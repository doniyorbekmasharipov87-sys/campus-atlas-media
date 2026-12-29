"""Interpenetration check: every ice vertex must stay inside the glass inner wall (with 1 mm margin) and above the floor, all frames."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.argv = ["x"]
from scene import ice_bm
from motion import *
worst, n = 1e9, 0
for f in range(0, NF, 2):
    t = f / FPS
    if not ice_present(t): continue
    a, p, zc, rot = ice_pose(t); bm = ice_bm(a, p, rot, zc, False)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y); gap = r_in(v.co.z) - r
        worst = min(worst, gap); n += (gap < 0.001) or (v.co.z < Z_FLOOR + 0.001)
    bm.free()
print("min clearance ice -> glass inner wall: %.1f mm; violations (< 1 mm): %d" % (worst * 1000, n))
