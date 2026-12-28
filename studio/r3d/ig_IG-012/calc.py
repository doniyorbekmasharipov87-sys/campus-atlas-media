"""IG-012 numbers: how high can air push water up a straw? (sea-level standard atmosphere, fresh water)"""
g = 9.80665; P0 = 101325.0            # m/s^2, Pa (standard atmosphere)
rho = 1000.0                           # kg/m3 (simple model)
for h in (1, 5, 10, 20): print(f"{h:2d} m of water needs {rho*g*h/1000:6.1f} kPa of push")
print(f"perfect vacuum, rho 1000: h_max = {P0/(rho*g):.2f} m")
rho20, pv20 = 998.2, 2338.8            # water at 20 C: density, vapour pressure (LibreTexts S3 table)
print(f"20 C water, vapour above the column: h_max = {(P0-pv20)/(rho20*g):.2f} m")
print(f"20 m straw: needs {rho*g*20/1000:.1f} kPa, air gives {P0/1000:.1f} kPa -> short by {(rho*g*20-P0)/1000:.1f} kPa")
