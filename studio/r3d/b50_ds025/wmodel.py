"""Physics model of the washing-machine Short (CAE-B50-DS025): unbalanced vertical-axis basket on a soft suspension
(Jeffcott whirl, steady state) + a liquid balance ring whose free surface is the rotating-frame paraboloid.
Units: mm, kg, s.  python3 wmodel.py  -> calculation ledger (wmodel_out.txt)."""
import math, cmath
import numpy as np
G = 9810.0                     # mm/s^2
M_U, R_U = 0.5, 200.0          # wet towel lump: 0.5 kg, centroid 200 mm from the basket axis (assumption)
M_ROT = 15.0                   # basket + wet laundry, rotating (assumption)
FN, ZETA = 2.5, 0.2            # suspension resonance 2.5 Hz (150 rpm) and damping ratio (assumptions)
RHO = 1.2e-6                   # salt water 1200 kg/m^3 -> kg/mm^3 (assumption)
RI, RO, HC = 228.0, 262.0, 50.0   # ring channel inside walls (radius from the basket axis O) and height
VOL = 6.0e5                    # 0.6 L of salt water
M_F = RHO * VOL
NR, NA = 56, 160
RHOS = np.linspace(RI, RO, NR); THS = np.linspace(0, 2 * math.pi, NA, endpoint=False)
PR, PT = np.meshgrid(RHOS, THS)                      # [NA, NR]
DA = (RO - RI) / (NR - 1) * (2 * math.pi / NA)
WR = np.ones(NR); WR[0] = WR[-1] = 0.5               # trapezoid weights along the radius


def omega(rpm): return 2 * math.pi * rpm / 60.0


def heights(rpm, c):
    """liquid column height (0..HC) over the ring grid; c = complex position of the spin axis C relative to the ring centre O
    (rotating frame, towel on +x). Liquid fills z < z0 + w^2 d^2 / 2g, d = distance from the spin axis."""
    k = omega(rpm) ** 2 / (2 * G)
    d2 = (PR * np.cos(PT) - c.real) ** 2 + (PR * np.sin(PT) - c.imag) ** 2
    vol = lambda z0: np.sum(np.clip(z0 + k * d2, 0, HC) * PR * WR) * DA
    lo, hi = -k * d2.max() - 10, HC + 10
    for _ in range(60):
        m = (lo + hi) / 2
        if vol(m) > VOL: hi = m
        else: lo = m
    return np.clip((lo + hi) / 2 + k * d2, 0, HC), (lo + hi) / 2, k


def fluid_moment(h):
    """first moment of the liquid about O (kg mm, complex)."""
    w = h * PR * WR * DA * RHO
    return complex(np.sum(w * PR * np.cos(PT)), np.sum(w * PR * np.sin(PT)))


def H(rpm):
    r = omega(rpm) / (2 * math.pi * FN)
    return r * r / complex(1 - r * r, 2 * ZETA * r)


def state(rpm, liquid=True, it=80):
    """steady whirl: Z = displacement of the basket centre O from the spin axis C (rotating frame, mm, complex);
    returns Z, liquid heights (or None), fluid moment, (z0, k) of the free surface."""
    Mt = M_ROT + M_U + (M_F if liquid else 0.0); Z = 0j; h = None; mf = 0j; z0 = k = 0.0
    for _ in range(it if liquid else 1):
        if liquid: h, z0, k = heights(rpm, -Z); mf = fluid_moment(h)
        Zn = H(rpm) * (M_U * R_U + mf) / Mt
        Z = Zn if not liquid else 0.6 * Z + 0.4 * Zn
    return Z, h, mf, (z0, k)


if __name__ == "__main__":
    out = []
    p = lambda *a: (print(*a), out.append(" ".join(str(x) for x in a)))
    w = omega(600); F = M_U * R_U / 1000 * w * w
    p(f"omega(600 rpm) = 2*pi*600/60 = {w:.3f} rad/s ; {600/60:.0f} rev/s")
    p(f"F = m r w^2 = {M_U} kg * {R_U/1000} m * {w:.3f}^2 = {F:.1f} N  (= weight of {F/9.81:.1f} kg)")
    p(f"F at 300 rpm = {M_U*R_U/1000*omega(300)**2:.1f} N (x1/4)")
    p(f"salt water: {VOL/1e6:.2f} L -> {M_F:.3f} kg ; still depth {VOL/(math.pi*(RO**2-RI**2)):.1f} mm ; full-speed layer {VOL/(HC*2*math.pi*(RO-VOL/(HC*2*math.pi*RO)/2)):.1f} mm")
    p(f"small-offset liquid stiffness rho*Hc*pi*R^2 = {RHO*HC*math.pi*((RO+RO-7.4)/2)**2:.2f} kg (moment per mm of offset)")
    for rpm in (60, 120, 150, 200, 300, 450, 600):
        Z0 = state(rpm, False)[0]; Z1, h, mf, _ = state(rpm, True)
        p(f"{rpm:4d} rpm: no liquid |Z| = {abs(Z0):6.2f} mm at {math.degrees(cmath.phase(Z0)):7.1f} deg | liquid |Z| = {abs(Z1):6.2f} mm at {math.degrees(cmath.phase(Z1)):7.1f} deg"
          f" ; liquid moment {abs(mf)*1e-3:.4f} kg m at {math.degrees(cmath.phase(mf)) if abs(mf)>1e-9 else 0:7.1f} deg ; ratio {abs(Z1)/abs(Z0):.2f}")
    Z0 = state(600, False)[0]; Z1, h, _, _ = state(600, True)
    p(f"600 rpm: wobble {abs(Z0):.2f} mm -> {abs(Z1):.2f} mm (x{abs(Z1)/abs(Z0):.2f})")
    i0 = 0; i1 = NA // 2
    th = lambda row: (np.sum(h[row] > 0.5 * HC) - 0.5) * (RO - RI) / (NR - 1)
    p(f"layer thickness (half-height) towel side {th(i0):.1f} mm, opposite side {th(i1):.1f} mm")
    open(__file__.replace("wmodel.py", "wmodel_out.txt"), "w").write("\n".join(out) + "\n")
