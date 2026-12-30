"""Timeline of IG-023 'Why don't train wheels need a differential?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; beats are anchored to word timings.

World: metres, z up, z = 0 at the rail crown. Track centre line: straight along +x for s < 0, then a circular curve to the LEFT
(+y) of radius R = 1000 m for s >= 0. Left rail = inner rail of the curve, right rail = outer rail.
Wheelset (generic, no brand): two 920 mm wheels with a 1:20 coned tread and a flange on the inside, pressed on one solid axle,
axle boxes outside. Rails 60 kg/m-like profile, canted 1:20 inward (so the cone sits on the rail crown), concrete sleepers every
0.6 m with clips, ballast. Wheelset-local frame: x forward, y left, z up; axle along y.
Model (ideal cones, pure rolling, no creep/suspension, see calc.py): shift y outward -> outer wheel rolls on r0 + g*y, inner on
r0 - g*y; for R = 1000 m pure rolling needs y = r0*b/(g*R) = 6.90 mm -> 460.345 / 459.655 mm. Flange touches at ~8 mm (FLANGE_Y)."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.24, 0.22, 0.22, 0.22, 0.24, 0.22, 0.24, 0.30]
EST = [4.7, 8.6, 4.9, 3.3, 7.8, 2.9, 3.1, 3.6, 2.8]


def _words(i):
    try: return json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return None


WJ = [_words(i) for i in range(len(EST))]
VLEN = [(w[-1]["end"] + 0.06) if w else e for w, e in zip(WJ, EST)]
VOICE = [0.10]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.55, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, default=None, exact=False):
    k = 0
    for w in (WJ[sec] or []):
        tx = w["text"].lower().strip('.,!?:;')
        if (tx == word.lower()) if exact else tx.startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    if default is not None: return VOICE[sec] + default
    raise KeyError(word)


T1, T2, T3, T4, T5, T6, T7, T8 = (VOICE[k] - 0.08 for k in range(1, 9))
T_AXLE = wt(0, "axle", default=2.1); T_HOW = wt(0, "how", default=3.1)
T_OUTER1, T_LONGER = wt(1, "outer", default=1.6), wt(1, "longer", default=3.5)
T_A, T_B, T_C = wt(1, "A", 2, default=4.3, exact=True), wt(1, "B", default=5.8, exact=True), wt(1, "C", default=7.6, exact=True)
T_CYL, T_CONE, T_ONE2, T_FAT = wt(2, "cylinder", default=1.3), wt(2, "cone", default=2.3), wt(2, "One", default=3.0, exact=True), wt(2, "fatter", default=3.8)
T_DRIFT, T_SEVEN = wt(3, "drifts", default=1.4), wt(3, "seven", default=2.3)
T_OUT4, T_INNER4, T_NOSLIP = wt(4, "outer", default=0.5), wt(4, "inner", default=4.5), wt(4, "No", default=7.0, exact=True)
T_STEER = wt(5, "steer", default=1.9)
T_TIGHT, T_FLANGE6 = wt(6, "tight", default=0.6), wt(6, "flanges", default=1.4)
T_ANS, T_SO = wt(7, "Answer", default=0.1), wt(7, "So", default=2.0, exact=True)
T_THANK, T_LIKE = wt(8, "Thanks", default=0.1), wt(8, "Like", default=1.2, exact=True)
HARD = [T2, T4, T5, T6, T7]                 # hard cuts (straight cuts on the voice line starts)

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def ramp(t, a, b, e=0.25):
    """0..1 over [a, b], constant speed in the middle, smooth ends"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    T = b - a; e = min(e, T / 2.01); v = 1.0 / (T - e); x = t - a
    if x < e: return v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 - v * y * y / (2 * e)
    return v * (x - e / 2)


# ---------------- geometry (m)
R = 1000.0                 # curve radius at the track centre
B = 0.7535                 # half distance between the rail-head centres (standard gauge 1435 mm + 72 mm head)
B_CALC = 0.75              # half contact distance used in the ledger (1.5 m)
R0 = 0.460                 # nominal rolling radius (920 mm wheel)
GAM = 1 / 20               # tread cone 1:20
CANT = math.atan(1 / 20)   # rails canted 1:20 inward
Y_CURVE = R0 * B_CALC / (GAM * R)          # 6.90 mm
V = 3.0                    # rolling speed of the model (m/s), 'slow model speed'
S_TRACK = (-240.0, 420.0)


