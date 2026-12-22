"""Timeline (22.0 s, 60 fps, 1320 frames). Every shot replays the SAME simulated run (geom.run()) at a stated speed."""
import math, numpy as np
from geom import *
FPS, DUR, NF = 60, 22.0, 1320
CUTS = [3.0, 7.0, 12.0, 14.4, 17.2]        # A hook (0.3x) | B side view, real speed | C front-high view 0.36x | D1 macro contact 0.3x | D2 tip vs start line 0.3x | E hero orbit + CTA 0.4x
VOICE = [0.05, 3.05, 7.10, 12.10, 17.30]
SO = run(); TS = SO.t[-1]                  # 1.607 s from rest
_tt = np.linspace(0, TS, 4001); _yy = SO.sol(_tt)[0]; _vv = SO.sol(_tt)[1]
_rot = np.concatenate([[0], np.cumsum(np.diff(_tt) * np.abs(_vv[1:]) * np.sqrt(1 + np.array([dz_i(y) for y in _yy[1:]]) ** 2) / np.array([rr_i(y) for y in _yy[1:]]))])
# (shot start, sim time at shot start, playback rate)
SHOTS = [(0.0, 0.42, 0.30), (CUTS[0], -0.45, 1.0), (CUTS[1], -0.12, 0.36), (CUTS[2], 0.55, 0.30), (CUTS[3], 0.95, 0.24), (CUTS[4], -0.05, 0.40)]
RATE_LABEL = ["SLOW MOTION 0.3×", "SIDE VIEW · REAL SPEED", "TOP-FRONT VIEW · 0.36×", "MACRO · CONTACT POINT · 0.3×", "SIDE CLOSE-UP · 0.24×", "ORBIT VIEW · 0.4×"]
def shot(t):
    i = 0
    for k, c in enumerate(CUTS):
        if t >= c: i = k + 1
    return i
def simtime(t):
    s0, a, rt = SHOTS[shot(t)]; return a + (t - s0) * rt
def state(t):
    """cone centre y (cm), centre z, spin angle (rad, about the cone axis), sim time"""
    s = simtime(t)
    if s <= 0: return Y0, zc_i(Y0), 0.0, s
    if s <= TS: y = float(np.interp(s, _tt, _yy)); return y, zc_i(y), float(np.interp(s, _tt, _rot)), s
    tau = s - TS; v = _vv[-1]; amp = v / 14.0 * 0.12          # soft rubber stop: small damped rebound (about 1 mm)
    dy = -amp * math.exp(-7 * tau) * abs(math.sin(14 * tau)); y = Y1 + dy
    return y, zc_i(y), float(_rot[-1]) + dy / rr_i(Y1), s
