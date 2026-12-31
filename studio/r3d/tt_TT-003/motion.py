"""Timeline of TT-003 'Finlyandiyada ish qidirishda 3 ta filtr' (TikTok, Uzbek): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json, uz-UZ-MadinaNeural +0 %) + fixed gaps.

World: metres, z up, desk top at z = 0. A wooden desk (x -0.95 .. 0.95, y -0.45 .. 0.45) in a flat at a winter window
(wall y = 0.62). 22 paper job-ad cards (generic, no employers) rain onto a pile at the left, then pass three wooden
'filter gates' in a row (JOYLASHUV / KASB / TIL). Rejected cards drop behind each gate; the matches land in a tray at the
right. One good card (Helsinki, cleaning, language field EMPTY) is rejected by the language gate and rescued later.
A phone on a stand (generic search UI, not the real site) mirrors the steps; wooden letter tiles show 'SIIVO*'."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
NV = 16
GAP = 0.15
EST = [3.5, 2.7, 6.6, 1.0, 3.2, 2.9, 3.0, 2.8, 2.5, 2.8, 5.7, 6.5, 4.1, 4.9, 2.0, 1.7]


def _words(i):
    try: return json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return None


WJ = [_words(i) for i in range(NV)]
VLEN = [(w[-1]["end"] + 0.06) if w else e for w, e in zip(WJ, EST)]
VOICE = [0.10]
for i in range(NV - 1): VOICE.append(VOICE[-1] + VLEN[i] + GAP)
DUR = round(VOICE[-1] + VLEN[-1] + 0.5, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, default=None, exact=False):
    k = 0
    for w in (WJ[sec] or []):
        tx = w["text"].lower().strip('.,!?:;—"')
        if (tx == word.lower()) if exact else tx.startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    if default is not None: return VOICE[sec] + default
    raise KeyError(word)


TL = [VOICE[k] - 0.08 for k in range(NV)]
# lines: 0 hook | 1 puzzle | 2 options | 3 answer C | 4 official site | 5 filter 1 place | 6 filter 2 occupation
#        7 filter 3 language | 8 list shorter | 9 some ads leave it empty | 10 hides good ad, search both ways
#        11 asterisk tip | 12 job alert, no login | 13 question/share | 14 thanks | 15 like/follow
SHOT_START = [0.0, TL[1], TL[4], TL[5], TL[6], TL[7], TL[8], TL[9], TL[10], TL[11], TL[12], TL[13]]
HARD = SHOT_START[1:]


def shot(t):
    k = 0
    for i, s in enumerate(SHOT_START):
        if t >= s: k = i
    return k


T_A, T_B, T_C = wt(2, "A", exact=True, default=0.16), wt(2, "B", exact=True, default=2.77), wt(2, "C", exact=True, default=5.62)
T_ANS = wt(3, "C.", exact=True, default=0.91)
T_SITE = wt(4, "Työmarkkinatori", default=0.6)
T_HEL = wt(5, "Helsinki", default=2.2); T_TOZ = wt(6, "tozalash", default=2.2); T_ING = wt(7, "ingliz", default=2.1)
T_BOSH = wt(9, "bo'sh", default=2.1); T_YASH = wt(10, "yashiradi", default=1.9); T_FSIZ = wt(10, "filtrsiz", default=4.5)
T_STAR = wt(11, "yulduzcha", default=0.84); T_SIIVO = wt(11, "Siivo", default=2.8); T_OJA = wt(11, "siivooja", default=3.95); T_US = wt(11, "siivous", default=4.9)
T_OGOH = wt(12, "ogohlantirishga", default=1.3); T_LOGIN = wt(12, "login", default=3.0)
T_Q = TL[13]; T_IZOH = wt(13, "Izohda", default=2.8); T_THANK = TL[14]; T_LIKE = TL[15]

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def lerp3(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def ramp(t, a, b, e=0.25):
    """0..1 over [a, b], constant speed in the middle, smooth ends (the camera drifts through the whole shot)"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    T = b - a; e = min(e, T / 2.01); v = 1.0 / (T - e); x = t - a
    if x < e: return v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 - v * y * y / (2 * e)
    return v * (x - e / 2)


