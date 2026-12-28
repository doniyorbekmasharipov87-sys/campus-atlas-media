"""Clearance check of every flow dot in every frame (2256) against the solid parts of the IG-005 scene: sphere (dot radius) vs boxes.
Door = oriented box (slab + bins + door items, conservatively 0.16 m deep) at its real opening angle. Prints violations and min clearance."""
import math, sys
import numpy as np
from motion import *
import flows as FL

T = 0.05; XI0, XI1 = FX0 + T, FX1 - T
B = {  # name: (x0, x1, y0, y1, z0, z1)
    "floor": (-9, 9, -9, 9, -1, 0.0), "wall": (-4, 4, 0.47, 0.50, 0, 3), "counter": (-1.97, -0.325, -0.32, 0.47, 0.0, 0.918),
    "wallcab": (-1.95, -0.335, 0.11, 0.47, 1.45, 2.15),
    "left": (FX0 - 0.004, XI0 + 0.003, FY0, FY1, 0.05, FH), "right": (XI1 - 0.003, FX1 + 0.004, FY0, FY1, 0.05, FH),
    "top": (XI0, XI1, FY0, FY1, FH - T - 0.003, FH + 0.004), "bottom": (XI0, XI1, FY0, 0.06, 0.046, 0.103),
    "rvert": (XI0, XI1, 0.057, 0.114, 0.05, 0.28), "rstep": (XI0, XI1, 0.06, FY1, 0.276, 0.333), "back": (XI0, XI1, FY1 - T - 0.003, FY1 + 0.004, 0.33, FH - T),
    "kick": (FX0, FX1, FY0 - 0.004, FY0 + 0.03, 0, 0.05), "frame_l": (FX0, XI0 + 0.004, FY0 - 0.003, FY0, 0.05, FH), "frame_r": (XI1 - 0.004, FX1, FY0 - 0.003, FY0, 0.05, FH),
    "coldplate": (-0.21, 0.21, 0.268, 0.277, 1.30, 1.71), "lamp": (-0.06, 0.06, -0.20, -0.10, FH - T - 0.012, FH - T),
    "crisper": (XI0, XI1, -0.31, 0.05, 0.105, 0.353), "milk": (-0.18, -0.105, -0.10, -0.025, 0.568, 0.80), "jar": (0.015, 0.105, -0.065, 0.025, 0.568, 0.69),
    "apples": (-0.16, 0.0, -0.19, 0.0, 0.928, 1.003), "bottle": (0.093, 0.167, 0.013, 0.087, 0.928, 1.21), "cheese": (-0.16, -0.04, -0.12, -0.03, 1.278, 1.33),
    "tub": (0.02, 0.19, -0.08, 0.10, 1.278, 1.37), "comp": (-0.13, 0.13, 0.12, 0.31, 0.0, 0.245), "brackets_lo": (-0.228, 0.228, FY1 + 0.004, 0.370, 0.362, 0.378),
    "brackets_hi": (-0.228, 0.228, FY1 + 0.004, 0.370, 1.642, 1.658), "coil": (-0.24, 0.24, 0.3585, 0.3693, 0.38, 1.64)}
for z in (0.56, 0.92, 1.27):
    B[f"shelf{z}"] = (XI0, XI1, -0.318, 0.25, z - 0.006, z + 0.014)


def d_box(p, b):
    q = [max(b[0] - p[0], 0, p[0] - b[1]), max(b[2] - p[1], 0, p[1] - b[3]), max(b[4] - p[2], 0, p[2] - b[5])]
    return math.sqrt(sum(v * v for v in q))


def d_door(p, a):
    th = -math.radians(a); u = (math.cos(th), math.sin(th)); v = (-math.sin(th), math.cos(th)); H = (FX0, FY0 - 0.06)
    dx, dy = p[0] - H[0], p[1] - H[1]; s = dx * u[0] + dy * u[1]; w = dx * v[0] + dy * v[1]
    def dd(s0, s1, w0, w1, z0, z1):
        q = [max(s0 - s, 0, s - s1), max(w0 - w, 0, w - w1), max(z0 - p[2], 0, p[2] - z1)]; return math.sqrt(sum(x * x for x in q))
    # slab + gasket + liner (w <= 0.07) full height; bins with their bottles / eggs (w <= 0.155) only at their heights
    return min(dd(0, 0.6, -0.005, 0.07, 0.012, 1.796), dd(0.06, 0.54, 0.07, 0.155, 0.38, 0.68), dd(0.06, 0.54, 0.07, 0.155, 0.86, 0.93), dd(0.06, 0.54, 0.07, 0.155, 1.36, 1.43))


viol = {}; mins = {}; bad_frames = set()
for f in range(NF):
    t = f / FPS; a = door_angle(t)
    for name, lst in (("cold", FL.cold(t)), ("gold", FL.gold(t)), ("red", FL.red(t))):
        for q in lst:
            if not q or q[1] < 1e-4: continue
            p, r = q
            items = [(k, d_box(p, b)) for k, b in B.items() if not (k in ("right", "frame_r") and panel_off(t) > 0.98) and not (k == "wall" and not wall_visible(t))]
            items.append(("door", d_door(p, a)))
            for k, dd in items:
                c = dd - r
                key = (name, k); mins[key] = min(mins.get(key, 9), c)
                if c < 0: viol[key] = viol.get(key, 0) + 1; bad_frames.add(f)
print("violations (dot stream, part): count of dot-frames:", viol if viol else "none")
print("frames with any violation:", len(bad_frames))
close = sorted(((v, k) for k, v in mins.items()), key=lambda x: x[0])[:8]
print("smallest clearances (m):", [(f"{v:.4f}", k) for v, k in close])