def track(s):
    """centre point (x, y), unit tangent, unit left normal at arclength s"""
    if s < 0: return np.array([s, 0.0]), np.array([1.0, 0.0]), np.array([0.0, 1.0])
    f = s / R
    return np.array([R * math.sin(f), R * (1 - math.cos(f))]), np.array([math.cos(f), math.sin(f)]), np.array([-math.sin(f), math.cos(f)])


# wheel profile (w = lateral, outward from the nominal contact line, m; r = radius, m); closed polygon incl. rim, web and hub
def tread_r(w): return R0 - GAM * w


WHEEL_PROFILE = (
    [(-0.070, 0.400), (-0.070, R0 + 0.016), (-0.068, R0 + 0.022), (-0.064, R0 + 0.026), (-0.059, R0 + 0.028), (-0.054, R0 + 0.0278),
     (-0.050, R0 + 0.0255), (-0.047, R0 + 0.020), (-0.0455, R0 + 0.015), (-0.044, R0 + 0.010), (-0.0425, R0 + 0.006), (-0.040, R0 + 0.0035),
     (-0.036, R0 + 0.0022), (-0.031, R0 + 0.0016)]
    + [(w, tread_r(w)) for w in np.linspace(-0.026, 0.056, 12)]
    + [(0.060, tread_r(0.060) - 0.0025), (0.063, tread_r(0.063) - 0.006), (0.065, R0 - 0.012), (0.065, 0.405), (0.060, 0.398),
       (0.022, 0.394), (0.012, 0.370), (0.010, 0.300), (0.014, 0.230), (0.022, 0.165), (0.030, 0.148), (0.080, 0.146), (0.084, 0.140),
       (0.084, 0.0985), (-0.096, 0.0985), (-0.096, 0.140), (-0.092, 0.146), (-0.040, 0.148), (-0.028, 0.165), (-0.020, 0.230),
       (-0.016, 0.300), (-0.018, 0.370), (-0.026, 0.394), (-0.060, 0.398)])


# rail profile in rail coords (u = lateral outward from the head centre, z), before the cant; closed, counter-clockwise
def _rail_profile():
    P = []
    for u in np.linspace(0.020, -0.020, 9): P.append((u, -u * u / (2 * 0.300)))                     # crown R 300
    for k in range(1, 7):                                                                          # gauge corner R 13 (inside, u < 0)
        a = math.radians(90 + 90 * k / 6); P.append((-0.023 + 0.013 * math.cos(a), -0.014 + 0.013 * math.sin(a)))
    P += [(-0.036, -0.051), (-0.0083, -0.069), (-0.0083, -0.140), (-0.020, -0.155), (-0.075, -0.162), (-0.075, -0.172),
          (0.075, -0.172), (0.075, -0.162), (0.020, -0.155), (0.0083, -0.140), (0.0083, -0.069), (0.036, -0.051)]
    for k in range(0, 6):                                                                          # field corner
        a = math.radians(0 + 90 * k / 6); P.append((0.023 + 0.013 * math.cos(a), -0.014 + 0.013 * math.sin(a)))
    return P


RAIL_PROFILE = _rail_profile()


def cant_rot(u, z, a=CANT):
    """inward cant: the crown tangent rises outward (matches the cone, contact at the crown)"""
    return (u * math.cos(a) - z * math.sin(a), u * math.sin(a) + z * math.cos(a))


RAIL_C = [cant_rot(u, z) for u, z in RAIL_PROFILE]


def _flange_touch():
    """outward shift at which the outer wheel's flange first meets the outer rail (2D section in the axle plane)"""
    from matplotlib.path import Path
    rail = Path(RAIL_C)
    fl = [(w, r) for w, r in WHEEL_PROFILE[:14]]
    fine = []
    for (w1, r1), (w2, r2) in zip(fl[:-1], fl[1:]):
        for k in range(20): fine.append((w1 + (w2 - w1) * k / 20, r1 + (r2 - r1) * k / 20))
    for y in np.arange(0.0, 0.0200, 0.0001):
        H = R0 + GAM * y
        pts = [(w + y, H - r) for w, r in fine]          # wheel w -> rail u (outer wheel moved outward by y)
        if rail.contains_points(pts).any(): return round(y - 0.0001, 4)
    return 0.02


