"""Timeline + exact 1D flow of the Venturi Reel (Instagram 24 Dec 2026 17:00). 22.0 s, native 60 fps, 1320 frames. World unit = 1 mm.
Model (ledger in README.md): horizontal glass Venturi tube, water rho = 1000 kg/m^3, ideal incompressible flow, no losses, uniform speed over
each cross-section (1D). Continuity A1 v1 = A2 v2; Bernoulli along a streamline p + 1/2 rho v^2 = const (same height).
Piezometer column height above the axis h = p / (rho g) (gauge pressure); inlet column held at 300 mm."""
import math
FPS, DUR, NF = 60, 22.0, 1320
A_, B_, C_, D_, E_ = CUTS = [3.35, 7.35, 11.05, 14.45, 18.6]
# 0-A_ hook macro (real time) | A_-B_ wide: columns separate | B_-C_ throat macro SLOW x1/10 | C_-D_ low orbit, Bernoulli | D_-E_ numbers, recovery | E_- CTA
VOICE = [0.05, 3.35, 7.35, 11.05, 14.45, 18.6]
G, RHO = 9.81, 1000.0
R1, R2 = 20.0, 10.0                                        # inner radius mm: pipe Ø40, throat Ø20 -> area ratio 4
XC0, XC1, XT1, XD1 = -75.0, -20.0, 20.0, 115.0             # converging cone -75..-20 (half angle 10.3°), throat -20..20, diffuser 20..115 (half angle 6.0°)
XL, XR = -330.0, 330.0                                     # glass section between the flanges
TAPS = [-170.0, 0.0, 200.0]                                # piezometer taps: inlet, throat, outlet
H1 = 300.0                                                 # inlet column above the axis, mm (held constant)
V1MAX = 0.5                                                # m/s in the Ø40 pipe
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
def R(x):
    if x <= XC0 or x >= XD1: return R1
    if x <= XC1: return R1 + (R2 - R1) * (x - XC0) / (XC1 - XC0)
    if x <= XT1: return R2
    return R2 + (R1 - R2) * (x - XT1) / (XD1 - XT1)
def v1(tau): return V1MAX * (0.3 + 0.7 * smooth(tau / 5.6))                # m/s, flow opening from 0.15 to 0.5 m/s
def speed(x, tau): return v1(tau) * (R1 / R(x)) ** 2                       # continuity
def head(x, tau):                                                         # column height above the axis, mm (Bernoulli, ideal)
    return H1 - (speed(x, tau) ** 2 - v1(tau) ** 2) / (2 * G) * 1000.0
# slow motion x1/10 in the throat macro (smooth 0.3 s transitions); tau = scene time
def slow(t): return 1.0 - 0.9 * smooth((t - B_ + 0.05) / 0.3) * (1 - smooth((t - C_ + 0.25) / 0.3))
_TAU = [0.0]
for n in range(1, int(DUR * 600) + 2): _TAU.append(_TAU[-1] + slow((n - 0.5) / 600) / 600)
def tau(t): k = min(len(_TAU) - 2, max(0, int(t * 600))); f = t * 600 - k; return _TAU[k] + (_TAU[k + 1] - _TAU[k]) * f
# volume coordinate along the tube (mm^3 per pi), for exact particle transport: d(vol)/dtau = Q
_X0, _DX = XL - 400.0, 0.5
_XS = [_X0 + i * _DX for i in range(int((XR + 400 - _X0) / _DX) + 1)]
_VOL = [0.0]
for i in range(1, len(_XS)): _VOL.append(_VOL[-1] + R((_XS[i] + _XS[i - 1]) / 2) ** 2 * _DX)
def x_of_vol(vv):
    lo, hi = 0, len(_VOL) - 1
    if vv <= 0: return _XS[0] + vv / R1 ** 2
    if vv >= _VOL[-1]: return _XS[-1] + (vv - _VOL[-1]) / R1 ** 2
    while hi - lo > 1:
        m = (lo + hi) // 2
        if _VOL[m] <= vv: lo = m
        else: hi = m
    return _XS[lo] + (vv - _VOL[lo]) / (_VOL[hi] - _VOL[lo]) * _DX
_Q = [0.0]                                                 # integral of v1 dtau in mm (inlet travel)
for n in range(1, int(DUR * 600) + 2): _Q.append(_Q[-1] + v1(((n - 0.5) / 600)) * 1000 / 600)
def travel(tt):                                            # inlet travel (mm) after scene time tt (tau grid uses the same 600 Hz)
    k = min(len(_Q) - 2, max(0, int(tt * 600))); f = tt * 600 - k; return _Q[k] + (_Q[k + 1] - _Q[k]) * f
if __name__ == "__main__":
    A1, A2 = math.pi * (R1 / 1000) ** 2, math.pi * (R2 / 1000) ** 2
    v2 = V1MAX * A1 / A2; dp = 0.5 * RHO * (v2 ** 2 - V1MAX ** 2)
    print(f"A1 = {A1*1e4:.3f} cm2  A2 = {A2*1e4:.3f} cm2  ratio {A1/A2:.2f}")
    print(f"v1 = {V1MAX} m/s -> v2 = {v2:.3f} m/s;  Q = {A1*V1MAX*1000:.4f} L/s = {A1*V1MAX*60000:.2f} L/min")
    print(f"dp = 1/2 rho (v2^2 - v1^2) = {dp:.1f} Pa;  dh = dp/(rho g) = {dp/RHO/G*1000:.1f} mm")
    print("heads at full flow:", [round(head(x, 99), 1) for x in TAPS], "  at t=0:", [round(head(x, 0), 1) for x in TAPS])
    print("cone half angles:", round(math.degrees(math.atan((R1 - R2) / (XC1 - XC0))), 2), round(math.degrees(math.atan((R1 - R2) / (XD1 - XT1))), 2))
    print("tau(DUR) =", round(tau(DUR), 3), " slow at 9 s =", slow(9.0))
