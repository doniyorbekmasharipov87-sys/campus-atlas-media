"""Timeline of TT-004 'Ohjaamo: yoshlar uchun bepul maslahat' (TikTok, Uzbek): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json, uz-UZ-MadinaNeural +0 %) + fixed gaps.

World: metres, z up, table top at z = 0. A long birch table (x -1.2 .. 1.2, y -0.45 .. 0.45) in a bright guidance lounge
(winter daylight window behind, wall y = 0.62). Stations along the table, the camera travels from left to right:
 S0 x -0.95  paper forms swirl down onto a pile (hook: 'where do I start?')
 S1 x -0.60  three plinths A (desk calendar = appointment) / B (coin stack = money) / C (empty) + a model doorway 'OHJAAMO'
 S2 x -0.25  age ruler 0..35 with the 15-29 band, number blocks, a pawn walking along
 S3 x  0.10  desk name plates (ISH / O'QISH / IJTIMOIY / QARZ), passport + residence card, speech bubbles FI SV EN
 S4 x  0.52  map tile: metro line, Itakeskus station, the Itis block (2nd floor lit), pin; city signs
 S5 x  0.92  desk clock 12 -> 16 + day tiles; S6 (0.95, -0.27) four steps with two pawns."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
NV = 16
GAP = 0.15
EST = [2.8, 2.9, 4.5, 2.6, 4.2, 3.2, 4.5, 4.4, 3.1, 4.6, 3.4, 2.7, 3.8, 4.7, 2.0, 1.7]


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
# lines: 0 hook | 1 puzzle | 2 options | 3 answer C, Ohjaamo | 4 age 15-29 | 5 free, no appointment, walk in
#        6 specialists | 7 residence permit advice | 8 languages | 9 Itis, Itakeskus | 10 hours | 11 other cities
#        12 not a guarantee, first step not alone | 13 question/share | 14 thanks | 15 like/follow
SHOT_START = [0.0, TL[1], TL[3], TL[4], TL[5], TL[6], TL[7], TL[8], TL[9], TL[10], TL[11], TL[12], TL[13]]
HARD = SHOT_START[1:]


def shot(t):
    k = 0
    for i, s in enumerate(SHOT_START):
        if t >= s: k = i
    return k


T_A, T_B, T_C = wt(2, "A", exact=True, default=0.17), wt(2, "B", exact=True, default=2.09), wt(2, "C", exact=True, default=3.6)
T_ANS = wt(3, "C.", exact=True, default=0.9); T_OHJ = wt(3, "Ohjaamo", default=1.43)
T_15 = wt(4, "besh", default=1.05); T_29 = wt(4, "to'qqiz", default=2.14)
T_BEPUL = wt(5, "Bepul", default=0.15); T_YOZ = wt(5, "yozilish", default=0.64); T_KIRIB = wt(5, "kirib", default=2.36)
T_P = [wt(6, "ish", exact=True, default=0.65), wt(6, "o'qish", default=0.97), wt(6, "ijtimoiy", default=1.45), wt(6, "qarz", default=2.15)]
T_RUX = wt(7, "yashash", default=0.96); T_IMM = wt(7, "immigratsiya", default=1.99)
T_L = [wt(8, "Fin", default=0.15), wt(8, "shved", default=0.5), wt(8, "ingliz", default=1.16)]
T_ITA = wt(9, "Itäkeskus", default=0.9); T_ITIS = wt(9, "Itis", exact=True, default=2.52); T_QAV = wt(9, "ikkinchi", default=3.77)
T_DU = wt(10, "Dushanbadan", default=0.16); T_JU = wt(10, "jumagacha", default=0.79); T_12 = wt(10, "ikkidan", default=2.08); T_4 = wt(10, "to'rtgacha", default=2.51)
T_CITY = [wt(11, "Vantaa", default=0.17), wt(11, "Tampere", default=0.7), wt(11, "Turkuda", default=1.29)]
T_KAF = wt(12, "kafolati", default=0.53); T_LEKIN = wt(12, "lekin", default=1.56); T_QADAM = wt(12, "qadamni", default=2.27)
T_Q = TL[13]; T_IZOH = wt(13, "Izohda", default=2.61); T_THANK = TL[14]; T_LIKE = TL[15]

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


def cramp(t, a, b, e=0.6, k=0.4):
    """camera ramp: same constant-speed middle as ramp(), but the ends keep k x that speed (the camera never stops at a cut);
    position runs slightly past 0 / 1 at the cut (linear extrapolation of the shot's move)"""
    T = b - a; e = min(e, T / 2.01); v = 1.0 / (T - e); x = t - a
    if x < e: return -k * v * e / 2 + k * v * x + (1 - k) * v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 + k * v * e / 2 - k * v * y - (1 - k) * v * y * y / (2 * e)
    return v * (x - e / 2)


def pop(t, t0, d=0.45):
    """0 -> 1 with a small overshoot (spring settle), used for objects rising onto the table"""
    u = (t - t0) / d
    if u <= 0: return 0.0
    if u >= 1.6: return 1.0
    if u < 1: e = smooth(u); return e * (1 + 0.12 * math.sin(math.pi * e))
    return 1.0 + 0.03 * math.sin(math.pi * (u - 1) / 0.6) * (1.6 - u) / 0.6


def bounce_drop(t, t0, h=0.25, d=0.42):
    """height of a dropped object: falls h in d seconds, two small bounces, then rests (returns z offset >= 0, or None before)"""
    if t < t0: return None
    x = t - t0
    if x < d: return h * (1 - (x / d) ** 2)
    x -= d; b1 = 0.16
    if x < b1: return 0.10 * h * math.sin(math.pi * x / b1)
    x -= b1; b2 = 0.09
    if x < b2: return 0.025 * h * math.sin(math.pi * x / b2)
    return 0.0


# ---------------- stations
S0 = (-0.95, -0.02); S1X = -0.60; S2X = -0.25; S3X = 0.10; S4 = (0.52, -0.02); CLOCK = (0.93, 0.16); STAIRS = (0.95, -0.25)
PLINTH = [(S1X - 0.09, -0.12), (S1X, -0.12), (S1X + 0.09, -0.12)]
DOOR = (S1X + 0.09, 0.06)              # model doorway rises behind plinth C
RULER_Y = -0.20; RULER_X0, RULER_X1 = S2X - 0.17, S2X + 0.17   # 0 .. 35 years
COIN = (S2X + 0.02, 0.10)
PLATES = [(S3X - 0.165 + 0.11 * k, -0.02) for k in range(4)]
PASS = (S3X + 0.02, -0.27)
BUBBLES = [(S3X - 0.10 + 0.10 * k, 0.20) for k in range(3)]
MAPW, MAPL = 0.34, 0.26
ITIS = (S4[0] + 0.07, S4[1] + 0.03)
CITIES = [(S4[0] - 0.13 + 0.13 * k, S4[1] + 0.20) for k in range(3)]


def age_x(a): return RULER_X0 + (RULER_X1 - RULER_X0) * a / 35.0


# ---------------- hook: paper forms swirl down onto a pile (frame 0 already moving)
NP = 14
_r = np.random.default_rng(4)
P_LAND = np.sort(_r.uniform(-0.6, 2.8, NP))
P_JIT = _r.uniform(-1, 1, (NP, 3)) * [0.03, 0.04, 0.7]
P_PH = _r.uniform(0, 2 * np.pi, NP)
P_SP = _r.uniform(-1, 1, (NP, 3))
PW, PL, PT = 0.084, 0.118, 0.0006


def paper_pose(i, t):
    """(x, y, z, roll, pitch, yaw): spiral descent of 1.6 s ending on the pile at P_LAND[i]; later swept aside"""
    j = P_JIT[i]; rest = (S0[0] + j[0], S0[1] + j[1], i * PT * 1.8 + PT / 2, j[2])
    td = P_LAND[i]; T = 1.6
    if t < td:
        u = max(0.0, (td - t) / T)          # 1 .. 0 (u = remaining fraction)
        u = min(u, 1.35)
        ang = P_PH[i] + 5.0 * u; r = 0.10 * u ** 0.8
        sp = P_SP[i]
        return (rest[0] + r * math.cos(ang), rest[1] + r * math.sin(ang) * 0.8, rest[2] + 0.24 * u ** 1.3,
                sp[0] * 1.3 * u, sp[1] * 1.0 * u, rest[3] + sp[2] * 3.0 * u)
    return (rest[0], rest[1], rest[2], 0.0, 0.0, rest[3])


# ---------------- puzzle / answer
def plinth_state(k, t):
    """(rise 0..1, sink 0..1, glow) for plinth A/B/C"""
    tt = TL[1] + 0.25 + 0.4 * k                      # all three are on the table while the question is asked
    rise = pop(t, tt, 0.4)
    tw = (T_A, T_B, T_C)[k] - 0.1                    # each hops when its option is read (rise > 1 = lifted)
    if t > tw: rise = max(rise, 1.0) + 0.6 * math.sin(math.pi * min(1.0, (t - tw) / 0.35))
    sink = 0.0
    if k < 2: sink = smooth((t - (T_ANS - 0.05 + 0.12 * k)) / 0.6)    # A, B lift off and fly away backwards
    else: sink = smooth((t - (TL[4] - 0.3)) / 0.6)
    glow = 0.0
    if k == 2: glow = smooth((t - (T_ANS - 0.1)) / 0.3)
    return rise, sink, glow


def door_state(t):
    """(rise 0..1, swing angle rad): rises on 'Ohjaamo' (line 3), swings open on 'kirib' (line 5)"""
    rise = pop(t, T_OHJ - 0.35, 0.6)
    ang = math.radians(78) * smooth((t - (T_KIRIB - 0.35)) / 0.9)
    return rise, ang


# ---------------- age ruler
def age_state(t):
    """(ruler rise, block15, block29, band 0..1, pawn age)"""
    r = pop(t, TL[4] - 0.1, 0.5)
    b15 = pop(t, T_15 - 0.1, 0.4); b29 = pop(t, T_29 - 0.1, 0.4)
    band = smooth((t - (T_29 + 0.05)) / 0.5)
    a = 15 + 14 * ramp(t, T_15 + 0.2, TL[5] + 0.2, 0.4)
    return r, b15, b29, band, a


def coin_state(t):
    """big '0 EUR' coin token: spins up on 'Bepul' (flip around x), lands flat"""
    t0 = T_BEPUL - 0.25
    if t < t0: return None
    x = t - t0
    z = 0.30 * (1 - x / 0.75) ** 2 if x < 0.75 else 0.0     # falls in from above the frame, spinning
    flip = 2 * math.pi * 2 * smooth(min(1.0, x / 0.75))
    return z, flip


# ---------------- specialists, passport, bubbles
def plate_rise(k, t): return pop(t, min(T_P[k] - 0.12, TL[6] + 0.05 + 0.3 * k), 0.38)


def passport_state(t):
    """(slide-in 0..1, cover open angle, card lift 0..1)"""
    s = smooth((t - (TL[7] - 0.05)) / 0.6)
    cov = math.radians(168) * smooth((t - (T_RUX - 0.35)) / 0.7)
    card = smooth((t - (T_IMM - 0.25)) / 0.6)
    return s, cov, card


def bubble_rise(k, t): return pop(t, T_L[k] - 0.12, 0.42)


# ---------------- map
def pin_z(t): return bounce_drop(t, T_ITIS - 0.5, 0.40, 0.45)


def floor_glow(t): return smooth((t - (T_QAV - 0.15)) / 0.35)


def metro_train_x(t):
    """little orange train model gliding along the metro line on the map (0..1 along the line)"""
    return (0.12 + 0.07 * (t - TL[9])) % 1.0


def city_rise(k, t): return pop(t, T_CITY[k] - 0.12, 0.42)


# ---------------- clock
def clock_hours(t):
    """displayed time (hours) on the desk clock: 11:40 drifting, then sweeps 12 -> 16 on 'o'n ikkidan to'rtgacha'"""
    if t < T_12 - 0.3: return 11.0 + 50 / 60 + (t - TL[10] + 2.0) / 60.0
    return 12.0 + 4.0 * ramp(t, T_12 - 0.3, T_4 + 0.6, 0.25)


def day_on(k, t):
    """day tiles DU SE CH PA JU (k 0..4) light up in sequence from 'Dushanbadan' to 'jumagacha'; SH YA stay grey"""
    if k > 4: return 0.0
    t0 = T_DU + (T_JU + 0.3 - T_DU) * k / 4.0
    return smooth((t - t0) / 0.25)


# ---------------- stairs + pawns
def pawn_pos(k, t):
    """two pawns on the floor before the steps; on 'qadamni' they hop onto step 1 together (k 1 a little later)"""
    sx, sy = STAIRS
    base = (sx - 0.09 + 0.0 * k, sy - 0.012 + 0.03 * k, 0.0)
    t0 = T_QADAM - 0.2 + 0.18 * k; u = smooth((t - t0) / 0.5)
    hop = 0.05 * math.sin(math.pi * u)
    step1 = (sx - 0.035, sy - 0.012 + 0.03 * k, 0.022)
    return (lerp(base[0], step1[0], u), lerp(base[1], step1[1], u), lerp(base[2], step1[2], u) + hop)


# ---------------- cameras: (loc, target, lens) per shot, interpolated (the camera never holds)
def cam(t):
    s = shot(t); a = SHOT_START[s]; b = SHOT_START[s + 1] if s + 1 < len(SHOT_START) else DUR; u = cramp(t, a, b, 0.6)
    x0, y0 = S0
    if s == 0:   # hook: low and close at the paper pile, forms swirling down, window behind
        return lerp3((x0 + 0.15, -0.31, 0.16), (x0 + 0.10, -0.27, 0.14), u), lerp3((x0 - 0.01, y0, 0.08), (x0, y0, 0.05), u), 30.0
    if s == 1:   # puzzle: plinths A B C rise one after another, slow truck right
        return lerp3((S1X - 0.16, -0.50, 0.17), (S1X - 0.08, -0.48, 0.15), u), lerp3((S1X - 0.01, -0.08, 0.06), (S1X + 0.02, -0.08, 0.055), u), 30.0
    if s == 2:   # answer: A, B sink, C glows, the doorway model rises; crane up
        return lerp3((S1X + 0.02, -0.52, 0.16), (S1X + 0.07, -0.46, 0.24), u), lerp3((S1X + 0.06, -0.02, 0.07), (S1X + 0.09, 0.0, 0.08), u), 30.0
    if s == 3:   # age ruler: low along the ruler following the pawn
        ax = age_x(15 + 14 * u)
        return lerp3((S2X - 0.12, -0.50, 0.15), (S2X - 0.02, -0.49, 0.14), u), (lerp(S2X - 0.07, ax + 0.02, u), RULER_Y + 0.03, 0.03), 32.0
    if s == 4:   # free + walk in: coin flips, then push in towards the opening door
        w_ = smooth((t - (T_KIRIB - 1.0)) / 1.1)
        A_ = (COIN[0] - 0.02 + 0.03 * u, COIN[1] - 0.26, 0.13); B_ = (DOOR[0] + 0.02, -0.30 + 0.05 * u, 0.17 - 0.02 * u); M_ = (-0.38, -0.55, 0.24)   # pull back between coin and door
        return lerp3(lerp3(A_, M_, w_), lerp3(M_, B_, w_), w_), lerp3((COIN[0], COIN[1], 0.035), (DOOR[0], DOOR[1], 0.09), w_), 32.0
    if s == 5:   # specialists: truck along the name plates
        return lerp3((S3X - 0.16, -0.30, 0.12), (S3X - 0.06, -0.31, 0.11), u), lerp3((S3X - 0.10, -0.02, 0.025), (S3X + 0.05, -0.02, 0.025), u), 30.0
    if s == 6:   # passport opens, residence card slides out: top-down-ish macro
        return lerp3((PASS[0] - 0.09, PASS[1] - 0.24, 0.26), (PASS[0] - 0.04, PASS[1] - 0.20, 0.24), u), lerp3((PASS[0], PASS[1] + 0.01, 0.0), (PASS[0] + 0.01, PASS[1] + 0.015, 0.0), u), 28.0
    if s == 7:   # speech bubbles rise behind the plates
        return lerp3((S3X - 0.12, -0.26, 0.17), (S3X - 0.04, -0.24, 0.16), u), lerp3((S3X - 0.02, BUBBLES[0][1], 0.08), (S3X + 0.02, BUBBLES[0][1], 0.08), u), 30.0
    if s == 8:   # map: crane down onto Itakeskus, the pin drops, 2nd floor lights
        return lerp3((S4[0] - 0.08, S4[1] - 0.40, 0.36), (ITIS[0] - 0.03, ITIS[1] - 0.25, 0.20), u), lerp3((S4[0], S4[1], 0.0), (ITIS[0], ITIS[1], 0.02), u), 32.0
    if s == 9:   # desk clock + day tiles
        cx, cy = CLOCK
        return lerp3((cx - 0.14, cy - 0.40, 0.14), (cx - 0.07, cy - 0.36, 0.13), u), lerp3((cx - 0.01, cy - 0.04, 0.07), (cx + 0.01, cy - 0.04, 0.065), u), 32.0
    if s == 10:  # city signs behind the map
        return lerp3((S4[0] - 0.08, S4[1] - 0.34, 0.20), (S4[0] + 0.0, S4[1] - 0.33, 0.18), u), lerp3((S4[0] - 0.02, CITIES[0][1], 0.045), (S4[0] + 0.02, CITIES[0][1], 0.045), u), 30.0
    if s == 11:  # steps + pawns, low and close
        sx, sy = STAIRS
        return lerp3((sx - 0.24, sy - 0.26, 0.11), (sx - 0.18, sy - 0.25, 0.10), u), lerp3((sx - 0.04, sy + 0.01, 0.035), (sx - 0.02, sy + 0.01, 0.035), u), 32.0
    # finale: slow orbit around the whole table, window and snow behind
    return (lerp(-0.42, 0.42, u), -0.70, 0.42 + 0.03 * u), (lerp(-0.36, 0.36, u), 0.02, 0.0), 30.0   # slow dolly along the whole table
