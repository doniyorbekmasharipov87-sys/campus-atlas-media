"""Exact kinematics + geometry for the coin-rotation Short. Units: 1 = 1 cm.
Locked gear Z1 = 36 (R = 6), rolling gear Z2 = 12 (r = 2), module m = 1/3 cm, pressure angle 25 deg (no undercut at 12 teeth: 2/sin^2 25 = 11.2).
Rolling without slip along a pitch curve theta(s) (outside): turn angle of the small gear = theta(s) - theta(0) + s/r."""
import math
import numpy as np
Z1, Z2, M = 36, 12, 1 / 3
R, r = M * Z1 / 2, M * Z2 / 2
AL = math.radians(25); PITCH = math.pi * M; L = 2 * math.pi * R
HA, HF, BACKLASH = 0.95 * M, 1.25 * M, 0.012
inv = lambda a: math.tan(a) - a


def half_thick(h, rho):
    """Half tooth thickness (measured along the pitch curve) at height h for a gear of pitch radius rho; rho -> inf is the straight rack."""
    if rho > 1e5: return math.pi * M / 4 - h * math.tan(AL) - BACKLASH
    c = min(1.0, rho * math.cos(AL) / (rho + h))
    return math.pi * M / 4 + rho * (inv(AL) - inv(math.acos(c))) - BACKLASH


def tooth_profile(rho, n=6):
    """(ds, h) points across one pitch, from gap centre to gap centre, along increasing s."""
    hs = np.linspace(-HF, HA, n)
    left = [(-half_thick(h, rho), h) for h in hs]; right = [(-a, h) for a, h in reversed(left)]
    return [(-PITCH / 2, -HF)] + left + [(0.0, HA)] + right


def ring_profile(Z, rho):
    """Closed/open pitch polyline: list of (s, h), teeth centred at s = (k + 1/2) p, starting in a gap at s = 0."""
    out = []
    for k in range(Z):
        out += [((k + 0.5) * PITCH + a, h) for a, h in tooth_profile(rho)]
    return np.array(out + [(Z * PITCH, -HF)])


def curve(s, kap):
    """Pitch curve of constant curvature kap, start (0,0) heading +y, bending to the left (centre at -x). Outward normal is +x at s = 0."""
    s = np.asarray(s, float); th = kap * s
    if abs(kap) < 1e-6: return np.stack([0 * s, s], -1), np.stack([np.ones_like(s), 0 * s], -1), th
    return np.stack([(np.cos(th) - 1) / kap, np.sin(th) / kap], -1), np.stack([np.cos(th), np.sin(th)], -1), th


def roller(s, kap):
    """Centre and turn angle (rad) of the small gear after rolling to s."""
    c, n, th = curve(s, kap); return c + r * n, float(th + s / r)


if __name__ == "__main__":
    print("ring lap:", (L / R + L / r) / (2 * math.pi), "turns; straight:", L / r / (2 * math.pi), "; contact ratio check, teeth 36/12 =", Z1 / Z2)
    # numeric check: integrate the spin of the small gear from no-slip at the contact point, circle path
    n = 200000; dphi = 2 * math.pi / n; v = (R + r) * dphi; print("integral of v/r over a lap:", n * v / r / (2 * math.pi))
    # interference check: planet flank vs ring flank, minimum gap along a pitch of rolling
    from shapely.geometry import Polygon
    from shapely import affinity
    def poly(Z, rho):
        p = ring_profile(Z, rho); a = p[:, 0] / rho; return Polygon(np.stack([(rho + p[:, 1]) * np.cos(a), (rho + p[:, 1]) * np.sin(a)], -1)).buffer(0)
    g1, g2 = poly(Z1, R), poly(Z2, r); worst = 0
    for f in np.linspace(0, 2 * math.pi / Z1, 40):
        p = affinity.rotate(g2, math.pi + math.pi / Z2 + 4 * f, origin=(0, 0), use_radians=True)
        p = affinity.translate(p, (R + r) * math.cos(f), (R + r) * math.sin(f)); worst = max(worst, g1.intersection(p).area)
    print("max overlap area cm^2:", worst)
