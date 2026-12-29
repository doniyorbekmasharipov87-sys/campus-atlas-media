"""Timeline of IG-019 'Why does a tape measure stand out straight in mid-air?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every shot is anchored to them.
World: metres, z up, workbench top z = 0, bench front edge x = EDGE, blades leave their cases along +x.
Case A (curved, the real tape) sits on a wooden riser at y = YA, case B (same steel, flattened) on the bench at y = YB.
Blade shapes are physical: quasi-static large-deflection elastica under the blade's own weight (calc.py numbers:
E 200 GPa, 7850 kg/m3, 25 x 0.15 mm; curved = circular arc 3 mm deep, I 3.14 mm^4 vs flat 0.0070 mm^4 -> 446x).
The fold (shot 5) is a model: local flattening at the root + rigid-body swing of the outer part under gravity, damped."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.22, 0.26, 0.22, 0.22, 0.30, 0.22, 0.30, 0.34]
EST = [5.2, 4.9, 4.8, 4.1, 6.1, 4.0, 2.8, 5.4, 3.2]

# ---------------- physics constants (calc.py)
EY, RHO, G = 200e9, 7850.0, 9.81
BW, BT, DEPTH = 0.025, 0.15e-3, 0.003
I_FLAT = BW * BT ** 3 / 12
I_CURV = 3.138e-12
QW = RHO * G * BW * BT                     # 0.289 N/m
EI_F, EI_C = EY * I_FLAT, EY * I_CURV


def _words(i):
    try: return json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return None


WJ = [_words(i) for i in range(len(EST))]
VLEN = [(w[-1]["end"] + 0.06) if w else e for w, e in zip(WJ, EST)]
VOICE = [0.10]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.60, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, default=None):
    k = 0
    for w in (WJ[sec] or []):
        if w["text"].lower().strip('.,!?:;').startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    if default is not None: return VOICE[sec] + default
    raise KeyError(word)


T1, T2, T3, T4, T5, T6, T7, T8 = (VOICE[k] - 0.08 for k in range(1, 9))
T_FLOPS = wt(0, "flops", default=4.7)
T_STAND = wt(0, "stand", default=3.0)
T_PUSH = wt(5, "push", default=0.3)
T_FLAT5 = wt(5, "flattens", default=1.8)
T_FOLDS = wt(5, "folds", default=3.6)
T_ROLLS = wt(6, "rolls", default=1.1)
T_CURVED2 = wt(2, "curved", default=3.6)
T_FLAT2 = wt(2, "flat", default=2.1)
T_POINT = wt(3, "point", default=2.5)
T_THREE = wt(4, "three", default=1.7)
T_FOUR = wt(4, "four", default=4.4)
T_CUT5 = T_FLAT5 - 0.30
HARD = [T2, T3, T5, T_CUT5, T6, T7]        # straight cuts between shot set-ups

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


# ---------------- layout
EDGE = 0.030                                # bench front edge (x)
RISER_H = 0.090
YA, YB = 0.055, -0.055
CASE_L, CASE_H, CASE_D = 0.075, 0.075, 0.038
MOUTH_Z = 0.006                             # blade leaves the case 6 mm above the case bottom
SPOOL = (-0.040, 0.036)                     # spool centre (x, z) in the case frame (case front at x = 0, bottom at z = 0)
RC = SPOOL[1] - MOUTH_Z                     # outer radius of the coiled blade (30 mm)
BENCH_X = -0.40; BENCH_Y = -0.21; BENCH_Z = (0.016, 0.052); BENCH_L = 0.06   # cut sections (flat low, curved above it), cut faces at x = BENCH_X


def case_base(which):
    """(x, y, z) of the case's front-bottom-centre"""
    return (0.0, YA, RISER_H) if which == "A" else (0.0, YB, 0.0)


# ---------------- elastica tables (clamped at the mouth, horizontal, own weight), cached
_cache = os.path.join(HERE, ".elastica.npz")
NS = 240


