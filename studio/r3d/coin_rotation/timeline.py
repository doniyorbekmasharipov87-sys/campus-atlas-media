"""Shared timing (s) for scene.py and composite.py. Voice counts are placed on the exact moments the arrow points up again."""
import math
import gearmath as gm
T_COUNT, LAP = 4.5, 5.0                 # counting lap: turns complete at 5.75, 7.0, 8.25, 9.5
T_B = 10.1                              # rim unrolls
U0, U1 = 10.25, 11.9                    # ring -> straight rack
R0, R1 = 12.0, 15.0                     # 3 turns along the straight rack, 1 s each
B0, B1 = 15.8, 18.35                     # rack bends back into a circle: +1 turn
T_E = 18.8                              # exploded orbit view
T_C = 21.4                              # Earth and Sun
T_G = 26.3                              # end card
T_END = 30.0
OM = 360 / LAP


def _s(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def stage(t): return "B" if T_B <= t < T_E else "C" if T_C <= t < T_G else "A"
def phi_deg(t):
    if t < T_B: return min(360.0, OM * (t - T_COUNT))
    return OM * (t - T_E)
def count(t):
    if t < T_COUNT: return 0
    if t < T_B: return min(4, int((t - T_COUNT) / (LAP / 4) + 1e-6))
    return 4
def explode(t): return _s((t - T_E - 0.1) / 0.8) * (1 - _s((t - T_C + 0.8) / 0.7)) if T_E <= t < T_C else 0.0
def kap_s(t):
    """(curvature of the rim, rolled length)."""
    k = 1 - _s((t - U0) / (U1 - U0)) if t < B0 else _s((t - B0) / (B1 - B0))
    s = gm.L * max(0.0, min(1.0, (t - R0) / (R1 - R0)))
    return k / gm.R, s
def turns(t): k, s = kap_s(t); return gm.roller(s, k)[1] / (2 * math.pi)
def fit_range(t):
    k, s = kap_s(t)
    if t < R0: return 0.0, gm.L
    if t < B0:
        u = _s((t - R0) / 0.9); return u * max(0, s - 11), gm.L + u * (min(gm.L, s + 9) - gm.L)
    return (1 - _s((t - B0) / 1.2)) * (gm.L - 11), gm.L
