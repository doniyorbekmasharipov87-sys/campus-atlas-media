"""Timeline of IG-014 'A stopped clock or a slow clock — which is right more often?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts are computed from the real Edge voice lengths (voice/v*/w.json) + fixed gaps, and every shot is anchored to them.
Clock A stopped at 10:10:37. Clock B loses 10 min a day (calc.py). Angles in radians, clockwise from 12. World unit = 1 m, z up, wall y = 0."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.22, 0.26, 0.78, 0.26, 0.26, 0.26, 0.30, 0.34]
EST = [3.35, 3.9, 3.8, 4.2, 5.8, 6.5, 4.4, 5.2, 3.1]


def _lens():
    out = []
    for i, e in enumerate(EST):
        p = os.path.join(HERE, "voice", f"v{i}", "w.json")
        try: out.append(json.load(open(p))["words"][-1]["end"] + 0.06)
        except Exception: out.append(e)
    return out


VLEN = _lens()
VOICE = [0.12]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.62, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS
T2, T3, T4, T5, T6, T7 = (VOICE[k] - 0.08 for k in (2, 3, 4, 5, 6, 7))
HARD = [T2, T3, T4, T5, T6]                    # straight cuts on the voice line starts (T7 = continuous camera)

# geometry
R_DIAL, R_CASE = 0.136, 0.155
CLK_Y = -0.046
ZA, ZB = 1.80, 1.38
M1 = 0.0008; A_MW = M1 * (12 + 36) / 2; M2 = 2 * A_MW / (10 + 40)
PHI = math.radians(-35.0)                       # direction centre -> minute-wheel arbor (local, CCW from +x)
MWX, MWY = A_MW * math.cos(PHI), A_MW * math.sin(PHI)
TWO_PI = 2 * math.pi

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k


def ramp(t, a, b, e=0.22):
    """0..1, constant speed between a+e and b-e with smooth (quadratic) ends: no jumps in speed"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    T = b - a; v = 1.0 / (T - e); x = t - a
    if x < e: return v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 - v * y * y / (2 * e)
    return v * (x - e / 2)


def tick(x):
    """quartz step: the second hand jumps at each whole second (fast move with a small overshoot, settled in 0.16 s)"""
    f = x - math.floor(x)
    if f < 0.07: v = 1.08 * smooth(f / 0.07)
    elif f < 0.16: v = 1.08 - 0.08 * smooth((f - 0.07) / 0.09)
    else: v = 1.0
    return math.floor(x) - 1 + v


def hands(minutes, sec=None):
    """clock reading in minutes after 12:00 -> (hour, minute, second) angles"""
    h = TWO_PI * (minutes / 720.0); m = TWO_PI * (minutes / 60.0)
    s = TWO_PI * ((minutes * 60.0 if sec is None else sec) % 60) / 60.0
    return h, m, s


# ---- clock A: stopped at 10:10:37; TRUE-TIME hands sweep past it in shot 2 (time-lapse)
A_STOP = 10 * 60 + 10 + 37 / 60
M1_T, M2_T = VOICE[2] + 1.15, VOICE[2] + 3.80              # the two matches (on "twice" / "day!")
def ghost_A(t):
    if not (T2 + 0.05 <= t < T3): return None
    g0 = 9 * 60 + 25
    if t < M1_T: return g0 + (A_STOP - g0) * ramp(t, T2 + 0.15, M1_T, 0.30)
    if t < M1_T + 0.40: return A_STOP
    return A_STOP + 720 * ramp(t, M1_T + 0.40, M2_T, 0.25)


def clock_A(t):
    h, m, s = hands(A_STOP, 37); g = ghost_A(t)
    d = dict(h=h, m=m, s=s, gh=None, gm=None)
    if g is not None: d["gh"], d["gm"] = hands(g)[:2]
    return d


# ---- clock B: loses 10 min a day
B0 = 8 * 60 + 52 + 10 / 60                     # reading at t = 0 (real time, shot 1-2)
D1_T, D30_T = VOICE[3] + 1.75, VOICE[3] + 3.55  # day 1 on "one day", day 30 on "a month"
D72_A, D72_T = VOICE[5] + 0.35, VOICE[5] + 3.05  # day 30 -> 72 ends on "twelve hours behind"
GT0, GT1 = T4 + 0.45, T5 - 0.55                  # cutaway: 12 h of turning (minute hand 12 turns, hour hand 1 turn)


def day_B(t):
    if t < T3: return None
    if t < T4: return 1.0 * ramp(t, VOICE[3] + 0.45, D1_T, 0.3) + 29.0 * ramp(t, D1_T + 0.15, D30_T, 0.3)
    if T5 <= t < T6: return 30.0 + 42.0 * ramp(t, D72_A, D72_T, 0.3)
    return None


