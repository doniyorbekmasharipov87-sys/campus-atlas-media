"""Flow-dot kinematics for IG-005 (pure numpy, shared by scene.py and clip_check.py). All dots are a MODEL of the flows.
cold  : cold, dense air spilling out low once the door is (almost) fully open, sliding over the floor; kept on the cabinet side of the door
gold  : room heat drawn into the open cabinet above the top shelf and its contents, to the cold plate
red   : warm air rising from the condenser coil behind the fridge (stays clear of the brackets and the kitchen wall)
Fixes after the 1st full render (QA 28.12): no dot passes through the door, a shelf, food, the door bins, the wall or the coil wires."""
import math
import numpy as np
from motion import *

rng = np.random.default_rng(5)
NC = 170
cR = dict(x=rng.uniform(-0.23, 0.23, NC), z=rng.uniform(0.12, 0.55, NC), ph=rng.uniform(0, 1, NC), ang=rng.uniform(-1.05, 1.05, NC), d=rng.uniform(0.35, 1.25, NC), s=rng.uniform(0.006, 0.010, NC))
_p0 = np.c_[rng.uniform(-0.5, 0.45, 72), rng.uniform(-1.25, -0.55, 72), rng.uniform(0.95, 1.75, 72)]
hR = dict(p0=_p0, tx=rng.uniform(-0.19, 0.19, 72), tz=rng.uniform(1.33, 1.69, 72), ph=rng.uniform(0, 1, 72))
oR = dict(x=rng.uniform(-0.23, 0.23, 108), z=rng.uniform(0.40, 1.62, 108), ph=rng.uniform(0, 1, 108), w=rng.uniform(0, 6.28, 108))
# remap the gold draws (same random stream) into the clear corridor: x -0.20 .. 0.20, z 1.46 .. 1.72 at the front, 1.46 .. 1.68 at the plate
hR["p0"][:, 0] = -0.20 + (hR["p0"][:, 0] + 0.5) / 0.95 * 0.40      # x -0.20 .. 0.20: clear of the door and of the right wall's front edge
hR["p0"][:, 2] = 1.46 + (hR["p0"][:, 2] - 0.95) / 0.80 * 0.26
hR["tz"] = 1.46 + (hR["tz"] - 1.33) / 0.36 * 0.22
T_SPILL = 1.70                                   # door >= 95 deg: from here the cold air spills (before, the swinging door is in the way)
XMIN = -0.22                                     # door inner face at 95-100 deg is at x <= -0.244 for its whole length


def soft_floor_x(x):
    """keep x >= XMIN smoothly (air slides along the open door instead of passing through it)"""
    return x if x > XMIN + 0.10 else XMIN + 0.10 * math.exp((x - (XMIN + 0.10)) / 0.10)


def cold(t):
    LIFE = 3.0; out = []
    for i in range(NC):
        u = ((t + 0.6) / LIFE + cR["ph"][i]) % 1.0; born = t + 0.6 - u * LIFE
        if born < T_SPILL: out.append(None); continue
        x0, z0 = cR["x"][i], cR["z"][i]
        if u < 0.30:
            k = u / 0.30; p = (x0, FY0 - 0.008 - 0.12 * k, z0 + (0.025 - z0) * k * k)
        else:
            k = (u - 0.30) / 0.70; dd = cR["d"][i] * (1 - (1 - k) ** 2); ang = cR["ang"][i]
            p = (x0 + dd * math.sin(ang), FY0 - 0.128 - dd * math.cos(ang), 0.025 + 0.02 * k)
        p = (soft_floor_x(p[0]), p[1], p[2])
        s = cR["s"][i] * min(1, u / 0.06) * min(1, (1 - u) / 0.25)
        out.append((p, s))
    return out


def gold(t):
    LIFE = 2.4; out = []
    for i in range(72):
        u = ((t - T_IN) / LIFE + hR["ph"][i]) % 1.0; born = t - u * LIFE
        if born < T_IN: out.append(None); continue
        p0 = np.array(hR["p0"][i]); p1 = np.array((hR["tx"][i], 0.245, hR["tz"][i])); mid = np.array((p0[0] * 0.4 + p1[0] * 0.6, -0.30, (p0[2] + p1[2]) / 2))
        k = smooth(u) * 0.3 + u * 0.7; p = (p0 * (1 - k) + mid * k) * (1 - k) + (mid * (1 - k) + p1 * k) * k
        out.append((tuple(p), 0.0095 * min(1, u / 0.12) * min(1, (1 - u) / 0.12)))
    return out


def red(t, YC=0.362):
    LIFE = 2.6; out = []
    for i in range(108):
        u = ((t - T_OUT) / LIFE + oR["ph"][i]) % 1.0; born = t - u * LIFE
        if born < T_OUT: out.append(None); continue
        z = oR["z"][i] + 0.55 * u * LIFE * 0.45
        p = (oR["x"][i] + 0.02 * math.sin(oR["w"][i] + 4 * u), YC + 0.02 + 0.06 * u, z)
        out.append((p, 0.0095 * min(1, u / 0.10) * min(1, (1 - u) / 0.20)))
    return out
