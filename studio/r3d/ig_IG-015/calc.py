"""IG-015 numbers: tennis ball stacked on a basketball, dropped together (1-D, sequential collisions: floor first, then ball-ball)."""
import math
M, m = 0.600, 0.058          # kg: basketball (FIBA size 7: 567-650 g), tennis ball (ITF: 56.0-59.4 g)
H = 1.0                      # m fall before the basketball touches the floor
g = 9.81
v = math.sqrt(2 * g * H); print(f"impact speed v = {v:.2f} m/s from {H} m; M/m = {M/m:.2f}")
def stack(e_floor, e_bb):
    u1 = e_floor * v; u2 = -v                     # basketball up after the floor, tennis ball still falling
    J = (1 + e_bb) * M * m / (M + m) * (u1 - u2)  # impulse
    return u2 + J / m, u1 - J / M
for name, ef, eb in [("perfect (elastic) balls", 1.0, 1.0), ("real-ball estimate", 0.766, 0.745)]:
    vt, vb = stack(ef, eb); print(f"{name}: tennis ball {vt/v:.2f} v -> rises {(vt/v)**2:.2f} m; basketball {vb/v:+.2f} v -> {max(vb,0)**2/(2*g):.2f} m")
vt, vb = stack(1, 1); KE0 = 0.5 * (M + m) * v * v; KE1 = 0.5 * m * vt * vt + 0.5 * M * vb * vb
print(f"energy check (elastic): before {KE0:.3f} J, after {KE1:.3f} J; share carried by the tennis ball {0.5*m*vt*vt/KE0*100:.0f} %")
print("limit M >> m: 3v -> 9x; three balls (each much lighter): 7v -> 49x")
print("FIBA bounce: 1.8 m (bottom) -> 1.2-1.4 m (top), d ~0.243 m -> e_floor =", round(math.sqrt((1.3 - 0.243) / 1.8), 3))
print("ITF rebound: 254 cm -> 135-147 cm -> e =", round(math.sqrt(1.41 / 2.54), 3), "(used for ball-ball, assumption)")
print("time to fall 1 m:", round(math.sqrt(2 * H / g), 3), "s; tennis ball 7 m flight up:", round(stack(1,1)[0] / g, 3), "s")
