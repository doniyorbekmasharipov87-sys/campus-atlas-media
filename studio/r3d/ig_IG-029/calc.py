"""IG-029 numbers: mixing temperature (energy balance, same water, no losses) and the disc model (discs.py)."""
from discs import state, slide, HOT, COLD, OUT, T_HOT, T_COLD
mix = lambda qh, qc: (qh * T_HOT + qc * T_COLD) / (qh + qc)
print("equal flows (60 + 10) / 2 =", mix(1, 1), "°C")
print("3/4 cold, 1/4 hot =", mix(1, 3), "°C")
print("hole areas mm2 hot/cold/out:", round(HOT.area, 2), round(COLD.area, 2), round(OUT.area, 2))
print("full lift 19.47 deg -> slide", round(slide(19.47), 2), "mm (stem 15 mm below the pivot)")
for a, p in ((0, 0), (9, 0), (19.47, 0), (19.47, -25), (19.47, 25)):
    s = state(a, p); print(f"lift {a:5.2f} turn {p:+4d}: open hot {s['a_hot']:.1f} cold {s['a_cold']:.1f} mm2, model T {s['T'] if s['T'] is None else round(s['T'],1)} °C")