def clock_B(t):
    d = day_B(t)
    if t < T3:                                   # real time (sweep second hand)
        mins = B0 + t / 60.0; h, m, s = hands(mins, tick(10.0 + t)); return dict(h=h, m=m, s=s, gh=None, gm=None, m_total=m)
    if d is not None:                            # time-lapse snapshot: the same true moment (12:00) every day
        lag = 10.0 * d; mins = 720.0 - lag; h, m, _ = hands(mins)
        return dict(h=h, m=m, s=0.0, gh=0.0, gm=0.0, m_total=m, day=d, lag=lag)
    if T4 <= t < T5:                             # cutaway: 7:00 (5 h behind) + 12 h of turning
        mins = 420.0 + 720.0 * ramp(t, GT0, GT1, 0.35); h, m, _ = hands(mins)
        return dict(h=h, m=m, s=0.0, gh=None, gm=None, m_total=m)
    mins = 720.0 + (t - T6) / 60.0; h, m, s = hands(mins, tick(t - T6))     # right again; real time from 12:00:00
    return dict(h=h, m=m, s=s, gh=None, gm=None, m_total=m)


def dial_off(t): return T4 <= t < T5


# ---- camera: shots framed in screen space (lens 50, sensor 24 mm vertical)
def frame_cam(cx, cz, ppm, px=(470, 900), phi=0.0, el=0.0, lens=50.0, tgt_y=CLK_Y - 0.01):
    """camera that shows world point (cx, tgt_y, cz) at pixel px with ppm pixels per metre at that depth"""
    f = lens / 24.0 * 1920; dist = f / ppm
    tx = cx + (540 - px[0]) / ppm; tz = cz + (px[1] - 960) / ppm       # point at the image centre (approx., small angles)
    p, e = math.radians(phi), math.radians(el)
    loc = (tx + dist * math.sin(p) * math.cos(e), tgt_y - dist * math.cos(p) * math.cos(e), tz + dist * math.sin(e))
    return (loc, (tx, tgt_y, tz)), lens


def cam_at(t):
    fs = 11.0
    if t < T2:       # both clocks, slow push-in + small arc
        u = t / T2; ppm = lerp(1440, 1560, ramp(t, -0.6, T2 + 0.4, 0.5)); cz = (ZA + ZB) / 2
        (lt, ln) = frame_cam(0.0, cz, ppm, (400, 990), phi=lerp(-15, -4, ramp(t, -0.6, T2 + 0.4, 0.5)), el=lerp(5, 2, u)); fs = 16
    elif t < T3:     # clock A close
        u = (t - T2) / (T3 - T2); (lt, ln) = frame_cam(0.0, ZA, lerp(2650, 2850, u), (470, 880), phi=lerp(7, 4, u), el=lerp(3, 1, u)); fs = 14
    elif t < T4:     # clock B close
        u = (t - T3) / (T4 - T3); (lt, ln) = frame_cam(0.0, ZB, lerp(2650, 2850, u), (470, 880), phi=lerp(-6, -3, u), el=lerp(-2, 0, u)); fs = 14
    elif t < T5:     # cutaway macro of B's motion work, slow orbit
        u = (t - T4) / (T5 - T4); ex = 0.011 * math.cos(PHI); ez = 0.011 * math.sin(PHI)
        (lt, ln) = frame_cam(ex, ZB + ez, lerp(12000, 13000, smooth(u)), (470, 900), phi=lerp(52, 40, u), el=lerp(-20, -12, u), tgt_y=CLK_Y + 0.009); fs = 16
    elif t < T6:     # clock B close again (day 30 -> 72)
        u = (t - T5) / (T6 - T5); (lt, ln) = frame_cam(0.0, ZB, lerp(2700, 2950, u), (470, 880), phi=lerp(3, 6, u), el=lerp(0, 2, u)); fs = 14
    else:            # both clocks: pull back, slow continuous arc through the ending (+ a livelier arc/push during the CTA, starts with zero speed)
        u = (t - T6) / (DUR - T6); cz = (ZA + ZB) / 2
        e = max(0.0, t - T7); ex = e * e / 1.6 if e < 0.8 else e - 0.4
        (lt, ln) = frame_cam(0.0, cz, lerp(1640, 1540, smooth(min(1, (t - T6) / 3.0))) - 40 * max(0, (t - T6 - 3.0)) / max(1, DUR - T6 - 3.0) + 9.0 * ex, (400, 990), phi=lerp(6, -8, u) - 1.6 * ex, el=lerp(3, 5, u) + 0.35 * ex); fs = 16
    return lt, ln, fs


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def dial_pt(clock, r, ang, dz=0.0):
    """world point on a dial: r from the centre, angle clockwise from 12; dz in front of the dial"""
    cz = ZA if clock == "A" else ZB
    return (r * math.sin(ang), CLK_Y - dz, cz + r * math.cos(ang))
