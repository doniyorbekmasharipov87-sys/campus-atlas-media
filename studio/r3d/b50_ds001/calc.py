"""Calculation ledger for CAE-B50-DS001 chain fountain (Biggins & Warner steady-state model). SI units. python3 calc.py > calc_out.txt"""
import math
g = 9.81
h1 = 1.00                     # drop from the pickup point to the floor (our choice, brief: 1 m)
alpha, beta = 0.12, 0.11      # best fit for a 4.5 mm brass ball chain (Biggins, arXiv:1401.5810, 1.72 m drop)
k = 1 - alpha - beta
v = math.sqrt(g * h1 / k)                                   # B&W: v^2 = g h1 / (1 - alpha - beta)
h2_vert = alpha * h1 / k                                    # B&W: h2/h1 = alpha/(1-alpha-beta)  (vertical legs, upper bound)
c = alpha * v * v / g                                       # height above the pickup where the arch compression vanishes (= h2_vert)
a = 0.015                                                   # our arch: catenary parameter (apex radius of curvature) 15 mm
h2 = c - a                                                  # apex height of this arch
b = a * math.acosh(c / a)                                   # pickup -> apex horizontal offset
w = b + a * math.acosh((c + h1) / a)                        # pickup -> floor landing horizontal offset
th_p = math.asin(a / c)                                     # take-off angle from vertical: a = c sin(theta_p)
h2_formula = alpha * h1 * (1 - math.sin(th_p)) / k          # Biggins (EPL): h2 = alpha h1 (1 - sin theta_p)/(1 - alpha - beta)
print(f"1-alpha-beta = {k:.3f}")
print(f"v = sqrt(g h1/(1-a-b)) = sqrt({g}*{h1}/{k:.2f}) = {v:.3f} m/s")
print(f"h2 (vertical legs) = alpha h1/(1-a-b) = {h2_vert:.4f} m")
print(f"c = alpha v^2/g = {c:.4f} m (equal to h2 vertical: {abs(c-h2_vert)<1e-12})")
print(f"arch a = {a} m -> apex h2 = c - a = {h2:.4f} m ; check vs (1 - sin th_p) formula: {h2_formula:.4f} m")
print(f"take-off angle from vertical = {math.degrees(th_p):.2f} deg ; apex offset b = {b*1000:.1f} mm ; floor landing offset w = {w*1000:.1f} mm")
print(f"tensions (in units of lambda v^2): above pile T = 1-alpha = {1-alpha:.2f}, pile push R = alpha = {alpha:.2f}, at floor T = beta = {beta:.2f}")
print(f"energy bound alpha+beta < 1/2: {alpha+beta:.2f}")
# rigid-link pickup model (B&W): link = rod mass m, length bl, inertia I; lifted at one end
for name, Ifac in (("3 beads (ends+middle): I = m b^2/6", 1/6), ("uniform rod: I = m b^2/12", 1/12)):
    R_over_ma = 0.5 * (1 - Ifac / 0.25)
    far = 1 - 0.25 / Ifac                                   # far-end velocity / centre velocity for a free link given an impulse at one end
    print(f"{name}: R = 1/2 m a (1 - I/(m b^2/4)) = {R_over_ma:.4f} m a ; free link far-end speed = {far:+.2f} x centre speed")
p = 0.006                                                   # bead pitch (4.5 mm ball + gap)
print(f"bead pitch {p*1000} mm -> {v/p:.0f} beads/s at full speed ; per 60 fps frame {v/60*1000:.1f} mm = {v/60/p:.1f} pitches")
for sl in (4, 24, 40): print(f"slow x{sl}: {v/sl/60*1000:.2f} mm per frame = {v/sl/60/p:.2f} pitch")
