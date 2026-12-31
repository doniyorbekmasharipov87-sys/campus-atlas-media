"""Timeline of TT-002 'HSL chiptasi yo'lda tugasa nima bo'ladi?' (TikTok, Uzbek): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json, uz-UZ-MadinaNeural +0 %) + fixed gaps.

World: metres, z up. A generic snowy city street at blue hour running along x. Two tram tracks: track A (y = -1.5, trams run +x)
and track B (y = +1.5, -x). Island tram stop (platform y -5.0 .. -2.6, top z = 0.25) with a glass shelter at x -3 .. 3.
Car lanes y = +/-6. Sidewalks |y| 9.5 .. 13, facades from |y| = 13. A generic metro entrance pavilion at x = 46, y = 11.5.
Story clock = the ticket's age in minutes (AB ticket, valid 80 min): shown on the phone screen in 3D."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
NV = 15
GAP = 0.18
EST = [2.8, 3.7, 4.6, 3.9, 1.0, 4.3, 3.7, 4.8, 4.4, 5.3, 2.4, 7.0, 5.0, 2.0, 1.7]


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
        tx = w["text"].lower().strip('.,!?:;—')
        if (tx == word.lower()) if exact else tx.startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    if default is not None: return VOICE[sec] + default
    raise KeyError(word)


TL = [VOICE[k] - 0.08 for k in range(NV)]          # line starts (cuts happen only here)
# lines: 0 hook | 1 puzzle AB 80 | 2 boarded at 75 | 3 options | 4 answer B | 5 rule | 6 ride on | 7 transfer | 8 metro/train
#        9 82nd minute | 10 buy new | 11 zones | 12 follow-up | 13 thanks | 14 like/follow
# shots: 0 hook: phone in the shelter, tram approaching (v0) | 1 phone macro (v1) | 2 tram stopped, doors, boarding (v2-v3)
#        3 tracking the tram, ticket runs out on board (v4-v6) | 4 junction from above: bus + tram transfer (v7)
#        5 metro entrance push-in (v8) | 6 phone macro: expired, next tram arriving (v9-v10) | 7 crane up, zones (v11)
#        8 finale orbit at the stop (v12-v14)
SHOT_START = [0.0, TL[1], TL[2], TL[4], TL[7], TL[8], TL[9], TL[11], TL[12]]
HARD = SHOT_START[1:]


def shot(t):
    k = 0
    for i, s in enumerate(SHOT_START):
        if t >= s: k = i
    return k


T_80 = wt(1, "sakson", default=2.1); T_75 = wt(2, "yetmish", default=0.4); T_TUG = wt(2, "tugadi", default=4.1)
T_A, T_B, T_C = wt(3, "A", exact=True, default=0.16), wt(3, "B", exact=True, default=0.97), wt(3, "C", exact=True, default=2.23)
T_ANS = wt(4, "B.", exact=True, default=0.9); T_OXIRGI = wt(5, "oxirgi", default=1.4); T_BAS = wt(5, "bas", default=3.9)
T_MANZIL = wt(6, "manzilgacha", default=2.0); T_AVT = wt(7, "avtobusdan", default=1.7); T_TRAM = wt(7, "tramvayga", default=2.4)
T_METROGA = wt(7, "metroga", default=3.3); T_TOLOV = wt(8, "to'lov", default=1.8)
T_82 = wt(9, "sakson", default=1.5); T_TUGAGAN = wt(9, "tugagan", default=4.8); T_YANGI = wt(10, "yangi", default=1.4)
T_ZAB = wt(11, "sakson", default=2.2); T_ZAC = wt(11, "to'qson", default=3.7); T_ZAD = wt(11, "bir", exact=True, default=5.0)
T_Q = TL[12]; T_IZOH = wt(12, "Izohda", default=2.8); T_THANK = TL[13]; T_LIKE = TL[14]

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def lerp3(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def ramp(t, a, b, e=0.25):
    """0..1 over [a, b], constant speed in the middle, smooth ends (never holds: the camera drifts through the whole shot)"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    T = b - a; e = min(e, T / 2.01); v = 1.0 / (T - e); x = t - a
    if x < e: return v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 - v * y * y / (2 * e)
    return v * (x - e / 2)


