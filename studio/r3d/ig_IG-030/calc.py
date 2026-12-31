"""IG-030 numbers. n(water, 20 C, visible) = 1.333 (OpenStax University Physics Vol 3, Table 1.1).
Near-vertical view: apparent depth h' = h / n (LibreTexts Tatum 'Real and Apparent Depth'; schoolphysics 'Swimming pool': 2.0 m -> 1.503 m).
Oblique view (meridional rays, same source): h/h' = n cos(tw) / sqrt(1 - n^2 sin^2 tw) = n cos(tw)/cos(ta), with sin(ta) = n sin(tw)."""
import math
n = 1.333; h = 2.0
print(f"straight down: {h} m / {n} = {h/n:.3f} m  (looks {100*(1-1/n):.0f} % closer)")
for ta in (0, 30, 45, 60, 70):
    a = math.radians(ta); w = math.asin(math.sin(a) / n)
    hp = h * math.cos(a) / (n * math.cos(w)) if ta else h / n
    print(f"view {ta:2d} deg from vertical: angle in water {math.degrees(w):5.1f} deg, apparent depth {hp:.3f} m")
print("stripe 25 cm under water, straight down, looks", round(25 / n, 1), "cm")
print("fish: object 1.0 m above water seen from below at near-vertical appears", n * 1.0, "m above (farther)")
