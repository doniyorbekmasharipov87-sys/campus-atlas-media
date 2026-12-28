"""Timeline of IG-013 'An EMPTY lift going down - why does the motor have to work?' (Instagram Reel): native 1080x1920, 60 fps,
every frame rendered. Traction lift in a 10-stop shaft, cut away at the front (camera on the -y side): car (1000 kg model) on the left,
counterweight (1500 kg = car + 50 % of the 1000 kg rated load) on the right, 4 steel ropes over a traction sheave + deflector sheave in the
machine room. Ride 1: EMPTY car down from floor 10 at 1.0 m/s (counterweight rises). Ride 2 (hard cut): FULL car (40 x 25 kg test
weights = 1000 kg) down from floor 10. World unit = 1 m, z up. Voice starts come from the Edge word timings (voice/v*/w.json)."""
import math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAP = 0.20
_DUR_EST = [2.95, 4.63, 4.88, 5.6, 7.2, 6.8, 4.0, 5.6]


def _vdur(i):
    try:
        w = json.load(open(f"{HERE}/voice/v{i}/w.json"))["words"]; return w[-1]["end"]
    except Exception: return _DUR_EST[i]


VOICE = []
_t = 0.12
for _i in range(8):
    VOICE.append(round(_t, 3)); _t += _vdur(_i) + GAP
    if _i == 6: _t += 0.15
DUR = round(VOICE[-1] + _vdur(7) + 0.60, 2)
DUR = round(DUR * FPS) / FPS
NF = int(round(DUR * FPS))

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

# ---- geometry (m)
NFLOOR, FH = 10, 3.0
ZTOP = (NFLOOR - 1) * FH            # floor 10 level = 27.0
CARX, CARW, CARD, CABH = -0.32, 1.10, 1.40, 2.30
HITCH = 2.75                         # rope hitch above the car floor
CWX, CWH, CWW, CWD = 0.85, 2.40, 0.56, 0.24
ZSUM = ZTOP + 0.60                   # car floor z + counterweight bottom z = const (1:1 roping)
SLAB = 30.60                         # machine-room floor (bottom)
TSX, TSZ, TSR = 0.0, 31.75, 0.32     # traction sheave (rope centre-line radius)
DSX, DSZ, DSR = CWX - 0.25, 31.15, 0.25   # deflector sheave
VMAX, ACC = 1.0, 0.6                 # rated speed 1.0 m/s, acceleration 0.6 m/s^2 (model)
ROPE_Y = (-0.075, -0.025, 0.025, 0.075)

# ---- rides
def _ride(t, t0, z0, z1):
    """position along a ride starting at rest at t0 from z0 to z1 (trapezoid velocity profile); returns (z, v_signed)"""
    D = abs(z1 - z0); sgn = 1 if z1 > z0 else -1
    ta = VMAX / ACC; da = 0.5 * ACC * ta * ta; tc = (D - 2 * da) / VMAX; T = 2 * ta + tc
    u = t - t0
    if u <= 0: return z0, 0.0
    if u < ta: s, v = 0.5 * ACC * u * u, ACC * u
    elif u < ta + tc: s, v = da + VMAX * (u - ta), VMAX
    elif u < T: w = T - u; s, v = D - 0.5 * ACC * w * w, ACC * w
    else: s, v = D, 0.0
    return z0 + sgn * s, sgn * v


R1_T0 = -0.5                              # empty ride starts before frame 0 -> already moving at frame 0
R2_CUT = VOICE[5] - 0.12                  # hard cut to the full car
R2_T0 = R2_CUT - 1.2                      # full ride started 1.2 s before the cut -> moving at the cut


def full(t): return t >= R2_CUT


def car(t):
    """(car floor z, signed speed m/s)"""
    if full(t): return _ride(t, R2_T0, ZTOP, 0.0)
    return _ride(t, R1_T0, ZTOP, 0.0)


def cw_z(t): return ZSUM - car(t)[0]


def rope_travel(t):
    """metres of rope passed over the traction sheave since the start of the current ride (sign: car going down = +)"""
    z = car(t)[0]; return ZTOP - z


def sheave_angle(t, r=TSR): return rope_travel(t) / r      # rad, clockwise seen from the front when the car goes down


def power_kw(t):
    """ideal motor power m g v (kW): >0 driving, <0 braking (regenerating). empty: -500 kg unbalance going down -> lifts the counterweight"""
    zc, v = car(t); load = 1000.0 if full(t) else 0.0
    unb = (1000.0 + load) - 1500.0                       # >0: car side heavier
    return -unb * 9.81 * (-v) / 1000 if v != 0 else 0.0  # v<0 (down): car side loses height: P_motor = -(unb) g |v|


