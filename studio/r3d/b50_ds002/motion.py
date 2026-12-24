"""Timeline of the zipper Short (CAE-B50-DS002). 38.5 s, native 60 fps, 2310 frames. World unit = 1 mm.
ys(t) = slider throat position (y of the point where the rows become straight); everything else follows from zgeom."""
import math
from zgeom import *
FPS, DUR = 60, 38.5
NF = int(round(DUR * FPS))
VOICE = [0.15, 2.6, 7.6, 12.6, 18.3, 25.3, 29.7, 33.6]
CUTS = [2.4, 7.3, 12.3, 18.0, 25.0, 29.4, 33.4]
SHOTS = [(0.0, 2.4, "MACRO · REAL TIME"), (2.4, 7.3, "MACRO · EXPLODED VIEW"), (7.3, 12.3, "TOP VIEW · CUTAWAY · REAL TIME"),
         (12.3, 18.0, "MACRO · SLOW MOTION ×1/10"), (18.0, 25.0, "EXPLODED VIEW · LOCKED PAIR"), (25.0, 29.4, "3/4 VIEW · CUTAWAY · REAL TIME"),
         (29.4, 33.4, "360° ORBIT · REASSEMBLY"), (33.4, DUR, "3/4 VIEW")]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
def sin2(t, a, b): return math.sin(math.pi * (t - a) / (b - a)) ** 2 if a <= t <= b else 0.0
SLOW = 3.0   # mm/s on screen in the slow-motion shot = 30 mm/s real at x1/10
def vel(t):
    v = 0.0
    v += -2 * 70 / 2.3 * sin2(t, 0.0, 2.3)              # opening at real speed: 112 -> 42 mm
    v += 2 * 46 / 2.7 * sin2(t, 9.3, 12.0)              # closing at real speed: 42 -> 88
    if 12.0 <= t <= 18.0: v += SLOW * seg(t, 12.0, 12.6) * (1 - seg(t, 17.4, 18.0))
    v += -2 * 64 / 3.6 * sin2(t, 25.0, 28.6)            # opening again
    v += 2 * 85 / 3.4 * sin2(t, 29.6, 33.0)             # closing to the top
    return v
_YS = [112.0]
for n in range(1, int(DUR * 600) + 2): _YS.append(_YS[-1] + vel((n - 0.5) / 600) / 600)
def ys(t): k = min(len(_YS) - 2, max(0, int(t * 600))); f = t * 600 - k; return _YS[k] + (_YS[k + 1] - _YS[k]) * f
def locked(t):   # elements whose arc position is already below the throat (straight, interlocked)
    y = ys(t); return sum(1 for sd, k, s in teeth(y) if s < y - Y0 - 0.5)
def plate(t):    # top plate cutaway: 0 = on, 1 = lifted aside
    return seg(t, 6.9, 7.9) * (1 - seg(t, 29.5, 30.6))
if __name__ == "__main__":
    for t in (0, 2.3, 9.3, 12.0, 12.3, 18.0, 25.0, 28.6, 29.6, 33.0, DUR): print(t, round(ys(t), 2), locked(t))
    print("max speed mm/s", round(max(abs(vel(n / 100)) for n in range(int(DUR * 100))), 1))
