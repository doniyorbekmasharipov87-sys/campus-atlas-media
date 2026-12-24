import sys, zgeom as Z
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
def run(RB, THM_deg, lo=20, hi=130):
    import math; Z.RB = RB; Z.THM = math.radians(THM_deg)
    base = Polygon(Z.outline_local())
    loc = unary_union([base, Point(Z.UB, Z.VB).buffer(Z.RBUMP, 32)]).difference(Point(Z.UH, Z.VH).buffer(Z.RHOL, 32))
    worst = 0; mind = 9
    for ys10 in range(lo * 10, hi * 10, 5):
        ys = ys10 / 10; tp = []
        for sd, k, s in Z.teeth(ys):
            o, u, v, th = Z.frame(s, ys, sd); tp.append((sd, Polygon([Z.to_world(o, u, v, a, b) for a, b in loc.exterior.coords])))
        for i in range(len(tp)):
            for j in range(i + 1, len(tp)):
                a, b = tp[i][1], tp[j][1]; d = a.distance(b)
                if d > 0.6: continue
                ar = a.intersection(b).area; worst = max(worst, ar)
                if ar == 0 and tp[i][0] != tp[j][0]: mind = min(mind, d)
    return worst, mind
for rb, th in [(16, 19), (40, 19), (200, 19), (12, 19), (16, 25)]:
    print(rb, th, [round(x, 4) for x in run(rb, th)])