def _elastica(L, EI):
    if L < 1e-4: return np.zeros(NS)
    s = np.linspace(0, L, NS); ds = s[1] - s[0]; c = QW / EI

    def run(k0):
        th = np.zeros(NS); k = k0
        for i in range(NS - 1):
            k += -c * (L - s[i]) * math.cos(th[i]) * ds; th[i + 1] = th[i] + k * ds
        return th, k
    lo, hi = -400.0, 0.0
    for _ in range(60):
        mid = (lo + hi) / 2; _, ke = run(mid)
        if ke < 0: lo = mid
        else: hi = mid
    return run((lo + hi) / 2)[0]


LF_GRID = np.linspace(0.0, 0.34, 69)
LC_GRID = np.linspace(0.0, 1.40, 71)
if os.path.exists(_cache):
    _z = np.load(_cache); THF, THC = _z["f"], _z["c"]
else:
    THF = np.array([_elastica(L, EI_F) for L in LF_GRID]); THC = np.array([_elastica(L, EI_C) for L in LC_GRID])
    np.savez(_cache, f=THF, c=THC)


def theta_of(L, curved):
    """tangent angle theta(u), u = 0..1 along the outside length from the mouth to the tip"""
    grid, tab = (LC_GRID, THC) if curved else (LF_GRID, THF)
    L = min(max(L, 0.0), grid[-1]); j = int(np.clip(np.searchsorted(grid, L), 1, len(grid) - 1))
    k = (L - grid[j - 1]) / (grid[j] - grid[j - 1]); return tab[j - 1] * (1 - k) + tab[j] * k


# ---------------- extension E(t) outside the mouth for each case, per shot
E_HOOK = 0.245


def ext(t, which):
    if t < T2: return 0.085 + (E_HOOK - 0.085) * ramp(t, -0.6, T_FLOPS + 0.3, 0.9)
    if t < T5: return E_HOOK
    if t < T6: return E_HOOK + (1.30 - E_HOOK) * ramp(t, T_PUSH - 0.25, T_FLAT5 - 0.15, 0.35) if which == "A" else E_HOOK
    if t < T7: return 0.32 - (0.32 - 0.004) * ramp(t, T6 + 0.35, T7 - 0.25, 0.3)
    return E_HOOK


# ---------------- fold (shot 5, case A only): flatten at s = FOLD_A from the mouth, then the outer part swings down
FOLD_A, FOLD_LEN = 0.080, 0.030
T_KINK0 = T_FLAT5 - 0.05                     # local flattening starts on "flattens"
T_KINK1 = T_KINK0 + 0.30


def _fold_sim():
    L = 1.30; th = theta_of(L, True); u = np.linspace(0, 1, NS); s = u * L; ds = s[1] - s[0]
    x = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * ds)]); z = np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * ds)])
    j = int(FOLD_A / L * (NS - 1)); px, pz = x[j:] - x[j], z[j:] - z[j]
    m_ = QW / G * (L - FOLD_A); cx, cz = px.mean(), pz.mean()
    I = m_ * np.mean(px ** 2 + pz ** 2)
    dt = 1 / 2400.0; d = -0.18; w = 0.0; out = []; c = 3.0
    for i in range(int(6.0 / dt)):
        ca, sa = math.cos(d), math.sin(d); rx = ca * cx - sa * cz       # centroid horizontal arm after rotating by d (negative = down)
        tq = -m_ * G * rx - c * w * I
        w += tq / I * dt; d += w * dt; out.append(d)
    return np.array(out), dt


FOLD_D, FOLD_DT = _fold_sim()


def fold_delta(t):
    """extra rotation (rad, negative = downwards) of the outer part"""
    if t < T_KINK1: return -0.18 * smooth((t - T_KINK0) / (T_KINK1 - T_KINK0)) if t > T_KINK0 else 0.0
    i = min(len(FOLD_D) - 1, int((t - T_KINK1) / FOLD_DT)); return FOLD_D[i]


def fold_flat(t):
    """0..1 how much the cross-section at the fold has flattened"""
    return smooth((t - T_KINK0) / (T_KINK1 - T_KINK0 + 0.05))


# ---------------- blade centreline (in the case frame: x forward, z up), returns stations from the tip inwards
NST = 720
L_IN = 0.040 + 2 * math.pi * RC * 1.15