# ---------------- geometry
CW, CL, CT = 0.074, 0.104, 0.0007          # card width (x), length (y), thickness
PILE = (-0.66, -0.10)
GATES = [-0.40, -0.10, 0.20]               # gate x (gate centre y = GY)
GY = -0.10
WAY = [PILE[0], -0.255, 0.05, 0.46]        # waypoint stacks: pile, after gate 1, after gate 2, result tray
REJ = [(g + 0.02, 0.17) for g in GATES]   # reject piles behind each gate
PHONE = (0.70, 0.20, 0.0)                  # phone stand on the desk (back right)
TILE_Y = -0.33                             # letter tiles row (front)

# ---------------- cards: (city, job, lang) — generic Finnish job titles, no employers
CITY = ["Helsinki", "Tampere", "Oulu", "Turku", "Espoo", "Jyväskylä"]
JOB = {"siiv": "Siivooja", "kokki": "Kokki", "rak": "Rakennustyöntekijä", "myyja": "Myyjä", "var": "Varastotyöntekijä", "hoit": "Lähihoitaja"}
_C = [("Helsinki", "siiv", "en"), ("Tampere", "kokki", "fi"), ("Helsinki", "rak", "fi"), ("Oulu", "siiv", "fi"), ("Helsinki", "siiv", "fi"),
      ("Turku", "var", "en"), ("Helsinki", "kokki", "en"), ("Espoo", "siiv", "en"), ("Helsinki", "siiv", None), ("Tampere", "myyja", "fi"),
      ("Helsinki", "var", "fi"), ("Jyväskylä", "hoit", "fi"), ("Helsinki", "siiv", "en"), ("Oulu", "rak", "en"), ("Helsinki", "myyja", "fi"),
      ("Turku", "siiv", "fi"), ("Helsinki", "hoit", "fi"), ("Tampere", "siiv", "en"), ("Helsinki", "siiv", "fi"), ("Espoo", "kokki", "fi"),
      ("Helsinki", "rak", "en"), ("Oulu", "var", "fi")]
CARDS = [dict(city=c, job=j, lang=l) for c, j, l in _C]
NC = len(CARDS)
BLANK = 8                                   # Helsinki cleaning ad with an EMPTY language field


def passes(i, k):
    c = CARDS[i]
    return (c["city"] == "Helsinki", c["job"] == "siiv", c["lang"] == "en")[k]


_r = np.random.default_rng(11)
DROP_T = np.sort(_r.uniform(-0.35, 2.6, NC))           # cascade landing order (frame 0 already moving)
DROP_JIT = _r.uniform(-1, 1, (NC, 3)) * [0.022, 0.03, 0.5]
FLY_SPIN = _r.uniform(-1, 1, (NC, 3))
LAND_ORDER = list(range(NC))                            # card i lands as the i-th card on the pile


def stage_times(k):
    """launch time of every card leaving stack k (k = 0 pile -> gate 1, 1 -> gate 2, 2 -> gate 3)"""
    line = 5 + k; a = TL[line] + 0.25; b = TL[line + 1] - 0.75
    members = [i for i in range(NC) if all(passes(i, q) for q in range(k))]
    members = members[::-1]                             # top of the stack first
    st = min(0.16, (b - a) / max(1, len(members)))
    return {i: a + n * st for n, i in enumerate(members)}


LAUNCH = [stage_times(k) for k in range(3)]
FLY = 0.62                                              # flight time between stacks
T_RESCUE = T_FSIZ - 0.3                                 # the blank card is lifted back into the tray


def _stack_pos(i, k):
    """resting place of card i in stack k (k 0 pile, 1/2 waypoints, 3 tray) with its height index"""
    if k == 0:
        n = LAND_ORDER.index(i); j = DROP_JIT[i]
        return (PILE[0] + j[0], PILE[1] + j[1], n * CT * 1.6 + CT / 2, j[2] * 0.6)
    order = sorted([q for q in LAUNCH[k - 1]], key=lambda q: LAUNCH[k - 1][q])
    order = [q for q in order if passes(q, k - 1)]
    n = order.index(i) if i in order else 0
    if k == 3 and i == BLANK: n = 2
    j = DROP_JIT[i]
    return (WAY[k] + j[0] * 0.35, GY + j[1] * 0.25, n * CT * 1.6 + CT / 2 + (0.012 if k == 3 else 0.0), j[2] * 0.25)


