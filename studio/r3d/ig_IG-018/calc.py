"""IG-018 numbers. OpenStax University Physics Vol.2 Table 1.2: alpha brass 19e-6/K, steel 12e-6/K; OpenStax College Physics Table 5.3: E brass 9.0e10 Pa, steel 20e10 Pa.
Bimetal curvature: Timoshenko (1925) 'Analysis of bi-metal thermostats', J. Opt. Soc. Am. 11, 233."""
aB, aS = 19e-6, 12e-6; L = 0.100; dT = 40.0
print(f"brass dL = {aB*L*dT*1e6:.1f} um, steel dL = {aS*L*dT*1e6:.1f} um, difference {(aB-aS)*L*dT*1e6:.1f} um")
EB, ES = 9.0e10, 20e10; t1 = t2 = 0.25e-3; h = t1 + t2; m = t1 / t2; n = EB / ES
k = 6 * (aB - aS) * dT * (1 + m) ** 2 / (h * (3 * (1 + m) ** 2 + (1 + m * n) * (m * m + 1 / (m * n))))
print(f"strip 2 x 0.25 mm: curvature {k:.3f} 1/m, radius {1/k:.2f} m, tip deflection of a 100 mm cantilever {k*L*L/2*1e3:.2f} mm")
print(f"display exaggeration for growth: x200 -> brass {aB*L*dT*200*1e3:.1f} mm, steel {aS*L*dT*200*1e3:.1f} mm on a 100 mm strip")
