"""Timeline of IG-022 '23 people: is a shared birthday more likely than not?' (birthday problem), Instagram Reel, native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every move is anchored to word times.
World (metres, oak desk top z = 0):
  * TABLE scene at the origin: 23 ceramic mugs on a circle (one per person), a brass pin in front of each mug; a teal thread between
    two pins = one PAIR of people (253 threads for 23 people). Ending: only the 22 threads from 'your' pin (gold).
  * CALENDAR scene at x = CX: a wooden day tray, 12 month columns x 31 day rows (365 open cells; 29 Feb not counted, short-month
    cells plugged). One ceramic marble per person drops into its birthday cell (one fixed illustrative sample, calc.py seed 100:
    person 23 lands on 15 April, the same day as person 19). A walnut gauge shows the exact chance of at least one shared
    birthday for the number of people dropped so far (365 equal days)."""
import math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.30, 0.35, 0.40, 0.30, 0.30, 0.40, 0.45]
WJ = [json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"] for i in range(8)]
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

# ---------------- numbers (calc.py)
def p_match(n):
    q = 1.0
    for i in range(int(n)): q *= (365 - i) / 365
    return 1 - q

DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
# calc.py seed 100: 50 birthdays (month 1-12, day); person 23 (index 22) = 15 Apr = person 19 (index 18)
DATES = [(3, 16), (8, 24), (8, 21), (3, 31), (12, 28), (7, 21), (6, 29), (8, 10), (9, 17), (2, 26), (9, 30), (3, 4), (2, 11), (8, 22), (5, 15),
         (1, 25), (12, 4), (11, 28), (4, 15), (6, 21), (4, 28), (6, 8), (4, 15), (4, 2), (3, 14), (4, 7), (6, 27), (7, 9), (11, 17), (7, 29),
         (4, 18), (7, 26), (8, 25), (10, 12), (5, 22), (7, 12), (3, 24), (11, 29), (11, 23), (3, 5), (4, 3), (1, 3), (11, 5), (7, 22), (3, 17),
         (10, 17), (3, 25), (4, 9), (3, 27), (1, 14)]
NB = 50
MATCH_A, MATCH_B = 18, 22

# ---------------- table scene geometry
NP = 23
R_MUG_RING = 0.56          # mug centres
R_PIN = 0.475              # brass pins (threads stay inside r < R_PIN, mugs start at r = 0.519 -> threads never touch a mug)
MUG_R, MUG_H = 0.041, 0.095
PIN_H = 0.016
ANG = [math.pi / 2 + 2 * math.pi * k / NP for k in range(NP)]      # person 0 ('you') at the top of the screen
PIN = [(R_PIN * math.cos(a), R_PIN * math.sin(a)) for a in ANG]
PAIRS = [(i, j) for j in range(1, NP) for i in range(j)]            # ordered as people arrive: person j brings j new pairs
assert len(PAIRS) == 253
YOU = 0

# ---------------- calendar scene geometry (tray centred at (CX, CY), months along +x, day 1 at the far end (+y))
CX, CY = 3.0, 0.0
PITCH = 0.024; HOLE = 0.0196; BALL_R = 0.0085
TRAY_T = 0.022                       # top of the tray
CELL_FLOOR = TRAY_T - 0.0095
BORDER = 0.030
TRAY_W = 12 * PITCH + 2 * BORDER; TRAY_L = 31 * PITCH + 2 * BORDER + 0.030     # extra at the far end for the month labels
G_X = CX + TRAY_W / 2 + 0.045        # gauge strip centre x
G_LEN = 31 * PITCH                   # 0 % .. 100 % along y
G_Y0 = CY - G_LEN / 2                # 0 % (near end)


def cell_xy(m, d):
    """month m (1-12), day d (1-31) -> world x, y of the cell centre"""
    return (CX + (m - 6.5) * PITCH, CY + (16 - d) * PITCH)


REST_Z = CELL_FLOOR + BALL_R
REST2 = (HOLE / 2 - BALL_R, math.sqrt((2 * BALL_R) ** 2 - (HOLE / 2 - BALL_R) ** 2))   # 2nd marble in an occupied cell: against the wall, on the 1st

# ---------------- key times
T_SHARE = wt(0, "share")
T_A = wt(1, "A"); T_B = wt(1, "B"); T_180 = wt(1, "hundred")
T_PEOPLE2 = wt(2, "people"); T_PAIRSW = wt(2, "pairs"); T_MAKE = wt(2, "make"); T_253 = wt(2, "fifty-three")
T_CAL = VOICE[3] - 0.10                  # cut to the calendar tray
T_DODGE = wt(3, "dodge")
T_CLIMB = wt(4, "climbs"); T_HALF = wt(4, "half")
T_507 = VOICE[5]; T_30 = wt(5, "thirty"); T_71 = wt(5, "seventy-one"); T_50 = wt(5, "fifty", 1); T_97 = wt(5, "ninety-seven")
T_BACK = VOICE[6] - 0.10                 # cut back to the table
T_ANSWER = wt(6, "Answer"); T_YOUR = wt(6, "YOUR"); T_253B = wt(6, "fifty-three"); T_WHY = wt(6, "Why")
CTA = VOICE[7]
CUTS = [T_CAL, T_BACK]

# ---------------- drops: landing time of each marble
FALL_H = 0.30
T_FALL = math.sqrt(2 * FALL_H / 9.81)
LAND = []
# people 1..23: first landing at 'add' + fall, last (the match) on 'crosses'; intervals shrink (ease-in)
_a, _b = wt(3, "birthdays") + 0.05, wt(4, "crosses") + 0.02
for k in range(23):
    u = k / 22; LAND.append(_a + (_b - _a) * (0.62 * u + 0.38 * u * u))
# people 24..30 land between 'thirty' and 'seventy-one'; 31..50 between 'fifty' and 'ninety-seven'
for k in range(23, 30): LAND.append(lerp(T_30 - 0.05, T_71 - 0.10, (k - 23) / 6))
for k in range(30, 50): LAND.append(lerp(T_50 - 0.12, T_97 - 0.05, (k - 30) / 19))
E_BOUNCE = 0.30


def marble(t, k):
    """(x, y, z, visible) of marble k; dropped straight down from FALL_H above its rest point, 2 damped bounces (e = 0.30)"""
    m, d = DATES[k]; x, y = cell_xy(m, d); zr = REST_Z
    if k == MATCH_B: x += REST2[0]; zr = REST_Z + REST2[1]
    tl = LAND[k]; t0 = tl - T_FALL
    if t < t0 - 0.02: return (x, y, zr + FALL_H, False)
    if t < tl: s_ = t - t0; return (x, y, zr + FALL_H - 0.5 * 9.81 * s_ * s_, True)
    v = 9.81 * T_FALL * E_BOUNCE; s = t - tl
    for _ in range(3):
        tb = 2 * v / 9.81
        if s < tb: return (x, y, zr + v * s - 0.5 * 9.81 * s * s, True)
        s -= tb; v *= E_BOUNCE
    return (x, y, zr, True)


def n_landed(t): return sum(1 for k in range(NB) if t >= LAND[k])


def gauge(t):
    """shown chance of a shared birthday: steps to p_match(n) at each landing, eased over 0.18 s"""
    p = 0.0
    for k in range(NB):
        if t >= LAND[k]: p = lerp(p_match(k), p_match(k + 1), smooth((t - LAND[k]) / 0.18))
    return p


# ---------------- table scene: thread growth (0..1 each) and colour state
T_CLUE = T_SHARE + 0.05              # one pair (pins 0 and 1) already in the hook
def thread_grow(t, idx):
    i, j = PAIRS[idx]
    if t >= T_BACK:                   # ending: only 'your' 22 threads, grown again in gold
        if i != YOU: return 0.0
        return seg(t, T_YOUR - 0.05 + 0.035 * j, T_YOUR + 0.30 + 0.035 * j)
    if idx == 0: return seg(t, T_CLUE, T_CLUE + 0.45)
    a, b = T_MAKE - 0.30, T_253 + 0.15  # all 253 between 'make' and 'fifty-three'
    s = a + (b - a) * (idx / 252) ** 0.8
    return seg(t, s, s + 0.30)


def thread_teal(t, idx):
    """teal web: grows as in thread_grow; after the cut back to the table it is still complete, then retracts while the gold
    'your' threads grow (a teal thread of pin 0 disappears the moment its gold twin starts, so they never overlap)"""
    if t < T_BACK: return thread_grow(t, idx)
    i, j = PAIRS[idx]
    if i == YOU and t >= T_YOUR - 0.05: return 0.0
    return 1.0 - seg(t, T_YOUR - 0.45, T_YOUR + 0.40)


def pins_lit(t):
    """number of people counted 'one by one' while the voice says 'don't count people' (gold ring overlay)"""
    a = wt(2, "don't"); return int(clamp((t - a) / (T_PAIRSW - a)) * NP)


# ---------------- cameras: (location, target, lens)
def cam_table(t):
    """hook: high camera already orbiting + slowly descending; ending: a top view that turns slowly"""
    if t < T_CAL:
        u = t / T_CAL
        az = math.radians(-90 + 26 * u)                 # orbit around the table
        el = math.radians(lerp(64, 74, smooth(u)))       # rises towards a top view as the web forms
        dist = lerp(1.62, 1.50, smooth(u))
        tgt = (0.0, 0.035, 0.0)
        loc = (tgt[0] + dist * math.cos(el) * math.cos(az), tgt[1] + dist * math.cos(el) * math.sin(az), dist * math.sin(el))
        return loc, tgt, 22.0
    u = (t - T_BACK) / (DUR - T_BACK)
    az = math.radians(-90 + 8 + 18 * u); el = math.radians(lerp(76, 70, smooth(u))); dist = lerp(1.48, 1.60, smooth(u))
    tgt = (0.0, 0.06, 0.0)
    loc = (tgt[0] + dist * math.cos(el) * math.cos(az), tgt[1] + dist * math.cos(el) * math.sin(az), dist * math.sin(el))
    return loc, tgt, 22.0


T_MACRO0 = LAND[MATCH_B] - 0.55; T_MACRO1 = T_507 + 1.55


def cam_cal(t):
    """calendar: wide, slow drift; push-in to the 15 Apr cell as the 23rd marble lands; pull back for 30 and 50 people"""
    m, d = DATES[MATCH_A]; mx, my = cell_xy(m, d)
    wide_t = (CX + 0.035, CY - 0.005, 0.0); u = (t - T_CAL) / (T_MACRO0 - T_CAL)
    az = math.radians(-90 + lerp(-6, 4, smooth(u))); el = math.radians(lerp(58, 62, smooth(u))); dist = lerp(0.86, 0.80, smooth(u))
    k_in = seg(t, T_MACRO0, T_MACRO0 + 0.75) * (1 - seg(t, T_MACRO1, T_MACRO1 + 0.9))
    tgt = tuple(lerp(a, b, k_in) for a, b in zip(wide_t, (mx, my, 0.02)))
    dist = lerp(dist, 0.36, k_in); el = lerp(el, math.radians(52), k_in)
    hold = clamp((t - T_MACRO0) / (T_MACRO1 + 0.9 - T_MACRO0))           # slow macro drift (no frozen hold): orbit 9 deg, push 0.36 -> 0.31 m
    az += math.radians(9.0 * smooth(hold)) * k_in; dist -= 0.05 * smooth(hold) * k_in
    if t > T_MACRO1: az += math.radians(3 * seg(t, T_MACRO1, DUR))
    loc = (tgt[0] + dist * math.cos(el) * math.cos(az), tgt[1] + dist * math.cos(el) * math.sin(az), tgt[2] + dist * math.sin(el))
    return loc, tgt, 30.0


def camera(t):
    return cam_cal(t) if T_CAL <= t < T_BACK else cam_table(t)


def is_cal(t): return T_CAL <= t < T_BACK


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
    print("cal", round(T_CAL, 2), "back", round(T_BACK, 2), "land23", round(LAND[22], 2), "land30", round(LAND[29], 2), "land50", round(LAND[49], 2))
    print("gauge at 23/30/50:", round(gauge(LAND[22] + 0.3), 4), round(gauge(LAND[29] + 0.3), 4), round(gauge(LAND[49] + 0.3), 4))
    print("min landing gap 1..23:", round(min(LAND[k + 1] - LAND[k] for k in range(22)), 3), "T_FALL", round(T_FALL, 3))
    # no other marble shares a cell except the match
    cells = [DATES[k] for k in range(NB)]; print("repeated cells:", [c for c in set(cells) if cells.count(c) > 1])
