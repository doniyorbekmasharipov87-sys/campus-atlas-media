"""Timeline + geometry of IG-012 'Can you drink through a 20-metre straw?' (Instagram Reel). Native 60 fps.
World unit = 1 m, z up. A rocks glass of (blue-dyed) water on a coaster on a light wooden floor; a clear Ø 8 mm straw rises straight up
from it, clipped to a square survey mast with 1 m bands, to a perfect vacuum pump at 20.3 m above the water surface.
Physics shown: air (101.3 kPa) pushes the water up; each metre needs rho*g*1 m = 9.8 kPa; with a perfect vacuum the column stops at
P0/(rho g) = 10.33 m; at 20 C the vacuum fills with water vapour (2.34 kPa) and the column settles at 10.11 m. The rising speed is a model
(illustrative), the heights are physics."""
import math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60


def vlen(i):
    try: return json.load(open(f"{HERE}/voice/v{i}/w.json"))["words"][-1]["end"]
    except Exception: return 5.0


GAPS = [0.35, 0.40, 0.40, 0.40, 0.40, 0.45]
VOICE = [0.15]
for i in range(6): VOICE.append(round(VOICE[-1] + vlen(i) + GAPS[i], 2))
DUR = round(VOICE[-1] + vlen(6) + 0.55, 2)
NF = int(round(DUR * FPS))
# shots: 0 hook low angle up the straw, 1 cutaway at the glass (air pushes), 2 climb with the column, 3 stop at 10.3 m + empty straw above,
# 4 macro boiling at the column top, 5 dive from the pump down the empty straw, 6 glass + straw again (loop)
shot_bounds = [0.0] + [VOICE[i] - 0.05 for i in range(1, 7)] + [DUR]
CUTS = shot_bounds[1:7]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

# glass (rocks tumbler from IG-011): outer radius 42 -> 45 mm, 100 mm tall, wall 3 mm, base 10 mm, on a 4 mm felt coaster
H_G, Z_FLOOR, LIFT = 0.100, 0.010, 0.004
def r_out(z): return 0.042 + 0.003 * z / H_G
def r_in(z): return r_out(z) - 0.003
ZW_G = 0.072                         # water line inside the glass (glass frame)
ZW = ZW_G + LIFT                     # world z of the water surface = 0 m on the mast
R_SO, R_SI = 0.0040, 0.0035          # straw outer / inner radius (Ø 8 mm)
Z_SB = LIFT + Z_FLOOR + 0.0005       # straw bottom
H_TOP = 20.30                        # straw top (pump inlet) above the water surface
MAST_X, MAST_Y, MAST_W = 0.085, 0.060, 0.050
MAST_ROT = -math.degrees(math.atan2(MAST_X, MAST_Y))   # mast face turned to the camera line behind the straw (-54.8 deg)
AZ0 = MAST_ROT                                            # camera azimuth that puts the mast right behind the straw
G, P0 = 9.80665, 101325.0
H_MAX = P0 / (1000.0 * G)            # 10.33 m (perfect vacuum, rho 1000)
H_20C = (P0 - 2338.8) / (998.2 * G)  # 10.11 m (20 C, vapour above the column)


def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2


def cut_mode(t): return shot(t) == 1


# column height above the water surface (m). Model speed; stops at H_MAX, settles to H_20C while it boils
def _wt(sec, word):
    try:
        for w in json.load(open(f"{HERE}/voice/v{sec}/w.json"))["words"]:
            if w["text"].lower().startswith(word): return VOICE[sec] + w["start"]
    except Exception: pass
    return VOICE[sec] + 2.0


T_NINETY = _wt(2, "ninety")          # column passes 9.8 m when the voice says "ninety-eight"
T_STOP = _wt(3, "ten")               # reaches 10.33 m at "ten point three"
T_BOIL0, T_BOIL1 = VOICE[4] + 0.6, VOICE[5] - 0.3


def column_h(t):
    if t < T_NINETY: return 0.05 + 9.75 * (max(0.0, t) / T_NINETY) ** 1.1
    if t < T_STOP: u = (t - T_NINETY) / (T_STOP - T_NINETY); return 9.80 + (H_MAX - 9.80) * (1 - (1 - u) ** 2)
    if t < T_BOIL0: return H_MAX
    return lerp(H_MAX, H_20C, seg(t, T_BOIL0, T_BOIL1))


def boiling(t): return T_BOIL0 - 0.2 < t < shot_bounds[5]


def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return (tgt[0] + dist * math.cos(el) * math.sin(az), tgt[1] - dist * math.cos(el) * math.cos(az), tgt[2] + dist * math.sin(el)), tgt


def cam(t):
    """((loc, target), lens mm)"""
    k = shot(t); B = shot_bounds
    if k == 0:                       # glass + straw + ruler mast, side view; camera already moving, tilting up a little
        u = seg(t, -1.5, B[1] + 0.6)
        return orbit(AZ0 + lerp(-8, 2, u), lerp(10, 7, u), lerp(0.42, 0.39, u), (0.0, 0.0, lerp(0.14, 0.24, u))), 35
    if k == 1:                       # cutaway at the glass
        u = seg(t, B[1] - 0.3, B[2] + 0.3)
        return orbit(lerp(-10, 6, u), lerp(10, 15, u), lerp(0.52, 0.47, u), (0.0, 0, lerp(0.066, 0.074, u))), 50
    if k == 2:                       # climb: follow the column top
        h = column_h(t); u = seg(t, B[2], B[3])
        return orbit(AZ0 + lerp(-10, 4, u), lerp(4, 2, u), 0.85, (0.0, 0.0, ZW + h - 0.10)), 50
    if k == 3:                       # column stops at 10.3 m; pull back and tilt up to the empty straw above
        u = seg(t, T_STOP - 0.4, B[4] + 0.2); h = column_h(t)
        tz = ZW + lerp(h - 0.10, H_MAX + 0.30, u)
        return orbit(AZ0 + lerp(4, -8, u), lerp(2, -6, u), lerp(0.85, 1.15, u), (0.0, 0.0, tz)), 50
    if k == 4:                       # macro at the column top: boiling
        u = seg(t, B[4], B[5])
        return orbit(AZ0 + lerp(-12, 2, u), lerp(6, 3, u), lerp(0.20, 0.15, u), (0.0, 0.0, ZW + column_h(t) + lerp(0.035, 0.012, u))), 50
    if k == 5:                       # from the pump at the top, dive down the EMPTY straw to the water 10 m below
        u = seg(t, B[5] + 0.7, B[6] - 0.25)
        tz = lerp(ZW + H_TOP + 0.06, ZW + H_20C - 0.05, u)
        return orbit(AZ0 + lerp(-8, 6, u), lerp(-4, 3, u), lerp(1.0, 0.75, u), (0.0, 0.0, tz)), 50
    u = seg(t, B[6] - 0.3, DUR + 1.0)            # loop back: low angle at the glass like frame 0
    return orbit(AZ0 + lerp(10, 0, u), lerp(11, 10, u), lerp(0.44, 0.40, u), (0.0, 0.0, lerp(0.18, 0.10, u))), 35


if __name__ == "__main__":
    print("DUR", DUR, "NF", NF, "shots", [round(x, 2) for x in shot_bounds], "T_NINETY", round(T_NINETY, 2), "T_STOP", round(T_STOP, 2))
    for t in (0, 2, VOICE[2], T_NINETY, T_STOP, T_BOIL1, DUR): print(round(t, 2), "h", round(column_h(t), 3))
    print("H_MAX", round(H_MAX, 3), "H_20C", round(H_20C, 3))
