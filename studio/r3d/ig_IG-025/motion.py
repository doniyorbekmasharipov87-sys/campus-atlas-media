"""Timeline of IG-025 'How does your phone feel your finger through glass?' (projected-capacitive touchscreen), Instagram Reel,
native 1080x1920, 60 fps. Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every move is
anchored to word times.
World (metres): a generic smartphone (71.5 x 147.5 x 7.8 mm, no brand) lies on an oak desk, screen up, long axis = +y (top).
  * Under the 0.7 mm cover glass: a diamond grid of see-through electrodes (tinted so they can be seen), pitch P = 5 mm
    (Microchip mutual-capacitance surface design: row/column pitch 4 / 6 / 10 mm min / typ / max): TX rows (teal) along x,
    RX columns (gold) along y, joined by a narrow bridge at every crossing.
  * MACRO stack at x = MX: a 16 x 16 mm cut piece of the same stack (glass, electrodes, display), cut face towards the camera,
    with model field lines between the TX and RX diamonds around one crossing, and the same fingertip at real size.
Fingertip, wool-glove fingertip and a snack sausage tap the same spot C (an app icon)."""
import math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.35, 0.35, 0.40, 0.35, 0.30, 0.35, 0.40, 0.35, 0.40]
NV = 10
WJ = [json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"] for i in range(NV)]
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
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(clamp(u))
smoother = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(clamp(u))
seg = lambda t, a, b: smoother((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k


def kf(t, keys):
    """piecewise smoother interpolation through (time, value) keys"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b: return lerp(va, vb, smoother((t - a) / (b - a)))
    return keys[-1][1]


# ---------------- phone geometry
PW, PL, PH = 0.0715, 0.1475, 0.0078          # body
DW, DL = 0.0660, 0.1420                      # active display
GLASS_T = 0.0007
Z_TOP = PH                                   # top of the cover glass
Z_GRID = PH - GLASS_T - 0.00004              # electrode plane (under glass + optical adhesive)
Z_DISP = Z_GRID - 0.00012                    # display surface
P = 0.005                                    # electrode pitch
NCOL, NROW = 13, 28                          # RX columns (x), TX rows (y)
XC = [(i - 6) * P for i in range(NCOL)]      # column / crossing x
YR = [(j - 13.5) * P for j in range(NROW)]   # row / crossing y
GAP = 0.0005
RD = (P - GAP * math.sqrt(2)) / 2            # half-diagonal of a diamond (edge-to-edge gap = GAP)

# home-screen icons (4 x 6), centres in mm; the tapped icon is at C
ICON_X = [-25.5, -9.0, 7.5, 24.0]
ICON_Y = [52.0, 37.0, 22.0, 7.0, -8.0, -23.0]
ICON_S = 11.0
C = (-0.0090, 0.0220)                        # touch point (centre of the tapped icon)
XS = (-0.010, 0.0225)                        # nearest crossing (column i=4, row j=18)

# ---------------- macro stack (local frame: crossing at the origin, electrode plane z = 0)
MX = 0.6
M_GLASS0, M_GLASS1 = 0.00004, 0.00004 + GLASS_T     # glass bottom / top above the electrode plane
M_CUT = -0.0042                                       # section plane y (cut face towards the camera)

# model field lines across the 4 diagonal gaps around the crossing: TX diamonds at (+-P/2, 0), RX diamonds at (0, +-P/2)
SPANS = [0.0008, 0.0016, 0.0026, 0.0036]
OFFS = [-0.0011, -0.00035, 0.00035, 0.0011]
ARCS = []
for sx in (1, -1):
    for sy in (1, -1):
        tx = (sx * P / 2, 0.0); rx = (0.0, sy * P / 2)
        mid = ((tx[0] + rx[0]) / 2, (tx[1] + rx[1]) / 2)
        n = ((rx[0] - tx[0]) / (P / math.sqrt(2)), (rx[1] - tx[1]) / (P / math.sqrt(2)))      # TX -> RX unit
        tg = (-n[1], n[0])
        for e in OFFS:
            for s in SPANS:
                a = (mid[0] + e * tg[0] - n[0] * s / 2, mid[1] + e * tg[1] - n[1] * s / 2)
                b = (mid[0] + e * tg[0] + n[0] * s / 2, mid[1] + e * tg[1] + n[1] * s / 2)
                ARCS.append(dict(a=a, b=b, h=0.45 * s, s=s, stolen=s >= 0.0035, k=len(ARCS)))
NSTOLEN = sum(1 for a in ARCS if a["stolen"])

# ---------------- key times
T_BUTTON = wt(0, "button"); T_PRESS = wt(0, "press"); T_HOW = wt(0, "how")
T_A = wt(1, "A"); T_B = wt(1, "B"); T_C = wt(1, "C"); T_ELEC = wt(1, "electricity")
T_CLUE = wt(2, "Clue"); T_TAPG = wt(2, "tap"); T_NOTH = wt(2, "nothing")
T_CUT = VOICE[3] - 0.10
T_GLASS = wt(3, "glass"); T_GRID = wt(3, "grid"); T_ROWS = wt(3, "Rows"); T_COLS = wt(3, "columns")
T_MACRO = VOICE[4] - 0.10
T_CROSS = wt(4, "crossing"); T_FIELD = wt(4, "field"); T_LEAKS = wt(4, "leaks")
T_FINGER = VOICE[5]; T_COND = wt(5, "conducts"); T_STEAL = wt(5, "steals"); T_FIELD2 = wt(5, "field"); T_SIGNAL = wt(5, "signal"); T_DROPS = wt(5, "drops")
T_SCAN = VOICE[6] - 0.10
T_CHECKS = wt(6, "checks"); T_HUNDRED = wt(6, "hundred"); T_FINDS = wt(6, "finds"); T_DIP = wt(6, "dip")
T_EXT2 = VOICE[7] - 0.10
T_ANSWER = wt(7, "Answer"); T_JOINS = wt(7, "joins"); T_GLOVE2 = wt(7, "glove"); T_SAUS = wt(7, "sausage"); T_WORKS = wt(7, "works")
T_RAIN = wt(8, "rain"); T_DROPS2 = wt(8, "drops"); T_TAPR = wt(8, "tap")
CTA = VOICE[9]; T_THANK = wt(9, "Thanks"); T_LIKE = wt(9, "Like")
CUTS = [T_CUT, T_MACRO, T_SCAN, T_EXT2]


def scene_of(t):
    if t < T_CUT: return "ext1"
    if t < T_MACRO: return "cut"
    if t < T_SCAN: return "macro"
    if t < T_EXT2: return "scan"
    return "ext2"


# ---------------- taps: distance s (m) of each tool from its contact pose along its approach direction
C_BARE1, C_BARE2 = T_BUTTON + 0.10, T_PRESS + 0.02           # bare-finger contacts in the hook
C_GLOVE1 = T_TAPG + 0.02
C_MACRO = T_COND + 0.30
C_GLOVE2 = T_GLOVE2 + 0.12
C_SAUS = T_WORKS - 0.06
OUT = 0.11
KEYS = {
    "finger": [(-0.30, 0.030), (C_BARE1, 0.0), (C_BARE1 + 0.12, 0.0), (C_BARE1 + 0.62, 0.011), (C_BARE2, 0.0), (C_BARE2 + 0.16, 0.0),
               (T_HOW + 0.2, 0.030), (T_HOW + 1.2, OUT)],
    "glove": [(T_CLUE - 0.9, OUT), (C_GLOVE1, 0.0), (C_GLOVE1 + 0.30, 0.0), (T_CUT + 0.05, 0.022),
              (T_EXT2, OUT), (T_GLOVE2 - 0.75, OUT), (C_GLOVE2, 0.0), (C_GLOVE2 + 0.25, 0.0), (T_SAUS - 0.15, 0.06), (T_SAUS + 0.3, OUT)],
    "sausage": [(T_GLOVE2 + 0.2, OUT), (C_SAUS, 0.0), (C_SAUS + 0.45, 0.0), (T_RAIN - 0.05, 0.05), (T_RAIN + 0.6, OUT)],
    "mfinger": [(T_MACRO, 0.030), (T_FINGER - 0.10, 0.030), (C_MACRO, 0.0)],
}


def tool_s(name, t): return 0.0 if (name == "finger" and scene_of(t) == "scan") else kf(t, KEYS[name])


def tool_visible(name, t):
    sc = scene_of(t)
    if name == "finger": return sc in ("ext1", "scan") and (sc == "scan" or tool_s(name, t) < OUT - 0.002)
    if name == "glove": return sc in ("ext1", "ext2") and tool_s(name, t) < OUT - 0.002
    if name == "sausage": return sc == "ext2" and tool_s(name, t) < OUT - 0.002
    if name == "mfinger": return sc == "macro"


def contacts():
    """(time, kind) of every real touch on the phone screen"""
    return [(C_BARE1, "finger"), (C_BARE2, "finger"), (C_GLOVE1, "glove"), (C_GLOVE2, "glove"), (C_SAUS, "sausage")]


def ghost(t):
    """x-ray ghosting of the fingertip in the scan view (0 = solid, 1 = nearly invisible)"""
    return 0.0 if scene_of(t) != "scan" else 0.55 * seg(t, T_SCAN + 0.1, T_SCAN + 0.6)


# ---------------- screen states
def icon_glow(t):
    """highlight of the tapped icon (only a conducting touch registers)"""
    g = 0.0
    for tc, kind in contacts():
        if kind == "glove": continue
        g = max(g, seg(t, tc - 0.02, tc + 0.06) * (1 - seg(t, tc + 0.25, tc + 0.55)) if kind == "finger" else seg(t, tc - 0.02, tc + 0.06))
    return g


def ripples(t):
    """active touch ripples: list of (x, y, radius, strength)"""
    out = []
    for tc, kind in contacts():
        if kind == "glove": continue
        u = (t - tc) / 0.65
        if 0 <= u <= 1: out.append((C[0], C[1], 0.002 + 0.011 * smooth(u), 1 - u))
    for k, (x, y, tl) in enumerate(DROPS):
        u = (t - tl) / 0.65
        if 0 <= u <= 1: out.append((x, y, 0.002 + 0.009 * smooth(u), 1 - u))
    return out


def app_open(t): return seg(t, C_SAUS + 0.02, C_SAUS + 0.42)


def disp_level(t):
    """display brightness: dimmed while the electrodes are shown"""
    sc = scene_of(t)
    return 0.22 if sc == "cut" else (0.10 if sc == "scan" else 1.0)


def glass_lift(t):
    """exploded view in the cutaway: the cover glass rises 12 mm and comes back"""
    if scene_of(t) != "cut": return 0.0
    return 0.012 * seg(t, T_CUT + 0.15, T_GLASS + 0.55) * (1 - seg(t, T_COLS + 0.55, T_MACRO - 0.02))


def row_pulse(t, j):
    """brightness of TX row j: a pulse runs down the rows ('rows send tiny pulses'), the scan sweep in the scan view (slowed)"""
    sc = scene_of(t)
    if sc == "cut" and t >= T_ROWS - 0.1:
        ph = (t - (T_ROWS - 0.1)) / 0.045          # ~22 rows per second (slowed for the eye)
        d = abs((NROW - 1 - j) - ph % 40)
        return max(0.0, 1 - d / 2.2)
    if sc == "scan": return max(0.0, 1 - abs(scan_row(t) - j) / 1.3) if scan_row(t) is not None else 0.0
    return 0.0


def col_listen(t):
    return seg(t, T_COLS - 0.1, T_COLS + 0.3) if scene_of(t) == "cut" else 0.0


SCAN0, SCAN1 = T_SCAN + 0.45, T_FINDS - 0.10
def scan_row(t):
    """row index being scanned (sweep from the top row 27 down to row 10 in the close view; shown slowed)"""
    if not (SCAN0 <= t <= SCAN1 + 0.4): return None
    u = clamp((t - SCAN0) / (SCAN1 - SCAN0)); return 27 - 17 * u


# touch signal (model): drop at each crossing ~ overlap of a 9 x 11 mm fingertip contact with the crossing's field area
def drop_at(i, j):
    dx = (XC[i] - C[0]) / 0.0042; dy = (YR[j] - C[1]) / 0.0050
    return math.exp(-(dx * dx + dy * dy))


def centroid():
    w = [(drop_at(i, j), XC[i], YR[j]) for i in range(NCOL) for j in range(NROW) if drop_at(i, j) > 0.05]
    s = sum(a for a, _, _ in w); return (sum(a * x for a, x, _ in w) / s, sum(a * y for a, _, y in w) / s)


# ---------------- macro: stolen fraction (0..1) of the high field lines as the finger lands
def steal(t):
    return seg(t, T_STEAL - 0.15, T_FIELD2 + 0.35) if scene_of(t) == "macro" else 0.0


def arc_grow(t, k):
    if scene_of(t) != "macro": return 0.0
    a = T_CROSS - 0.05 + 0.020 * (k % 16) + 0.06 * (k // 16)
    return seg(t, a, a + 0.55)


def signal(t):
    """share of the field lines still reaching RX at the crossing (model): 1 -> 1 - NSTOLEN/len(ARCS)"""
    return 1 - steal(t) * NSTOLEN / len(ARCS)


# ---------------- rain drops (follow-up): landing points on the screen and times
DROPS = [(0.012, 0.004, T_RAIN + 0.18), (-0.019, -0.030, T_DROPS2 + 0.20), (0.021, 0.041, T_TAPR + 0.05)]
DROP_R = 0.0016
DROP_H = 0.09


def drop_state(t, k):
    """(x, y, z, flat 0..1, visible)"""
    x, y, tl = DROPS[k]
    if scene_of(t) != "ext2": return (x, y, 0, 0, False)
    tf = math.sqrt(2 * DROP_H / 9.81)
    if t < tl - tf: return (x, y, Z_TOP + DROP_H, 0, False)
    if t < tl: s_ = t - (tl - tf); return (x, y, Z_TOP + DROP_R + DROP_H - 0.5 * 9.81 * s_ * s_, 0, True)
    f = smooth((t - tl) / 0.09)
    return (x, y, Z_TOP + DROP_R * lerp(1.0, 0.38, f), f, True)


# ---------------- cameras: (location, target, lens)
def orbit(tgt, az, el, dist):
    az, el = math.radians(az), math.radians(el)
    return (tgt[0] + dist * math.cos(el) * math.cos(az), tgt[1] + dist * math.cos(el) * math.sin(az), tgt[2] + dist * math.sin(el))


# anti-hold camera trucks (QA 30.12: adjacent-frame check found near-frozen frames where the eased camera keys stop):
# a sideways truck (target + camera move together) whose speed is non-zero exactly where the base camera stops.
#   mid  : o = A sin^2(pi u), base key at u = 0.25   | start: o = A (1-u)^2 (cut hides o(0))   | end: o = A u^2
TRUCKS = [("mid", VOICE[1] - 0.2 - 0.50, 2.0, 0.004), ("mid", T_ELEC + 0.2 - 0.30, 1.2, 0.003), ("mid", VOICE[2] + 0.4 - 0.25, 1.0, 0.003),
          ("start", T_CUT, 0.5, 0.002), ("start", T_MACRO, 1.0, 0.0003), ("start", T_SCAN, 0.5, 0.0015), ("start", T_EXT2, 1.0, 0.004),
          ("mid", T_RAIN - 0.3 - 0.30, 1.2, 0.003), ("mid", CTA - 0.30, 1.2, 0.003), ("end", DUR - 0.8, 0.8, 0.003)]


def truck(t):
    o = 0.0
    for kind, a, L, A in TRUCKS:
        u = (t - a) / L
        if not (0 <= u <= 1): continue
        o += A * (math.sin(math.pi * u) ** 2 if kind == "mid" else (1 - u) ** 2 if kind == "start" else u * u)
    return o


def camera(t):
    (lx, ly, lz), (tx_, ty_, tz_), lens = camera0(t); o = truck(t)
    return (lx + o, ly, lz), (tx_ + o, ty_, tz_), lens


def camera0(t):
    sc = scene_of(t)
    if sc == "ext1":
        # hook push-in -> low side look (thin glass, no buttons) during A/B/C -> back up for the glove clue
        az = kf(t, [(-0.4, -104), (VOICE[1] - 0.2, -96), (T_ELEC + 0.2, -48), (VOICE[2] + 0.4, -62), (T_CUT, -70)])
        el = kf(t, [(-0.4, 56), (VOICE[1] - 0.2, 50), (T_ELEC + 0.2, 24), (VOICE[2] + 0.4, 40), (T_CUT, 44)])
        dist = kf(t, [(-0.4, 0.262), (VOICE[1] - 0.2, 0.200), (T_ELEC + 0.2, 0.215), (VOICE[2] + 0.4, 0.170), (T_CUT, 0.150)])
        tx = kf(t, [(-0.4, -0.002), (VOICE[1] - 0.2, -0.006), (T_ELEC + 0.2, 0.0), (VOICE[2] + 0.4, -0.007), (T_CUT, -0.008)])
        ty = kf(t, [(-0.4, 0.010), (VOICE[1] - 0.2, 0.018), (T_ELEC + 0.2, 0.004), (VOICE[2] + 0.4, 0.018), (T_CUT, 0.020)])
        tgt = (tx, ty, 0.004); return orbit(tgt, az, el, dist), tgt, 50.0
    if sc == "cut":
        u = (t - T_CUT) / (T_MACRO - T_CUT)
        tgt = (C[0] + 0.001, C[1] - 0.004, Z_GRID + 0.004 * smooth(u * 2))
        return orbit(tgt, lerp(-78, -62, smooth(u)), lerp(42, 34, smooth(u)), lerp(0.165, 0.120, smooth(u))), tgt, 50.0
    if sc == "macro":
        u = (t - T_MACRO) / (T_SCAN - T_MACRO)
        tgt = (MX, 0.0002, 0.0026)
        return orbit(tgt, lerp(-102, -84, smooth(u)), lerp(22, 15, smooth(u)), lerp(0.036, 0.031, smooth(u))), tgt, 100.0
    if sc == "scan":
        u = (t - T_SCAN) / (T_EXT2 - T_SCAN)
        tgt = (C[0] + 0.0015, C[1] + 0.0005, Z_GRID)
        return orbit(tgt, lerp(-96, -84, smooth(u)), lerp(64, 70, smooth(u)), lerp(0.110, 0.098, smooth(u))), tgt, 50.0
    # ext2: answer + glove vs sausage, rain drops, thank-you
    az = kf(t, [(T_EXT2, -66), (T_RAIN - 0.3, -78), (CTA, -90), (DUR, -96)])
    el = kf(t, [(T_EXT2, 46), (T_RAIN - 0.3, 52), (CTA, 58), (DUR, 62)])
    dist = kf(t, [(T_EXT2, 0.165), (T_SAUS, 0.180), (T_RAIN - 0.3, 0.215), (CTA, 0.235), (DUR, 0.265)])
    tx = kf(t, [(T_EXT2, -0.007), (T_RAIN - 0.3, 0.000), (DUR, 0.000)])
    ty = kf(t, [(T_EXT2, 0.018), (T_RAIN - 0.3, 0.008), (DUR, 0.006)])
    tgt = (tx, ty, 0.004); return orbit(tgt, az, el, dist), tgt, 50.0


import numpy as np


def project(t, p):
    """world point -> pixel (x, y) in the 1080x1920 frame for the camera at time t (pinhole, sensor fit vertical 36 mm)"""
    loc, tgt, lens = camera(t)
    loc = np.array(loc); fw = np.array(tgt) - loc; fw /= np.linalg.norm(fw)
    up0 = np.array((0, 0, 1.0)) if abs(fw[2]) < 0.999 else np.array((0, 1.0, 0))
    rt = np.cross(fw, up0); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    v = np.array(p) - loc; zc = v @ fw
    if zc <= 1e-4: return None
    f_px = lens / 36.0 * 1920
    return (540 + f_px * (v @ rt) / zc, 960 - f_px * (v @ up) / zc)


if __name__ == "__main__":
    print("DUR", round(DUR, 3), "NF", NF, "VOICE", [round(v, 2) for v in VOICE])
    print("cuts", [round(c, 2) for c in CUTS], "contacts", [(round(a, 2), b) for a, b in contacts()])
    print("arcs", len(ARCS), "stolen", NSTOLEN, "signal after", round(1 - NSTOLEN / len(ARCS), 3), "RD mm", round(RD * 1000, 3))
    print("centroid mm", [round(v * 1000, 2) for v in centroid()], "touch C mm", [v * 1000 for v in C])
