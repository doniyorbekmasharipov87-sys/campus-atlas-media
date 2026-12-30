"""Timeline of TT-001 'Helsinkida Yangi yil kechasi uyga qanday qaytasiz?' (TikTok, Uzbek): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json, uz-UZ-MadinaNeural +0 %) + fixed gaps.

World: metres, z up. Elevated island metro platform (generic, no brand): platform along x, platform top z = 1.05 above the
rail crown (z = 0). Track A centre y = -1.65 (platform edge y = 0), track B centre y = 9.65 (edge y = 8). Canopy over
x in [-48, 48]. Ground (streets) at z = -9. City skyline beyond. Fireworks far away (200-380 m) over the city.
Trains: generic 4-car metro (4 x 22 m) on track A; a generic commuter train on track B.
Story clock: shown on the station clock; shot 1 at midnight, the timetable shots at 01:21 -> 01:36."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
NV = 16
GAP = 0.25
EST = [3.1, 2.1, 3.5, 3.6, 5.2, 4.8, 4.2, 2.2, 3.2, 3.7, 3.8, 3.2, 3.3, 3.1, 2.0, 1.7]


def _words(i):
    try: return json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return None


WJ = [_words(i) for i in range(NV)]
VLEN = [(w[-1]["end"] + 0.06) if w else e for w, e in zip(WJ, EST)]
VOICE = [0.10]
for i in range(NV - 1): VOICE.append(VOICE[-1] + VLEN[i] + GAP)
DUR = round(VOICE[-1] + VLEN[-1] + 0.6, 2)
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
# shots: 0 hook platform (v0-v1) | 1 puzzle, looking down the track (v2-v3) | 2 train arrives, side (v4) | 3 board (v5-v6)
#        4 clock macro + train leaves (v7) | 5 crane up, commuter train + skyline (v8-v9) | 6 wide outside (v10-v11) | 7 finale (v12-v15)
SHOT_START = [0.0, TL[2], TL[4], TL[5], TL[7], TL[8], TL[10], TL[12]]
HARD = SHOT_START[1:]


def shot(t):
    k = 0
    for i, s in enumerate(SHOT_START):
        if t >= s: k = i
    return k


T_A, T_B, T_C = wt(3, "A", exact=True, default=0.15), wt(3, "B", exact=True, default=1.35), wt(3, "C", exact=True, default=2.39)
T_ANS = wt(4, "C.", exact=True, default=0.93); T_IKKI = wt(4, "ikki", default=3.74)
T_KIV = wt(5, "Kivenlahtiga", default=1.18); T_136 = wt(5, "bir-u", default=3.14)
T_MEL = wt(6, "Mellunmäkiga", default=0.16); T_VUO = wt(6, "Vuosaariga", default=2.34)
T_15 = wt(7, "o'n", default=0.82)
T_IP = wt(8, "I", exact=True, default=2.02); T_348 = wt(9, "uch-u", default=2.21)
T_JAN = wt(10, "Birinchi", default=0.16); T_YAK = wt(10, "yakshanba", default=2.06); T_HSL = wt(11, "HSL", default=1.96)
T_Q = TL[12]; T_IZOH = wt(13, "Izohda", default=0.17); T_THANK = TL[14]; T_LIKE = TL[15]

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def lerp3(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def ramp(t, a, b, e=0.25):
    """0..1 over [a, b], constant speed in the middle, smooth ends"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    T = b - a; e = min(e, T / 2.01); v = 1.0 / (T - e); x = t - a
    if x < e: return v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 - v * y * y / (2 * e)
    return v * (x - e / 2)


# ---------------- geometry
PLAT_Z = 1.05
YA, YB = -1.65, 9.65
CAN = (-48.0, 48.0)
CAR_L, NCAR = 22.0, 4
TRAIN_L = CAR_L * NCAR
STOP_X = 40.0              # metro front stops here (heading -x? no: train runs +x); front x when stopped

