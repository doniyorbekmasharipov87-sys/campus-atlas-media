"""Timeline + geometry of IG-011 'Will melting ice overflow a full glass?' (Instagram Reel). Native 60 fps.
World unit = 1 m, z up, glass axis = z axis. One 100 g ice cube (109.1 mL, rounded superellipsoid) floats in a brim-full rocks glass of
fresh water. Archimedes: it floats with 91.7 % of its volume (100 mL) below the water line; melting turns 100 g of ice into 100 mL of
water, so the level never moves (ideal: same temperature, no evaporation). Cutaway shots use the same model cut by the plane y = 0."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
RHO_ICE = 0.917
def vlen(i):
    try: return json.load(open(f"{HERE}/voice/v{i}/w.json"))["words"][-1]["end"]
    except Exception: return 5.5
GAPS = [0.40, 0.40, 0.40, 0.40, 0.40, 0.45]
VOICE = [0.15]                                                   # start of each voice line (s), from the real Edge timings
for i in range(6): VOICE.append(round(VOICE[-1] + vlen(i) + GAPS[i], 2))
DUR = round(VOICE[-1] + vlen(6) + 0.55, 2)
NF = int(round(DUR * FPS))
# shots: 0 hero, 1 cutaway reveal, 2 macro under water, 3 macro water line, 4 melt (cutaway, time-lapse), 5 hero rim after melt, 6 follow-up
shot_bounds = [0.0, VOICE[1] - 0.05, VOICE[2] - 0.05, VOICE[3] - 0.05, VOICE[4] - 0.05, VOICE[5] + 2.0, VOICE[6] - 0.05, DUR]
CUTS = [shot_bounds[1], shot_bounds[5], shot_bounds[6]]            # hard cuts (other shot changes are continuous camera moves)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

# glass (rocks tumbler): outer radius 42 mm at the foot -> 45 mm at the rim, 100 mm tall, wall 3 mm, base 10 mm
H_G, Z_FLOOR = 0.100, 0.010
def r_out(z): return 0.042 + 0.003 * z / H_G
def r_in(z): return r_out(z) - 0.003
ZW = 0.0985                                   # water line, 1.5 mm under the rim ("full to the brim")
V_ICE = 109.1e-6                              # m^3: 100 g of ice at 0.917 g/mL
MELT0, MELT1 = VOICE[4] + 0.30, VOICE[4] + 5.6   # time-lapse melt


def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2


def cut_mode(t): return shot(t) in (1, 2, 3, 4)


def melt_frac(t):
    """remaining ice volume fraction"""
    if t < MELT0: return 1.0
    return max(0.0, 1.0 - seg(t, MELT0, MELT1))


def ice_present(t): return shot(t) <= 4 and melt_frac(t) > 0.004


def p_exp(t): return 3.0 + 5.0 * melt_frac(t) ** 0.5      # rounder as it melts


G = math.gamma
def se_volume(a, p): return 8 * a ** 3 * G(1 + 1 / p) ** 3 / G(1 + 3 / p)


def half_size(t):
    p = p_exp(t); V = V_ICE * melt_frac(t)
    return (V / se_volume(1.0, p)) ** (1 / 3)


def draft_offset(a, p, frac=RHO_ICE):
    """centre height above the water line so that `frac` of the volume is below it (Archimedes, fresh water)"""
    z = np.linspace(-a, a, 2001); c = np.clip(a ** p - np.abs(z) ** p, 0, None) ** (1 / p)
    A = 4 * c ** 2 * G(1 + 1 / p) ** 2 / G(1 + 2 / p); cum = np.concatenate([[0], np.cumsum((A[1:] + A[:-1]) / 2 * np.diff(z))]); cum /= cum[-1]
    zc = np.interp(frac, cum, z)               # local height of the water line
    return -zc                                 # cube centre = ZW - zc


def ice_pose(t):
    a = half_size(t); p = p_exp(t)
    zc = ZW + draft_offset(a, p)
    rot = math.radians(14 + 5.0 * t)           # slow free drift (rotation about z), keeps moving from frame 0
    return a, p, zc, rot


def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return (tgt[0] + dist * math.cos(el) * math.sin(az), tgt[1] - dist * math.cos(el) * math.cos(az), tgt[2] + dist * math.sin(el)), tgt


def cam(t):
    """((loc, target), lens mm)"""
    k = shot(t); B = shot_bounds
    if k == 0:
        u = seg(t, -1.2, B[1] + 0.4)            # already moving at frame 0
        return orbit(lerp(-24, -8, u), lerp(24, 15, u), lerp(0.56, 0.47, u), (0, 0, lerp(0.068, 0.072, u))), 50
    if k in (1, 2, 3):
        u1 = seg(t, B[1] - 0.5, B[2] + 0.6); u2 = seg(t, B[2] - 0.3, B[3] + 0.4); u3 = seg(t, B[3] - 0.3, B[4] + 0.3)
        az = lerp(-7, 0, u1) + lerp(0, 5, u2) + lerp(0, -3, u3); el = lerp(9, 5, u1) + lerp(0, 2, u2) + lerp(0, 5, u3)
        dist = lerp(0.42, 0.40, u1) - 0.13 * u2 - 0.04 * u3
        tz = lerp(0.074, 0.076, u1) + 0.002 * u2 + 0.014 * u3
        return orbit(az, el, dist, (0, 0, tz)), 50
    if k == 4:
        u = seg(t, B[4] - 0.2, B[4] + 1.6); w = seg(t, B[4], B[5])
        a0 = orbit(2, 12, 0.23, (0, 0, 0.092))[0]; a1 = orbit(lerp(-2, 4, w), lerp(10, 12, w), 0.36, (0, 0, 0.072))[0]
        tz = lerp(0.092, 0.072, u)
        return (tuple(lerp(a0[i], a1[i], u) for i in range(3)), (0, 0, tz)), 50
    if k == 5:
        u = seg(t, B[5], B[6] + 0.3)
        return orbit(lerp(26, 38, u), lerp(16, 19, u), lerp(0.34, 0.31, u), (0.0, 0, 0.080)), 50
    u = seg(t, B[6] - 0.2, DUR + 0.5)
    return orbit(lerp(-14, 6, u), lerp(20, 24, u), lerp(0.50, 0.56, u), (0, 0, 0.100)), 50


if __name__ == "__main__":
    print("DUR", DUR, "NF", NF, "shots", [round(x, 2) for x in shot_bounds])
    for t in (0, 5, 10, 20, MELT0, (MELT0 + MELT1) / 2, MELT1 - 0.3):
        a, p, zc, r = ice_pose(t); print(round(t, 2), "side mm", round(2 * a * 1000, 1), "p", round(p, 2), "top above water mm", round((zc + a - ZW) * 1000, 2), "bottom z", round(zc - a, 4))
