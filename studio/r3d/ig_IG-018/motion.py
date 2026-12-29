"""Timeline of IG-018 'The kettle clicks off by itself — how does it know?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every shot is anchored to them.
World: 1 m units, z up, table top z = 0, kettle axis at x = y = 0, handle on +x, spout on -x, camera on the -y side.
Bimetal demo bench at x = BX. Numbers: calc.py (brass 19e-6/K, steel 12e-6/K, 100 mm, +40 K -> 76 um / 48 um; tip ~4 mm)."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.20, 0.30, 0.22, 0.24, 0.26, 0.26, 0.30, 0.34]
EST = [4.8, 4.4, 4.2, 3.0, 6.0, 4.2, 7.2, 4.4, 3.4]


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
T_BOILS = wt(0, "boils", default=1.9)              # hook: the switch clicks off on "boils"
T_DOMED = wt(5, "domed", default=1.6)               # v5: bent strip -> disc demo
T_CLICK = wt(5, "Click", default=3.6)
T_RUSH = wt(6, "rushes", default=1.6)
T_SNAPS = wt(6, "snaps", default=3.4)
T_ROD = wt(6, "rod", default=4.0)
T_APART = wt(6, "apart", default=5.2)
T_POWER = wt(6, "power", default=5.8)
T_LID = wt(7, "lid", default=2.6)
HARD = [T1, T2, T3, T4, T5, T_DOMED - 0.12, T6, T_SNAPS - 0.35, T7]
SNAP_DEMO = T_CLICK - 0.05                         # demo disc flips exactly on "Click!"
SNAP_K = T_SNAPS + 0.05                            # in-kettle disc flips on "snaps"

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


# ---------------- kettle geometry (shared with scene.py / composite.py)
Z_PLATE = 0.045; Z_WATER = 0.150; R_IN = 0.0765
DISC_C = (0.052, 0.0, 0.030); DISC_R = 0.009; DISC_H = 0.0011      # in-kettle snap disc (half shown in the cutaway)
HANDLE = [(0.068, 0.0, 0.214), (0.098, 0.0, 0.214), (0.118, 0.0, 0.199), (0.126, 0.0, 0.165), (0.125, 0.0, 0.110),
          (0.115, 0.0, 0.070), (0.096, 0.0, 0.052), (0.077, 0.0, 0.047)]
TUBE = [(0.050, 0.0, 0.222), (0.068, 0.0, 0.217)] + HANDLE[1:6] + [(0.098, 0.0, 0.049), (0.082, 0.0, 0.0405), (0.066, 0.0, 0.0400), (0.056, 0.0, 0.0385), (0.0525, 0.0, 0.0355)]


def catmull(pts, n_per=14):
    P = [np.array(p, float) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n_per):
            u = k / n_per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(np.array(pts[-1], float)); return np.array(out)


TUBE_PATH = catmull(TUBE)
_seg = np.linalg.norm(np.diff(TUBE_PATH, axis=0), axis=1); TUBE_S = np.concatenate([[0], np.cumsum(_seg)]); TUBE_LEN = TUBE_S[-1]


def tube_pt(u):
    s = max(0.0, min(1.0, u)) * TUBE_LEN; i = min(len(_seg) - 1, int(np.searchsorted(TUBE_S, s) - 1)); i = max(i, 0)
    k = (s - TUBE_S[i]) / max(1e-9, _seg[i]); return TUBE_PATH[i] * (1 - k) + TUBE_PATH[i + 1] * k


# ---------------- states
def boil(t):
    """0 = still water, 0.3 = heating (a few bubbles), 1 = full rolling boil"""
    if t < T2: return 1.0 if t < T_BOILS + 0.6 else max(0.0, 1.0 - (t - T_BOILS - 0.6) / 1.6)
    if t < T4: return 0.30
    if T6 <= t < T7:
        if t < SNAP_K + 0.6: return lerp(0.30, 1.0, ramp(t, T6 + 0.2, T_RUSH - 0.2, 0.3))
        return max(0.0, 1.0 - (t - SNAP_K - 0.6) / 2.5)
    if t >= T7: return 0.75
    return 0.30


def power(t):
    """1 = element on (switch ON, indicator lit), 0 = off"""
    if t < T2: return 1.0 if t < T_BOILS else 0.0
    if T2 <= t < T4: return 1.0
    if T6 <= t < T7: return 1.0 if t < SNAP_K + 0.05 else 0.0
    if t >= T7: return 0.0
    return 1.0


def steam_tube(t):
    """steam puffs travelling down the tube: list of path positions u in 0..1 (only in the boil shot)"""
    if not (T6 <= t < T7): return []
    t0 = T_RUSH - 0.55; out = []
    for k in range(18):
        ts = t0 + k * 0.16
        u = (t - ts) / 1.35
        if 0.0 <= u <= 1.0 and t < SNAP_K + 2.2 + k * 0.05: out.append(u)
    return out


def snap_kettle(t):
    """in-kettle disc dome: +1 (cold, bulges up) -> -1 (hot, snapped down); slow motion in the macro"""
    if t < T6: return 1.0
    if t >= T7: return -1.0
    s = 1.0 - 0.25 * ramp(t, T_RUSH, SNAP_K - 0.02, 0.3)         # creeps as it warms
    if t >= SNAP_K: s = lerp(0.75, -1.0, ramp(t, SNAP_K, SNAP_K + 0.45, 0.12))
    return s


def rod_k(t):
    """push rod travel 0..1 (follows the disc, then the leaf opens on 'apart')"""
    if t < SNAP_K: return 0.0
    return ramp(t, SNAP_K + 0.05, T_APART + 0.1, 0.25) if t < T7 else 1.0


def lever_k(t):
    """exterior switch lever: 0 = ON (down), 1 = OFF (up)"""
    if t < T2: return ramp(t, T_BOILS, T_BOILS + 0.09, 0.03)
    if t < T7: return 0.0 if t < T6 else ramp(t, T_POWER, T_POWER + 0.09, 0.03)
    return 1.0


def lid_k(t):
    """lid opening angle 0..1 (max 70 deg) in the answer shot, on 'lid'"""
    return ramp(t, T_LID - 0.15, T_LID + 0.9, 0.3) if t >= T7 else 0.0


# ---------------- bench demo (bimetal strips + demo disc)
BX = 1.0; STRIP_L = 0.100; STRIP_W = 0.008; LAYER = 0.0006; STRIP_Z = 0.020
GROW_X = 200.0                              # growth shown x200
B_DL, S_DL = 76e-6, 48e-6
BEND_TIP = 0.012                             # tip drop shown (real 2 x 0.25 mm strip: 4.0 mm, shown x3 on a 2 x 0.6 mm strip)
DEMO_DISC = (BX + 0.070, 0.060, 0.0122); DEMO_R = 0.016; DEMO_H = 0.0032


def grow(t):
    """0..1 heating of the separate strips (+40 K) in v4"""
    if T4 <= t < T5: return ramp(t, T4 + 1.0, wt(4, "steel", 0, 4.6) + 0.6, 0.4)
    return 0.0


def bond(t):
    """0..1: brass strip slides onto the steel strip (bonded) at the start of v5"""
    if t < T5: return 0.0
    return ramp(t, T5 + 0.05, T5 + 0.75, 0.2)


def bend(t):
    """0..1 bend of the bonded strip (heated again)"""
    if T5 <= t < T_DOMED - 0.12: return ramp(t, T5 + 0.85, T_DOMED - 0.25, 0.25)
    return 0.0


def snap_demo(t):
    if t < T_DOMED - 0.12 or t >= T6: return 1.0
    s = 1.0 - 0.28 * ramp(t, T_DOMED, SNAP_DEMO - 0.02, 0.3)
    if t >= SNAP_DEMO: s = lerp(0.72, -1.0, ramp(t, SNAP_DEMO, SNAP_DEMO + 0.10, 0.03))
    return s


def disc_bounce(t):
    """small jump of the demo disc when it snaps (it pops off its supports, real snap discs do)"""
    if t < SNAP_DEMO or t >= T6: return 0.0
    x = t - SNAP_DEMO - 0.03
    if x < 0: return 0.0
    v0 = 0.35; z = v0 * x - 4.905 * x * x
    if z > 0: return z
    x2 = x - 2 * v0 / 9.81; v1 = v0 * 0.3; z2 = v1 * x2 - 4.905 * x2 * x2
    return max(0.0, z2) if x2 < 2 * v1 / 9.81 else 0.0


# ---------------- camera
def _cam(loc, tgt, lens): return (tuple(loc), tuple(tgt)), lens


def orbit(target, dist, az, el, lens):
    a, e = math.radians(az), math.radians(el)
    loc = (target[0] + dist * math.sin(a) * math.cos(e), target[1] - dist * math.cos(a) * math.cos(e), target[2] + dist * math.sin(e))
    return loc, target, lens


def cam_raw(t):
    """(loc, target, lens, fstop) per shot"""
    if t < T1:      # exterior hook: push-in, small arc
        u = ramp(t, -0.8, T1 + 0.5, 0.6)
        return (*orbit((0.0, 0.0, lerp(0.150, 0.155, u)), lerp(1.10, 0.88, u), lerp(-32, -12, u), lerp(15, 10, u), 50), 11)
    if t < T2:      # A/B/C: handle side, slow arc
        u = ramp(t, T1, T2 + 0.4, 0.4)
        return (*orbit((0.010, 0.0, 0.148), lerp(0.96, 0.90, u), lerp(18, 30, u), lerp(9, 13, u), 50), 11)
    if t < T3:      # cutaway, front half removed; slow orbit + push towards the handle
        u = ramp(t, T2, T3 + 0.3, 0.3)
        return (*orbit((lerp(0.025, 0.045, u), 0.0, lerp(0.140, 0.130, u)), lerp(0.84, 0.74, u), lerp(-10, -2, u), lerp(10, 12, u), 50), 13)
    if t < T4:      # macro of the switch unit (half section of the disc)
        u = ramp(t, T3, T4 + 0.3, 0.3); c = (DISC_C[0] + 0.004, 0.0, DISC_C[2] + 0.002)
        return (*orbit(c, lerp(0.150, 0.125, u), lerp(-16, -8, u), lerp(14, 10, u), 50), 22)
    if t < T5:      # bench: two separate strips heat and grow
        u = ramp(t, T4, T5 + 0.3, 0.3); c = (BX + 0.050, -0.003, STRIP_Z - 0.002)
        return (*orbit(c, lerp(0.56, 0.52, u), lerp(-8, 2, u), lerp(34, 30, u), 50), 16)
    if t < T_DOMED - 0.12:   # bonded strip bends (side view)
        u = ramp(t, T5, T_DOMED, 0.3); c = (BX + 0.058, 0.0, STRIP_Z - 0.010)
        return (*orbit(c, lerp(0.44, 0.40, u), lerp(-6, 0, u), lerp(9, 5, u), 50), 16)
    if t < T6:      # demo disc snap
        u = ramp(t, T_DOMED - 0.12, T6 + 0.3, 0.3); c = (DEMO_DISC[0], DEMO_DISC[1], DEMO_DISC[2] + 0.004)
        return (*orbit(c, lerp(0.20, 0.175, u), lerp(-14, -6, u), lerp(10, 7, u), 50), 16)
    if t < T_SNAPS - 0.35:   # boil + steam down the tube (cutaway)
        u = ramp(t, T6, T_SNAPS, 0.3)
        return (*orbit((0.050, 0.0, lerp(0.140, 0.120, u)), lerp(0.78, 0.70, u), lerp(4, 10, u), lerp(11, 9, u), 50), 13)
    if t < T7:      # macro: disc snaps (slow motion), rod, contacts open; pull back a little on "power off"
        u = ramp(t, T_SNAPS - 0.35, T7, 0.3); c = (DISC_C[0] + 0.006, 0.0, DISC_C[2] - 0.003)
        return (*orbit(c, lerp(0.125, 0.150, u), lerp(-6, -14, u), lerp(8, 12, u), 50), 22)
    # answer + follow-up + thank-you: exterior again, lid opens, slow continuous arc
    u = ramp(t, T7, DUR + 0.5, 0.4)
    return (*orbit((0.0, 0.0, lerp(0.160, 0.170, u)), lerp(0.98, 0.92, u), lerp(-22, -8, u), lerp(14, 16, u), 50), 11)


def cam_at(t):
    loc, tgt, lens, fs = cam_raw(t); return (loc, tgt), lens, fs


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def cutaway(t): return T2 <= t < T4 or T6 <= t < T7
def bench(t): return T4 <= t < T6
