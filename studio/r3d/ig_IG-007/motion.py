"""Timeline of IG-007 'Two mirrors, one mug — how many copies do you see?' (Instagram Reel): 45.0 s, native 60 fps, 2700 frames.
Two plane mirrors hinged on the z axis (hinge at the origin), opening angle theta(t), symmetric about the bisector (-y, towards the camera).
A mug stands on the bisector 0.13 m from the hinge. Copies = images of the mug in the dihedral mirror group: N = 360/theta - 1 when
360/theta is an even integer (90 -> 3, 60 -> 5, 45 -> 7, 30 -> 11). The renderer finds the copies by real mirror ray tracing; the
analytic image positions below are only used to place the number tags."""
import math
import numpy as np
FPS, DUR = 60, 45.0
NF = int(round(DUR * FPS))
VOICE = [0.15, 7.70, 12.85, 18.73, 25.59, 29.67, 36.22]
R0 = 0.20                    # mug centre distance from the hinge, m
MW, MH = 0.40, 0.46          # mirror glass width (from the hinge) and height, m
MUG_R, MUG_H = 0.041, 0.096  # mug outer radius / height, m
shot_bounds = [0.0, 12.75, 18.60, 29.60, 33.30, 36.20, DUR]
CUTS = [33.30, 36.20]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
# opening angle (degrees): keys (t, angle) with smooth steps between them
ANG = [(0.0, 120.0), (3.2, 90.0), (18.85, 90.0), (20.15, 60.0), (25.62, 60.0), (26.85, 45.0), (27.55, 45.0), (28.85, 30.0)]


def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2


def theta(t):
    if shot(t) == 4: return 0.0                       # parallel set
    if shot(t) == 5: return 60.0                      # answer
    if t <= ANG[0][0]: return ANG[0][1]
    for (a, x), (b, y) in zip(ANG, ANG[1:]):
        if t <= b:
            if a == 0.0: return lerp(x, y, 1 - (1 - min(1.0, t / b)) ** 2.2)      # already closing at full speed in frame 0
            return lerp(x, y, seg(t, a, b))
    return ANG[-1][1]


def mirror_dirs(th):
    """unit in-plane directions (from the hinge, along the glass) of mirror A (left, -x) and B (right, +x)"""
    h = math.radians(th) / 2
    return np.array([-math.sin(h), -math.cos(h), 0.0]), np.array([math.sin(h), -math.cos(h), 0.0])


def reflect(p, u):
    p = np.array(p, float); q = p.copy(); q[:2] = 2 * (p[:2] @ u[:2]) * u[:2] - p[:2]; return q


def images(th, p=(0.0, -R0, 0.05)):
    """virtual copies of point p (BFS over mirror words, a copy only spawns from the half-space in front of the mirror it reflects in)"""
    if th < 1: return []
    uA, uB = mirror_dirs(th); p = np.array(p, float); seen = [p]; out = []; front = [(p, None, 0)]
    nA = np.array([uA[1], -uA[0], 0]); nB = np.array([-uB[1], uB[0], 0])          # normals pointing into the wedge
    if nA @ p < 0: nA = -nA
    if nB @ p < 0: nB = -nB
    while front:
        q, last, dpt = front.pop(0)
        for name, u, n in (("A", uA, nA), ("B", uB, nB)):
            if name == last or dpt >= 14: continue
            if n @ q <= 1e-9: continue                      # must lie in front of that mirror to be reflected by it
            r = reflect(q, u)
            if any(np.linalg.norm(r - s) < 1e-4 for s in seen): continue
            seen.append(r); out.append((r, dpt + 1)); front.append((r, name, dpt + 1))
    return out


def count(th): return len(images(th))


def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return (tgt[0] + dist * math.cos(el) * math.sin(az), tgt[1] - dist * math.cos(el) * math.cos(az), tgt[2] + dist * math.sin(el)), tgt


HERO_T = (0.0, -0.08, 0.150)


def cam(t):
    """((loc, target), lens mm, f-stop)"""
    k = shot(t)
    if k == 0:                       # slow arc round the wedge, slight push-in
        u = seg(t, 0.0, 12.75); dr = 1.5 * smooth((t - 10.75) / 2.0) if t > 10.75 else 0.0   # never a still camera at the shot end
        return orbit(lerp(-5, 2, u) + dr, lerp(23, 20, u), lerp(0.90, 0.84, u), HERO_T), lerp(22, 21, u), 11.0
    if k == 1:                       # push in towards the corner copy (behind the hinge) and the left mirror copy
        u = seg(t, 12.75, 14.6); w = seg(t, 13.9, 18.6)      # push-in and a slow continuous arc (no still holds)
        a = orbit(2 + 1.5 * smooth((12.75 - 10.75) / 2.0), 20, 0.84, HERO_T); b = orbit(lerp(-12, 20, w), 19, 0.62, (lerp(-0.08, 0.02, w), 0.14, 0.085))
        return tuple(tuple(lerp(a[i][j], b[i][j], u) for j in range(3)) for i in range(2)), lerp(21, 30, u), 11.0
    if k == 2:                       # pull back, high view so every copy round the hinge is visible
        u = seg(t, 18.60, 20.0); v = seg(t, 20.0, 29.6)
        a = orbit(20, 19, 0.62, (0.02, 0.14, 0.085)); b = orbit(lerp(-1, 1, v), lerp(25, 29, v), lerp(0.92, 0.90, v), (0.0, -0.01, 0.15))
        return tuple(tuple(lerp(a[i][j], b[i][j], u) for j in range(3)) for i in range(2)), lerp(30, 20, u), 11.0
    if k == 3:                       # into the 30 degree kaleidoscope
        u = seg(t, 29.6, 33.3)
        return orbit(lerp(1, 0, u), lerp(29, 33, u), lerp(0.90, 0.76, u), (0.0, -0.01, lerp(0.15, 0.11, u))), lerp(20, 22, u), 11.0
    if k == 4:                       # parallel mirrors: look over the right mirror into the left one
        u = seg(t, 33.3, 36.2)
        return ((lerp(0.150, 0.145, u), lerp(-0.27, -0.26, u), lerp(0.50, 0.49, u)), (-0.60, lerp(-0.21, -0.205, u), lerp(0.02, 0.0, u))), 24, 11.0
    u = seg(t, 36.2, DUR)            # answer: 60 degrees, five copies
    return orbit(lerp(-3, 2, u), lerp(26, 24, u), lerp(0.94, 0.90, u), (0.0, -0.03, 0.15)), 21, 11.0


if __name__ == "__main__":
    for th in (120, 90, 72, 60, 45, 36, 30):
        print(th, "deg ->", count(th), "copies; 360/th - 1 =", round(360 / th - 1, 2))
    for t in (0, 1, 3.2, 10, 19.5, 20.2, 26.3, 28.9, 34, 40):
        print(t, shot(t), round(theta(t), 2))
