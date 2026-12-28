"""IG-009 numbers: suction cup on glass. F = (p_out - p_in) * A (Tiwari & Persson 2019, arXiv 1905.09042; Purdue demo 2A-01)."""
import math
p0 = 101.325e3            # standard atmosphere, Pa
g = 9.80665
R = 0.030                 # sealed circle radius (6 cm cup)
A = math.pi * R ** 2
print(f"A = {A*1e4:.2f} cm^2")
F = p0 * A; print(f"perfect vacuum: F = {F:.1f} N = {F/g:.1f} kg-force")
print(f"air pressure = {p0/g/1000:.2f} tonnes-force per m^2 = {p0/g/1e4:.3f} kg-force per cm^2")
# model of this animation: pressed cavity volume V_p at p0, released sealed volume V_s = 2 V_p (paraboloid cavity: V ~ pi R^2 h / 2, h 2 mm -> 4 mm)
hp, hs = 2.0, 4.0; p_in = p0 * hp / hs
print(f"model: cavity h {hp} -> {hs} mm (V x{hs/hp:.0f}, Boyle) -> p_in = {p_in/1e3:.1f} kPa, grip {(p0-p_in)*A:.1f} N = {(p0-p_in)*A/g:.1f} kg-force")
m = 0.200; W = m * g; prel = p_in + W / A
print(f"200 g weight: {W:.2f} N; in the jar the cup lets go when outside pressure < {prel/1e3:.1f} kPa")
print(f"paper check, r = 19 mm cup ideal: {math.pi*0.019**2*100e3:.0f} N (paper: ~113 N; measured max ~9 kg)")
H = 0.070; print(f"fall {H*1000:.0f} mm: {math.sqrt(2*H/g):.3f} s = {math.sqrt(2*H/g)*60:.1f} frames at 60 fps")
print("Moon: essentially no atmosphere -> no outside push -> a suction cup cannot hold (NASA Moon fact sheet: surface pressure ~3e-15 bar)")
