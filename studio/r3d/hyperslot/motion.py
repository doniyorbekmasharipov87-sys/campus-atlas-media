"""Timeline: phi(t) of the turntable for every shot (deg). 22.0 s, 60 fps; the last frame joins frame 0 (loop)."""
import numpy as np
from scipy.interpolate import PchipInterpolator as P
from geom import *
FPS, DUR, NF = 60, 22.0, 1320
CUTS = [5.9, 7.95, 10.65, 15.05]                                # A pass | B straight slot | C macro | D front, trace | E tower -> F end/loop
T_IN = 3.45; T_HIT = 7.05; PHC = contact_phi()
VOICE = [0.1, 3.9, 5.95, 7.08, 7.95, 10.65, 13.3, 15.05, 18.35]   # start of each narration segment v0..v8
fA = P([0, 0.5, 1.3, 2.4, 3.2, T_IN, 4.2, 4.8, 5.2, 5.9], [-122, -97, -80, -72, -67, PHI_IN, 0, 62, 117, 190])
fC = P([7.95, 9.3, 10.65], [-52, -12, 24])
fD = P([10.65, 11.8, 12.9, 13.3, 15.05], [-64, 0, 64, 114, 246])
fE = P([15.05, 17.0, 19.0, 21.0, 22.0], [-66, 18, 110, 198, 238])   # 238 = -122 + 360: same pose and speed as frame 0
def phi(t):
    if t < CUTS[0]: return float(fA(t))
    if t < CUTS[1]:
        if t < T_HIT: return PHC - 38 * (T_HIT - t) - 0.0
        u = t - T_HIT; return PHC - 1.6 * abs(np.sin(2 * np.pi * 3.2 * u)) * np.exp(-6 * u)      # bounces off, never enters
    if t < CUTS[2]: return float(fC(t))
    if t < CUTS[3]: return float(fD(t))
    return float(fE(t))
NR = 24
def grow(t, k, fam):                                          # growth 0..1 of rod k in family fam (0 = first rod's family)
    if t < CUTS[3]: return 0.0
    t0 = (15.35 if fam == 0 else 16.75) + 0.045 * k
    g = min(1, max(0, (t - t0) / 0.45)); g = g * g * (3 - 2 * g)
    b = min(1, max(0, (21.75 - 0.018 * (k + (NR if fam == 0 else 0)) * 0.5 - t) / 0.35)); return g * b * b * (3 - 2 * b)
