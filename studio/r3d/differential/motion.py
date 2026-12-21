"""Timeline of the differential Short: 22.6 s, 60 fps. All part angles (degrees) come from here; frame NF = frame 0 (loop)."""
import math, numpy as np
from geom import NC, NOUT, NIN, SPEED, RTURN
FPS, DUR, NF = 60, 22.6, 1356
A_, B_, C_, D_, E_, F_ = CUTS = [3.55, 5.90, 8.60, 10.85, 15.70, 19.00]
# 0-A_ chassis in a turn | A_-B_ top view | B_-C_ housing opens | C_-D_ straight, slow motion | D_-E_ riding with the cage | E_-F_ one wheel held | F_- chassis, loop
VOICE = [0.05, 3.60, 5.95, 8.65, 10.90, 15.75, 19.10]
SLOW_A, SLOW_D = 0.5, 0.2                          # playback speed of the shots (1 = real time)
W = NC * 6                                         # cage, deg/s in real time
T_STOP, RAMP = 16.52, 0.16                         # wheel held: left speed goes 100 -> 0 rpm (model: cage speed kept constant)
def rpm(t):                                        # left (inner), cage, right (outer)
    if t < B_ or t >= F_ or D_ <= t < E_: return NIN, NC, NOUT
    if E_ <= t < F_:
        k = min(1, max(0, (t - T_STOP) / RAMP)); d = NC * k * k * (3 - 2 * k); return NC - d, NC, NC + d
    return NC, NC, NC
def rate(t): return SLOW_A if t < A_ or t >= F_ else 1.0 if t < B_ or D_ <= t < E_ else SLOW_D
TT = np.arange(int(round((DUR + 0.5) * 1200))) / 1200; R3 = np.array([rpm(t) for t in TT]) * 6 * np.array([[rate(t)] for t in TT])
CUM = np.vstack([[0, 0, 0], np.cumsum(R3, 0) / 1200])
def ang(t):
    """(left wheel, cage, right wheel) in degrees; restarts at each cut so that every shot has a chosen start pose."""
    if t >= F_: u = (t - DUR) * SLOW_A; return NIN * 6 * u, W * u, NOUT * 6 * u       # joins frame 0
    t0 = max([0.0] + [c for c in CUTS if c <= t]); i, j = int(round(t * 1200)), int(round(t0 * 1200)); d = CUM[i] - CUM[j]
    if D_ <= t < E_: return d[0] - d[1], 0.0, d[2] - d[1]                              # seen from the rotating cage
    return tuple(d + (0 if t < B_ else 120 if t < C_ else -20 if t < D_ else 60))
def road(t):                                       # heading angle of the car in the turn, degrees
    w = math.degrees(SPEED / RTURN)
    if t < A_: return w * SLOW_A * t
    if t >= F_: return w * SLOW_A * (t - DUR)
    return -31 + w * (min(t, B_) - A_)
if __name__ == "__main__":
    print("road shot B: angle driven", road(B_) - road(A_), "outer", math.radians(road(B_) - road(A_)) * (RTURN + .75), "inner", math.radians(road(B_) - road(A_)) * (RTURN - .75))
    print("E relative", ang(E_ - 1e-6)); print("F end", ang(F_ - 1e-6), "loop", ang(0), ang(DUR)); a = ang(12.); print("mean check", (a[0] + a[2]) / 2 - a[1])
