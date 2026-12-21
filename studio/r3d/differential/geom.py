"""OPEN DIFFERENTIAL geometry + ledger + checks.  python3 geom.py
Straight bevel gears with exact spherical-involute flanks; every tooth line passes through the common apex (origin).
Axes: x = axle (right +), y = driving direction, z = up. Differential in cm; road model: 1 unit = 2.5 cm."""
import math, numpy as np
AL = math.radians(25)
ZS, ZP = 16, 10                                # side (sun) gears, spider gears
ZR, ZD = 37, 10                                # ring gear, drive pinion -> 3.7 : 1
DS, DP = math.atan2(ZS, ZP), math.atan2(ZP, ZS)  # pitch cone half-angles, sum 90 deg
DR, DD = math.atan2(ZR, ZD), math.atan2(ZD, ZR)
RS, RR = 4.0, 12.0                             # pitch radii at the heel: side gear, ring gear
LS, LR = RS / math.sin(DS), RR / math.sin(DR)  # cone distances
# --- road model
RTURN, TRACK, WBASE, RW = 7.5, 1.5, 2.7, 0.35   # m: turn radius to the axle centre, track, wheelbase, rolling radius
NC = 100.0                                     # cage speed, rpm
NOUT = NC * (RTURN + TRACK / 2) / RTURN; NIN = NC * (RTURN - TRACK / 2) / RTURN
SPEED = 2 * math.pi * RW * NC / 60             # m/s at the axle centre
def flank(theta, gb):                          # spherical involute: turn angle at polar angle theta, base cone gb
    return math.acos(min(1, math.cos(theta) / math.cos(gb))) / math.sin(gb) - math.acos(min(1, math.tan(gb) / math.tan(theta)))
def outline(Z, g, L, ha=0.92, hf=1.18, back=0.010, half=False, n=8):
    """[(polar angle, azimuth)] round the gear; tooth 0 centred on azimuth 0 (or a gap when half=True). back = flank relief in cm at the heel."""
    m = 2 * L * math.sin(g) / Z; gb = math.asin(math.cos(AL) * math.sin(g)); ga, gf = g + ha * m / L, g - hf * m / L
    c0 = math.pi / (2 * Z) + flank(g, gb) - back / (L * math.sin(g)); g0 = max(gb + 1e-6, gf)
    fl = [(t, c0 - flank(t, gb)) for t in np.linspace(g0, ga, n)]
    if gf < gb: fl = [(gf, c0)] + fl
    P = []; o = math.pi / Z if half else 0
    for k in range(Z):
        c = 2 * math.pi * k / Z + o; P += [(t, c - a) for t, a in fl] + [(t, c + a) for t, a in reversed(fl)] + [(gf, c + math.pi / Z)]
    return P
side = lambda: outline(ZS, DS, LS)
spider = lambda: outline(ZP, DP, LS, half=True)
ring = lambda: outline(ZR, DR, LR)
drive = lambda: outline(ZD, DD, LR, half=True)
def frame(ax):                                 # (e1, e2, axis) right-handed; azimuth 0 = e1
    return {"+x": ((0, 0, 1), (0, -1, 0), (1, 0, 0)), "-x": ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), "+z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
            "-z": ((1, 0, 0), (0, -1, 0), (0, 0, -1)), "+y": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "ring": ((0, 1, 0), (0, 0, 1), (1, 0, 0))}[ax]
def pts(out, ax, spin=0.0):                     # unit vectors
    e1, e2, e3 = (np.array(v, float) for v in frame(ax)); return np.array([math.sin(t) * (math.cos(a + spin) * e1 + math.sin(a + spin) * e2) + math.cos(t) * e3 for t, a in out])
if __name__ == "__main__":
    from shapely.geometry import Polygon
    for ax in ("+x", "-x", "+z", "-z", "+y", "ring"): e = [np.array(v) for v in frame(ax)]; assert np.allclose(np.cross(e[0], e[1]), e[2])
    print(f"cone angles side {math.degrees(DS):.2f} spider {math.degrees(DP):.2f} | ring {math.degrees(DR):.2f} drive {math.degrees(DD):.2f}; axle ratio {ZR/ZD}")
    print(f"turn R={RTURN} m track={TRACK} m: outer {RTURN+TRACK/2} m, inner {RTURN-TRACK/2} m, ratio {(RTURN+TRACK/2)/(RTURN-TRACK/2):.4f}; quarter turn {math.pi/2*(RTURN+TRACK/2):.2f} / {math.pi/2*(RTURN-TRACK/2):.2f} m")
    print(f"rpm cage {NC} outer {NOUT} inner {NIN} mean {(NOUT+NIN)/2}; speed {SPEED:.3f} m/s = {SPEED*3.6:.1f} km/h, side accel {SPEED**2/RTURN:.2f} m/s2; engine shaft {NC*ZR/ZD} rpm; spider on its pin {(NOUT-NC)*ZS/ZP} rpm")
    def proj(p, c):                            # gnomonic map round contact direction c
        c = np.array(c, float); a = np.cross(c, (0.3, 0.5, 0.8)); a /= np.linalg.norm(a); b = np.cross(c, a); d = p @ c; ok = d > 0.85; return np.stack([p @ a / d, p @ b / d], -1), ok
    def teeth(out, Z, ax, spin, c):            # individual tooth polygons near the contact line
        n = len(out) // Z; r = []
        for k in range(Z):
            q = pts(out[k * n:(k + 1) * n - 1], ax, spin); xy, ok = proj(q, c)
            if ok.all(): r.append(Polygon(xy).buffer(0))
        return r
    def test(name, A, B, L):
        w = 0; g = 9
        for a in A:
            for b in B: w = max(w, a.intersection(b).area); g = min(g, a.distance(b))
        return w * L * L, g * L
    def sweep(name, f, L): r = [f(q) for q in np.linspace(0, 1, 49)]; print(f"{name}: max tooth overlap {max(a for a, _ in r):.2e} cm2, smallest gap {min(g for _, g in r):.4f}, largest nearest-gap {max(g for _, g in r):.4f} cm")
    cs = (math.cos(DS), 0, math.sin(DS)); cr = (math.cos(DR), math.sin(DR), 0)
    # spin about a gear's own axis; right side gear +a about +x -> top spider -a*ZS/ZP about +z ; left gear turns -a about x = +a about its own -x axis
    def f1(q): a = 2 * math.pi / ZS * q; return test("", teeth(side(), ZS, "+x", a, cs), teeth(spider(), ZP, "+z", -a * ZS / ZP, cs), LS)
    cl = (-cs[0], 0, cs[2])
    def f2(q): a = 2 * math.pi / ZS * q; return test("", teeth(side(), ZS, "-x", a, cl), teeth(spider(), ZP, "+z", -a * ZS / ZP, cl), LS)
    cb = (cs[0], 0, -cs[2])
    def f3(q): a = 2 * math.pi / ZS * q; return test("", teeth(side(), ZS, "+x", a, cb), teeth(spider(), ZP, "-z", -a * ZS / ZP, cb), LS)
    def f4(q): a = 2 * math.pi / ZR * q; return test("", teeth(ring(), ZR, "ring", a, cr), teeth(drive(), ZD, "+y", -a * ZR / ZD, cr), LR)
    sweep("side R / top spider", f1, LS); sweep("side L / top spider", f2, LS); sweep("side R / bottom spider", f3, LS); sweep("ring / drive pinion", f4, LR)
