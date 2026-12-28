"""Timeline of IG-015 'A light ball on a heavy ball: can it bounce higher than it fell?' (Instagram Reel): native 1080x1920, 60 fps.
Physics (calc.py): basketball M = 0.600 kg (R 0.1215 m), tennis ball m = 0.058 kg (R 0.0335 m), dropped from 1.0 m (basketball bottom),
small gap 25 mm between the balls (textbook 'sequential collisions' model). Contacts are ideal linear springs without damping (perfectly
elastic): floor-basketball 4 ms, ball-ball 1.5 ms -> tennis ball leaves at 2.65 v, rises 7.0 m; basketball 0.65 v, 0.42 m.
The physical clock tau is mapped to screen time with smooth monotone time-warps (slow motion, labelled on screen).
World: metres, z up, floor z = 0, wall plane y = WALL_Y (camera looks +y)."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
G = 9.81
M, m = 0.600, 0.058
RB, RT = 0.1215, 0.0335            # basketball (size 7, d 243 mm), tennis ball (d 67 mm)
RP, MP = 0.020, 0.0027             # follow-up: table-tennis ball (40 mm, 2.7 g)
H0 = 1.0; GAP = 0.025
WALL_Y = 0.55; BOARD_X = -0.36     # height board on the wall, left of the balls
SOLO_X = 0.0                       # shot 2: tennis ball alone, same spot (basketball hidden)
V0 = math.sqrt(2 * G * H0)

GAPS = [0.16, 0.18, 0.16, 0.16, 0.18, 0.16, 0.16, 0.20, 0.16]
EST = [3.78, 4.86, 4.91, 3.24, 4.54, 5.48, 3.67, 4.28, 4.03, 3.27]


def _lens():
    out = []
    for i, e in enumerate(EST):
        try: out.append(json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"][-1]["end"] + 0.06)
        except Exception: out.append(e)
    return out


VLEN = _lens()
VOICE = [0.12]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.55, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS


def W(i, word, nth=0):
    """screen time of a word in voice line i"""
    try: ws = json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return VOICE[i] + 0.5
    k = 0
    for w in ws:
        if w["text"].lower().strip('.,!?:;').startswith(word.lower()):
            if k == nth: return VOICE[i] + w["start"]
            k += 1
    raise KeyError(word)


SH = [VOICE[k] - 0.06 for k in range(1, 10)]   # shot starts: 1 solo, 2-4 super slow, 5 flight, 6 basketball, 7 wide, 8 CTA
S1, S2, S5, S6, S7, S8 = SH[0], SH[1], SH[4], SH[5], SH[6], SH[7]
HARD = [S1, S2, S5, S6, S7, S8]

# ---------------- physics: stack drop, ideal springs, dt = 2 us
K1 = M * (math.pi / 0.004) ** 2
MU = M * m / (M + m); K2 = MU * (math.pi / 0.0015) ** 2
K3 = m * (math.pi / 0.004) ** 2     # tennis ball on the floor (only if it lands; not shown)
_cache = os.path.join(HERE, ".sim.npz")


def _sim():
    dt = 2e-6; n = int(3.2 / dt); step = 25
    zb = H0 + RB; zt = zb + RB + GAP + RT; vb = vt = 0.0
    out = []; contact = []
    for i in range(n):
        d1 = RB - zb; d2 = (RB + RT) - (zt - zb); d3 = RT - zt
        fb = -M * G + (K1 * d1 if d1 > 0 else 0.0) - (K2 * d2 if d2 > 0 else 0.0)
        ft = -m * G + (K2 * d2 if d2 > 0 else 0.0) + (K3 * d3 if d3 > 0 else 0.0)
        vb += fb / M * dt; vt += ft / m * dt; zb += vb * dt; zt += vt * dt
        if i % step == 0: out.append((i * dt, zb, zt, vb, vt))
        contact.append(1 if d1 > 0 else (2 if d2 > 0 else 0)) if i % step == 0 else None
    a = np.array(out); c = np.array([x for x in contact if x is not None])
    return a, c


if os.path.exists(_cache):
    _z = np.load(_cache); SIM, CON = _z["a"], _z["c"]
else:
    SIM, CON = _sim(); np.savez(_cache, a=SIM, c=CON)
TAU = SIM[:, 0]
def _first_run(idx):
    k = 1
    while k < len(idx) and idx[k] == idx[k - 1] + 1: k += 1
    return idx[:k]
_i1 = _first_run(np.where(CON == 1)[0]); _i2 = _first_run(np.where(CON == 2)[0])
TF0, TF1 = TAU[_i1[0]], TAU[_i1[-1]]           # floor contact (basketball)
TC0, TC1 = TAU[_i2[0]], TAU[_i2[-1]]           # ball-ball contact
_after = _i2[-1] + 40
VT_OUT, VB_OUT = SIM[_after, 4], SIM[_after, 3]
_fl = _after + np.argmax(SIM[_after:, 2]); T_APEX = TAU[_fl]; Z_APEX = SIM[_fl, 2]
ZT_C = SIM[_i2[-1], 2]                          # tennis centre height when it leaves
B_APEX_T = TAU[_after + np.argmax(SIM[_after:_after + 9000, 1])]


def state(tau):
    """(zb, zt, vb, vt) at physical time tau"""
    tau = min(max(tau, 0.0), TAU[-1]); j = np.searchsorted(TAU, tau)
    if j <= 0: return tuple(SIM[0, 1:])
    k = (tau - TAU[j - 1]) / (TAU[j] - TAU[j - 1]); return tuple(SIM[j - 1, 1:] * (1 - k) + SIM[j, 1:] * k)


def solo_z(tau):
    """tennis ball alone, perfect bounce from 1 m (bottom height), centre z"""
    T = 2 * math.sqrt(2 * H0 / G); x = tau % T
    tf = T / 2
    h = H0 - 0.5 * G * x * x if x < tf else 0.5 * G * (T - x) ** 2 * 0 + H0 - 0.5 * G * (T - x) ** 2
    return RT + max(0.0, h)


def pchip(xs, ys):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); h = np.diff(xs); dl = np.diff(ys) / h; n = len(xs); d = np.zeros(n)
    for k in range(1, n - 1):
        if dl[k - 1] * dl[k] > 0: w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]; d[k] = (w1 + w2) / (w1 / dl[k - 1] + w2 / dl[k])
    d[0], d[-1] = dl[0], dl[-1]
    def f(x):
        k = int(np.clip(np.searchsorted(xs, x) - 1, 0, n - 2)); t = (x - xs[k]) / h[k]
        h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
        return h00 * ys[k] + h10 * h[k] * d[k] + h01 * ys[k + 1] + h11 * h[k] * d[k + 1]
    return f


# time-warps (screen s -> tau) per shot
SLOW1 = 12.0
WARP_SUPER = pchip([S2, W(2, "floor") - 0.05, W(2, "speed") + 0.10, W(3, "two") - 0.05, W(4, "back") + 0.05, S5],
                   [TF0 - 0.018, TF0, TF1 + 0.00005, TC0, TC1, TC1 + 0.010])
WARP_FLY = pchip([S5, W(5, "seven") , W(5, "seven", 1) + 0.1, S6], [TC1 + 0.010, TC1 + 0.38, T_APEX, T_APEX + 0.06])
WARP_BB = lambda s: TC1 + 0.004 + (s - S6) * (0.80 / (S7 - S6))          # basketball bounce, ~x4.7 slow
WARP_WIDE = pchip([S7, S8], [0.33, 1.70])
SLOW8 = 22.0


def tau_at(t):
    if t < S1: return 0.07 + t / SLOW1
    if t < S2: return None                       # solo ball shot
    if t < S5: return float(WARP_SUPER(t))
    if t < S6: return float(WARP_FLY(t))
    if t < S7: return WARP_BB(t)
    if t < S8: return float(WARP_WIDE(t))
    return 0.04 + (t - S8) / SLOW8               # CTA: three-ball stack falling, slow


def shot(t):
    for k, s in enumerate([S1, S2, S5, S6, S7, S8]):
        if t < s: return k
    return 6


def balls(t):
    """dict: basketball/tennis/pingpong centre (x, y, z), squash factors, visibility"""
    k = shot(t); tau = tau_at(t)
    d = dict(bb=(0, 0, RB), tb=(0, 0, 0), pp=None, show_bb=True, show_tb=True, sq_b=0.0, sq_t=0.0, tau=tau)
    if k == 1:
        z = solo_z(t - S1 + 0.0); d.update(show_bb=False, tb=(SOLO_X, 0, z)); d["sq_t"] = max(0.0, RT - z); return d
    if k == 6:
        zb = H0 + RB - 0.5 * G * tau * tau; zt = zb + RB + GAP + RT; zp = zt + RT + GAP * 0.8 + RP
        d.update(bb=(0, 0, zb), tb=(0, 0, zt), pp=(0, 0, zp)); return d
    zb, zt, vb, vt = state(tau)
    d.update(bb=(0, 0, zb), tb=(0, 0, zt), sq_b=max(0.0, RB - zb), sq_t=max(0.0, (RB + RT) - (zt - zb)))
    return d


# ---------------- camera
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def frame_cam(cx, cz, ppm, px=(540, 960), phi=0.0, el=0.0, lens=50.0, ty=0.0):
    """camera showing world point (cx, ty, cz) at pixel px, ppm pixels per metre at that depth; phi = yaw (deg), el = elevation (deg)"""
    f = lens / 24.0 * 1920; dist = f / ppm
    tx = cx + (540 - px[0]) / ppm; tz = cz + (px[1] - 960) / ppm
    p, e = math.radians(phi), math.radians(el)
    loc = (tx + dist * math.sin(p) * math.cos(e), ty - dist * math.cos(p) * math.cos(e), tz + dist * math.sin(e))
    return (loc, (tx, ty, tz)), lens


_zt_s = {}
def _track_z(t):
    """smoothed tennis-ball height for the flight shot (camera follows with a little lag)"""
    key = round(t * FPS)
    if key in _zt_s: return _zt_s[key]
    acc, wsum = 0.0, 0.0
    for j in range(-12, 1):
        tt = max(S5, t + j / FPS); w = math.exp(j / 6.0); acc += w * balls(tt)["tb"][2]; wsum += w
    _zt_s[key] = acc / wsum; return _zt_s[key]


def cam_at(t):
    k = shot(t); fs = 8.0
    if k == 0:       # hook: low 3/4 view of the falling stack, push-in
        u = t / S1; zc = balls(t)["bb"][2] + 0.10
        (lt, ln) = frame_cam(0.0, zc, lerp(1250, 1400, smooth(u)), (560, 1060), phi=lerp(-16, -9, u), el=lerp(-4, 0, u), lens=45)
    elif k == 1:     # solo ball, side view with the board
        u = (t - S1) / (S2 - S1); (lt, ln) = frame_cam(-0.14, 0.62, lerp(1080, 1130, u), (540, 1010), phi=lerp(8, 4, u), el=lerp(3, 2, u), lens=50)
    elif k == 2:     # super slow motion close-up of the contact zone, slow orbit
        u = (t - S2) / (S5 - S2); zc = 0.24
        (lt, ln) = frame_cam(0.0, zc, lerp(2150, 2300, smooth(u)), (560, 980), phi=lerp(-28, 22, smooth(u)), el=lerp(4, 9, u), lens=60); fs = 5.6
    elif k == 3:     # flight: camera rises with the tennis ball along the board
        u = (t - S5) / (S6 - S5); zc = max(0.62, _track_z(t))
        (lt, ln) = frame_cam(-0.12, zc, lerp(1350, 1250, u), (600, lerp(1000, 860, smooth(u))), phi=lerp(-6, 4, u), el=lerp(4, 0, u), lens=45)
    elif k == 4:     # basketball barely bounces, low side view
        u = (t - S6) / (S7 - S6); (lt, ln) = frame_cam(-0.10, 0.42, lerp(1180, 1240, u), (560, 1000), phi=lerp(10, 5, u), el=lerp(1, 2, u), lens=50)
    elif k == 5:     # wide: the whole 8 m wall
        u = (t - S7) / (S8 - S7); (lt, ln) = frame_cam(-0.10, 4.15, lerp(156, 161, smooth(u)), (560, 1060), phi=lerp(-3, 2, u), el=lerp(2, 1, u), lens=35)
    else:            # CTA: three-ball stack, slow descent, gentle arc
        u = (t - S8) / max(0.1, DUR - S8); zc = balls(t)["tb"][2] - 0.05
        (lt, ln) = frame_cam(0.0, zc, lerp(1000, 1060, smooth(u)), (560, 1240), phi=lerp(-12, 10, u), el=lerp(-2, 3, u), lens=45)
    return lt, ln, fs


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


if __name__ == "__main__":
    print("VOICE", [round(v, 2) for v in VOICE], "DUR", DUR, "NF", NF)
    print(f"floor contact {TF0:.5f}-{TF1:.5f}, ball contact {TC0:.5f}-{TC1:.5f}, overlap {TC0 < TF1}")
    print(f"v = {V0:.3f}; tennis out {VT_OUT / V0:.3f} v, basketball out {VB_OUT / V0:.3f} v; apex {Z_APEX - RT:.3f} m (bottom) at {T_APEX:.3f} s; "
          f"rise above contact {Z_APEX - ZT_C:.3f} m; basketball apex {B_APEX_T:.3f}")
    print("shots", [round(x, 2) for x in [S1, S2, S5, S6, S7, S8]])
