"""IG-002 numbers: ideal doubling of a 0.1 mm sheet, Gallivan single-direction strip length, scale references."""
import math
t = 0.1e-3                                    # m, 80 g/m² copy paper ≈ 0.1 mm (500-sheet ream ≈ 50 mm)
for n in (1, 2, 3, 4, 5, 6, 7, 10, 12, 14, 17, 20, 41, 42):
    h = t * 2 ** n; print(f"n={n:2d} layers={2**n:>14,d} height={h:.6g} m")
L = lambda n, t: math.pi * t / 6 * (2 ** n + 4) * (2 ** n - 1)   # Gallivan (U Michigan page), single direction
print("strip for 20 folds:", round(L(20, t) / 1000), "km ; /Earth circumference 40075 km =", round(L(20, t) / 1000 / 40075, 2))
print("strip for 7 folds:", round(L(7, t), 3), "m ; 12 folds:", round(L(12, t)), "m")
print("A4 footprint after 20 folds (mm²):", 210 * 297 / 2 ** 20)
print("storeys at 3.5 m:", round(t * 2 ** 20 / 3.5, 1), "; Moon 384400 km: 2^41 ->", t * 2 ** 41 / 1000, "km, 2^42 ->", t * 2 ** 42 / 1000, "km")
