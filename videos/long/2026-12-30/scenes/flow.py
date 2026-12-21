"""Joukowski aerofoil, 2D ideal (incompressible, inviscid) flow with the Kutta condition — numbers for CAE-L-20261230-WING.
Circle: |zeta - mu| = R through zeta = b; z = zeta + b^2/zeta, scaled to chord c, leading edge at x = 0, trailing edge at x = c.
python3 flow.py prints every number used in the film; import Flow for streamlines, velocities and surface pressure."""
import numpy as np
RHO, PATM, G = 1.225, 101325.0, 9.81


class Flow:
    def __init__(s, U=60.0, chord=1.6, alpha=2.0, thick=0.095, camber=0.02):
        s.U, s.c, s.a = U, chord, np.radians(alpha); s.b = 1.0
        s.mu = complex(-thick, camber * 2); s.R = abs(s.b - s.mu); s.beta = np.arcsin(s.mu.imag / s.R)
        s.Gam_ = 4 * np.pi * s.R * np.sin(s.a + s.beta)                      # for unit U, unscaled plane; clockwise circulation (lift up)
        th = np.linspace(0, 2 * np.pi, 20001); z = s.z0(s.mu + s.R * np.exp(1j * th)); s.x0 = z.real.min(); s.sc = chord / (z.real.max() - s.x0)
        s.Gam = s.Gam_ * U * s.sc; s.Lk = RHO * U * s.Gam                     # Kutta-Joukowski, N per metre span
    def z0(s, ze): return ze + s.b ** 2 / ze
    def z(s, ze): return (s.z0(ze) - s.x0) * s.sc
    def w0(s, ze):                                                            # dW/dzeta (unit U, plane frame = chord horizontal, wind rises at alpha)
        d = ze - s.mu; return np.exp(-1j * s.a) - np.exp(1j * s.a) * s.R ** 2 / d ** 2 + 1j * s.Gam_ / (2 * np.pi * d)
    def vel_ze(s, ze): return np.conj(s.U * s.w0(ze) / (1 - s.b ** 2 / ze ** 2))
    def inv(s, z):                                                            # physical z -> zeta outside the circle
        q = z / s.sc + s.x0; r = np.sqrt(q * q / 4 - s.b ** 2 + 0j); a, b = q / 2 + r, q / 2 - r; return np.where(abs(a - s.mu) >= abs(b - s.mu), a, b)
    def vel(s, z): return s.vel_ze(s.inv(np.asarray(z, complex)))
    def surface(s, n=4000):
        e = 1e-4; th = -s.beta + np.linspace(e, 2 * np.pi - e, n); ze = s.mu + s.R * np.exp(1j * th); v = abs(s.vel_ze(ze)); return s.z(ze), 0.5 * RHO * (s.U ** 2 - v ** 2), v, th


if __name__ == "__main__":
    from scipy.optimize import brentq
    M, S = 1100.0, 16.0; need = M * G / S; ca = 1.6; print("weight N", M * G, "pressure needed Pa", need, "of atm %", need / PATM * 100, "span", S / ca, "kg per m2", M / S)
    f = lambda al: Flow(alpha=al).Lk * np.cos(0) / ca - need
    al = brentq(f, -4, 6); F = Flow(alpha=al); print("alpha", al, "L' KJ N/m", F.Lk, "Gamma", F.Gam, "CL", F.Lk / (.5 * RHO * 3600 * ca))
    z, p, v, th = F.surface(20000); dz = np.diff(z); pm = (p[1:] + p[:-1]) / 2; fo = 1j * np.sum(pm * dz) ; L = (fo * np.exp(-1j * F.a)).imag; D = (fo * np.exp(-1j * F.a)).real; print("pressure integral lift, drag", L, D)
    i = len(z); up = z.imag > np.interp(z.real, [0, ca], [0, 0]); le = np.argmin(z.real); U_, Lo = slice(0, le), slice(le, i)
    print("upper min p", p[U_].min(), "vmax up", v[U_].max(), "at x/c", z.real[U_][np.argmin(p[U_])] / ca, "lower min p", p[Lo].min(), "vmax low", v[Lo].max(), "max p", p.max())
    print("mean p upper", np.sum(((p[U_][1:] + p[U_][:-1]) / 2) * -np.diff(z.real[U_])) / ca, "lower", np.sum(((p[Lo][1:] + p[Lo][:-1]) / 2) * np.diff(z.real[Lo])) / ca)
    print("thickness/c", (max(np.interp(x, z.real[U_][::-1], z.imag[U_][::-1]) - np.interp(x, z.real[Lo], z.imag[Lo]) for x in np.linspace(.01, 1.59, 300))) / ca)
    # momentum: tall planes ahead / behind in wind axes
    rot = np.exp(1j * F.a); T = 0
    for X in (-3.0, 5.0):
        t = np.tan(np.linspace(-np.pi / 2 + 1e-5, np.pi / 2 - 1e-5, 400001)); y = t * 3; vv = F.vel((X + 1j * y) * rot) * np.exp(-1j * F.a); m = RHO * np.trapezoid(vv.real * vv.imag, y); print("plane", X, "downward momentum flux", -m, "w at centre", F.vel((X) * rot) * np.exp(-1j * F.a)); T += m * (1 if X < 0 else -1)
    print("momentum change N/m", T)
    # transit: tracers released 1.0 chord ahead just above/below the dividing streamline
    def run(y0, X0=-1.6, X1=1.6):
        q = complex(X0, y0); dt = 1e-5; t = 0
        while q.real < X1 and t < .2:
            k1 = complex(F.vel(q)); k2 = complex(F.vel(q + dt * k1 / 2)); q += dt * k2; t += dt
        return t, q
    lo, hi = -.6, .3
    for _ in range(34):
        m = (lo + hi) / 2; tt, q = run(m) if _ < 34 else 0
        # above the wing or below?
        if q.imag > 0.0: hi = m
        else: lo = m
    print("dividing height", lo, hi)
    for d in (.01, .03, .08): a, b = run(hi + d), run(lo - d); print("offset", d, "upper ms", a[0] * 1e3, "lower ms", b[0] * 1e3, "lead mm", (b[0] - a[0]) * 60 * 1e3)
