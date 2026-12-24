"""Zipper kinematics (CAE-B50-DS002). World unit = 1 mm. Zipper axis = y, tapes in the x-y plane, z up.
Two rows of identical teeth on flexible, inextensible tape edges. Each tooth is a rigid element clamped on the tape bead;
its position is fixed by ARC LENGTH along the tape edge from the bottom stop (y = Y0), so pulling the slider only bends the
open part of the rows. Inside the slider the edge of each row follows a circular arc of radius RB (the Y channel wall) from
straight (closed, below the throat ys) to the open half angle THM. Bending the row fans the tooth tips apart:
tip spacing = P * (1 + h / RB) at distance h from the edge -> extra gap dG = P * h / RB.
Tooth (local u along the tooth towards its tip, v along the row): block u in [-1.2, 5.2], v in [-T/2, T/2], round tip,
bump = sphere (u = 4.0, v = +0.9, r = 0.70) on the +v face, hollow = sphere (u = 4.0, v = -1.6, r = 0.78) cut into the -v face.
Rows: L teeth at s = P*k, R teeth at s = P*k + P/2 (mirror of L in x). Closed: L bump sits inside the hollow of R tooth k."""
import math
P = 5.0             # tooth pitch along one row, mm (both rows together: one element every 2.5 mm)
T = 2.3             # tooth thickness along the row
E0 = 4.0            # tape edge distance from the centre line when closed
U0, U1 = -1.2, 5.2  # tooth extent along u (edge at u = 0)
UB, VB, RBUMP = 4.0, 0.9, 0.70
UH, VH, RHOL = 4.0, -1.6, 0.78
RB = 16.0           # channel-wall bend radius of the tape edge
THM = math.radians(19.0)   # open half angle of the Y channel
Y0 = 0.0            # bottom stop
NT = 30             # teeth per row (150 mm of chain)
def edge(s, ys, side=-1):
    """Point (x, y), tooth axis angle th of the tape edge at arc length s; side -1 = left row, +1 = right row."""
    sg = s - (ys - Y0)
    if sg <= 0: x, y, th = E0, Y0 + s, 0.0
    elif sg <= RB * THM:
        th = sg / RB; x = E0 + RB * (1 - math.cos(th)); y = ys + RB * math.sin(th)
    else:
        th = THM; s2 = sg - RB * THM; x = E0 + RB * (1 - math.cos(THM)) + s2 * math.sin(THM); y = ys + RB * math.sin(THM) + s2 * math.cos(THM)
    return side * x, y, th
def frame(s, ys, side=-1):
    """Origin, unit u (towards the tip) and unit v (along the row, +y when closed) of a tooth at arc length s."""
    x, y, th = edge(s, ys, side)
    if side < 0: u = (math.cos(th), math.sin(th)); v = (-math.sin(th), math.cos(th))
    else: u = (-math.cos(th), math.sin(th)); v = (math.sin(th), math.cos(th))
    return (x, y), u, v, th
def teeth(ys):
    """[(side, k, s)] for all teeth."""
    out = []
    for k in range(NT):
        out.append((-1, k, P * k + 1.25)); out.append((1, k, P * k + 1.25 + P / 2))
    return out
def to_world(o, u, v, a, b): return (o[0] + a * u[0] + b * v[0], o[1] + a * u[1] + b * v[1])
def outline_local(n=24):
    """Tooth outline (z = 0 slice) in local (u, v): rectangle with a round tip, without bump/hollow."""
    r = T / 2; pts = [(U0, -r), (U1 - r, -r)]
    for i in range(1, n):
        a = -math.pi / 2 + math.pi * i / n; pts.append((U1 - r + r * math.cos(a), r * math.sin(a)))
    pts += [(U1 - r, r), (U0, r)]; return pts
if __name__ == "__main__":
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union
    base = Polygon(outline_local())
    def tooth_poly(side, s, ys):
        o, u, v, th = frame(s, ys, side)
        loc = unary_union([base, Point(UB, VB).buffer(RBUMP, 32)]).difference(Point(UH, VH).buffer(RHOL, 32))
        return Polygon([to_world(o, u, v, a, b) for a, b in loc.exterior.coords])
    worst = 0; wpos = None
    for ys10 in range(200, 1300, 5):
        ys = ys10 / 10; tp = [(sd, k, tooth_poly(sd, s, ys)) for sd, k, s in teeth(ys)]
        for i in range(len(tp)):
            for j in range(i + 1, len(tp)):
                a, b = tp[i][2], tp[j][2]
                if a.distance(b) > 0.5: continue
                ar = a.intersection(b).area
                if ar > worst: worst, wpos = ar, (ys, tp[i][:2], tp[j][:2])
    print("max overlap area mm^2:", round(worst, 4), wpos)
    # clearance in the closed state and fan gap
    print("closed: bump inside hollow clearance", round(RHOL - RBUMP - math.hypot(UB - UH, (VB) - (VH + P / 2 - 0)) * 0, 3))
    print("dG = P*h/RB at the bump (h = 4.0):", round(P * 4.0 / RB, 3), "mm;  teeth per second per row at 30 mm/s:", 30 / P)
