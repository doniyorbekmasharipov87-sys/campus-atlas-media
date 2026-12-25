"""No-overlap + link-length checks over the whole timeline (CAE-B50-DS001). python3 geomcheck.py > geomcheck_out.txt"""
import numpy as np, sys
from scipy.spatial import cKDTree
from chain import *
from motion import NF, FPS, pulled
fails = 0; worst = 9; wl = (9, 0)
for f in list(range(0, NF, 12)) + [NF - 1]:
    D = pulled(f / FPS); X = beads(D)
    t = cKDTree(X); pr = t.query_pairs(2 * RB - 1e-4, output_type="ndarray")
    if len(pr): fails += 1; print("OVERLAP frame", f, len(pr), pr[:3])
    dd, _ = t.query(X, k=2); worst = min(worst, dd[:, 1].min())
    lk = np.linalg.norm(np.diff(X, axis=0), axis=1); wl = (min(wl[0], lk.min()), max(wl[1], lk.max()))
    # cup wall and shelf clearance for flying beads
    r = np.hypot(X[:, 0], X[:, 1]); inside = (X[:, 2] > CUP_BOT) & (X[:, 2] < RIM_Z + 0.004)
    bad = inside & (r > CUP_R_IN - RB + 1e-4) & (r < CUP_R_IN + CUP_WALL + RB)
    if bad.any(): fails += 1; print("CUP WALL frame", f, bad.sum())
    shelf = (X[:, 2] < PL_TOP + RB) & (X[:, 0] < PL_EDGE + RB) & (np.abs(X[:, 1]) < PL_HALF + RB)
    if shelf.any(): fails += 1; print("SHELF frame", f, shelf.sum())
print(f"min centre distance {worst*1000:.2f} mm (ball dia {2*RB*1000} mm); link length range {wl[0]*1000:.2f}-{wl[1]*1000:.2f} mm; FAILS {fails}")