# ---------------- geometry
YA, YB = -1.5, 1.5
PLAT = (-5.0, -2.6, 0.25)            # y0, y1, top z
SHELTER = (-3.0, 3.0)
PHONE = (1.6, -4.45, 0.25 + 0.46)    # phone on the shelter bench (bench seat top z = 0.71)
TRAM_CAR, TRAM_N = 10.5, 3
TRAM_L = TRAM_CAR * TRAM_N
STOP_X = 14.0                        # tram front x when stopped at the platform (platform x -16 .. 16)
METRO = (46.0, 11.5)

# ---------------- ticket age (minutes since purchase) shown on the phone; AB ticket valid 80 min
VALID = 80.0


def ticket_min(t):
    s = shot(t)
    if s == 0: return 73.6 + (t - 0.0) / 60 * 12              # hook: 6 min 24 s left, ticking a little fast
    if s == 1: return 74.0 + (t - TL[1]) / 60 * 12
    if s == 2: return 74.75 + 0.25 * smooth((t - TL[2]) / (TL[4] - TL[2]))    # 75:00 when the doors close
    if s == 3:                                                   # time-lapse on board: 75 -> 80 (expires) -> 83
        return 75.0 + 8.0 * smooth((t - TL[4]) / (TL[7] - TL[4] - 0.3))
    if s in (4, 5): return 83.0 + (t - TL[7]) / 60 * 10
    if s == 6: return 81.4 + 0.6 * smooth((t - TL[9]) / (T_82 + 0.4 - TL[9])) + max(0.0, t - T_82 - 0.4) / 60 * 6
    return 85.0


T_EXPIRE = None
for _k in range(4000):   # moment the ticket runs out on board (shot 3)
    _t = TL[4] + _k * (TL[7] - TL[4]) / 4000
    if ticket_min(_t) >= VALID: T_EXPIRE = _t; break

# ---------------- tram on track A (+x): arrives braking 1.1 m/s^2, stops with its front at STOP_X, doors, leaves 1.0 m/s^2
V_IN = 9.0
A_BR = 1.1
T_STOP = TL[2] - 0.35                # standstill just after the cut into shot 2
T_BR0 = T_STOP - V_IN / A_BR
X_BR0 = STOP_X - V_IN ** 2 / (2 * A_BR)
T_DOOR_O, T_DOOR_C = TL[2] + 0.5, TL[3] + 2.4
T_LEAVE = TL[4] + 0.15
A_GO = 1.0
V_MAX = 11.0


def tram_front(t):
    if t < T_BR0: return X_BR0 - V_IN * (T_BR0 - t)
    if t < T_STOP: u = t - T_BR0; return X_BR0 + V_IN * u - 0.5 * A_BR * u * u
    if t < T_LEAVE: return STOP_X
    u = t - T_LEAVE; ta = V_MAX / A_GO
    if u < ta: return STOP_X + 0.5 * A_GO * u * u
    return STOP_X + 0.5 * A_GO * ta * ta + V_MAX * (u - ta)


def tram_speed(t):
    if t < T_BR0: return V_IN
    if t < T_STOP: return V_IN - A_BR * (t - T_BR0)
    if t < T_LEAVE: return 0.0
    return min(V_MAX, A_GO * (t - T_LEAVE))


def door_open(t):
    return smooth((t - T_DOOR_O) / 1.0) * (1 - smooth((t - T_DOOR_C) / 1.0))


# second tram (track A) for the 82nd-minute shot: arrives braking, stops at STOP_X near the end of v9
T2_STOP = TL[10] + 1.2
T2_BR0 = T2_STOP - V_IN / A_BR
X2_BR0 = STOP_X - V_IN ** 2 / (2 * A_BR)


def tram2_front(t):
    if t < T2_BR0: return X2_BR0 - V_IN * (T2_BR0 - t)
    if t < T2_STOP: u = t - T2_BR0; return X2_BR0 + V_IN * u - 0.5 * A_BR * u * u
    return STOP_X


def tram2_speed(t):
    if t < T2_BR0: return V_IN
    if t < T2_STOP: return V_IN - A_BR * (t - T2_BR0)
    return 0.0


# oncoming tram on track B (-x) passing in shots 3-4 and in the finale
def tramb_front(t):
    if t < TL[8]: return -10.0 - 10.0 * (t - (TL[7] + 2.5))
    return 210.0 - 10.0 * (t - TL[12])


