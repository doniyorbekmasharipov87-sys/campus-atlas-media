"""Timeline of the buckling Short, 60 fps; all loads and bends come from geom.py. Frame NF joins frame 0 (loop)."""
import math
import geom as G
FPS = 60
VOICE = [0.05, 4.70, 9.50, 14.35, 18.85, 20.85]
A_, B_, C_, D_, E_ = CUTS = [4.65, 9.45, 14.30, 18.80, 20.80]; DUR = 24.4; NF = round(DUR * FPS)
# 0-A_ press folds the long rod | A_-B_ long and half rod side by side | B_-C_ why: lever arm, bending stress | C_-D_ ring in the middle | D_-E_ crane mast | E_- press opens, rod springs back
PL, PS = G.Path(G.L, G.AL), G.Path(G.L / 2, G.AS); PC, PCS = G.pcr(G.L), G.pcr(G.L / 2)
sm = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: sm((t - a) / (b - a))
lerp_ = lambda a, b, k: a + (b - a) * k
def find(path, frac):                                            # u at which P/Pcr first reaches frac
    lo, hi = 0.0, 1.0
    for _ in range(50):
        m = (lo + hi) / 2
        if path(m)[1] < frac: lo = m
        else: hi = m
    return lo
UL = find(PL, 0.985); U0 = PL.u[int((PL.a < 0.045).sum())]       # loop pose: the rod is already bent 45 mm
UA = lambda t: U0 + (1 - U0) * seg(t, -0.9, 3.1)
T1, T2, TR = 6.2, 8.0, 15.85                                    # long rod starts to fold | half rod starts to fold | ring snaps on
def state(t):
    """dict: aL (m) long rod, PLn (N); aH, PH half rod; S (m) two-half-wave bend with the ring."""
    d = dict(aL=G.L / 5000, PLn=0.0, aH=G.L / 10000, PH=0.0, S=0.0)
    if t < A_: u = UA(t); a, p = PL(u); d.update(aL=a, PLn=p * PC)
    elif t < B_:                                                 # equal load on both rods until the long one folds
        if t < T1: P = PC * 0.985 * min(1, max(0, (t - A_ + .1) / (T1 - A_ + .1))); u = find(PL, P / PC)
        else: u = UL + (1 - UL) * seg(t, T1, T1 + 1.9)
        a, p = PL(u); d.update(aL=a, PLn=p * PC); USH = find(PS, 0.985)
        if t < T1: PHn = min(P, PC); v = find(PS, PHn / PCS)
        elif t < T2: P = PC * 0.985 + (PCS * 0.985 - PC * 0.985) * ((t - T1) / (T2 - T1)); v = find(PS, P / PCS)
        else: v = USH + (1 - USH) * seg(t, T2, T2 + 1.3)
        a, p = PS(v); d.update(aH=a, PH=p * PCS)
    elif t < C_: u = UL * .9 + (1 - UL * .9) * seg(t, B_ - .15, 13.9); a, p = PL(u); d.update(aL=a, PLn=p * PC)
    elif t < D_:
        if t < TR: a, p = PL(UL + (1 - UL) * .85 * (1 - seg(t, C_ + .1, TR - .25))); a = max(a * (1 - seg(t, TR - .5, TR - .05)), G.L / 5000); d.update(aL=a, PLn=p * PC if a > .003 else PC * .5)
        else:
            w = (t - TR) / (17.45 - TR); USH = find(PS, 0.985)
            v = find(PS, 0.12 + 0.865 * w) if w < 1 else USH + (1 - USH) * seg(t, 17.45, 18.7); a, p = PS(v); d.update(aL=0, S=a, PLn=p * PCS)
    elif t >= E_:
        if t < 22.5: q = seg(t, E_ - .2, 22.45); a = G.AL * (1 - q) + G.L / 5000 * q; d.update(aL=a, PLn=PC * max(0, G.ratio(a, G.L)))
        else: a, p = PL(lerp_(0.40, UA(0), min(1, (t - 22.5) / (DUR - 22.5)))); d.update(aL=a, PLn=p * PC)
    return d
if __name__ == "__main__":
    import numpy as np
    for t in np.arange(0, DUR + .01, 0.4): s = state(min(t, DUR)); print(f"{t:5.2f} aL {s['aL']*1e3:6.1f} mm  P {s['PLn']/G.g:6.1f} kg | aH {s['aH']*1e3:5.1f}  {s['PH']/G.g:6.1f} kg | S {s['S']*1e3:5.1f}")
    print(U0, UL, state(0), state(DUR))
