"""Timeline of IG-029 'One handle: how does a single-lever tap mix hot and cold?' (Instagram Reel, native 1080x1920, 60 fps).
Units: MILLIMETRES. Tall single-lever basin mixer on a counter behind a round vessel basin; spout towards -y (the viewer).
Lever states alpha (lift, deg) and psi (turn, deg, + = to the viewer's right = cold) drive the discs (discs.py)."""
import math, json, os
import numpy as np
from discs import state, slide, A_FULL, R_DISC
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.30, 0.40, 0.35, 0.35, 0.40, 0.40]
WJ = [json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"] for i in range(7)]
VLEN = [w[-1]["end"] + 0.06 for w in WJ]
VOICE = [0.10]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = VOICE[-1] + VLEN[-1] + 0.75
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, end=False):
    k = 0
    for w in WJ[sec]:
        if w["text"].lower().strip(".,!?:;").startswith(word.lower()):
            if k == nth: return VOICE[sec] + (w["end"] if end else w["start"])
            k += 1
    raise KeyError(word)


clamp = lambda u: max(0.0, min(1.0, u))
smoother = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(clamp(u))
seg = lambda t, a, b: smoother((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

T_LIFT = wt(0, "Lift"); T_TURN0 = wt(0, "Turn"); T_WATER = wt(0, "water"); T_HOTTER = wt(0, "hotter"); T_COLDER = wt(0, "colder"); T_HOW = wt(0, "How")
T_A = VOICE[1]; T_B = wt(1, "B"); T_SLIDES = wt(1, "slides"); T_TURNS = wt(1, "turns")
T_LOOK = VOICE[2]; T_CART = wt(2, "cartridge"); T_CER = wt(2, "ceramic"); T_BOTTOM = wt(2, "bottom"); T_FIXED = wt(2, "fixed")
T_HOT = wt(2, "hot"); T_COLD = wt(2, "cold"); T_OUT = wt(2, "out")
T_TOP = VOICE[3]; T_HOLLOW = wt(3, "hollow"); T_LIFT2 = wt(3, "Lift"); T_SLIDES2 = wt(3, "slides"); T_OPENS = wt(3, "opens"); T_AREA = wt(3, "area")
T_TURN2 = VOICE[4]; T_ROTATES = wt(4, "rotates"); T_MOREHOT = wt(4, "More"); T_LESS = wt(4, "less"); T_HALF = wt(4, "Half"); T_60 = wt(4, "60"); T_35 = wt(4, "35")
T_ANS = VOICE[5]; T_TWO = wt(5, "two"); T_SO = wt(5, "So"); T_FLUSH = wt(5, "flushes")
CTA = VOICE[6]; T_LIKE = wt(6, "Like")

PSI_HOT, PSI_COLD, A_MAX = -25.0, 25.0, 19.47
# lever keys (t, alpha, psi); smoother interpolation between keys
LEVER = [
    (0.00, 9.0, 0.0), (T_WATER + 0.10, A_MAX, 0.0), (T_TURN0 - 0.05, A_MAX, 0.0), (T_HOTTER + 0.15, A_MAX, PSI_HOT), (T_COLDER - 0.08, A_MAX, PSI_HOT),
    (T_COLDER + 0.50, A_MAX, PSI_COLD), (T_HOW + 0.30, A_MAX, PSI_COLD), (T_HOW + 1.10, A_MAX, 0.0),
    (T_LOOK - 0.20, A_MAX, 0.0), (T_LOOK + 0.50, 0.0, 0.0),                                    # closes: water stops, the inside is shown at rest
    (T_LIFT2 - 0.05, 0.0, 0.0), (T_SLIDES2 + 0.90, A_MAX, 0.0),                                 # lift: the disc slides (slowed for clarity)
    (T_ROTATES - 0.45, A_MAX, 0.0), (T_LESS + 0.10, A_MAX, PSI_HOT),                            # turn: more hot hole
    (T_HALF - 0.10, A_MAX, PSI_HOT), (T_HALF + 0.70, A_MAX, 0.0),                               # half and half
    (DUR, A_MAX, 0.0),
]


def lever(t):
    for (t0, a0, p0), (t1, a1, p1) in zip(LEVER, LEVER[1:]):
        if t <= t1:
            k = seg(t, t0, t1); return lerp(a0, a1, k), lerp(p0, p1, k)
    return LEVER[-1][1], LEVER[-1][2]


def disc(t):
    a, p = lever(t); st = state(a, p); st["alpha"], st["psi"] = a, p; return st


# ---------------- water stream: flow switches on/off; front / tail fall freely from the aerator
G = 9810.0  # mm/s^2


def _events():
    """times where the flow crosses 0 (on / off), sampled at 1/600 s"""
    ts = np.arange(0, DUR + 0.01, 1 / 600.0); on = np.array([disc(x)["flow"] > 0.05 for x in ts]); ev = []
    for i in range(1, len(ts)):
        if on[i] != on[i - 1]: ev.append((ts[i], bool(on[i])))
    return ev, bool(on[0])
EV, ON0 = _events()


def stream_span(t, fall_h):
    """(top_drop, bottom_drop) in mm below the aerator, or None; a stream already running at t = 0"""
    on, t_on, t_off = ON0, -10.0, None
    for te, e in EV:
        if te > t: break
        if e: on, t_on, t_off = True, te, None
        else: on, t_off = False, te
    if on:
        return 0.0, min(fall_h, 0.5 * G * (t - t_on) ** 2 + 0.0)
    if t_off is None: return None
    top = 0.5 * G * (t - t_off) ** 2
    if top >= fall_h: return None
    return top, fall_h


# ---------------- story phases
T_CUT0, T_CUT1 = T_LOOK + 0.15, T_LOOK + 1.25           # front-left half of body / cap / housing slides away
T_UP0, T_UP1 = T_BOTTOM - 0.45, T_BOTTOM + 0.55         # exploded view: upper disc + slider + stem + lever lift 140 mm -> the fixed disc's holes
T_DD0, T_DD1 = T_HOLLOW + 0.15, T_LIFT2 - 0.30          # the upper disc alone comes back down (translucent, hollow outlined) -> top view
UP_H = 140.0
T_DN0, T_DN1 = T_ANS + 0.10, T_ANS + 1.10               # assembly comes back down
T_CL0, T_CL1 = T_ANS + 1.10, T_ANS + 2.10               # cutaway closes
def cut_open(t): return seg(t, T_CUT0, T_CUT1) * (1 - seg(t, T_CL0, T_CL1))
def up_lift(t): return seg(t, T_UP0, T_UP1) * (1 - seg(t, T_DN0, T_DN1))
def disc_down(t): return seg(t, T_DD0, T_DD1)
def ghost(t): return seg(t, T_TOP - 0.3, T_TOP + 0.3) * (1 - seg(t, T_DN0 - 0.3, T_DN0 + 0.2))   # upper disc translucent from 'The top disc'
def z_assy(t): return UP_H * up_lift(t)                         # slider, stem, lever, cap
def z_udisc(t): return UP_H * up_lift(t) * (1 - disc_down(t))   # upper disc

# ---------------- geometry anchors (mm)
Z_DISC = 196.0          # lower disc top = interface plane
BODY_R = 24.0
Z_PIV = 221.0           # lever pivot pin (inside the cartridge top)
SPOUT_Z = 168.0; SPOUT_Y = -150.0; AER_Z = SPOUT_Z - 14.0
BOWL_C = (0.0, -185.0); BOWL_Z_BOT = -62.0 + 0.0      # drain surface
FALL_H = AER_Z - 18.0

# ---------------- camera keys (t, target, dist, az, el, lens)
KEYS = [
    (0.00, (0, -75, 150), 520.0, -114.0, 15.0, 40.0),
    (T_HOTTER, (0, -65, 160), 470.0, -102.0, 15.0, 40.0),
    (T_HOW, (0, -50, 170), 420.0, -90.0, 14.0, 40.0),
    (T_A + 0.6, (0, -15, 205), 330.0, -122.0, 14.0, 45.0),
    (T_TURNS, (0, 0, 215), 260.0, -146.0, 16.0, 50.0),
    (T_CUT1 + 0.3, (0, 0, 205), 150.0, -166.0, 18.0, 50.0),
    (T_BOTTOM, (0, 0, 200), 130.0, -170.0, 24.0, 50.0),
    (T_HOT - 0.2, (0, 0, 196), 96.0, -150.0, 42.0, 50.0),
    (T_OUT + 0.2, (0, -1, 196), 90.0, -130.0, 52.0, 50.0),
    (T_DD1 - 0.2, (0, -2.0, 196), 108.0, -94.0, 84.0, 50.0),
    (T_AREA, (0, -2.5, 196), 110.0, -90.5, 86.5, 50.0),
    (T_LESS, (0, -2.5, 196), 111.0, -89.5, 86.0, 50.0),
    (T_35 + 0.3, (0, -2.5, 196), 110.0, -91.0, 86.5, 50.0),
    (T_DN1, (0, 0, 200), 150.0, -150.0, 24.0, 50.0),
    (T_CL1 + 0.4, (0, -30, 170), 420.0, -118.0, 14.0, 45.0),
    (CTA + 0.6, (0, -55, 140), 560.0, -106.0, 15.0, 40.0),
    (DUR, (0, -55, 140), 600.0, -100.0, 16.0, 40.0),
]


def _herm(t):
    ts = [k[0] for k in KEYS]
    vals = [np.array([*k[1], k[2], k[3], k[4], k[5]], dtype=float) for k in KEYS]
    i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t, side="right")) - 1))
    t0, t1 = ts[i], ts[i + 1]; h = t1 - t0; u = clamp((t - t0) / h)
    def tan(j):
        if j == 0: return (vals[1] - vals[0]) / (ts[1] - ts[0])
        if j == len(ts) - 1: return (vals[-1] - vals[-2]) / (ts[-1] - ts[-2])
        return (vals[j + 1] - vals[j - 1]) / (ts[j + 1] - ts[j - 1])
    m0, m1 = tan(i) * h, tan(i + 1) * h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return h00 * vals[i] + h10 * m0 + h01 * vals[i + 1] + h11 * m1


