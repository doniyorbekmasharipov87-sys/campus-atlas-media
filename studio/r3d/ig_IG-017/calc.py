"""IG-017 numbers: pin-jointed shelf frame (loose screws = hinges). Post spacing W, pin height H (centre lines)."""
import math
W, H, DX = 0.80, 1.80, 0.10           # m; DX = how far the top sways sideways
L0 = math.hypot(W, H)
th = math.asin(DX / H); top = (W + DX, H * math.cos(th))
L1 = math.hypot(*top); L2 = math.hypot(top[0] - 2 * W + W, top[1])   # other diagonal: from (W,0) to (DX, Hcos)
L2 = math.hypot(W - DX, H * math.cos(th))
E, fy = 210e9, 235e6                  # steel: EN 1993-1-1 3.2.6 E = 210 000 N/mm2; S235 fy = 235 N/mm2
eps_y = fy / E
print(f"diagonal L0 = {L0*1000:.1f} mm")
print(f"sway {DX*100:.0f} cm: post tilt {math.degrees(th):.2f} deg, top drops {H*(1-math.cos(th))*1000:.1f} mm")
print(f"diagonal A (stretched) = {L1*1000:.1f} mm -> +{(L1-L0)*1000:.1f} mm ({(L1/L0-1)*100:.2f} %)")
print(f"diagonal B (squeezed) = {L2*1000:.1f} mm -> {(L2-L0)*1000:.1f} mm")
print(f"steel yield strain {eps_y*100:.3f} % -> elastic stretch of the diagonal before yield {eps_y*L0*1000:.2f} mm")
print(f"ratio needed/available {(L1-L0)/(eps_y*L0):.0f}x")
# Maxwell count in the plane: rigid needs bars >= 2*joints - 3
for name, b, j in (("rectangle", 4, 4), ("rectangle + 1 diagonal", 5, 4), ("triangle", 3, 3)):
    print(f"{name}: bars {b}, joints {j}, needed 2j-3 = {2*j-3} -> {'rigid' if b >= 2*j-3 else f'{2*j-3-b} free motion(s)'}")
# extra shelf (option A), pinned to the same continuous posts at height h: its two pins move by the same (h sin th, h cos th),
# so its length stays exactly W for every tilt -> it allows the sway (does not stop it)
for h in (0.6, 0.9, 1.2):
    l = math.hypot((W + h * math.sin(th)) - (h * math.sin(th)), 0.0)
    print(f"extra shelf at h = {h} m: length at {math.degrees(th):.2f} deg tilt = {l*1000:.1f} mm (unchanged) -> sway still free")
