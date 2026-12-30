"""IG-027 numbers: lever / see-saw torque. Hanging brass weights on a beam pivoted at its centre (hang holes on the axle line)."""
import math
g = 9.81
mH, dH = 2.0, 0.10     # heavy 2 kg at 10 cm (left)
mL, dL = 1.0, 0.30     # light 1 kg at 30 cm (right)
tH, tL = mH*g*dH, mL*g*dL
print(f"torque heavy 2 kg x 10 cm = {mH*dH*100:.0f} kg*cm = {tH:.4f} N*m")
print(f"torque light 1 kg x 30 cm = {mL*dL*100:.0f} kg*cm = {tL:.4f} N*m  -> light side wins, ratio {tL/tH:.2f}")
print(f"balance distance for 1 kg: {mH*dH/mL*100:.1f} cm")
# beam: oak 800 x 40 x 18 mm, rho 700 kg/m3 (assumed), pivot at centroid
mb = 700*0.8*0.04*0.018; Ib = mb*0.8**2/12
I = Ib + mH*dH**2 + mL*dL**2
alpha = (tL-tH)/I; th_stop = math.radians(10.0)
t_stop = math.sqrt(2*th_stop/alpha)
print(f"beam mass {mb*1000:.0f} g, I_beam {Ib:.4f}, I_total {I:.4f} kg m2, net torque {tL-tH:.4f} N*m, alpha {alpha:.2f} rad/s2")
print(f"time to the 10 deg stop (real) {t_stop:.3f} s; slowed x4 on screen {4*t_stop:.2f} s")
d2 = 0.22; I2 = Ib + mH*dH**2 + mL*d2**2; a2 = (mL*g*d2 - tH)/I2
print(f"1 kg at 22 cm: torque {mL*g*d2:.4f} vs {tH:.4f}, alpha {a2:.2f}, time to stop {math.sqrt(2*th_stop/a2):.2f} s real")
# brass hook weights (rho 8.4 g/cm3): body cylinders
for m,R,H in ((2.0,0.031,0.080),(1.0,0.025,0.064)): print(f"{m} kg body R {R*1000:.0f} mm H {H*1000:.0f} mm -> {math.pi*R*R*H*8400:.2f} kg brass (+ neck/knob)")