# ---- cameras: shots (t0, t1, kind, params); hard cuts at shot boundaries
def _wt(i, word, nth=0):
    try:
        w = json.load(open(f"{HERE}/voice/v{i}/w.json"))["words"]; k = 0
        for x in w:
            if x["text"].lower().startswith(word.lower()):
                if k == nth: return VOICE[i] + x["start"]
                k += 1
    except Exception: pass
    return VOICE[i] + 1.0


T_CW = _wt(2, "counterweight")
T_MOTOR = _wt(4, "motor")
T_BRAKES = _wt(5, "brakes")
T_CROSS = next(i / 100 for i in range(0, 4000) if (lambda z: z + 1.3 <= ZSUM - z + 1.2)(_ride(i / 100, R1_T0, ZTOP, 0.0)[0]))
SHOTS = [(0.0, VOICE[2] - 0.1, "car1"), (VOICE[2] - 0.1, T_CW - 0.25, "top"), (T_CW - 0.25, T_MOTOR - 0.2, "cross"),
         (T_MOTOR - 0.2, R2_CUT, "motor"), (R2_CUT, T_BRAKES - 0.3, "car2"), (T_BRAKES - 0.3, VOICE[6] - 0.1, "brake"),
         (VOICE[6] - 0.1, VOICE[7] - 0.1, "answer"), (VOICE[7] - 0.1, DUR + 1, "cta")]
HARD = [s[0] for s in SHOTS[1:]]


def shot(t):
    for s in SHOTS:
        if s[0] <= t < s[1]: return s
    return SHOTS[-1]


def _orbit(tx, tz, phi, dist, el, ty=0.0):
    p = math.radians(phi); e = math.radians(el)
    loc = (tx + dist * math.cos(e) * math.sin(p), ty - dist * math.cos(e) * math.cos(p), tz + dist * math.sin(e))
    return loc, (tx, ty, tz)


def cam_at(t):
    """((loc, target), lens_mm, fstop)"""
    a, b, k = shot(t); u = (t - a) / max(1e-6, b - a); zc = car(t)[0]; zw = cw_z(t)
    if k == "car1":       # close on the empty car, pulling back while it travels down; frame 0 already moving
        tz = zc + 1.35; d = lerp(4.6, 7.6, seg(u, 0.0, 1.0)); ph = lerp(-14, 6, u); el = lerp(9, 3, u)
        return _orbit(lerp(-0.25, 0.05, u), tz, ph, d, el), 35, 8
    if k == "top":        # machine: traction sheave turning, ropes running; push-in
        return _orbit(0.22, 31.48, lerp(-38, -26, u), lerp(3.9, 3.4, u), lerp(7, 3, u)), 35, 8
    if k == "cross":      # car and counterweight meet half-way, then follow the (heavier) counterweight going up
        mid = (zc + 1.3 + zw + 1.2) / 2; span = abs((zc + 1.3) - (zw + 1.2))
        f = seg(t, T_CROSS + 1.2, T_CROSS + 4.5); tz = lerp(mid, zw + 1.25, f)
        d = lerp(min(12.0, max(7.4, 1.25 * span + 4.0)), 4.6, f)
        return _orbit(lerp(0.2, 0.72, f), tz, lerp(lerp(-10, 6, u), 2, f), d, lerp(2, 6, f)), 35, 8
    if k == "motor":      # machine room: the motor drives (lifts the heavier counterweight side)
        return _orbit(0.22, 31.45, lerp(-30, -18, u), lerp(3.8, 3.3, u), lerp(5, 1, u)), 35, 8
    if k == "car2":       # full car with test weights, from above-front
        return _orbit(lerp(-0.35, -0.2, u), zc + 1.05, lerp(-6, 10, u), lerp(4.4, 5.4, u), lerp(24, 15, u)), 35, 8
    if k == "brake":      # machine again: brake highlighted, motor brakes
        return _orbit(0.22, 31.48, lerp(-40, -28, u), lerp(3.4, 3.0, u), lerp(6, 2, u)), 35, 8
    if k == "answer":     # wide on the descending full car and the rising counterweight
        mid = (zc + 1.3 + zw + 1.2) / 2; span = abs((zc + 1.3) - (zw + 1.2))
        return _orbit(0.2, lerp(zc + 1.5, mid, 0.35), lerp(-12, -2, u), max(7.0, 0.9 * span + 5.5), 3), 35, 8
    # cta: keep moving to the last frame
    return _orbit(-0.2, zc + 1.4, -16 + 30 * u, 6.2 - 0.8 * u, 6 + 4 * u), 35, 8
