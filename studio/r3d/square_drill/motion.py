"""Timeline of the square-drill Reel (60 fps). Every pose comes from here; the end joins frame 0 (loop)."""
import math
from geom import *
FPS, DUR, NF = 60, 22.7, 1362
A_, B_, C_, D_, E_, F_ = CUTS = [2.75, 6.55, 8.70, 13.20, 16.20, 19.55]
# 0-A_ drill cuts and lifts | A_-B_ three circles | B_-C_ width test | C_-D_ turning in the square | D_-E_ floating joint + guide, cutaway | E_-F_ finished hole | F_- drilling again, loop
VOICE = [0.05, 2.80, 6.60, 8.75, 13.25, 16.25, 19.60]
SLOW = 0.2; RPM = 300                                             # model spindle speed; the drilling shots are slowed 5x -> 1 turn/s on screen
sm = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
def phi(t):                                                       # drill angle, degrees; clockwise from above = negative
    if t < A_: return -360.0 * t
    if t >= F_: return -360.0 * (t - DUR)
    if t < B_: return 90.0
    if t < C_: return 90 - 130.0 * (t - B_)
    if t < D_: return 90 - 95.0 * (t - C_)
    if t < E_: return 40 - 360.0 * (t - D_)
    return 90.0
def zd(t):                                                        # height of the drill tip above the top face of the block (units of 2 mm)
    if t < A_: return -5.0 - 0.5 * min(t, 0.95) / 0.95 if t < 0.95 else -5.5 + 12.5 * sm((t - 0.95) / 0.85)
    if t >= F_: return 7.0 - 11.6 * sm((t - F_) / 1.25) if t < F_ + 1.25 else -4.6 - 0.4 * (t - F_ - 1.25) / (DUR - F_ - 1.25)
    if D_ <= t < E_: return -6.6 - 0.8 * (t - D_) / (E_ - D_)
    return 7.0
def depth(t):                                                     # depth of the hole
    if t < A_: return 5.0 + 0.5 * min(t, 0.95) / 0.95
    if t >= F_: return max(4.6, -zd(t))
    if D_ <= t < E_: return -zd(t)
    return 5.5
def cutting(t): t %= DUR; return t < 0.95 or t >= F_ + 1.25 or D_ <= t < E_
def explode(t): return 1 - sm((t - D_ - 0.75) / 0.75) if D_ <= t < E_ else 0.0
