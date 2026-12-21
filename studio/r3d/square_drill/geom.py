"""Square-hole drill: exact geometry of a Reuleaux triangle turning in a square of side S (constant width = S).
World unit = 2 mm, S = 10 units = 20 mm.   python3 geom.py -> ledger and numerical checks (needs shapely)."""
import math, numpy as np
S, MM = 10.0, 2.0
RC = S / math.sqrt(3)                                             # centre -> tip
FRAC = 2 * math.sqrt(3) + math.pi / 6 - 3                         # area of the hole / area of the square (MathWorld)
def tips(phi, w=S):                                               # tips of the centred triangle, tip 0 at angle phi (degrees)
    return [(w / math.sqrt(3) * math.cos(math.radians(phi + 120 * k)), w / math.sqrt(3) * math.sin(math.radians(phi + 120 * k))) for k in range(3)]
def outline(phi=0.0, n=40, w=S):                                  # arc k is centred on tip k and joins the two other tips
    T, P = tips(phi, w), []
    for k in range(3):
        c = T[k]; a0 = phi + 120 * k + 150
        P += [(c[0] + w * math.cos(math.radians(a0 + 60 * i / n)), c[1] + w * math.sin(math.radians(a0 + 60 * i / n))) for i in range(n)]
    return P
def ext(phi, d, w=S):                                             # support function (exact): farthest reach in direction d (degrees)
    a = (d - phi) % 360; k = round(a / 120) % 3; off = (a - 120 * k + 180) % 360 - 180
    if abs(off) <= 30: return w / math.sqrt(3) * math.cos(math.radians(off))          # a tip touches
    k = round((a - 180) / 120) % 3; t = math.radians(phi + 120 * k)
    return w / math.sqrt(3) * math.cos(t - math.radians(d)) + w                      # an arc touches
def centre(phi):                                                  # where the centre must be so that all four sides are touched
    return ((ext(phi, 180) - ext(phi, 0)) / 2, (ext(phi, 270) - ext(phi, 90)) / 2)
def hole(n=1440):                                                 # outline of the hole = path of one tip over a full turn
    P = []
    for i in range(n):
        p = 360 * i / n; c = centre(p); t = tips(p)[0]; P.append((c[0] + t[0], c[1] + t[1]))
    return P
def tri_width(phi, d=0.0, w=S):                                   # straight-sided triangle with the same tips
    v = [x * math.cos(math.radians(d)) + y * math.sin(math.radians(d)) for x, y in tips(phi, w)]; return min(v), max(v)
def fluted(n=40):                                                 # cutter section: Reuleaux triangle with three flutes, tips untouched
    from shapely.geometry import Polygon, Point
    p = Polygon(outline(0, n))
    for k in range(3): a = math.radians(180 + 120 * k); p = p.difference(Point(5.5 * math.cos(a), 5.5 * math.sin(a)).buffer(3.25, 48))
    return p
if __name__ == "__main__":
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    sq = box(-S / 2, -S / 2, S / 2, S / 2); H = Polygon(hole())
    print("width over all directions", min(ext(p, 0) + ext(p, 180) for p in np.arange(0, 360, .1)), max(ext(p, 0) + ext(p, 180) for p in np.arange(0, 360, .1)))
    worst = 0
    for p in np.arange(0, 120, 0.25):
        c = centre(p); q = Polygon([(x + c[0], y + c[1]) for x, y in outline(p)]); b = q.bounds; worst = max(worst, max(abs(abs(v) - S / 2) for v in b))
    print("largest gap to a side", worst)
    U = unary_union([Polygon([(x + centre(p)[0], y + centre(p)[1]) for x, y in outline(p)]) for p in np.arange(0, 120, 0.25)])
    print("fraction exact", FRAC, "tip path", H.area / S**2, "swept union", U.area / S**2, "outside square", H.difference(sq).area)
    print("hole mm2", FRAC * 400, "missing per corner mm2", (1 - FRAC) * 100, "straight side ends mm from corner", (2 - math.sqrt(3)) * 10)
    C = np.array([centre(p) for p in np.arange(0, 360, .05)]); a = np.unwrap(np.arctan2(C[:, 1], C[:, 0])); r = np.hypot(*C.T) * MM
    print("centre loops per turn", (a[-1] - a[0]) / (2 * math.pi), "radius mm", r.min(), r.max())
    print("triangle width mm", min(np.subtract(*tri_width(p)[::-1]) for p in np.arange(0, 120, .1)) * MM, max(np.subtract(*tri_width(p)[::-1]) for p in np.arange(0, 120, .1)) * MM)
    f = fluted(); print("cutter", f.geom_type, f.area / Polygon(outline()).area)
