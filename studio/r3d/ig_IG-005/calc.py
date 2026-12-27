"""IG-005 numbers: open fridge in a closed kitchen (steady state, compressor running nonstop). Model example, not a measurement."""
W = 100.0                 # W, electrical input of the compressor while running (model example; household fridges ~100-200 W running)
COP = 2.0                 # refrigerator COP (OpenStax: real refrigerators 2 to 6)
Qc = COP * W              # heat pulled from the room air that flows into the open cabinet
Qh = Qc + W               # heat released at the back (OpenStax: Qh = Qc + W)
net = Qh - Qc
print(f"W = {W:.0f} W, COP = {COP}, Qc = {Qc:.0f} W (front, taken from the room), Qh = {Qh:.0f} W (back, given to the room)")
print(f"net to the room = -{Qc:.0f} + {Qh:.0f} = +{net:.0f} W = W (all electricity ends up as heat)")
for cop in (2, 3, 4, 6):
    print(f"  COP {cop}: front -{cop*W:.0f} W, back +{cop*W+W:.0f} W, net +{W:.0f} W")
print(f"one day: {net*24/1000:.1f} kWh of heat = {net*24*3600/1e6:.2f} MJ")
