"""Timeline of the chain-fountain Short (CAE-B50-DS001): 39.0 s, native 60 fps, 2340 frames.
Each shot has its own slow-motion factor; D(t) = chain length pulled out of the cup (m). The real-speed wide shot (S2) is a separate take
(starts again from a nearly full cup); the close shots continue one take."""
import math
from chain import V, P, POT, RB
FPS, DUR = 60, 39.0
NF = int(round(DUR * FPS))
VOICE = [0.20, 4.70, 9.50, 14.50, 20.70, 26.40, 33.00]
shot_bounds = [0.0, 4.55, 9.4, 14.4, 20.6, 26.3, 32.7, DUR]
CUTS = shot_bounds[1:-1]
SLOW = [4, 1, 40, None, 24, 24, 24]
SHOTS = [(0.0, 4.55, "SLOW MOTION ×4"), (4.55, 9.4, "REAL SPEED · 1 m DROP"), (9.4, 14.4, "MACRO · SLOW MOTION ×40"),
         (14.4, 20.6, "MODEL · ONE STIFF LINK"), (20.6, 26.3, "SLOW MOTION ×24"), (26.3, 32.7, "SLOW MOTION ×24"), (32.7, DUR, "")]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2
D_START = {0: 3.0, 1: 3.0}
def _starts():
    d = {}; D = 3.0
    for k in range(7):
        if k == 1: d[k] = 3.0; continue
        d[k] = D
        if SLOW[k]: D += V * (shot_bounds[k + 1] - shot_bounds[k]) / SLOW[k]
    return d
D0 = _starts()
def pulled(t):
    k = shot(t); s = SLOW[k] or 24
    return D0[k] + V * (t - shot_bounds[k]) / s
HL = int(round((D0[2] + V * (11.6 - 9.4) / 40) / P))      # highlighted link (beads HL, HL+1) leaves the pile at t = 11.6 s
def pile_top(D): return POT[min(len(POT) - 1, int(D / P))][2] + RB
if __name__ == "__main__":
    print(NF, {k: round(v, 3) for k, v in D0.items()}, "end D", round(pulled(DUR - 1e-6), 2), "HL", HL)