def _rej_pos(i, k):
    order = sorted([q for q in LAUNCH[k] if not passes(q, k)], key=lambda q: LAUNCH[k][q]); n = order.index(i)
    j = DROP_JIT[i]; x, y = REJ[k]
    if i == BLANK: return (x - 0.005, y - 0.045, len(order) * CT * 1.6 + CT / 2, 0.08)
    return (x + j[0] * 0.6, y + j[1] * 0.5, n * CT * 1.6 + CT / 2, 0.4 * j[2] + 0.5 * (k - 1))


def _arc(p0, p1, u, h, spin):
    e = smooth(u); x = lerp(p0[0], p1[0], e); y = lerp(p0[1], p1[1], e); z = lerp(p0[2], p1[2], e) + h * math.sin(math.pi * e)
    yaw = lerp(p0[3], p1[3], e) + spin[2] * 0.35 * math.sin(math.pi * e)
    roll = spin[0] * 0.25 * math.sin(math.pi * e); pitch = spin[1] * 0.25 * math.sin(math.pi * e)
    return (x, y, z, roll, pitch, yaw)


def card_pose(i, t):
    """(x, y, z, roll, pitch, yaw) of card i at time t"""
    # cascade: falls from above onto the pile, tumbling, 0.75 s fall
    p_pile = _stack_pos(i, 0); td = DROP_T[i]
    if t < td:
        u = max(0.0, 1 - (td - t) / 0.75); sp = FLY_SPIN[i]
        z = p_pile[2] + 0.42 * (1 - u) ** 1.6
        x = p_pile[0] - 0.10 * sp[0] * (1 - u); y = p_pile[1] - 0.12 * (1 - u)
        return (x, y, z, sp[0] * 1.2 * (1 - u), sp[1] * 1.0 * (1 - u), p_pile[3] + sp[2] * 2.0 * (1 - u))
    cur = p_pile
    for k in range(3):
        if i not in LAUNCH[k]: return (*cur[:3], 0.0, 0.0, cur[3])
        tl = LAUNCH[k][i]
        if passes(i, k): nxt = _stack_pos(i, k + 1)
        else: nxt = _rej_pos(i, k)
        if t < tl: return (*cur[:3], 0.0, 0.0, cur[3])
        if t < tl + FLY:
            return _arc(cur, nxt, (t - tl) / FLY, 0.11, FLY_SPIN[i])
        if not passes(i, k):
            if i == BLANK and t >= T_RESCUE:                # rescue: lifted into the tray
                tray = _stack_pos(i, 3)
                if t < T_RESCUE + 1.0: return _arc(nxt, tray, (t - T_RESCUE) / 1.0, 0.16, (0.3, -0.2, 0.6))
                return (*tray[:3], 0.0, 0.0, tray[3])
            return (*nxt[:3], 0.0, 0.0, nxt[3])
        cur = nxt
    return (*cur[:3], 0.0, 0.0, cur[3])


def gate_x_cross(i, k):
    """time card i crosses gate k's plane (None if it never flies there)"""
    if i not in LAUNCH[k]: return None
    return LAUNCH[k][i] + FLY * 0.45


def gate_lamp(k, t):
    """(colour key, strength): 'idle' until the puzzle, warm 'on' in the puzzle and before its own line, then a STEADY teal
    'ok' from its own filter line on (no per-card flashing: no strobe)"""
    if t < TL[1]: return "idle", 1.0
    if t < TL[5 + k]: return "on", 1.0 if t >= TL[4] else 1.6
    return "ok", 1.0 + 1.5 * max(0.0, 1 - (t - TL[5 + k]) / 0.6)


# letter tiles: S I I V O * + O J A / U S (slide in on the asterisk line)
TILES = ["S", "I", "I", "V", "O", "*"]
TILE_S = 0.044


def tile_pos(j, t):
    """tile j (0..5) of SIIVO* slides in from the front edge, staggered"""
    x = -0.17 + j * (TILE_S + 0.008); t0 = TL[11] - 0.4 + 0.07 * j
    if j == 5: t0 = T_SIIVO + 0.25
    u = smooth((t - t0) / 0.45)
    if u <= 0.0: return (x, TILE_Y, -5.0, 0.0)
    return (x, TILE_Y, 0.14 * (1 - u) ** 2, (1 - u) * 0.6)