# bus on the far car lane (y = +6, runs -x): arrives at the bus stop x = 30 in shot 4 (transfer), then idles
BUS_STOP_X = -20.0
B_STOP = TL[7] + 2.6
B_V = 8.0; B_A = 1.3


def bus_front(t):
    tb0 = B_STOP - B_V / B_A; xb0 = BUS_STOP_X + B_V ** 2 / (2 * B_A)
    if t < tb0: return xb0 + B_V * (tb0 - t)
    if t < B_STOP: u = t - tb0; return xb0 - B_V * u + 0.5 * B_A * u * u
    if t < TL[9]: return BUS_STOP_X
    u = t - TL[9]; return BUS_STOP_X - 0.5 * 1.0 * u * u


def bus_speed(t):
    tb0 = B_STOP - B_V / B_A
    if t < tb0: return B_V
    if t < B_STOP: return B_V - B_A * (t - tb0)
    if t < TL[9]: return 0.0
    return 1.0 * (t - TL[9])


# ---------------- cameras: (loc, target, lens) per shot, interpolated
def cam(t):
    s = shot(t); a = SHOT_START[s]; b = SHOT_START[s + 1] if s + 1 < len(SHOT_START) else DUR; u = ramp(t, a, b, 0.6)
    px, py, pz = PHONE
    if s == 0:   # low in the shelter behind the phone (screen sharp), the tram approaching in the street behind
        return lerp3((px + 0.44, py - 0.30, pz + 0.13), (px + 0.36, py - 0.25, pz + 0.11), u), lerp3((px - 0.58, py + 0.30, pz + 0.24), (px - 0.66, py + 0.26, pz + 0.22), u), 30.0
    if s == 1:   # macro push-in onto the screen
        return lerp3((px + 0.20, py - 0.17, pz + 0.17), (px + 0.11, py - 0.10, pz + 0.13), u), lerp3((px, py + 0.015, pz + 0.07), (px, py + 0.015, pz + 0.075), u), 40.0
    if s == 2:   # platform, wide side view of the stopped tram, doors open, slow dolly along the platform
        return lerp3((-15.5, -3.25, 1.65), (-12.5, -3.15, 1.75), u), lerp3((2.0, -1.7, 1.45), (5.0, -1.7, 1.5), u), 22.0
    if s == 3:   # tracking alongside the leaving tram (car lane), then letting it pull away
        xf = tram_front(t); return (xf - TRAM_L - 9.0 - 10.0 * u * u, -6.4 + 0.4 * u, 2.3 + 0.6 * u), (xf - 8.0, -1.0, 3.4 + 0.4 * u), 24.0
    if s == 4:   # high over the junction: bus arriving at its stop, a tram on track B passing
        return lerp3((-36.0, -11.5, 15.0), (-31.0, -11.0, 13.5), u), lerp3((-12.0, 2.5, 0.0), (-10.0, 2.0, 0.3), u), 24.0
    if s == 5:   # push-in towards the metro entrance pavilion
        mx, my = METRO; return lerp3((mx - 15.0, my - 11.0, 2.4), (mx - 8.5, my - 6.5, 2.2), u), lerp3((mx, my, 2.0), (mx, my + 0.5, 2.0), u), 26.0
    if s == 6:   # phone again (expired), the next tram arriving behind in soft focus; slow arc
        return lerp3((px + 0.34, py - 0.27, pz + 0.15), (px + 0.26, py - 0.22, pz + 0.13), u), lerp3((px - 0.66, py + 0.30, pz + 0.20), (px - 0.70, py + 0.36, pz + 0.22), u), 30.0
    if s == 7:   # crane up over the stop: the whole street, trams, bus, metro entrance
        return lerp3((-14.0, -11.0, 5.0), (-22.0, -11.8, 21.0), u), lerp3((8.0, 0.0, 1.0), (22.0, 3.0, 0.0), u), 22.0
    # finale: low orbit around the shelter, tram 2 leaving, snowfall
    a0 = math.radians(-120 + 40 * u); r = 9.0
    return (r * math.cos(a0), -3.8 + r * math.sin(a0) * 0.9, 1.5 + 0.6 * u), (0.0, -3.4, 1.4), 24.0


# tram 2 leaves in the finale
T2_LEAVE = TL[12] + 0.8


def tram2_front_all(t):
    if t < T2_LEAVE: return tram2_front(t)
    u = t - T2_LEAVE; return STOP_X + 0.5 * A_GO * u * u
