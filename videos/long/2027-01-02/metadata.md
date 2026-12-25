**Title:** How a Heat Pump Works: 1 kWh In, 4 kWh of Heat Out (3D, Real Numbers)

**Description:**
One kilowatt-hour of electricity goes in, four kilowatt-hours of heat come out. Is a heat pump breaking the laws of physics? No — it does not make heat, it moves it. We modelled a real refrigeration cycle (propane, R290) and follow the refrigerant through a 3D heat pump: from the cold winter air, through the boiling evaporator, the compressor, the condenser coil in a water tank and the expansion valve — and then we look at the physical limit.

0:00 1 kWh in, 4 kWh out?
0:11 An electric heater: 1 in, exactly 1 out
0:24 The missing three come from the outside air
0:39 Boiling at −8 °C: colder than winter air
0:53 The compressor: 3.7 → 13.7 bar, 63 °C
1:10 The condenser: 3 + 1 = 4 kWh into the water
1:26 The expansion valve: flash to −8 °C
1:37 The limit: Carnot 8.8, our model about half
1:55 It moves heat uphill — and thank you!

THE CALCULATION (own cycle model, CoolProp property data)
• Assumed conditions: outside air 0 °C, heating water 35 °C; refrigerant boils at −8 °C (8 K below the air) and condenses at 40 °C (5 K above the water); 5 K superheat, 3 K subcooling; compressor isentropic efficiency 0.70
• Pressures: 3.69 bar → 13.69 bar (ratio 3.71); discharge gas 63.1 °C; after the valve −8 °C with 30.7 % vapour
• Per kilogram of refrigerant: heat taken from outside q_C = 275.8 kJ, compressor work w = 90.3 kJ, heat into the water q_H = 366.2 kJ (q_C + w = q_H)
• COP = q_H / w = 4.05 (typical heat pumps ≈ 4, IEA). Per 1 kWh of electricity: 3 kWh from outside + 1 kWh of work = 4 kWh of heat
• An electric resistance heater has COP = 1: all electricity becomes heat, never more
• Air needed for 3 kWh: 10.8 MJ / (1005 J/(kg·K) × 5 K) = 2149 kg = 1664 m³ of air at 0 °C cooled by 5 K
• Carnot limit COP_max = T_H / (T_H − T_C) = 308.15 K / 35 K = 8.8 at 0 °C outside (7 °C: 11.0 · −7 °C: 7.3 · −15 °C: 6.2); our model 4.8 / 4.05 / 3.5 / 3.0 → about half of the limit; colder air = bigger temperature lift = lower COP

ASSUMPTIONS
Generic heat pump of our own design, no brand; simplified split layout (the condenser coil sits in the water tank). Only the compressor's shaft work is counted — fan, motor, pump and defrost losses are left out, so real seasonal values are lower. Refrigerant flow, bubbles and rings are schematic and shown in slow motion (labelled); the fan is slowed ×1/5; the compressor and valve are magnified. 1 cube = 1 kWh. Nothing here is a lab measurement or a simulation of a real product — it is a textbook cycle calculation with real property data.

SOURCES
IEA — The Future of Heat Pumps (how a heat pump works, typical COP): https://www.iea.org/reports/the-future-of-heat-pumps/executive-summary
The Open University, OpenLearn — Energy in buildings, 4.3.1 Heat pumps (ideal COP T_H/(T_H − T_C)): https://www.open.edu/openlearn/
Bell, Wronski, Quoilin, Lemort (2014), CoolProp — thermophysical property library, Ind. Eng. Chem. Res. 53(6): http://www.coolprop.org/
Own calculation (Python): R290 vapour-compression cycle.

Original 3D animation (Blender Cycles, 960×540 rendered, upscaled to 1080p), AI narration, natural sound effects, no music.

Thank you for watching! If you learned something new, a like and a subscribe truly help our small team make the next film. Which machine should we open up next? Tell us in the comments.

#physics #engineering #heatpump

**Tags:** how a heat pump works, heat pump, COP, coefficient of performance, refrigeration cycle, Carnot limit, thermodynamics, compressor, evaporator, condenser, expansion valve, R290, propane heat pump, physics, engineering, 3D animation
