"""IG-003 numbers: rolling without slipping, 700x25C road wheel (ETRTO 25-622) at 18 km/h."""
import math
v = 18 / 3.6                      # m/s
r = (622 + 2 * 25) / 2 / 1000     # outer radius of a 25-622 tyre (nominal), m
w = v / r
print(f"v = {v:.3f} m/s; r = {r:.3f} m (diameter {2*r*1000:.0f} mm)")
print(f"omega = {w:.2f} rad/s = {w*60/2/math.pi:.1f} rpm = {w/2/math.pi:.3f} rev/s; one turn = {2*math.pi*r:.3f} m")
for name, d in (("top", r), ("hub", 0.0), ("contact", -r)):
    vx = v + w * d                # v_point = v_hub + omega x r  (rim point at height d above the hub)
    print(f"{name:8s} speed = {vx:.3f} m/s = {vx*3.6:.1f} km/h")
print(f"contact point acceleration (upward, centripetal) = v^2/r = {v*v/r:.1f} m/s^2")
dt = 1 / 60
print(f"photo 1/60 s: top moves {2*v*dt*100:.1f} cm, hub {v*dt*100:.1f} cm")
th = w * dt / 2                   # contact point over +-1/120 s: cycloid x = r(th - sin th), y = r(1 - cos th)
print(f"contact point over 1/60 s: dx = {2*r*(th-math.sin(th))*1000:.3f} mm, dy = {r*(1-math.cos(th))*1000:.2f} mm (sharp)")
# 45 cm from the hub on a spoke? spokes end at the rim (r_rim ~ 0.311). point at height y above contact: speed = w * distance to contact
for d_ in (0.05, 0.10, 0.30, 2 * r):
    print(f"point {d_*100:.0f} cm from the contact point moves at {w*d_*3.6:.1f} km/h")
# train follow-up (pinned comment only): flange 30 mm below the rail head, tread radius 0.46 m, 100 km/h
vt, rt, fl = 100 / 3.6, 0.46, 0.03
print(f"train 100 km/h, tread r {rt} m, flange tip {fl*1000:.0f} mm below the rail: {vt*(1-(rt+fl)/rt)*3.6:.1f} km/h (negative = backwards)")