def blade_line(t, which):
    """arrays s (material distance from the tip), x, z, theta (tangent, pointing from tip towards the mouth is -theta dir),
    depth (transverse arc depth at each station)"""
    E = ext(t, which); curved = which == "A"; tot = E + L_IN
    s = np.linspace(0.0, tot, NST)
    x = np.zeros(NST); z = np.zeros(NST); th = np.zeros(NST); dep = np.zeros(NST)
    # outside: from the mouth (s = E) to the tip (s = 0); arc length from the mouth r = E - s
    out = s <= E; r = E - s[out]
    tha = theta_of(E, curved); uu = np.linspace(0, 1, NS) * max(E, 1e-6)
    thr = np.interp(r, uu, tha)
    if curved and T5 <= t < T6 and t > T_KINK0:
        thr = thr + fold_delta(t) * np.array([smooth((v - (FOLD_A - FOLD_LEN / 2)) / FOLD_LEN) for v in r])
    # integrate from the mouth outwards
    order = np.argsort(r); rs = r[order]; ts = thr[order]
    xs = np.zeros_like(rs); zs = np.zeros_like(rs)
    for i in range(1, len(rs)):
        d = rs[i] - rs[i - 1]; a = 0.5 * (ts[i] + ts[i - 1]); xs[i] = xs[i - 1] + math.cos(a) * d; zs[i] = zs[i - 1] + math.sin(a) * d
    xo = np.empty_like(xs); zo = np.empty_like(zs); to = np.empty_like(ts); xo[order] = xs; zo[order] = zs; to[order] = ts
    x[out] = xo; z[out] = zo + MOUTH_Z; th[out] = to
    dep[out] = DEPTH if curved else 0.0
    if curved and T5 <= t < T6 and t > T_KINK0:
        ff = fold_flat(t); dep[out] = DEPTH * (1 - ff * np.array([max(0.0, 1 - abs(v - FOLD_A) / (FOLD_LEN * 0.75)) ** 0.7 for v in r]))
    # inside: straight back to the tangent point under the spool, then around the coil (clockwise seen from -y)
    q = s[~out] - E
    xi = np.where(q <= -SPOOL[0], -q, 0.0); zi = np.full_like(q, MOUTH_Z); ti = np.zeros_like(q)
    arc = q > -SPOOL[0]
    qa = q[arc] + SPOOL[0]; phi = -math.pi / 2 - qa / RC; rr = RC - BT * 1.6 * qa / (2 * math.pi * RC)
    xi[arc] = SPOOL[0] + rr * np.cos(phi); zi[arc] = SPOOL[1] + rr * np.sin(phi); xi[~arc] = -q[~arc]
    ti[arc] = phi + math.pi / 2
    x[~out] = xi; z[~out] = zi; th[~out] = ti
    # transverse curvature: flat on the coil, opens to full depth over the last 18 mm before the mouth
    dep[~out] = (DEPTH if curved else 0.0) * np.clip(1 - q / 0.018, 0, 1)
    return s, x, z, th, dep


def spool_angle(t, which):
    """roll rotation (rad) = paid-out length / radius (positive = unwinding)"""
    return (ext(t, which) - E_HOOK) / RC


# ---------------- camera
def _cam(loc, tgt, lens): return (tuple(loc), tuple(tgt)), lens


def orbit(target, dist, az, el, lens):
    a, e = math.radians(az), math.radians(el)
    return _cam((target[0] + dist * math.cos(e) * math.sin(a), target[1] - dist * math.cos(e) * math.cos(a), target[2] + dist * math.sin(e)), target, lens)


