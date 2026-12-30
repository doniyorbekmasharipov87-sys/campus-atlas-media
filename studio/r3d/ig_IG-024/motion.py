"""Timeline of IG-024 'How does a tiny ball control the ink in a ballpoint pen?' Instagram Reel, native 1080x1920, 60 fps.
Units: MILLIMETRES (1 Blender unit = 1 mm). Paper top at z = 0. The pen leans 60 deg from the paper in the x-z plane (top towards +x),
writes along +x (a dragged stroke). Ball (tungsten carbide, D = 1.0 mm) rolls without slipping: every mm of line turns it 1/(pi*1 mm).
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every move is anchored to word times.
Beats: hook (pen writing a wave line) -> A/B -> 'Look inside': the front half of pen + refill + tip slides away (cutaway) ->
ball at rest with ink paste on its back -> 'As you write' rolling (slowed x5) with a live turn counter -> 'Stop' (ball = plug) ->
cutaway closes, pull back -> the pen lifts and turns tip-up for the follow-up question -> thank-you."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.30, 0.35, 0.35, 0.35, 0.40, 0.45]
WJ = [json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"] for i in range(7)]
VLEN = [w[-1]["end"] + 0.06 for w in WJ]
VOICE = [0.10]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = VOICE[-1] + VLEN[-1] + 0.80
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, end=False):
    k = 0
    for w in WJ[sec]:
        if w["text"].lower().strip(".,!?:;").startswith(word.lower()):
            if k == nth: return VOICE[sec] + (w["end"] if end else w["start"])
            k += 1
    raise KeyError(word)


clamp = lambda u: max(0.0, min(1.0, u))
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(clamp(u))
smoother = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(clamp(u))
seg = lambda t, a, b: smoother((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

# ---------------- pen geometry (pen local frame: origin = ball centre, +z = along the pen towards its top)
R = 0.5                      # ball radius (1.0 mm ball)
TILT = math.radians(60)      # pen axis angle above the paper
U = (math.cos(TILT), 0.0, math.sin(TILT))   # unit pen axis (tip -> top) in world
PHI0 = math.pi / 2 - TILT    # rotation about world +y that maps local +z onto U
LIP_Z, LIP_RI, LIP_RO = -0.24, 0.444, 0.50   # rolled-in rim: inner radius 0.444 < ball radius 0.5 -> ball retained
PEN_LEN = 143.0

# ---------------- key times
T_WHY = wt(0, "why"); T_LEAK = wt(0, "leak"); T_DRY = wt(0, "dry")
T_A = VOICE[1]; T_B = wt(1, "B"); T_BALL1 = wt(1, "ball")
T_LOOK = VOICE[2]; T_MM = wt(2, "one-millimetre"); T_CARB = wt(2, "tungsten"); T_BRASS = wt(2, "brass"); T_RIM = wt(2, "rim"); T_ESC = wt(2, "escape")
T_THICK = VOICE[3]; T_BACKW = wt(3, "back"); T_WRITE = wt(3, "write"); T_ROLLS = wt(3, "rolls"); T_THREE = wt(3, "three"); T_CM = wt(3, "centimetre")
T_FILM = wt(3, "film"); T_PAPER = wt(3, "paper")
T_STOP = VOICE[4]; T_PLUG = wt(4, "plug"); T_PASTE = wt(4, "paste"); T_SQUEEZE = wt(4, "squeeze"); T_AIR = wt(4, "air"); T_DRY2 = wt(4, "dry")
T_ANS = VOICE[5]; T_VALVE = wt(5, "rolling"); T_SO = wt(5, "So"); T_UPSIDE = wt(5, "upside")
CTA = VOICE[6]; T_THANK = CTA; T_LIKE = wt(6, "Like")

# ---------------- writing speed (mm/s of line) and the stroke path
V_FAST = 22.0                 # hook writing speed (playback = real time)
V_SLOW = V_FAST / 5.0         # 'As you write' in the cutaway: slowed x5
T_SLOWDOWN = T_LOOK - 0.9     # fast writing eases to a stop while the cutaway opens


def speed(t):
    if t < T_SLOWDOWN: return V_FAST
    if t < T_LOOK + 0.6: return V_FAST * (1 - smooth((t - T_SLOWDOWN) / (T_LOOK + 0.6 - T_SLOWDOWN)))
    if t < T_WRITE - 0.1: return 0.0
    if t < T_STOP + 0.05: return V_SLOW * smooth((t - T_WRITE + 0.1) / 0.45)
    if t < T_STOP + 0.50: return V_SLOW * (1 - smooth((t - T_STOP - 0.05) / 0.45))
    return 0.0


# path parameter: s = line length along the stroke. Stroke = wave whose amplitude dies out -> straight where the macro happens
S_PRE = 150.0                  # line already written before frame 0
DS = 0.05
_ss = np.arange(0.0, 520.0, DS)


def _amp(x): return 2.6 * (1 - smooth((x - 60.0) / 110.0))


def _wave_xy(x): return x, _amp(x) * math.sin(2 * math.pi * x / 13.0)


# build the path as x-parametrised curve, then resample by arc length
_xs = np.arange(-S_PRE, 400.0, 0.01)
_ys = np.array([_wave_xy(x)[1] for x in _xs])
_seg = np.hypot(np.diff(_xs), np.diff(_ys)); _arc = np.concatenate([[0.0], np.cumsum(_seg)])
S0 = float(np.interp(0.0, _xs, _arc))         # arc length at the frame-0 tip position (x = 0)


def path_xy(s):
    """tip contact point on the paper (x, y) at arc length s (s = 0 at the very start of the already-written line)"""
    return float(np.interp(s, _arc, _xs)), float(np.interp(s, _arc, _ys))


def path_dir(s):
    a, b = path_xy(s - 0.05), path_xy(s + 0.05); d = np.array([b[0] - a[0], b[1] - a[1]]); return d / max(1e-9, np.linalg.norm(d))


# integrate per frame: arc length S[i], ball rotation quaternion Q[i] (w, x, y, z) in world
_S = [S0]
for i in range(1, NF + 1):
    t = (i - 0.5) / FPS; _S.append(_S[-1] + speed(t) / FPS)
S_F = np.array(_S)


def qmul(a, b):
    w1, x1, y1, z1 = a; w2, x2, y2, z2 = b
    return (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)


Q_F = [(1.0, 0.0, 0.0, 0.0)]
for i in range(1, NF + 1):
    ds = S_F[i] - S_F[i - 1]
    if ds < 1e-9: Q_F.append(Q_F[-1]); continue
    d = path_dir(0.5 * (S_F[i] + S_F[i - 1])); ax = np.array([-d[1], d[0], 0.0])   # z x v  (rolling without slipping)
    ang = ds / R; h = ang / 2; dq = (math.cos(h), *(ax * math.sin(h)))
    q = qmul(dq, Q_F[-1]); n = math.sqrt(sum(c * c for c in q)); Q_F.append(tuple(c / n for c in q))


def fidx(t): return max(0, min(NF, int(round(t * FPS))))
def s_at(t): return float(np.interp(t * FPS, np.arange(NF + 1), S_F))
def turns_since(t, t0): return (s_at(t) - s_at(t0)) / (2 * math.pi * R)


def last_dir(t):
    """direction of the most recent motion (the ink film sits on the leading side)"""
    i = fidx(t)
    while i > 0 and S_F[i] - S_F[i - 1] < 1e-9: i -= 1
    return path_dir(S_F[max(i, 1)])


# ---------------- pen pose: rest on the paper -> lift + flip tip-up for the follow-up question
T_LIFT0, T_LIFT1 = T_SO - 0.05, T_UPSIDE + 0.55
T_CLOSE0, T_CLOSE1 = T_ANS + 0.15, T_ANS + 1.45      # cutaway closes during the answer


def rot_y(phi):
    c, s = math.cos(phi), math.sin(phi); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def pen_pose(t):
    """(origin = ball centre in world, 3x3 rotation local->world, phi)"""
    x, y = path_xy(s_at(min(t, T_LIFT0)))
    base = np.array([x, y, R]); phi = PHI0
    if t <= T_LIFT0: return base, rot_y(phi), phi
    k = seg(t, T_LIFT0, T_LIFT1); kl = seg(t, T_LIFT0, T_LIFT0 + 0.9)
    mid0 = base + np.array(U) * 70.0
    mid = mid0 + np.array([0, 0, 38.0 * kl])
    phi = PHI0 + (math.pi - PHI0) * k
    spin = 0.0
    if t > T_SPIN0:                      # 25 deg/s about the pen's own axis, eased in over 0.8 s
        u = t - T_SPIN0; spin = math.radians(25.0) * (u - 0.8 * (1 - math.exp(-u / 0.8)) if True else u)
    c, s_ = math.cos(spin), math.sin(spin); Rz = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    Rm = rot_y(phi) @ Rz; org = mid - Rm @ np.array([0, 0, 70.0])
    return org, Rm, phi


def ball_center(t): return pen_pose(t)[0]


def front_offset(t):
    """local offset of the front (camera-side) halves: they slide 'up-left' (local -x) and out of the macro view"""
    k = seg(t, T_LOOK - 0.05, T_LOOK + 1.25) * (1 - seg(t, T_CLOSE0, T_CLOSE1))
    return (-14.0 * k, 0.0, 3.0 * k)


def cut_open(t): return seg(t, T_LOOK - 0.05, T_LOOK + 1.25) * (1 - seg(t, T_CLOSE0, T_CLOSE1))


# ---------------- camera keys (target relative to the ball centre unless 'pen' mode; dist, azimuth, elevation, lens)
# az = -90 looks straight along +y at the cut plane
KEYS = [  # time, target offset (x, y, z), dist, az, el, lens
    (0.00, (1.0, 0.0, 15.0), 88.0, -112.0, 22.0, 50),
    (T_WHY - 0.2, (-4.0, 0.0, 6.5), 48.0, -104.0, 20.0, 50),
    (T_A - 0.1, (-2.5, 0.0, 3.5), 30.0, -98.0, 18.0, 50),
    (T_BALL1 - 0.1, (0.2, 0.0, 0.8), 11.0, -94.0, 12.0, 50),
    (T_LOOK + 1.3, (0.95, 0.0, 1.55), 8.6, -120.0, 16.0, 50),
    (T_RIM - 0.1, (0.15, 0.0, 0.2), 4.4, -113.0, 14.0, 50),
    (T_THICK + 0.2, (0.6, 0.0, 1.1), 6.2, -108.0, 14.0, 50),
    (T_WRITE, (0.45, 0.0, 0.9), 7.4, -92.0, 15.0, 50),
    (T_FILM, (-0.1, 0.0, 0.45), 6.0, -62.0, 18.0, 50),
    (T_STOP + 0.4, (0.1, 0.0, 0.45), 6.0, -68.0, 17.0, 50),
    (T_PLUG + 0.1, (0.05, 0.0, 0.05), 3.6, -82.0, 15.0, 50),
    (T_AIR - 0.2, (0.1, 0.0, 0.25), 4.8, -94.0, 17.0, 50),
    (T_ANS + 0.2, (0.2, 0.0, 0.4), 5.6, -102.0, 17.0, 50),
    (T_ANS + 2.2, (4.0, 0.0, 14.0), 70.0, -102.0, 18.0, 50),
    (T_LIFT0 + 0.2, (14.0, 0.0, 30.0), 140.0, -100.0, 14.0, 50),
    (T_LIFT1 + 0.2, (0.0, 0.0, 118.0), 150.0, -96.0, 10.0, 50),
    (DUR + 0.1, (0.0, 0.0, 127.0), 132.0, -80.0, 12.0, 50),
]
CUTS = []


def _cam_params(t):
    for a, b in zip(KEYS[:-1], KEYS[1:]):
        if a[0] <= t <= b[0]:
            k = smoother((t - a[0]) / (b[0] - a[0]))
            # log-interpolate the distance so push-ins feel constant in screen terms
            off = [lerp(a[1][j], b[1][j], k) for j in range(3)]
            d = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
            return off, d, lerp(a[3], b[3], k), lerp(a[4], b[4], k), lerp(a[5], b[5], k)
    a = KEYS[-1]; return list(a[1]), a[2], a[3], a[4], a[5]


# keep the camera moving through every key (the smoother segments stop at each key): a local orbit drift
# A * tau * (1 - (tau / w)^2)^2 around the key time (zero outside +-w) gives the azimuth a speed of A deg/s exactly at the key
_DRIFT_KEYS = [(T_BALL1 - 0.1, 0.55), (T_LOOK + 1.3, 0.55), (T_RIM - 0.1, 0.55), (T_THICK + 0.2, 0.55), (T_WRITE, 0.75), (T_FILM, 0.55),
               (T_STOP + 0.4, 0.55), (T_PLUG + 0.1, 0.55), (T_AIR - 0.2, 0.75), (T_ANS + 0.2, 0.55), (T_ANS + 2.2, 0.55), (T_LIFT1 + 0.2, 0.55)]
DRIFT_A = 12.0


def _drift(t):
    out = 0.0
    for tk, w in _DRIFT_KEYS:
        tau = t - tk
        if abs(tau) < w:
            i = [k[0] for k in KEYS].index(tk) if tk in [k[0] for k in KEYS] else None
            sg = 1.0
            if i is not None and 0 < i < len(KEYS) - 1:
                dz = KEYS[i + 1][3] - KEYS[i - 1][3]; sg = 1.0 if dz >= 0 else -1.0
            out += sg * DRIFT_A * tau * (1 - (tau / w) ** 2) ** 2
    return out


def drift_windows():
    return [(tk - w, tk + w) for tk, w in _DRIFT_KEYS]


T_SPIN0 = T_LIFT1 + 0.2 - 0.55          # end shot: the pen turns slowly about its own axis (re-rendered part starts here)


def camera(t):
    off, d, az, el, lens = _cam_params(t)
    az += _drift(t)
    if t > KEYS[-2][0]:                   # end shot keeps orbiting at the speed it has instead of easing to a stop
        k0 = KEYS[-2][0]; az = KEYS[-2][3] + (KEYS[-1][3] - KEYS[-2][3]) * (t - k0) / (KEYS[-1][0] - k0) + _drift(t)
    if t >= T_LIFT0 - 0.0:
        # follow the pen's mid point once it lifts (smoothly blended from the ball-centred target)
        base0 = ball_center(T_LIFT0); mid = pen_pose(t)[0] + pen_pose(t)[1] @ np.array([0, 0, 70.0])
        kb = seg(t, T_LIFT0, T_LIFT1)
        b = base0 * (1 - kb) + (mid - np.array([0, 0, 70.0])) * kb
    else:
        b = ball_center(t)
    tgt = np.array(b) + np.array(off)
    a, e = math.radians(az), math.radians(el)
    loc = tgt + d * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    return tuple(loc), tuple(tgt), lens


def project(t, p):
    """world point -> pixel (x, y) in the 1080x1920 frame for the camera at time t (pinhole, sensor 36 mm fit vertical)"""
    loc, tgt, lens = camera(t)
    loc = np.array(loc); fw = np.array(tgt) - loc; fw /= np.linalg.norm(fw)
    up0 = np.array((0, 0, 1.0)); rt = np.cross(fw, up0); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    v = np.array(p) - loc; zc = v @ fw
    if zc <= 1e-4: return None
    f_px = lens / 36.0 * 1920
    return (540 + f_px * (v @ rt) / zc, 960 - f_px * (v @ up) / zc)


def pen_local_to_world(t, p):
    org, Rm, _ = pen_pose(t); return tuple(org + Rm @ np.array(p))


def film_amount(t): return 1.0     # the leading side of the ball always carries ink (it was writing at frame 0)


if __name__ == "__main__":
    print(f"DUR {DUR:.3f} s, NF {NF}, voice starts {[round(v, 2) for v in VOICE]}")
    print(f"line written {S_F[-1] - S0:.1f} mm; turns in 'write' phase until stop: {turns_since(T_STOP + 0.6, T_WRITE - 0.1):.2f}")
    print("T_LOOK", round(T_LOOK, 2), "T_WRITE", round(T_WRITE, 2), "T_STOP", round(T_STOP, 2), "T_ANS", round(T_ANS, 2), "CTA", round(CTA, 2))