FLANGE_Y = _flange_touch()


# ---------------- states
def s_of(t):
    if T5 <= t < T6: return -150.0 + V * (t - T5)          # straight track (separate shot)
    return 24.0 + V * t


def y_of(t):
    """outward shift of the wheelset (m, + = towards the outer rail = -left)"""
    if t < T3 + 0.4: return 0.0
    if t < T4: return Y_CURVE * ramp(t, T_DRIFT - 0.15, T_SEVEN + 0.55, 0.35)
    if t < T5: return Y_CURVE
    if t < T6:                                              # straight: started off-centre, cones steer it back (true size)
        s = s_of(t); s0 = s_of(T5); return 0.0060 * math.exp(-(s - s0) / 14.0) * math.cos(2 * math.pi * (s - s0) / 16.5)
    if t < T7: return lerp(Y_CURVE, FLANGE_Y, ramp(t, T_TIGHT - 0.1, T_FLANGE6 + 0.2, 0.3))
    return Y_CURVE


def radii(y):
    """(right/outer, left/inner) rolling radius at the contact for an outward shift y (cone region)"""
    return R0 + GAM * y, R0 - GAM * y


def pose(t):
    """world pose of the wheelset centre at axle height: position, forward, left, roll (rad), spin (rad), y"""
    s = s_of(t); y = y_of(t); c, T, N = track(s)
    rr, rl = radii(y); H = (rr + rl) / 2
    p = c - N * y
    roll = -(rr - rl) / (2 * B)
    spin = s / R0
    return np.array([p[0], p[1], H]), np.array([T[0], T[1], 0.0]), np.array([N[0], N[1], 0.0]), roll, spin, y


def to_world(t, loc):
    """wheelset-local (x fwd, y left, z up from the rail crown) -> world (follows the wheelset along the track, not its shift)"""
    s = s_of(t); c, T, N = track(s); x, y, z = loc
    return (c[0] + T[0] * x + N[0] * y, c[1] + T[1] * x + N[1] * y, z)


def contact_world(t, side):
    """contact point on the rail crown, side = -1 right/outer rail, +1 left/inner rail"""
    return to_world(t, (0.0, side * B, 0.0))


# ---------------- camera (wheelset-local positions, converted to world each frame)
def _cam(loc, tgt, lens): return (tuple(loc), tuple(tgt)), lens


SEC_D = 0.56               # section macro: camera distance behind the axle plane (= clip distance -> planar cut at x = 0)
SEC_Y = -B - 0.004         # section macro: lateral centre (outer rail)
T_SWING0, T_SWING1 = T2 + 0.95, T2 + 1.55          # exterior 3/4 macro -> axis-aligned behind
T_SLIDE1 = T_SWING1 + 0.70                          # sideways dolly into the section
T_CLIP0, T_CLIP1 = T_SWING0 + 0.25, T_SWING1        # cutting plane sweeps from the camera to the axle plane


def clip_of(t):
    """camera clip start (m): > 0.05 only in the section macro shots"""
    if T2 <= t < T3: return lerp(0.01, SEC_D, ramp(t, T_CLIP0, T_CLIP1, 0.15))
    if T3 <= t < T4 or T6 <= t < T7: return SEC_D
    return 0.01


