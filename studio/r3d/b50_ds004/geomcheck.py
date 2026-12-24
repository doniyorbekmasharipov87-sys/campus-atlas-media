"""Clearance checks (no interpenetration) for CAE-B50-DS004. python3 geomcheck.py > geomcheck_out.txt"""
import math, sys
sys.path.insert(0, '.')
from motion import *
HRX, HRY, HRZ, EZ = 75.0, 98.0, 150.0, 150.0; HCZ = EZ + 25
def head_x(y, z):
    q = 1 - (abs(y) / HRY) ** 4 - (abs(z - HCZ) / HRZ) ** 4
    return HRX * q ** 0.25 if q > 0 else 0.0
mx = max(head_x(r * math.sin(a), EZ + r * math.cos(a)) for r in [27 + i * 0.5 for i in range(49)] for a in [k * 2 * math.pi / 360 for k in range(360)])
print(f"head surface max x under the cushion ring (r 27..51): {mx:.3f} mm  < cushion face 75.3 -> gap {75.3 - mx:.3f} mm")
# headband pad (arc centre z = EZ+95, inner radius 104.5-8 = 96.5, angles 0.50..pi-0.50) vs head (y=0 section is the widest)
cz = EZ + 95; ri = 96.5; dmin = 1e9
for i in range(2001):
    z = HCZ - HRZ + i * 2 * HRZ / 2000; x = head_x(0, z); d = math.hypot(x, z - cz)
    a = math.atan2(z - cz, x)
    if 0.50 <= a <= math.pi - 0.50: dmin = min(dmin, ri - d)
print(f"headband pad inner surface to head: min gap {dmin:.2f} mm")
# beads
tmax = [i / FPS for i in range(NF)]
mo = max(abs(noise_disp(t, 146)) for t in tmax); mi = max(abs(inner_disp(t, 81)) for t in tmax); mc = max(abs(cone_x(t)) for t in tmax)
print(f"outer beads: x >= 146 - {mo:.2f} - 2.2 = {146 - mo - 2.2:.2f} mm (cup back 133.6, yoke/slider <= 123)")
print(f"inner beads: x in [{81 - mi - 1.98:.2f}, {90 + mi + 1.98:.2f}] (head <= {head_x(0, EZ):.2f}, inner mic face 98.65); radius <= {18 + 1.98:.2f} (cushion inner 27)")
print(f"cone travel +-{mc:.2f}: mouth x 104.5 -> [{104.5 - mc:.2f}, {104.5 + mc:.2f}] inside baffle hole r 21.5 > 19; dust cap/neck max x {110.5 + mc:.2f} < pole 112.0 / top plate 112.5; coil x max {116 + mc:.2f} < back plate 119; coil r 6.7..7.3 between pole 5.6 and plate 8.2")
# PCB corners vs shell inner radius (profile SHELL inner side)
inner = [(130.6, 38), (128.6, 44), (123.6, 48.3), (116, 50.2), (103, 50.2)]
def rin(x):
    for (x1, r1), (x0, r0) in zip(inner, inner[1:]):
        if x0 <= x <= x1: return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
    return 50.2
worst = min(rin(x) - math.hypot(y, z) for x in (110, 124) for y in (22.0, 23.6) for z in (18, 36))
print(f"PCB corners to shell inner wall: min clearance {worst:.2f} mm")
