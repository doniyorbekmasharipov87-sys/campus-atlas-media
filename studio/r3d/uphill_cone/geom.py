"""Double cone rolling 'uphill' on diverging, rising rails — geometry + dynamics ledger (units: cm, s).
python3 geom.py prints the ledger and the brute-force checks."""
import math, numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
R, LC = 5.0, 12.0                       # cone radius at the middle, half-length (tip at x = ±12)
PSI = math.atan(R / LC)                 # half apex angle: radius shrinks by tan(psi) per cm along the axis
RHO = 0.45                              # rail radius
TH, PH = math.radians(4.0), math.radians(15.0)   # rail rise angle (over the horizontal y run), half spread angle in plan
W0, LY = 2.0, 30.0                      # rail axis half-gap at y = 0, horizontal run of the track
G = 981.0                               # cm/s^2
def rail(y, s=1): return np.array([s * (W0 + y * math.tan(PH)), y, y * math.tan(TH)])
def gap(yc, zc):                        # smallest (cone surface -> rail axis) distance minus rail radius, right rail (left is the mirror)
    q = np.linspace(yc - 6, yc + 6, 2401); x = W0 + q * math.tan(PH); z = q * math.tan(TH)
    a, b = np.abs(x), np.hypot(q - yc, z - zc)       # axial and radial coordinates w.r.t. the cone axis (x axis through (yc, zc))
    d = (b - (R - a * math.tan(PSI))) * math.cos(PSI)
    i = np.argmin(d); return d[i] - RHO, q[i], x[i], z[i]
def zc(yc): return brentq(lambda z: gap(yc, z)[0], yc * math.tan(TH), yc * math.tan(TH) + 12, xtol=1e-9)
def contact(yc):                        # centre height, contact point, rolling radius (axis -> contact)
    z = zc(yc); _, q, x, zr = gap(yc, z); rr = (np.hypot(q - yc, zr - z) - 0) ; return z, (x, q, zr), R - x * math.tan(PSI)
Y0, Y1 = 1.0, 27.0                      # centre start / stop on the track
YS = np.linspace(Y0 - 1, Y1 + 1, 281); ZS = np.array([zc(y) for y in YS]); RS = np.array([contact(y)[2] for y in YS])
zc_i = lambda y: float(np.interp(y, YS, ZS)); rr_i = lambda y: float(np.interp(y, YS, RS)); dz_i = lambda y: float(np.interp(y, YS, np.gradient(ZS, YS)))
K = 0.3                                 # solid double cone: I = (3/10) M R^2 about its axis
FS = (1 + np.gradient(ZS, YS) ** 2) * (1 + K * R * R / RS ** 2); FP = np.gradient(FS, YS)
f_i = lambda y: float(np.interp(y, YS, FS)); fp_i = lambda y: float(np.interp(y, YS, FP))
def rhs(t, s):                          # Lagrange, one coordinate y: T/M = f(y) v^2 / 2, f = (1 + z'^2)(1 + K R^2 / r^2) (no slip: w = |v| / r)
    y, v = s; return [v, (-G * dz_i(y) - 0.5 * fp_i(y) * v * v) / f_i(y)]
def run():
    ev = lambda t, s: s[0] - Y1; ev.terminal = True
    so = solve_ivp(rhs, (0, 20), [Y0, 0.0], max_step=0.002, events=ev, rtol=1e-9, atol=1e-11, dense_output=True); return so
if __name__ == "__main__":
    print(f"psi = {math.degrees(PSI):.3f} deg, tan psi = {math.tan(PSI):.4f}; tan theta = {math.tan(TH):.4f}; tan phi = {math.tan(PH):.4f}")
    print(f"condition tan th < tan ph * tan psi : {math.tan(TH):.4f} < {math.tan(PH)*math.tan(PSI):.4f} -> {math.tan(TH) < math.tan(PH)*math.tan(PSI)}")
    for y in (0, Y0, 10, 20, Y1, LY):
        z, c, r = contact(y); print(f"y={y:5.1f}  rail axis z={y*math.tan(TH):6.3f}  rail gap 2w={2*(W0+y*math.tan(PH)):6.2f}  centre z={z:7.4f}  contact x={c[0]:6.3f} r_roll={r:5.3f}")
    rise = (Y1 - Y0) * math.tan(TH); drop = zc(Y0) - zc(Y1); simple = (Y1 - Y0) * (math.tan(PH) * math.tan(PSI) - math.tan(TH))
    print(f"run {Y1-Y0} cm: rails rise {rise:.3f} cm, centre drops {drop:.3f} cm (simple formula {simple:.3f} cm)")
    print("slope dz/dy min/max", np.gradient(ZS, YS).min().round(5), np.gradient(ZS, YS).max().round(5), "(simple", round(math.tan(TH) - math.tan(PH)*math.tan(PSI), 5), ")")
    so = run(); T = so.t[-1]; print(f"time from rest Y0->Y1: {T:.3f} s, end speed {so.y[1][-1]:.2f} cm/s")
    for t in np.linspace(0, T, 6):
        y, v = so.sol(t); zp = dz_i(y); r = rr_i(y); E = 0.5 * v * v * f_i(y) + G * (zc_i(y) - zc_i(Y0)); print(f" t={t:.2f} y={y:6.2f} v={v:6.2f} energy/m={E:8.3f}")
def stop_pad(clear=0.5):                # rubber collar on each rail at the far end: where the resting cone (centre at Y1) is 'clear' cm from the rail surface
    z = zc(Y1); q = np.linspace(Y1 - 6, Y1 + 6, 6001); x = W0 + q * math.tan(PH); zr = q * math.tan(TH)
    d = (np.hypot(q - Y1, zr - z) - (R - x * math.tan(PSI))) * math.cos(PSI) - RHO
    i0 = int(np.argmin(d)); i = i0 + int(np.argmax(d[i0:] >= clear)); return float(q[i])