def cam_raw(t):
    if t < T1:                       # hook: behind-right, wheelset in front, curve ahead
        k = ramp(t, -0.4, T1, 0.5)
        return to_world(t, (lerp(-4.4, -3.7, k), lerp(-1.95, -1.65, k), lerp(1.55, 1.40, k))), to_world(t, (lerp(1.6, 1.9, k), lerp(0.75, 0.80, k), 0.20)), 30
    if t < T2:                       # crane up and back: the whole curve, outer vs inner rail
        k = ramp(t, T1 - 0.1, T1 + 3.4, 0.9); k2 = ramp(t, T1 + 3.0, T2, 0.5)
        loc = (lerp(-3.7, -48.0, k) - 6 * k2, lerp(-1.65, -26.0, k) - 4 * k2, lerp(1.40, 34.0, k) + 3 * k2)
        tgt = (lerp(1.9, 70.0, k), lerp(0.80, 6.0, k), lerp(0.20, 0.0, k))
        return to_world(t, loc), to_world(t, tgt), lerp(30, 32, k)
    if t < T4:                       # macro of the outer (right) wheel: 3/4 exterior, swing behind (outside the wheel), slide into the section
        ka = ramp(t, T2, T_SWING0, 0.4); ks = smooth(ramp(t, T_SWING0, T_SWING1, 0.25)); kl = ramp(t, T_SWING1, T_SLIDE1, 0.3); kz = ramp(t, T_SLIDE1, T4, 0.5)
        ext = (lerp(-0.95, -0.85, ka), -B - lerp(0.78, 0.70, ka), lerp(0.24, 0.20, ka)); ext_t = (0.0, -B + 0.02, lerp(0.13, 0.10, ka))
        if t < T_SWING1:
            sec = (-SEC_D, -B - 0.30, 0.014); sec_t = (0.0, -B - 0.30, 0.014)
            loc = tuple(lerp(a_, b_, ks) for a_, b_ in zip(ext, sec)); tgt = tuple(lerp(a_, b_, ks) for a_, b_ in zip(ext_t, sec_t))
            return to_world(t, loc), to_world(t, tgt), lerp(35, 55, ks)
        yy = lerp(-B - 0.30, SEC_Y, kl)
        return to_world(t, (-SEC_D, yy, 0.014)), to_world(t, (0.0, yy, 0.014)), lerp(55, 58, kz)
    if t < T5:                       # behind, raised: both wheels + axle, radius lines
        k = ramp(t, T4, T5, 0.6)
        return to_world(t, (lerp(-6.9, -6.4, k), lerp(-0.35, -0.15, k), lerp(1.10, 1.05, k))), to_world(t, (0.0, 0.0, 0.26)), 28
    if t < T6:                       # straight track, from above and behind: the cones steer it back to the centre
        k = ramp(t, T5, T6, 0.5)
        return to_world(t, (lerp(-6.5, -5.8, k), lerp(-1.6, -1.3, k), lerp(5.6, 5.2, k))), to_world(t, (lerp(2.2, 2.6, k), 0.0, 0.0)), 30
    if t < T7:                       # section macro again: flange against the gauge face (tighter curve)
        k = ramp(t, T6, T7, 0.6)
        return to_world(t, (-SEC_D, SEC_Y + lerp(0.010, 0.016, k), 0.006)), to_world(t, (0.0, SEC_Y + lerp(0.010, 0.016, k), 0.006)), lerp(58, 62, k)
    # answer + thanks: front-left, the wheelset rolls towards the camera on the curve
    k = ramp(t, T7, DUR, 0.8)
    return to_world(t, (lerp(3.7, 4.4, k), lerp(2.2, 2.7, k), lerp(0.95, 1.15, k))), to_world(t, (lerp(0.0, -0.3, k), lerp(-0.1, -0.15, k), 0.30)), 30


def cam_at(t):
    loc, tgt, lens = cam_raw(t); return (loc, tgt), lens


def project(t, p):
    (loc, tgt), lens = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def label(t):
    if t < T2: return "MODEL · one wheelset (bogie hidden), slow speed"
    if t < T_CLIP0: return "MACRO · outer wheel, true size"
    if t < T4: return "CUTAWAY · section at the axle · true size"
    if t < T5: return "MODEL · curve R = 1 000 m"
    if t < T6: return "STRAIGHT TRACK · sideways path ×20"
    if t < T7: return "CUTAWAY · tighter curve (model)"
    return "MODEL · ideal cones"


if __name__ == "__main__":
    print("DUR", DUR, "NF", NF, "T", [round(x, 2) for x in (T1, T2, T3, T4, T5, T6, T7, T8)])
    print("Y_CURVE mm", round(Y_CURVE * 1000, 3), "FLANGE_Y mm", FLANGE_Y * 1000, "radii", [round(r * 1000, 3) for r in radii(Y_CURVE)])
    for t in np.arange(0, DUR, 1.0):
        p, T, N, roll, spin, y = pose(t); print(f"{t:5.1f} s {s_of(t):7.2f} y {y*1000:6.2f} mm roll {math.degrees(roll):7.4f} pos {p.round(2)}")
