"""Timeline of IG-017 'Wobbly shelf: why does one diagonal make it rigid?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every shot is anchored to them.
Shelf model: 4 pine posts pivot on their glide feet (pin-jointed model = loose screws); boards on rails translate, posts tilt by TH(t).
World: 1 m, z up, x right, shelf front y = -D/2, back y = +D/2, wall y = WALL_Y."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.30, 0.34, 0.30, 0.34, 0.36, 0.30, 0.30]
EST = [3.25, 3.4, 3.7, 5.6, 6.8, 6.1, 4.4, 3.3]


def _lens():
    out = []
    for i, e in enumerate(EST):
        try: out.append(json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"][-1]["end"] + 0.06)
        except Exception: out.append(e)
    return out


VLEN = _lens()
VOICE = [0.12]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.70, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS
T1, T2, T3, T4, T5, T6, T7 = (VOICE[k] - 0.08 for k in range(1, 8))
T3B = VOICE[3] + 1.70                 # macro hinge -> front view ("so the rectangle ...")
HARD = [T1, T2, T3, T3B, T4, T5, T6]   # straight cuts (T7 = continuous camera)


def wtime(i, k):
    """start of word k of voice line i (falls back to an estimate)"""
    try: return VOICE[i] + json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"][k]["start"]
    except Exception: return VOICE[i] + 0.4 * k


# ---- geometry (calc.py): post centre spacing W, diagonal pins from the bottom rail (h = H0) to the top rail (h = H0 + H)
W, D, H0, H = 0.80, 0.34, 0.045, 1.80
HTOP = H0 + H
LEVELS = [H0, 0.64, 1.24, HTOP]       # shelf rail heights (centre of the rail screws)
H_A = 0.94                             # option A: one more shelf
POST = 0.040; POST_L = HTOP + 0.045; GLIDE = 0.008
WALL_Y = 0.62
XL, XR = -W / 2, W / 2
SWAY10 = math.asin(0.10 / H)           # tilt that moves the top 10 cm relative to the bottom rail

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def damped(tau, X, f=0.95, a=0.55):
    """released from X with zero speed: X e^-a tau (cos w tau + a/w sin w tau)"""
    w = 2 * math.pi * f
    return X * math.exp(-a * tau) * (math.cos(w * tau) + a / w * math.sin(w * tau))


TP_A = wtime(2, 1) + 0.05              # push on "A."
TP_B = wtime(4, 3) - 0.10              # push on "holds!"
T_FOLD = wtime(3, 8)                   # "folds"


def top_dx(t):
    """sideways shift of the top rail relative to the bottom rail (m), + = right"""
    if t < T2:                                     # shots 1-2: free wobble already going at frame 0, dies out in shot 2
        x = 0.062 * math.sin(2 * math.pi * 0.92 * t + 0.55)
        if t > T1: x *= math.exp(-2.4 * (t - T1))
        return x
    if t < T3:                                     # option A: push (0.55 s) to 10 cm, hold 0.35 s, release
        if t < TP_A: return 0.0
        if t < TP_A + 0.55: return 0.10 * smooth((t - TP_A) / 0.55)
        if t < TP_A + 0.90: return 0.10
        return damped(t - TP_A - 0.90, 0.10)
    if t < T3B:                                    # macro on a hinge: slow lean, slowed x4 (labelled)
        u = (t - T3) / (T3B - T3); return 0.10 * math.sin(math.pi * smooth(u)) * 0.9
    if t < T4:                                     # front view: rectangle folds into a parallelogram on "folds", holds, eases back
        a, b = T_FOLD - 0.25, T_FOLD + 0.55
        if t < a: return 0.0
        if t < b: return 0.10 * smooth((t - a) / (b - a))
        return 0.10 * (1 - smooth((t - (T4 - 0.9)) / 0.8))
    return 0.0                                     # with the diagonal: rigid


def theta(t): return math.asin(max(-0.2, min(0.2, top_dx(t) / H)))
def opt_A(t): return T2 <= t < T3                  # extra shelf installed
def diag_on(t): return t >= T4                     # steel diagonal installed
def ghosts(t): return T1 <= t < T2                 # option previews (teal shelf A, gold diagonal B)
GA_T, GB_T = wtime(1, 0), wtime(1, 4)              # "A:" and "B:"


def post_pt(x0, h, th):
    """point at height h along a post whose foot pivot is at (x0, 0)"""
    return (x0 + h * math.sin(th), h * math.cos(th))


# ---- cameras (loc, target, lens); sensor 24 mm vertical
def cam_at(t):
    TG = (0.0, 0.0, 1.15)
    if t < T1:    # 3/4 front left, gentle push-in
        u = smooth(t / T1); return (lerp(-1.45, -1.25, u), lerp(-3.75, -3.55, u), lerp(1.32, 1.28, u)), (0.03, 0.0, 1.15), 35.0, 14
    if t < T2:    # straight-ish front, slight arc
        u = (t - T1) / (T2 - T1); return (lerp(0.45, 0.28, u), lerp(-3.85, -3.75, u), 1.25), TG, 35.0, 14
    if t < T3:    # 3/4 front right
        u = (t - T2) / (T3 - T2); return (lerp(1.35, 1.15, u), lerp(-3.75, -3.55, u), lerp(1.35, 1.30, u)), (0.03, 0.0, 1.15), 35.0, 14
    if t < T3B:   # macro: top-left front hinge, slow orbit (follows the joint)
        u = (t - T3) / (T3B - T3); th = theta(t); jx, jz = post_pt(XL, HTOP, th)
        return (jx + lerp(0.16, 0.10, u), -D / 2 - 0.40, jz + lerp(-0.07, -0.04, u)), (jx + 0.012, -D / 2 - 0.04, jz - 0.012), 50.0, 11
    if t < T4:    # straight front, longer lens (flatter, for the rectangle outline)
        u = (t - T3B) / (T4 - T3B); return (0.0, lerp(-5.65, -5.50, u), 1.15), TG, 50.0, 22
    if t < T5:    # 3/4 front left, a little higher: the diagonal behind the open shelves
        u = (t - T4) / (T5 - T4); return (lerp(-1.20, -1.02, u), lerp(-3.75, -3.55, u), lerp(1.50, 1.42, u)), TG, 35.0, 14
    if t < T6:    # macro from behind the shelf (between shelf and wall): the strap's top end at the right post
        u = (t - T5) / (T6 - T5); tgt = (XR, D / 2 + POST / 2 + 0.02, HTOP)
        return (lerp(XR - 0.24, XR - 0.19, u), 0.56, lerp(HTOP - 0.15, HTOP - 0.12, u)), tgt, 30.0, 9
    # ending: front, pull back + slow arc through thank-you
    u = (t - T6) / (DUR - T6); e = smooth(min(1.0, (t - T6) / 2.5))
    return (lerp(-0.85, 0.75, u), lerp(-3.45, -3.85, e), lerp(1.30, 1.36, u)), TG, 35.0, 14


def project(t, p):
    loc, tgt, lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def frame_pt(x0, h, y, t):
    """world point of a post joint at height h, depth y, at time t"""
    px, pz = post_pt(x0, h, theta(t)); return (px, y, pz)
