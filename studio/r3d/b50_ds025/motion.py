"""Timeline of the washing-machine balance-ring Short (CAE-B50-DS025). 43.2 s, native 60 fps, 2592 frames. World unit = 1 mm.
Two model runs: run 1 (3.0-16.5 s) ring EMPTY, run 2 (16.5 s on) ring with 0.6 L salt water; the hook (0-3 s) shows run 1 at 600 rpm.
Spin is shown in slow motion x20 (600 rpm -> 0.5 rev/s on screen), the whirl orbit drawn x5. Spin-ups are compressed in time."""
import math
FPS, DUR = 60, 43.2
NF = int(round(DUR * FPS))
SLOW, EXAG = 20.0, 5.0
VOICE = [0.15, 3.0, 7.1, 10.55, 16.5, 20.8, 27.35, 31.55, 38.2]
shot_bounds = [0.0, 3.0, 7.1, 10.55, 16.5, 20.8, 27.35, 31.55, 38.2]
CUTS = shot_bounds[1:]
SHOTS = [(0.0, 3.0, "SLOW MOTION ×20"), (3.0, 7.1, "TOP VIEW · RING EMPTY"), (7.1, 10.55, "SPIN-UP · SLOW MOTION ×20"),
         (10.55, 16.5, "UNBALANCED LOAD · ×20 SLOW"), (16.5, 20.8, "CUTAWAY · BALANCE RING"), (20.8, 27.35, "RING COVER REMOVED · ×20 SLOW"),
         (27.35, 31.55, "MACRO · CAMERA TURNS WITH DRUM"), (31.55, 38.2, "CUTAWAY · SUSPENSION"), (38.2, DUR, "")]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k


def rpm(t):
    if t < 3.0: return 600.0
    if t < 16.5: return 600.0 * seg(t, 4.4, 9.6)
    if t < 20.8: return 0.0
    return 600.0 * seg(t, 21.0, 26.0)


def liquid(t): return t < 3.0 and False or t >= 16.5


PHI0 = {0: 0.6, 1: math.radians(-60), 2: math.radians(-100)}         # towel start angle of each run (on screen)
def run(t): return 0 if t < 3.0 else (1 if t < 16.5 else 2)
PHI = []
_acc, _run = 0.0, -1
for _f in range(NF):
    _t = _f / FPS
    if run(_t) != _run: _run = run(_t); _acc = PHI0[_run]
    PHI.append(_acc); _acc += 2 * math.pi * rpm(_t) / 60.0 / SLOW / FPS
def phi(t): return PHI[min(NF - 1, max(0, int(round(t * FPS))))]
def arrows(t): return seg(t, 12.0, 12.8) * (1 - seg(t, 16.2, 16.5))
def arrows2(t): return seg(t, 28.2, 29.0) * (1 - seg(t, 31.2, 31.55))
if __name__ == "__main__":
    for t in (0, 3, 4.4, 7, 9.6, 16.5, 21, 23, 26, 30, DUR - 0.01): print(t, round(rpm(t)), liquid(t), round(math.degrees(phi(t)) % 360, 1))
