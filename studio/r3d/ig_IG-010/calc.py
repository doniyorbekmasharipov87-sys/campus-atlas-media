"""IG-010 numbers: P-trap geometry of the 3D model (1 1/2-inch trap) and the U-tube slosh period. Run: python3 calc.py > calc_out.txt"""
import math
RO, RI = 0.020, 0.0175            # pipe outer / inner radius (m): 40 mm OD, 35 mm ID (1 1/2" trap, nominal)
XL, XR, RB, ZB = 0.0, 0.09, 0.045, 0.44   # inlet leg x, outlet leg x, U-bend centre-line radius, bend centre z
ZARM = 0.50                       # horizontal arm centre-line z
weir = ZARM - RI                  # crown weir = inner floor of the arm
dip = ZB - (RB - RI)              # top inner surface of the U bottom
print(f"crown weir z = {weir:.4f} m, dip z = {dip:.4f} m, trap seal depth = {(weir-dip)*100:.1f} cm (code: 2-4 in = 5.1-10.2 cm, IPC 1002.4)")
Lw = 2 * (weir - ZB) + math.pi * RB  # water column length along the centre line (static, both legs at the weir)
print(f"water column length {Lw:.3f} m; U-tube slosh period T = 2*pi*sqrt(L/2g) = {2*math.pi*math.sqrt(Lw/2/9.81):.2f} s")
A = math.pi * RI**2; print(f"water held in the seal ~ {A*Lw*1000:.2f} L (cross-section {A*1e4:.2f} cm2 x {Lw*100:.0f} cm)")
print(f"inches: 2 in = {2*2.54:.2f} cm, 4 in = {4*2.54:.2f} cm")
