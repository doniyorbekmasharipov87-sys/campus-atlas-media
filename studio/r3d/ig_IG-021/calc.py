"""IG-021 number ledger: recomputes every number used on screen / in the voice / caption from the model geometry."""
import math
from motion import P, ANG, H, SPEED, V, NSTEP, LOOP, RL, RU, RS, FLAT, XT1, COMB_T, X_TOP, COMB_B
print(f"step pitch along the chain (= flat tread depth): {P*100:.0f} cm (KONE planning guide: 3 flat steps = 1200 mm)")
print(f"rise per step at 30 deg: {P*100:.0f} cm x sin 30 = {P*math.sin(ANG)*100:.1f} cm; horizontal advance {P*math.cos(ANG)*100:.1f} cm")
print(f"at 35 deg (EN 115-1 limit for <= 6 m rise, <= 0.5 m/s): {P*math.sin(math.radians(35))*100:.1f} cm; at 60 deg it would be {P*math.sin(math.radians(60))*100:.1f} cm")
print(f"trailer wheel offset V = {V} m -> vertical gap of the two wheel lines: slope {(V[1]-V[0]*math.tan(ANG))*100:.1f} cm, flat {V[1]*100:.1f} cm")
print(f"speed {SPEED} m/s -> one step passes every {P/SPEED:.2f} s; a chain roller seats on the sprocket every {P/3/SPEED:.3f} s")
print(f"model: rise {H} m, transition radii lower {RL} m / upper {RU} m (EN 115-1 min 1.0 m at <= 0.5 m/s), turnaround pitch radius {RS:.4f} m (24 teeth x 133.3 mm)")
print(f"steps {NSTEP}, loop {LOOP:.2f} m; flat run before the top comb {COMB_T - X_TOP:.2f} m = {(COMB_T - X_TOP)/P:.1f} steps (min 2 = 0.8 m)")
