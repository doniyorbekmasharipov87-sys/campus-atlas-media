"""IG-023 number ledger: coned wheelset on a curve (ideal cones, pure rolling, no creep/suspension)."""
import math
r0 = 0.460      # nominal rolling radius (m), typical 920 mm wheel
b = 0.75        # half the distance between the two rolling contacts (m) (~1.5 m for standard gauge 1435 mm)
gam = 1 / 20    # tread cone slope 1:20 (classic coned tread)
R = 1000.0      # curve radius at the track centre (m)
L = 1000.0      # curve length along the centre line (m)
dL = L * (R + b) / R - L * (R - b) / R
print(f"outer rail - inner rail over {L:.0f} m: {dL:.3f} m")
need = (R + b) / (R - b)
dr = r0 * 2 * b / R                     # small-angle: r_out - r_in
y = r0 * b / (gam * R)                  # lateral shift for pure rolling
ro, ri = r0 + gam * y, r0 - gam * y
print(f"needed ratio {need:.7f}; radii {ro*1000:.3f} / {ri*1000:.3f} mm -> ratio {ro/ri:.7f}; diff {dr*1000:.3f} mm; shift y = {y*1000:.2f} mm")
rev = L / (2 * math.pi * r0)
print(f"wheel revolutions over the curve {rev:.1f}; outer travel/rev {2*math.pi*ro:.5f} m, inner {2*math.pi*ri:.5f} m")
ymax = 0.0098   # flange meets the gauge corner at 9.8 mm in this model (motion.FLANGE_Y, 2D section check)
print(f"with ~{ymax*1000:.0f} mm flange clearance: pure rolling only for R >= {r0*b/(gam*ymax):.0f} m (ideal cones)")
lam = 2 * math.pi * math.sqrt(r0 * b / gam)
print(f"Klingel kinematic wavelength on straight track: {lam:.1f} m")
# rigid cylinders (no cone): slip over the 1 km curve
print(f"cylindrical wheels: {dL/2:.2f} m of slip per wheel relative to the axle over the curve (outer slides back, inner forward)")
