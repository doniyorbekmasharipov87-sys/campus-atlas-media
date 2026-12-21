"""TUSI COUPLE geometry (cm) + ledger + numerical checks.  python3 geom.py
Front view: x right, z up.  Arm angle th from the vertical (clockwise), planet turns by -th in the fixed frame."""
import math, numpy as np
Z1, Z2, M = 40, 80, 0.25                       # planet teeth, ring teeth, module (cm)
r, R = Z1 * M / 2, Z2 * M / 2                  # pitch radii 5 and 10 cm: R = 2 r
AL = math.radians(20); BACK = 0.004            # pressure angle; clearance per flank (cm)
def outline(Z, ra, rf, grow=0.0, nf=9):
    """External-gear outline (Z teeth, module M) with free tip/root radii; grow = flank offset in cm. Also used as the ring's HOLE."""
    p = M * Z / 2; rb = p * math.cos(AL); inv = lambda a: math.tan(a) - a
    th0 = math.pi / (2 * Z) + inv(AL) + grow / p; r0 = max(rb, rf); P = []
    t0, t1 = math.sqrt((r0 / rb) ** 2 - 1), math.sqrt((ra / rb) ** 2 - 1); fl = []
    for i in range(nf + 1): u = t0 + (t1 - t0) * i / nf; fl.append((rb * math.sqrt(1 + u * u), th0 - (u - math.atan(u))))
    for k in range(Z):
        c = 2 * math.pi * k / Z
        t = [(q, c - a) for q, a in fl] + [(q, c + a) for q, a in reversed(fl)]
        if rf < rb: t = [(rf, c - th0)] + t + [(rf, c + th0)]
        P += t + [(rf, c + math.pi / Z)]
    return [(q * math.cos(a), q * math.sin(a)) for q, a in P]
planet = lambda: outline(Z1, r + M, r - 1.25 * M, -BACK)
hole = lambda: outline(Z2, R + 1.25 * M, R - M, BACK)
def centre(th): a = math.radians(th); return np.array([r * math.sin(a), r * math.cos(a)])
def point(th, al=0.0):                          # rim point with phase al on the planet
    a = math.radians(al - th); return centre(th) + r * np.array([math.sin(a), math.cos(a)])
if __name__ == "__main__":
    from shapely.geometry import Polygon; from shapely import affinity
    print("R/r =", R / r, " pin stroke 2R = 4r =", 2 * R, "cm")
    dev = max(abs(point(t)[0]) for t in np.linspace(0, 360, 3601)); err = max(abs(point(t)[1] - 2 * r * math.cos(math.radians(t))) for t in np.linspace(0, 360, 3601))
    print("max sideways deviation", dev, "cm; max |h - 2 r cos th|", err)
    for al in range(0, 360, 45):
        n = np.array([math.cos(math.radians(al / 2)), -math.sin(math.radians(al / 2))]); print(" rim point", al, "deg -> line at", al / 2, "deg, off-line", f"{max(abs(point(t, al) @ n) for t in range(360)):.1e}")
    q = lambda t: centre(t) + 0.5 * (point(t) - centre(t)); print(" point at half radius: x half-axis", max(abs(q(t)[0]) for t in range(360)), " z half-axis", max(abs(q(t)[1]) for t in range(360)), "(ellipse, not a line)")
    H, P = Polygon(hole()), Polygon(planet()); print("valid", H.is_valid, P.is_valid); worst = 0; gap = 9
    for t in np.linspace(0, 4 * 4.5, 73):       # 4 ring pitches, 0.25 deg steps
        # 2D (u,v): u = z, v = x; planet tooth 0 points along the pin
        G = affinity.translate(affinity.rotate(P, -t, origin=(0, 0)), r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
        worst = max(worst, G.difference(H).area); gap = min(gap, G.exterior.distance(H.exterior))
    print("tooth overlap area (cm^2), worst:", worst, " min gap:", gap)
    print("mean pin speed at 180 deg/s:", 4 * R / 2, "cm/s; peak", 2 * r * math.pi, "cm/s")
