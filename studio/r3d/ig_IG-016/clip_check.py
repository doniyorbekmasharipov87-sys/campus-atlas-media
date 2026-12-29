"""interpenetration check of all cookies on the table over the whole timeline (only where it could be seen: inside the top-down frame)"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion import *
bad = []; worst = (9, None)
for f in range(NF):
    t = f / FPS
    if is_side(t) or t >= T_PLATES and t < T_MOON: continue
    P = [(nb_pose(t, g, k, rx, ry, a), r) for (g, k, rx, ry, r, a) in NB] + [((G1[0], G1[1], 0), R_C), (mover(t), R_C)]
    cx, cy, s, psi = topdown(t); hh, hw = s / 2 + 0.06, s * 9 / 32 + 0.06
    vis = lambda p: abs(p[0] - cx) < hw + 0.03 and abs(p[1] - cy) < hh
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            (p, r), (q, s2) = P[i], P[j]
            if abs(p[2] - q[2]) > 0.009: continue
            dd = math.hypot(p[0] - q[0], p[1] - q[1]) - r - s2
            if dd < worst[0] and (vis(p) or vis(q)): worst = (dd, (round(t, 2), i, j))
            if dd < 0 and (vis(p) or vis(q)): bad.append((round(t, 2), i, j))
print("visible interpenetrations:", len(bad), bad[:8], "| min visible gap mm", round(worst[0] * 1000, 2), worst[1])
