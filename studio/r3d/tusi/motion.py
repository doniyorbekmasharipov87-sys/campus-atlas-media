"""Timeline: arm angle theta(t) in degrees for every shot. 22.0 s, 60 fps; frame 1320 = frame 0 (seamless loop)."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator as P
FPS, DUR, NF = 60, 22.0, 1320
CUTS = [3.65, 6.05, 8.10, 12.25, 15.15, 18.35]        # A hero | B macro mesh | C eight points | D why | E piston drops in | E2 side/back orbit | F hero, loop
VOICE = [0.05, 3.70, 6.05, 8.20, 12.30, 15.20, 18.45]
TH0 = 130.0                                           # pin low, rushing up/down through the axis soon after frame 0
W0 = 200.0                                            # deg/s in the hero shots
fB = P([3.65, 4.6, 5.3, 6.05], [-52, -12, 14, 44])     # slow motion, the pin reaches the ring at theta = 0
fD = P([8.10, 8.7, 10.2, 11.6, 12.25], [22, 38, 128, 245, 325])
fE = P([12.25, 13.0, 13.6, 15.15, 16.5, 18.35], [150, 175, 225, 480, 735, 1105])
def theta(t):
    t = t % DUR if t >= DUR else t
    if t < CUTS[0]: return TH0 + W0 * t
    if t < CUTS[1]: return float(fB(t))
    if t < CUTS[2]: return 10 + 190 * (t - CUTS[1])
    if t < CUTS[3]: return float(fD(t))
    if t < CUTS[5]: return float(fE(t))
    return TH0 + W0 * (t - DUR)                       # joins frame 0 with the same pose and speed
T_SNAP = 13.35                                        # rod bearing lands on the pin
def drop(t):                                          # remaining distance of the piston unit (cm), 0 after the snap
    if t < CUTS[3] or t >= T_SNAP: return 0.0
    u = (t - CUTS[3]) / (T_SNAP - CUTS[3]); return 20 * (1 - u) ** 1.6
