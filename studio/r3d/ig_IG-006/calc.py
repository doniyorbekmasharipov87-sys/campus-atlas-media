"""IG-006 numbers: a household broom balanced on a fingertip as an inverted pendulum (rigid body, pivot fixed at the fingertip,
no friction). theta'' = (M g d / I_p) sin(theta). Released from 2 degrees at rest; time to reach 30 degrees (too far to save)."""
import math
import numpy as np
g = 9.81
LH, RH, RHO = 1.20, 0.012, 550.0           # wooden handle: 1.20 m long, 24 mm diameter, pine ~550 kg/m^3
mh = math.pi * RH**2 * LH * RHO            # handle mass
LB, WB, mb, cb = 0.20, 0.30, 0.40, 0.07    # head: 0.20 m along the axis, 0.30 m wide, 0.40 kg, centre of mass 0.07 m from the handle end
M = mh + mb
def body(up):
    """(d = pivot -> centre of mass distance, I_p about the pivot) for head UP (pivot at the handle tip) or head DOWN (pivot at the bristle tips)"""
    if up:  zh, zb = LH / 2, LH + cb
    else:   zh, zb = LB + LH / 2, LB - cb
    Ih = mh * (LH**2 / 12 + zh**2)                       # thin rod about the pivot (parallel axis)
    Ib = mb * ((LB**2 + WB**2) / 12 + zb**2)             # head as a box falling in its wide plane
    d = (mh * zh + mb * zb) / M
    return d, Ih + Ib, zb
def fall(up, th0=2.0, th1=30.0, dt=1e-5):
    d, I, _ = body(up); k = M * g * d / I; th, w, t = math.radians(th0), 0.0, 0.0; marks = {}
    while th < math.radians(th1):
        a = k * math.sin(th); w += a * dt; th += w * dt; t += dt
        for m_ in (5, 10, 20, 30):
            if m_ not in marks and th >= math.radians(m_): marks[m_] = t
    return t, marks, k
def angle_at(up, T, th0=2.0, dt=1e-5):
    d, I, _ = body(up); k = M * g * d / I; th, w, t = math.radians(th0), 0.0, 0.0
    while t < T: w += k * math.sin(th) * dt; th += w * dt; t += dt
    return math.degrees(th)
print(f"handle {LH} m, d {2*RH*1000:.0f} mm, {mh:.3f} kg; head {mb} kg; broom total {M:.3f} kg, length {LH+LB:.2f} m")
res = {}
for up in (False, True):
    d, I, zb = body(up); tau = math.sqrt(I / (M * g * d)); t30, marks, k = fall(up); res[up] = t30
    print(f"head {'UP  ' if up else 'DOWN'}: head CoM {zb:.3f} m above the finger, broom CoM d = {d:.3f} m, I_p = {I:.4f} kg m^2, "
          f"effective length I/(M d) = {I/(M*d):.3f} m, tau = sqrt(I/(M g d)) = {tau:.3f} s")
    print(f"           released at 2 deg: 5 deg {marks[5]:.3f} s, 10 deg {marks[10]:.3f} s, 20 deg {marks[20]:.3f} s, 30 deg {t30:.3f} s; "
          f"after 0.25 s: {angle_at(up, 0.25):.1f} deg, after 0.5 s: {angle_at(up, 0.5):.1f} deg")
print(f"ratio of times to 30 deg: {res[True]/res[False]:.2f}")
# follow-up (pinned comment): a 17.5 cm pencil (uniform rod) on its tip
L = 0.175; tau = math.sqrt((L**2 / 3) / (g * L / 2)); th, w, t = math.radians(2), 0, 0
while th < math.radians(30): w += g * (L / 2) / (L**2 / 3) * math.sin(th) * 1e-5; th += w * 1e-5; t += 1e-5
print(f"pencil 17.5 cm uniform rod: tau = {tau:.3f} s, 2 -> 30 deg in {t:.3f} s")