def camera(t, with_up=False):
    v = _herm(t); tgt = v[:3]; d, az, el, lens = v[3], v[4] + 0.4 * math.sin(t * 0.8), v[5], v[6]
    a, e = math.radians(az), math.radians(el)
    loc = tgt + d * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    up = np.array([-math.sin(e) * math.cos(a), -math.sin(e) * math.sin(a), math.cos(e)])   # screen-up: in the vertical plane, never flips
    return (tuple(loc), tuple(tgt), lens, up) if with_up else (tuple(loc), tuple(tgt), lens)


def cam_up(loc, tgt):
    fw = np.array(tgt) - np.array(loc); fw /= np.linalg.norm(fw)
    up0 = np.array((0, 0, 1.0)) if abs(fw[2]) < 0.97 else np.array((0, 1.0, 0))
    return fw, up0


def project(t, p):
    loc, tgt, lens, up0 = camera(t, True)
    loc = np.array(loc); fw = np.array(tgt) - loc; fw /= np.linalg.norm(fw)
    rt = np.cross(fw, up0); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    v = np.array(p) - loc; zc = v @ fw
    if zc <= 1e-4: return None
    f_px = lens / 36.0 * 1920
    return (540 + f_px * (v @ rt) / zc, 960 - f_px * (v @ up) / zc)


if __name__ == "__main__":
    print("VOICE", [round(v, 2) for v in VOICE], "DUR", round(DUR, 3), "NF", NF, "events", EV)
    for t in np.arange(0, DUR, 0.5):
        d = disc(t); print(f"{t:5.2f} a {d['alpha']:5.1f} psi {d['psi']:6.1f} s {d['s']:4.2f} hot {d['a_hot']:5.2f} cold {d['a_cold']:5.2f} flow {d['flow']:5.2f} T {d['T'] and round(d['T'],1)} span {stream_span(t, FALL_H)}")
