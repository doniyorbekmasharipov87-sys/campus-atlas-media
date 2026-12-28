"""IG-013 numbers: traction lift with counterweight (ideal: no friction, rope mass and efficiency neglected). Run: python3 calc.py > calc_out.txt"""
g, v = 9.81, 1.0                 # m/s^2, rated speed 1.0 m/s (typical low-rise passenger lift; model value)
car, Q = 1000.0, 1000.0          # car + sling mass (model), rated load 1000 kg (EN 81-20 table: 1000 kg = 13 persons)
bal = 0.50                       # counterweight = car + 40-50 % of rated load (TK Elevator); this model: 50 %
cw = car + bal * Q
print(f"counterweight = {car:.0f} + {bal:.0%} x {Q:.0f} = {cw:.0f} kg")
for name, load in (("empty", 0.0), ("half load", 500.0), ("full", Q)):
    d = (car + load) - cw        # >0: car side heavier
    P = abs(d) * g * v / 1000
    down = "motor BRAKES (can regenerate)" if d > 0 else ("motor DRIVES (lifts the counterweight)" if d < 0 else "balanced: motor only overcomes friction")
    up = "motor DRIVES (lifts the car side)" if d > 0 else ("motor BRAKES (can regenerate)" if d < 0 else "balanced")
    print(f"{name:9s}: car side {car+load:.0f} kg vs cw {cw:.0f} kg -> unbalance {d:+.0f} kg, |m g v| = {P:.2f} kW | going DOWN: {down} | going UP: {up}")
print(f"5 kW ~ {4.905/2.0:.1f} electric kettles of 2 kW (not shown)")
