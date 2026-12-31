"""Timeline + geometry of IG-030 'The pool looks shallow — how deep is it really?' (Instagram Reel): native 1080x1920, 60 fps.
World: 1 m, z up. Pool interior x -3.5..3.5, y -2..2, water surface z = 0 (gentle ripples, ~3 mm), floor z = -2.0 (real depth 2.0 m),
deck/coping top z = +0.15. Striped measuring pole (25 cm stripes) stands on the floor at (PX, PY). Cutaway shots cut the pool at y = 0
(near half removed) and look through the flat cut face of the water (perpendicular view = true depth)."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
N_W = 1.333
DEPTH = 2.0
PX, PY = -1.55, 0.35          # pole
GAPS = [0.30, 0.32, 0.34, 0.34, 0.34, 0.34, 0.30]
EST = [3.6, 5.3, 5.0, 6.0, 5.9, 5.2, 6.7, 3.3]


def _words(i):
    try: return json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return None


VLEN = [(_words(i)[-1]["end"] + 0.06) if _words(i) else e for i, e in enumerate(EST)]
VOICE = [0.12]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.70, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wtime(i, word, nth=0):
    ws = _words(i)
    if not ws: return VOICE[i] + 0.3
    k = 0
    for w in ws:
        if w["text"].lower().strip(".,!?:;").startswith(word.lower()):
            if k == nth: return VOICE[i] + w["start"]
            k += 1
    raise KeyError(word)


smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k
T1, T2, T3, T4, T5, T6, T7 = (VOICE[k] - 0.08 for k in range(1, 8))
T4B = wtime(4, "2") - 0.25                 # straight-down view -> cutaway with the 1.5 m 'ghost floor'
T5B = wtime(5, "At", 1) - 0.12             # real slant view -> cutaway with the 60 deg ray
CTA = wtime(6, "Your") - 0.10
SHOTS = [0.0, T1, T2, T3, T4, T4B, T5, T5B, T6, DUR + 1]
CUT_SHOTS = (3, 5, 7)                      # cutaway (y = 0 section) shots


def shot(t):
    for k in range(len(SHOTS) - 1):
        if t < SHOTS[k + 1]: return k
    return len(SHOTS) - 2


def cut_mode(t): return shot(t) in CUT_SHOTS


def L3(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))


def cam_at(t):
    """(location, target, lens mm with a 24 mm vertical sensor)"""
    k = shot(t); a, b = SHOTS[k], min(SHOTS[k + 1], DUR); u = (t - a) / max(1e-6, b - a); s = smooth(u)
    if k == 0:   # hook: standing at the edge, looking steeply down at the pole and the floor; slow push-in (moving at frame 0)
        return L3((-2.35, -2.05, 2.30), (-2.10, -1.70, 2.02), u), L3((-1.45, 0.25, -1.75), (-1.45, 0.30, -1.80), u), 19.0
    if k == 1:   # options: slow arc to the right, the whole deep end in view
        return L3((-2.10, -1.70, 2.02), (-0.85, -2.25, 1.92), s), L3((-1.45, 0.30, -1.80), (-1.15, 0.40, -1.75), s), 19.0
    if k == 2:   # the pole at the water line: oblique, close
        return L3((-3.05, -1.45, 0.80), (-2.92, -1.30, 0.74), u), L3((PX, PY, -0.10), (PX, PY, -0.16), u), 22.0
    if k in (3, 5, 7):   # cutaway: straight side view through the cut face, slow drift
        x0 = {3: -0.85, 5: -1.05, 7: -0.80}[k]
        return L3((x0 - 0.10, -4.55, -1.10), (x0 + 0.10, -4.40, -1.10), u), L3((x0 - 0.10, 0.6, -1.10), (x0 + 0.10, 0.6, -1.10), u), 20.0
    if k == 4:   # straight down from above the pole (tiles look magnified and closer)
        return L3((PX + 0.05, PY - 0.30, 3.30), (PX + 0.05, PY - 0.20, 3.05), u), L3((PX + 0.05, PY + 0.02, -2.0), (PX + 0.05, PY + 0.05, -2.0), u), 22.0
    if k == 6:   # slant: low at the shallow end... eye 0.7 m above the water, looking along the pool
        return L3((-3.95, -1.25, 0.78), (-3.85, -1.20, 0.74), u), L3((0.6, 0.55, -1.45), (0.6, 0.55, -1.50), u), 20.0
    # answer + CTA: the depth sign on the coping, then rise and look over the whole pool
    if t < CTA:
        return L3((-2.95, -2.85, 0.95), (-2.75, -2.75, 1.00), s), L3((-2.45, -2.18, 0.10), (-2.30, -1.90, 0.02), s), 24.0
    v = smooth((t - CTA) / 2.5)
    return L3((-2.75, -2.75, 1.00), (-2.30, -3.10, 2.40), v), L3((-2.30, -1.90, 0.02), (-0.80, 0.20, -1.60), v), lerp(24.0, 19.0, v)


def project(t, p):
    loc, tgt, lens = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); up = np.array([0, 0, 1.0]) if abs(zc[2]) < 0.999 else np.array([0, 1.0, 0])
    xc = np.cross(up, zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def ripple(x, y, t):
    """gentle surface waves (m): a few long, slow travelling sines; ~3 mm amplitude"""
    return (0.0016 * np.sin(2 * np.pi * (x * 0.9 + y * 0.35) / 1.1 - 1.7 * t) + 0.0011 * np.sin(2 * np.pi * (-x * 0.3 + y) / 0.75 - 2.2 * t + 1.0)
            + 0.0008 * np.sin(2 * np.pi * (x * 0.6 - y * 0.8) / 0.45 - 3.1 * t + 2.0) + 0.0006 * np.sin(2 * np.pi * (x + y * 0.2) / 0.27 - 4.0 * t)
            + 0.00035 * np.sin(2 * np.pi * (-x * 0.5 + y * 0.87) / 0.16 - 5.2 * t + 0.7) + 0.00025 * np.sin(2 * np.pi * (x * 0.95 + y * 0.3) / 0.11 - 6.3 * t + 2.4))


def ray_oblique(ta_deg, xf, depth=DEPTH):
    """meridional ray from a floor point (xf, -depth) leaving the surface at ta_deg from the vertical (toward +x):
    returns floor point, surface point, eye direction, apparent image point (same vertical as the object, h' from calc.py)"""
    ta = math.radians(ta_deg); tw = math.asin(math.sin(ta) / N_W)
    xs = xf + depth * math.tan(tw)
    hp = depth / N_W if ta_deg == 0 else depth * math.cos(ta) / (N_W * math.cos(tw))
    xi = xs - hp * math.tan(ta)            # back-traced straight line crosses depth hp here
    return (xf, -depth), (xs, 0.0), (math.sin(ta), math.cos(ta)), (xi, -hp), hp


if __name__ == "__main__":
    print("DUR", DUR, "NF", NF, "shots", [round(x, 2) for x in SHOTS])
    print("60 deg", ray_oblique(60, -1.6)); print("30 deg", ray_oblique(30, -1.6))