def suffix_pos(word, t):
    """'OJA' (after T_OJA) then 'US' (after T_US) slide in over the star tile and replace it"""
    x0 = -0.17 + 5 * (TILE_S + 0.008)
    t0 = T_OJA - 0.15 if word == "OJA" else T_US - 0.15
    t1 = (T_US - 0.25) if word == "OJA" else 1e9
    u = smooth((t - t0) / 0.4) * (1 - smooth((t - t1) / 0.35))
    return x0, u


# envelope from the phone on the job-alert line
def env_pose(t):
    t0 = T_OGOH - 0.2; u = smooth((t - t0) / 1.2)
    px, py, _ = PHONE
    p = lerp3((px - 0.02, py - 0.03, 0.10), (px - 0.12, py - 0.14, 0.20), u)
    return p, u, (t - t0)


# ---------------- cameras: (loc, target, lens) per shot, interpolated (the camera never holds)
def cam(t):
    s = shot(t); a = SHOT_START[s]; b = SHOT_START[s + 1] if s + 1 < len(SHOT_START) else DUR; u = ramp(t, a, b, 0.6)
    px, py, _ = PHONE
    if s == 0:   # hook: low and close at the pile, cards raining down, phone + window behind
        return lerp3((-0.50, -0.44, 0.17), (-0.54, -0.38, 0.15), u), lerp3((-0.68, -0.08, 0.05), (-0.67, -0.08, 0.045), u), 30.0
    if s == 1:   # puzzle + answer: crane up and round to reveal the row of gates and the tray
        return lerp3((-0.98, -0.42, 0.26), (-0.82, -0.72, 0.44), u), lerp3((-0.20, -0.06, 0.07), (0.02, -0.06, 0.05), u), 30.0
    if s == 2:   # phone macro (official site = generic illustration)
        return lerp3((px - 0.17, py - 0.30, 0.15), (px - 0.11, py - 0.21, 0.13), u), lerp3((px - 0.005, py - 0.01, 0.08), (px - 0.005, py - 0.005, 0.083), u), 40.0
    if s in (3, 4, 5):   # tracking along the gates, each gate in turn
        g = GATES[s - 3]
        return lerp3((g - 0.33, -0.44, 0.18), (g - 0.22, -0.42, 0.16), u), lerp3((g - 0.04, GY, 0.08), (g + 0.03, GY, 0.075), u), 30.0
    if s == 6:   # list got shorter: high over the tray
        return lerp3((0.38, -0.40, 0.40), (0.44, -0.33, 0.36), u), lerp3((0.45, GY, 0.0), (0.46, GY, 0.0), u), 38.0
    if s == 7:   # macro on the rejected blank card behind gate 3
        x, y = REJ[2]
        return lerp3((x + 0.17, y - 0.17, 0.25), (x + 0.12, y - 0.15, 0.21), u), lerp3((x - 0.005, y - 0.045, 0.0), (x - 0.005, y - 0.042, 0.0), u), 42.0
    if s == 8:   # medium: the card is rescued into the tray, phone behind
        return lerp3((0.04, -0.62, 0.30), (0.12, -0.58, 0.27), u), lerp3((0.34, 0.0, 0.04), (0.42, 0.0, 0.04), u), 30.0
    if s == 9:   # letter tiles, low and close, sliding along
        return lerp3((-0.31, -0.60, 0.31), (-0.25, -0.63, 0.30), u), lerp3((-0.035, TILE_Y + 0.03, 0.0), (0.005, TILE_Y + 0.03, 0.0), u), 30.0
    if s == 10:  # phone + envelope (job alert); half linear so the camera already moves on the first frame (no hold)
        u = 0.5 * u + 0.5 * max(0.0, min(1.0, (t - a) / (b - a)))
        return lerp3((px - 0.33, py - 0.45, 0.21), (px - 0.22, py - 0.33, 0.18), u), lerp3((px - 0.03, py - 0.04, 0.10), (px - 0.05, py - 0.06, 0.11), u), 36.0
    # finale: slow orbit around the desk, window and snow behind
    a0 = math.radians(-120 + 28 * u); r = 1.15
    return (0.0 + r * math.cos(a0), -0.05 + r * math.sin(a0), 0.46 + 0.06 * u), (0.0, 0.02, 0.10), 26.0