# ---------------- metro on track A: arrives from -x, brakes at 1.0 m/s^2, stops with its front at STOP_X, doors open,
# closes, leaves at 0.9 m/s^2 (typical metro values ~1 m/s^2)
V_IN = 16.0                # m/s at the start of braking (~58 km/h)
A_BR = 1.0
T_STOP = TL[4] + 3.4       # standstill moment (inside the 'answer' shot)
T_BR0 = T_STOP - V_IN / A_BR
X_BR0 = STOP_X - V_IN ** 2 / (2 * A_BR)
T_DOOR_O, T_DOOR_C = T_STOP + 0.9, TL[7] + 0.5
T_LEAVE = TL[7] + 1.6
A_GO = 0.9


def metro_front(t):
    """front x of the metro; before braking it cruises at V_IN"""
    if t < T_BR0: return X_BR0 - V_IN * (T_BR0 - t)
    if t < T_STOP: u = t - T_BR0; return X_BR0 + V_IN * u - 0.5 * A_BR * u * u
    if t < T_LEAVE: return STOP_X
    u = t - T_LEAVE; return STOP_X + 0.5 * A_GO * u * u


def metro_speed(t):
    if t < T_BR0: return V_IN
    if t < T_STOP: return V_IN - A_BR * (t - T_BR0)
    if t < T_LEAVE: return 0.0
    return A_GO * (t - T_LEAVE)


def door_open(t):
    """0 closed .. 1 open (leaf slides 0.65 m)"""
    return smooth((t - T_DOOR_O) / 1.2) * (1 - smooth((t - T_DOOR_C) / 1.2))


# commuter train on track B, passing in shot 5 (runs -x), 20 m/s
CT_L = 75.0
CT_V = 20.0
CT_T0 = TL[8] + 0.6


def commuter_front(t): return 180.0 - CT_V * (t - CT_T0)


# ---------------- story clock (hours as float on the station clock)
def clock_h(t):
    s = shot(t)
    if s == 0: return 0 + t / 3600                                # midnight: the salvo
    if s in (1, 2): return 0 + 25 / 60 + (t - TL[2]) / 3600
    if s == 3: return 1 + 21 / 60 + (t - TL[5]) / 3600
    if s == 4: return 1 + 21 / 60 + 15 / 60 * smooth((t - TL[7] - 0.2) / (TL[8] - TL[7] - 0.6))   # time-lapse 15 min
    return 1 + 36 / 60 + (t - TL[8]) / 3600 * 30                                                    # gentle time-lapse after


T_MIDNIGHT = 8.0 - 52 + 52   # placeholder, recomputed below
T_MIDNIGHT = 8.0


# ---------------- fireworks: (t_launch, x, y, z_burst, radius, colour hex, n)
FW_COL = ["#D8A34A", "#E8E8E3", "#328F83", "#B94B42", "#D8CFBF", "#6FA8C9"]
rng = np.random.default_rng(31)
FW = []
_t = -1.6
while _t < DUR + 0.5:
    sh = None
    x = float(rng.uniform(230, 380)); y = float(rng.uniform(-150, 170)); z = float(rng.uniform(70, 125))
    FW.append(dict(t0=_t, x=x, y=y, z=z, r=float(rng.uniform(32, 46)), col=FW_COL[len(FW) % len(FW_COL)], n=int(rng.integers(150, 210)), seed=len(FW)))
    _t += float(rng.uniform(0.55, 1.15)) if not (TL[2] < _t < TL[7]) else float(rng.uniform(1.0, 1.8))
# a big salvo right at midnight (hook) and in the finale
for k in range(5): FW.append(dict(t0=-0.9 + 0.32 * k, x=255 + 22 * k, y=-60 + 28 * k, z=72 + 9 * (k % 3), r=46, col=FW_COL[k], n=230, seed=500 + k))
for k in range(6): FW.append(dict(t0=TL[14] - 1.0 + 0.25 * k, x=250 + 22 * k, y=-110 + 42 * k, z=90 + 10 * (k % 3), r=46, col=FW_COL[(k + 2) % 6], n=220, seed=600 + k))
FW.append(dict(t0=-1.62, x=280, y=-20, z=80, r=50, col="#D8A34A", n=240, seed=700))   # frame 0: big burst opening in the centre     # frame 0: a burst already opening
RISE = 1.25
G, DRAG = 9.81, 1.25


