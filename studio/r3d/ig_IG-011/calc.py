"""IG-011 numbers: floating ice in a brim-full glass of fresh water (ideal: same temperature, no evaporation)."""
rho_ice, rho_w, rho_sea = 0.917, 1.000, 1.026          # g/mL (Reading 2015 blog values; ice 917 kg/m3)
m = 100.0                                               # g of ice
V_ice = m / rho_ice                                     # volume of the cube
V_sub = m / rho_w                                       # Archimedes: displaced water has the ice's weight
V_melt = m / rho_w                                      # meltwater volume
print(f"ice {V_ice:.1f} mL, under water {V_sub:.1f} mL ({V_sub/V_ice*100:.1f} %), above {V_ice-V_sub:.1f} mL ({(V_ice-V_sub)/V_ice*100:.1f} %)")
print(f"meltwater {V_melt:.1f} mL -> level change {V_melt-V_sub:.1f} mL = 0")
print(f"ice lighter than water by {(1-rho_ice/rho_w)*100:.1f} %")
# sea ice (follow-up): floats in sea water, meltwater is fresh
V_sub_sea = m / rho_sea
print(f"in sea water: displaces {V_sub_sea:.1f} mL, melts to {V_melt:.1f} mL fresh -> +{V_melt-V_sub_sea:.1f} mL ({(V_melt/V_sub_sea-1)*100:.1f} % of displaced)")
