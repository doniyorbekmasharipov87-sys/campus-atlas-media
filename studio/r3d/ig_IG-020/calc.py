"""IG-020 number ledger: the model numbers used on screen and in the caption (python3 calc.py > calc_out.txt)."""
import math
from motion import *
print("Rules quoted (UN Regulation No. 16 = EU Decision 2018/629, 07 series suppl. 2):")
print("  6.2.5.3.1.2 type 4: must NOT lock below 0.8 g strap acceleration (4N: 1.0 g)")
print("  6.2.5.3.2  multiple sensitivity incl. strap: must lock at >= 3.0 g strap acceleration")
print("  6.2.5.3.3  strap movement before locking <= 50 mm")
print("  6.2.5.3.1.1 vehicle-sensitive: locked by 0.45 g vehicle deceleration (type 4; 4N 0.85 g)")
print("  US FMVSS 209 S4.3(j): lock before 25 mm at 0.7 g; webbing-sensitive must not lock before 51 mm at <= 0.3 g")
print(f"0.8 g = {0.8*G:.2f} m/s^2, 3 g = {3*G:.1f} m/s^2, 0.45 g = {0.45*G:.2f} m/s^2")
print('model trigger (disc lag starts) 1.2 g, inside the 0.8..3.0 g window (illustrative)')
print(f"geometry: webbing 48 mm x 1.1 mm, spool core r {R0*1000:.0f} mm, roll r {coil_r(0.03)*1000:.1f} mm (payout 0.03 m) .. {coil_r(0.70)*1000:.1f} mm (0.70 m)")
print(f"ring {NT} teeth (pitch {360/NT:.0f} deg), disc {DISC_NT} teeth; pawl tip r {tip_polar(0)[0]*1000:.1f} -> {tip_polar(BETA_MAX)[0]*1000:.1f} mm vs tooth tip r {RING_TIP*1000:.1f} mm")
t_l, mm = EV["hook"]
print(f"hook yank 6 g from 0.06 m/s: lock after {mm:.1f} mm of webbing, {1000*(t_l-T_YANK0):.1f} ms (pawl swing 6 ms + turn to next face)")
print(f"rules demo 3.5 g from rest: lock after {EV['rule'][1]:.1f} mm, {1000*EV['rule'][4]:.1f} ms (both << 50 mm)")
print(f"worst case for this model: one tooth pitch at r 27 mm = {2*math.pi/NT*0.027*1000:.1f} mm + swing travel")
print(f"gentle pull 0.06 m/s^2 = {0.06/G:.4f} g; rules glide 0.12 m/s at 0 g (constant speed = zero acceleration)")
print(f"vehicle sensor: ball r {BALL_R*1000:.1f} mm in a {math.degrees(CONE):.0f} deg cone, rolls {BALL_TRAVEL*1000:.1f} mm, lever finger r {lever_tip_r(0)*1000:.1f} -> {lever_tip_r(1)*1000:.1f} mm vs disc tooth tip {DISC_TR*1000:.1f} mm")
print(f"  (a ball in a cone of slope a starts to climb when deceleration > g*tan(a): tan({math.degrees(CONE):.0f}) = {math.tan(CONE):.2f} g in this model geometry; real sensors are tuned to the 0.45 g limit)")