def fw_particles(t, f):
    """positions (N,3), colours (N,3, linear), brightness (N,) of all firework sparks + rocket trails at time t"""
    P, C, B = [], [], []
    tb = t - f["t0"] - RISE
    hx = f["col"].lstrip("#"); col = np.array([(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])
    if -RISE <= tb < 0:                               # rocket rising
        u = (tb + RISE) / RISE
        for k in range(6):
            uu = max(0.0, u - k * 0.035); z = -9 + (f["z"] + 9) * (1 - (1 - uu) ** 2)
            P.append((f["x"], f["y"], z)); C.append(np.array([1.0, 0.75, 0.45])); B.append(0.9 * (1 - k / 6))
        return P, C, B
    if tb < 0 or tb > 2.6: return P, C, B
    r = np.random.default_rng(f["seed"]); n = f["n"]
    d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    v0 = d * (f["r"] * DRAG) * r.uniform(0.85, 1.0, size=(n, 1))       # reaches ~radius at t -> inf (no gravity)
    flick = r.uniform(0, 6.28, size=n)
    for k, lag in enumerate((0.0, 0.05, 0.10, 0.16)):                    # spark + short trail
        tt = max(0.0, tb - lag)
        e = (1 - math.exp(-DRAG * tt)) / DRAG
        pos = np.array([f["x"], f["y"], f["z"]]) + v0 * e
        pos[:, 2] += -G / DRAG * (tt - e)
        life = max(0.0, 1 - tb / 2.6) ** 1.6
        flash = 1.0 + 2.5 * max(0.0, 1 - tb / 0.15)
        tw = 1.0 if tb < 1.6 else (0.55 + 0.45 * np.sin(flick + tb * 40))
        b = life * flash * (1 - k * 0.24) * tw
        P += list(map(tuple, pos)); C += [col] * n; B += list(np.broadcast_to(b, (n,)))
    return P, C, B


# ---------------- cameras: (loc, target, lens) per shot, interpolated
def cam(t):
    s = shot(t); a = SHOT_START[s]; b = SHOT_START[s + 1] if s + 1 < len(SHOT_START) else DUR; u = ramp(t, a, b, 0.6)
    if s == 0:   # beyond the canopy end of the platform: fireworks over the snowy city, tracks running into the night
        return lerp3((45.0, 2.6, 2.05), (49.4, 3.4, 2.45), u), lerp3((300.0, -18.0, 58.0), (300.0, -2.0, 68.0), u), 22.0
    if s == 1:   # at the platform edge near the far end, looking back along track A: headlights approach
        return lerp3((44.0, 1.3, 2.25), (41.0, 1.0, 2.15), u), lerp3((-60.0, -1.8, 1.0), (-60.0, -1.6, 1.25), u), 30.0
    if s == 2:   # side view of the arriving train, slow lateral track with it
        return lerp3((8.0, 3.1, 1.95), (15.0, 2.9, 1.95), u), lerp3((14.0, -1.6, 2.1), (24.0, -1.6, 2.15), u), 22.0
    if s == 3:   # push-in to the hanging info screen
        return lerp3((-8.75, 5.7, 3.05), (-8.2, 4.5, 3.3), u), lerp3((-4.5, 4.0, 3.42), (-4.5, 4.0, 3.42), u), lerp(24.0, 26.0, u)
    if s == 4:   # clock macro, train leaving behind (soft focus)
        return lerp3((2.6, 5.0, 3.0), (2.1, 4.75, 3.05), u), lerp3((4.0, 3.9, 3.88), (4.0, 3.9, 3.88), u), 40.0
    if s == 5:   # crane up over the canopy edge: commuter train on track B + skyline + fireworks
        return lerp3((52.0, 4.0, 3.2), (60.0, 6.0, 14.0), u), lerp3((150.0, 9.0, 4.0), (260.0, 20.0, 40.0), u), 24.0
    if s == 6:   # wide outside the station, the metro running away into the night, slow orbit
        return lerp3((90.0, -38.0, 16.0), (96.0, -30.0, 19.0), u), lerp3((10.0, 4.0, 2.0), (40.0, 8.0, 8.0), u), 24.0
    # finale: platform end, low, slow rise and turn toward the big salvo over the city
    return lerp3((44.0, 6.8, 1.6), (50.0, 6.0, 2.4), u), lerp3((300.0, 60.0, 55.0), (300.0, 20.0, 75.0), u), 20.0
