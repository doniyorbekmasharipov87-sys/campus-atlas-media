"""IG-009 clipping check for the cutaway shots: every air-molecule dot (radius DOT, centre in the section plane) must stay clear of the
rubber section (profile polygon, mirrored to both sides of the axis) and of the glass (d < 0), in every frame of shots 1-2 (+/- 1/240 s
for the motion-blur keys). Dots sit at x = -0.95 mm, fully inside the removed half (x < 0), so in 3D they never touch the x >= 0 rubber;
this 2D test is the visual one (no dot ever drawn over the rubber or glass cut faces). Prints violations; exit 1 if any."""
import sys
import numpy as np
from motion import *


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(np.dot(p - a, ab) / max(1e-12, np.dot(ab, ab)), 0, 1); return np.linalg.norm(p - (a + t * ab))


def inside(p, poly):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: c = not c
    return c


def check(P, pts):
    """min distance of every point to the polygon edges + inside flags (vectorised)"""
    A = P; Bq = np.roll(P, -1, 0); AB = Bq - A; L2 = np.maximum((AB ** 2).sum(1), 1e-12)
    AP = pts[:, None, :] - A[None]; t = np.clip((AP * AB[None]).sum(2) / L2[None], 0, 1)
    dist = np.linalg.norm(AP - t[..., None] * AB[None], axis=2).min(1)
    y = pts[:, 1][:, None]; x = pts[:, 0][:, None]
    cond = (A[None, :, 1] > y) != (Bq[None, :, 1] > y)
    xi = (Bq[None, :, 0] - A[None, :, 0]) * (y - A[None, :, 1]) / (Bq[None, :, 1] - A[None, :, 1] + 1e-12) + A[None, :, 0]
    ins = ((cond & (x < xi)).sum(1) % 2) == 1
    return dist, ins


bad = 0; worst = 9.0; n = 0
for f in range(int(SB[1] * FPS), int(SB[3] * FPS)):
    for dt in (-1 / 240, 0.0, 1 / 240):
        t = f / FPS + dt
        h, g, off = sec_state(t); pr = np.array(profile(h, g, off)); pm = pr * np.array((-1, 1))
        pts = np.array(dots(t, 2.2 if shot(f / FPS) == 2 else 1.0)); n += len(pts)
        gl = pts[:, 1] - DOT < 0
        for P in (pr, pm):
            dist, ins = check(P, pts)
            v = ins | (dist < DOT * 0.98) | gl
            if v.any():
                bad += int(v.sum())
                for i in np.where(v)[0][:3]: print("violation frame", f, "dot", i, np.round(pts[i], 2), "dist", round(float(dist[i]), 3), "inside", bool(ins[i]))
            worst = min(worst, float((dist - DOT).min()))
print("checked", n, "dot positions; violations", bad, "; min clearance", round(worst, 3), "mm")
sys.exit(1 if bad else 0)
