"""Exact large-deflection elastica of a pinned steel rod + calculation ledger. Lengths in cm for the scene, SI in the ledger."""
import math, numpy as np
from scipy.special import ellipk, ellipe, ellipj
E, SY, DIA, L = 210e9, 1650e6, 0.010, 1.0          # Pa, Pa (spring steel 60SiCrV7, EN 10089, quenched + tempered), m, m
I = math.pi * DIA ** 4 / 64; AREA = math.pi * DIA ** 2 / 4; g = 9.81
def pcr(l): return math.pi ** 2 * E * I / l ** 2
_al = np.radians(np.linspace(0, 40, 4001)); _k = np.sin(_al / 2); _K = ellipk(_k ** 2)
_amp = _k / _K                                     # mid deflection / length  (a = 2k/lam, lam*l = 2K)
def alpha_of(a_over_l): return float(np.interp(abs(a_over_l), _amp, _al))
def curve(l, a, n=61):
    """Rod of length l bent to mid deflection a: s, x (sideways), z (up), theta. Exact pinned elastica."""
    s = np.linspace(0, l, n); al = alpha_of(a / l)
    if al < 1e-7: return s, 0 * s, s.copy(), 0 * s
    k = math.sin(al / 2); K = ellipk(k * k); ss = np.linspace(0, l, 40 * (n - 1) + 1); sn = ellipj(K - 2 * K * ss / l, k * k)[0]
    th = 2 * np.arcsin(np.clip(k * sn, -1, 1)); c = lambda f: np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(ss))])
    x, z = c(np.sin(th))[::40], c(np.cos(th))[::40]; q = 1 if a >= 0 else -1; return s, x * q, z, th[::40] * q
def ratio(a, l, a0=None):
    """P / Pcr on the way: starting bow a0 = l/5000 (precision-ground rod), leading post-buckling term included."""
    a0 = l / 5000 if a0 is None else a0; return (1 - a0 / a) * (1 + (math.pi * a / l) ** 2 / 8)
class Path:
    """Press-driven, quasi-static path: u in 0..1 -> (mid deflection a, P/Pcr), even speed in the (P, a) diagram."""
    def __init__(s, l, amax, w=1.0):
        s.l = l; s.a = l / 5000 * 1.02 * (amax / (l / 5000 * 1.02)) ** np.linspace(0, 1, 4000); s.p = np.array([ratio(a, l) for a in s.a])
        d = np.hypot(np.diff(s.p), w * np.diff(s.a) / amax); s.u = np.concatenate([[0], np.cumsum(d)]); s.u /= s.u[-1]
    def __call__(s, u): u = min(1, max(0, u)); return float(np.interp(u, s.u, s.a)), float(np.interp(u, s.u, s.p))
def stress(l, a):
    al = alpha_of(a / l); k = math.sin(al / 2); K = ellipk(k * k); P = 4 * K * K * E * I / l ** 2; return P, P * a, P * a * DIA / 2 / I + P / AREA
AL, AS = 0.150, 0.037                              # largest mid deflection used: long rod / half rod (m)
if __name__ == "__main__":
    print(f"I = {I:.4e} m4, A = {AREA*1e6:.2f} mm2, slenderness L/r = {L/(DIA/4):.0f} and {L/2/(DIA/4):.0f}, Euler limit slenderness {math.pi*math.sqrt(E/SY):.0f}")
    for l, a in ((L, AL), (L / 2, AS)):
        P, M, s = stress(l, a); z = curve(l, a)[2][-1]
        print(f"l = {l} m: Pcr = {pcr(l):.1f} N = {pcr(l)/g:.1f} kg; axial stress {pcr(l)/AREA/1e6:.1f} MPa; at a = {a*1e3:.0f} mm: end angle {math.degrees(alpha_of(a/l)):.1f} deg, P = {P:.0f} N ({P/pcr(l):.4f} Pcr; path formula {ratio(a,l):.4f}), M = P*a = {M:.1f} N m, max stress {s/1e6:.0f} MPa (< {SY/1e6:.0f}), ends closer by {(l-z)*1e3:.1f} mm")
        s_, x, zz, th = curve(l, a, 401); print("   check: arc", np.hypot(np.diff(x), np.diff(zz)).sum(), "mid", x[200], "end x", x[-1], "EI*curv vs P*x", E*I*-(np.gradient(th, s_))[200], P*x[200])
    print(f"yield load sy*A = {SY*AREA/1e3:.1f} kN = {SY*AREA/g:.0f} kg; ratio {SY*AREA/pcr(L):.0f}")
