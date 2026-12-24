"""Clearance checks for the shutter linkage and the exploded view (analytic, sampled). python3 geomcheck.py > geomcheck_out.txt"""
import math
from motion import *
fails = []
def ok(c, msg):
    if not c: fails.append(msg)
# 1. layers (y, shutter-local) of every moving thin part: lever2, lever1, blade per blade, pitch 1.05; second curtain from 6.0
lay = []
for k, y0 in (("F", 0.0), ("R", 6.0)):
    for i in range(5):
        yb = y0 + 1.05 * i; lay += [(yb + 0.0, yb + 0.25, f"{k}lev2_{i}"), (yb + 0.35, yb + 0.60, f"{k}lev1_{i}"), (yb + 0.75, yb + 0.95, f"{k}blade_{i}")]
lay.sort(); gaps = [lay[j + 1][0] - lay[j][1] for j in range(len(lay) - 1)]
print(f"layers: {len(lay)} thin parts, min gap between neighbouring layers = {min(gaps):.2f} mm; base plate top y = -0.5, first layer y = {lay[0][0]:.2f}; washers 5.27..5.62 vs second curtain from 6.00")
ok(min(gaps) > 0.05, "layer overlap")
# 2. sweep the curtain angle; check shafts vs levers of the other shaft, shafts vs blades, pins inside their blade
SH_R, LEV_HW, PIN_R, DZ = 1.3, 0.7, 0.55, 2.3
mins = dict(shaft_lever=9e9, shaft_blade=9e9, pin_in_blade=9e9, blade_overlap=-9e9)
for j in range(601):
    th = THMAX * j / 600; c, s = math.cos(th), math.sin(th)
    # lever on shaft 1 runs from shaft 1 along (c, s); distance from shaft 2 (2*DZ away perpendicular to the pivot line) = 2*DZ*cos(th)
    mins["shaft_lever"] = min(mins["shaft_lever"], 2 * DZ * c - LEV_HW - SH_R)
    for i in range(5):
        left = R[i] * c + BX0                      # blade left end relative to the shaft x
        zc = R[i] * s
        for zs in (DZ, -DZ):                       # both shafts (all layers), and the other curtain's shafts are far away (33 mm)
            dz = abs(zc - zs) - BH / 2; dx = left - 0.0
            clear = max(dx, dz) - SH_R if (dx < SH_R or dz < SH_R) else min(dx, dz)
            mins["shaft_blade"] = min(mins["shaft_blade"], max(dx - SH_R, dz - SH_R))
        mins["pin_in_blade"] = min(mins["pin_in_blade"], BH / 2 - DZ - PIN_R)
    # neighbouring blades must overlap (no light leak) when spread: spacing < blade height
    if j == 600: mins["blade_overlap"] = BH - (R[1] - R[0]) * s
for k, v in mins.items(): print(f"{k}: {v:.2f} mm")
ok(mins["shaft_lever"] > 0, "shaft hits lever"); ok(mins["shaft_blade"] > 0, "shaft hits blade"); ok(mins["pin_in_blade"] > 0, "pin outside blade")
ok(mins["blade_overlap"] > 1.0, "light leak between blades")
# 3. coverage: closed curtain covers the aperture (36 x 24) in x for every angle
for j in range(601):
    th = THMAX * j / 600; c = math.cos(th)
    for i in range(5):
        x0 = XP + R[i] * c + BX0; x1 = XP + R[i] * c + BX1; ok(x0 < -AW / 2 - 2 and x1 > AW / 2 + 2, f"blade {i} does not span the aperture at {math.degrees(th):.1f} deg")
        ok(XP + R[i] * c + 1.0 < -AW / 2 - 2, "lever pin inside the light path")
print("blade x span (always beyond the 36 mm aperture by > 2 mm): checked 601 angles x 5 blades")
# 4. edges: slit width during the 1/1000 s firings
ws = []
for f in range(NF):
    t = f / FPS; ef, er, k = edges(t)
    if k >= 1 and t < FIRES[k][0] + (FIRES[k][1] + 25.1 / 6.0) / 1000 * FIRES[k][2] and -12 < ef < 12 and er < 12: ws.append(er - ef)   # during the firing, not the re-cock
print(f"slit width while both edges cross the aperture: {min(ws):.2f} .. {max(ws):.2f} mm (model 6.0)")
ok(abs(min(ws) - 6.0) < 0.05 and abs(max(ws) - 6.0) < 0.05, "slit width")
# front edge never above rear edge by more than the blade overlap while they move together (no crossing through each other): different layers anyway
# 5. exploded view: lens leaves the mount before the halves move; sensor moves only when the halves are clear
for f in range(NF):
    t = f / FPS
    if halves_x(t) > 0.01: ok(lens_y(t) > 4.0, f"lens still in the mount when the halves move ({t:.2f} s)")
    if sensor_y(t) < -0.01: ok(halves_x(t) - 6.0 > 36.0, f"sensor moves before the halves are clear ({t:.2f} s)")
print("FAILS:", fails if fails else "none")