def cam_raw(t):
    if t < T1:          # hook: 3/4 front-right, slow push in
        k = ramp(t, 0.0, T_FLOPS + 0.4, 0.8); return orbit((0.075, 0.0, lerp(0.07, 0.03, k)), lerp(0.56, 0.80, k), lerp(78, 77, k), lerp(19, 18, k), 40)
    if t < T2:          # prediction: slow orbit to a straighter side view
        k = ramp(t, T1, T2, 0.6); return orbit((0.075, 0.0, 0.03), lerp(0.80, 0.76, k), lerp(77, 84, k), lerp(18, 15, k), 40)
    if t < T3:          # slice: both cut ends, end-on
        k = ramp(t, T2, T3, 0.5); c = (BENCH_X - 0.004, BENCH_Y, (BENCH_Z[0] + BENCH_Z[1]) / 2 - 0.004)
        return _cam((c[0] + lerp(0.19, 0.16, k), c[1] - lerp(0.030, 0.010, k), c[2] + lerp(0.012, 0.006, k)), c, 50)
    if t < T4:          # flat end macro
        k = ramp(t, T3, T4, 0.5); c = (BENCH_X - 0.002, BENCH_Y, BENCH_Z[0])
        return _cam((c[0] + lerp(0.11, 0.075, k), c[1] - lerp(0.010, 0.004, k), c[2] + lerp(0.004, 0.0025, k)), c, 50)
    if t < T5:          # curved end macro, slow pull back to see the depth
        k = ramp(t, T4, T5, 0.6); c = (BENCH_X - 0.004, BENCH_Y, BENCH_Z[1] - 0.0015)
        return _cam((c[0] + lerp(0.098, 0.118, k), c[1] - lerp(0.004, 0.010, k), c[2] + lerp(0.004, 0.009, k)), c, 50)
    if t < T6:          # push too far: high behind-left of case A, looking along the blade
        k = ramp(t, T5, T6, 0.6)
        if t < T_CUT5:
            k = ramp(t, T5, T_CUT5, 0.5)
            return _cam((lerp(-0.26, -0.28, k), lerp(YA - 0.12, YA - 0.14, k), lerp(0.30, 0.31, k)), (lerp(0.42, 0.46, k), YA, lerp(-0.08, -0.12, k)), 22)
        k = ramp(t, T_KINK1 - 0.1, T_KINK1 + 1.3, 0.5)
        tg = (lerp(0.045, 0.08, k), YA, lerp(0.100, -0.20, k)); d = lerp(0.40, 1.00, k)
        return _cam((tg[0] + 0.47 * d, tg[1] - 0.87 * d, tg[2] + lerp(0.22, 0.05, k) * d), tg, 28)
    if t < T7:          # cutaway: side view of case A
        k = ramp(t, T6, T7, 0.5); c = (-0.022, YA, RISER_H + 0.034)
        return _cam((c[0] + lerp(0.010, 0.000, k), c[1] - lerp(0.30, 0.26, k), c[2] + lerp(0.030, 0.022, k)), c, 50)
    k = ramp(t, T7, DUR, 0.8); return orbit((0.075, 0.0, 0.03), lerp(0.82, 0.78, k), lerp(77, 80, k), lerp(20, 18, k), 40)


HOLD_FIX = [(4.95, 5.95, 1.2, 0.020), (T_CUT5 + 0.03, T_KINK1 - 0.07, 1.0, 0.020)]   # windows where nothing else moves: gentle C1 camera bump


def cam_at(t):
    (loc, tgt), lens = cam_raw(t)
    for a, b, deg, eps in HOLD_FIX:
        if a < t < b:
            u = (t - a) / (b - a); sn, cs = math.sin(math.pi * u), math.cos(math.pi * u)
            dl = math.radians(deg) * sn * sn; e = eps * sn * sn * cs
            v = np.array(loc) - np.array(tgt); c_, s_ = math.cos(dl), math.sin(dl)
            v = np.array([c_ * v[0] - s_ * v[1], s_ * v[0] + c_ * v[1], v[2]]) * (1 + e); loc = tuple(np.array(tgt) + v)
    return (loc, tgt), lens, (64.0 if T2 <= t < T5 else 8.0)


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def show_b(t): return not (T5 <= t < T7)
def cutaway(t): return T6 <= t < T7
def blade_pt(t, which, s_from_tip):
    """world point on the blade centreline (top surface centre) at material distance s from the tip"""
    s, x, z, th, dep = blade_line(t, which); bx, by, bz = case_base(which)
    return (bx + float(np.interp(s_from_tip, s, x)), by, bz + float(np.interp(s_from_tip, s, z)))
