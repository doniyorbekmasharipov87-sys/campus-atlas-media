"""Calculation ledger for CAE-B50-DS014 (focal-plane shutter). python3 calc.py > calc_out.txt"""
import math
H = 24.0; T = 4.0e-3                                   # frame height (mm) crossed by vertical curtains; example travel time (s)
v = H / 1000 / T; print(f"curtain speed v = 24 mm / 4 ms = {v:.1f} m/s  (Nikon FM2 1982: 3.6 ms, 6.7 m/s; Copal Square 1965: 7 ms -- Wikipedia 'Focal-plane shutter')")
for name, ex in (("1/1000 s", 1e-3), ("1/125 s", 1 / 125)):
    w = v * ex * 1000; print(f"{name}: slit width w = v*t = {v:.1f} m/s * {ex*1000:.2f} ms = {w:.1f} mm" + ("  >= 24 mm -> whole frame open" if w >= H else ""))
    print(f"   each row lit for {ex*1000:.2f} ms; first row opens at 0, last row closes at travel + exposure = {(T+ex)*1000:.2f} ms")
    if ex >= T: print(f"   whole frame fully open for exposure - travel = {(ex-T)*1000:.1f} ms")
print(f"fastest speed with the whole frame open at once (sync limit, this model) = travel time {T*1000:.0f} ms = 1/{1/T:.0f} s")
sweep = (T + 1e-3); f = 20.0
print(f"fan 20 rev/s (1200 rpm, example): rotation during the 1/1000 s sweep = 360 deg * {f} * {sweep*1000:.0f} ms = {360*f*sweep:.0f} deg; blur within one row = {360*f*1e-3:.1f} deg")
print(f"fan drawn slowed x40 -> 0.5 rev/s on screen; shutter drawn slowed x500 (1/125 s) and x1000 (1/1000 s)")
print(f"tip speed of a 140 mm blade at 20 rev/s = {2*math.pi*0.14*f:.1f} m/s")
# blade linkage check: outer pin radius 29 mm, sin(theta_max) = 25.1/29
import motion as m
print(f"linkage: theta spread = {math.degrees(m.THMAX):.2f} deg; blade spacing spread = {(m.R[1]-m.R[0])*m.SMAX:.2f} mm < blade height {m.BH} mm -> overlap {m.BH-(m.R[1]-m.R[0])*m.SMAX:.2f} mm")
