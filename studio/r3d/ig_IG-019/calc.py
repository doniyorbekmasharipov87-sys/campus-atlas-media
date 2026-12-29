"""IG-019 numbers: flat vs curved steel tape (same steel, same thickness). Model blade: width 25 mm, thickness 0.15 mm,
transverse circular arc 3 mm deep (MP brief O01 model values). Second moment of area about the centroidal axis, by integration."""
import numpy as np, math
w, t, h = 25e-3, 0.15e-3, 3e-3
E, rho, g = 200e9, 7850, 9.81
I_flat = w * t**3 / 12
R = ((w / 2)**2 + h**2) / (2 * h); phi = math.asin((w / 2) / R)
th = np.linspace(-phi, phi, 200001); ds = np.full_like(th, R * (th[1] - th[0]))
y = R * np.cos(th); yc = np.sum(y * ds) / np.sum(ds); s_len = np.sum(ds)
I_curv = np.sum(t * (y - yc)**2 * ds) + s_len * t**3 / 12
q = rho * g * w * t
print(f"arc radius R = {R*1e3:.2f} mm, arc length {s_len*1e3:.2f} mm, centroid {(R-yc)*1e3:.2f} mm below the crown (depth {h*1e3:.1f} mm)")
print(f"I_flat = {I_flat*1e12:.4f} mm^4   I_curved = {I_curv*1e12:.3f} mm^4   ratio = {I_curv/I_flat:.0f}x")
print(f"weight per metre q = {q:.3f} N/m  ({q/g*1000:.1f} g/m)")
for L in (0.10, 0.20, 0.25, 0.30, 1.0):
    print(f"curved, L = {L:.2f} m: small-deflection tip drop qL^4/(8EI) = {q*L**4/(8*E*I_curv)*1e3:.2f} mm")

def elastica(L, EI, n=4000):
    """large-deflection cantilever under its own weight: theta'' = -(q/EI)(L-s) cos(theta), clamped horizontal, free tip; shooting on theta'(0)"""
    s = np.linspace(0, L, n); dsx = s[1] - s[0]
    def run(k0):
        th = np.zeros(n); k = k0
        for i in range(n - 1):
            k += -(q / EI) * (L - s[i]) * math.cos(th[i]) * dsx; th[i + 1] = th[i] + k * dsx
        return th, k
    lo, hi = -50.0, 0.0
    for _ in range(80):
        mid = (lo + hi) / 2; _, kend = run(mid)
        if kend < 0: lo = mid
        else: hi = mid
    th, _ = run((lo + hi) / 2)
    x = np.cumsum(np.cos(th)) * dsx; z = np.cumsum(np.sin(th)) * dsx
    return s, th, x, z
for L in (0.10, 0.22):
    s, th_, x, z = elastica(L, E * I_flat)
    print(f"flat, L = {L:.2f} m (large deflection): tip angle {math.degrees(-th_[-1]):.1f} deg, tip drop {-z[-1]*1e3:.1f} mm, reach {x[-1]*1e3:.1f} mm")
np.save("flat_elastica_22cm.npy", np.vstack(elastica(0.22, E * I_flat)))
