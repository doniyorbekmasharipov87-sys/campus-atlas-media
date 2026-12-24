"""Freehub ratchet geometry (model, mm). 2D plane = hub section seen from the drive side: (x right, z up), standard math angles.
FORWARD rotation of the wheel and the cassette = CLOCKWISE on screen = decreasing math angle (in Blender: +rotation about +Y).
Ring: 36 internal teeth (turns with the hub shell). Freehub body: 3 pawls in phase, 120 deg apart, each pushed out by a coil spring.
psi = ring angle relative to the freehub (math angle). Coasting (wheel faster) -> psi decreases; pedalling catches when psi reaches a lock value.
pawl_angle(psi) = largest spring-side angle at which the pawl polygon does not overlap the ring (bisection) -> no interpenetration by construction.
python3 geom.py   -> checks (overlaps over two tooth pitches, pocket clearance) + table printout."""
import math, json, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely import affinity
from shapely.ops import unary_union

N = 36; PITCH = 360.0 / N
R_ROOT, R_CREST, R_OUT = 16.0, 14.9, 19.0       # ring: root (outer) radius of the tooth gaps, crest radius, ring outer radius
CREST_W, ROOT_W = 1.2, 1.2                       # deg of flat crest / flat root
R_BODY, R_BORE = 14.5, 8.0                       # freehub core radius at the pawl section, axle bore
RP, R_PIN = 12.9, 0.9                            # pawl pivot radius, pivot round end
T_R, DELTA, H_TIP = 15.85, 16.2, 1.5             # seated tip corner radius, angle pivot->tip (deg), radial height of the tip face
PAWL_AT = [90.0, 210.0, 330.0]                   # pivot angles on the freehub (deg); 120 deg = 12 teeth -> all 3 in phase
CLEAR = 0.03                                     # mm, smallest gap allowed by the bisection


def pol(r, a): a = math.radians(a); return (r * math.cos(a), r * math.sin(a))


def ring_inner(s0=0.0, n_ramp=14):
    """Inner boundary, CCW order. Tooth k: steep radial face at angle s = s0 + 10k; tooth material lies CW of it
    (crest from s-CREST_W..s, ramp down to the root, root flat up to the next steep face at s-10)."""
    pts = []
    for k in range(N):
        s = s0 + PITCH * k                       # CCW order: root(prev) -> ramp up -> crest -> steep face at s (drops to root)
        a_root_end = s - PITCH + ROOT_W           # root flat (s-10 .. s-10+ROOT_W) just CCW of the previous steep face
        pts.append(pol(R_ROOT, s - PITCH + 0.0001))
        for i in range(n_ramp + 1):
            u = i / n_ramp; a = a_root_end + u * (PITCH - ROOT_W - CREST_W); r = R_ROOT + (R_CREST - R_ROOT) * u
            pts.append(pol(r, a))
        pts.append(pol(R_CREST, s - 0.0001))     # end of crest, then the steep face drops straight out to R_ROOT at angle s
    return pts


RING0 = Polygon([pol(R_OUT, a) for a in np.linspace(0, 360, 256, endpoint=False)], [ring_inner()[::-1]])


def ring_at(psi): return affinity.rotate(RING0, psi, origin=(0, 0))


def pawl_local():
    """Pawl for the pivot at angle 0 in the seated position: hull of the pivot circle and the tip face (radial at the tip)."""
    P = Point(pol(RP, 0.0)); T = pol(T_R, -DELTA); Ti = pol(T_R - H_TIP, -DELTA)
    tipface = LineString([T, Ti]).buffer(0.0001)
    return P.buffer(R_PIN, 32).union(tipface).convex_hull


PAWL0 = pawl_local()
SIGN = 1.0                                      # rotation sign that moves the tip inwards (set below)


def pawl_poly(alpha, at=0.0):
    """alpha <= 0: rotated inwards by |alpha| deg about its pivot; then carried to pivot angle 'at'."""
    p = affinity.rotate(PAWL0, SIGN * alpha, origin=pol(RP, 0.0))
    return affinity.rotate(p, at, origin=(0, 0))


def _tip_r(alpha): c = pawl_poly(alpha).exterior.coords; return max(math.hypot(x, y) for x, y in c)


SIGN = 1.0
SIGN = -1.0 if _tip_r(-5) > _tip_r(0) else 1.0    # negative alpha must move the tip inwards
ALPHA_IN = -16.0


def pawl_angle(psi, at=PAWL_AT[0]):
    """Spring pushes the pawl out to alpha = 0 (seated) unless a tooth is in the way."""
    R = ring_at(psi).buffer(CLEAR, 16)
    if not pawl_poly(0.0, at).intersects(R): return 0.0
    lo, hi = ALPHA_IN, 0.0                       # lo: free, hi: blocked
    if pawl_poly(lo, at).intersects(R): return None
    for _ in range(30):
        m = (lo + hi) / 2
        if pawl_poly(m, at).intersects(R): hi = m
        else: lo = m
    return lo


def lock_psi():
    """psi at which the seated pawl tip face touches a steep face (drive): scan, then refine the upper end of the free interval."""
    at = PAWL_AT[0]; g = at - DELTA
    R = lambda p: ring_at(p).buffer(CLEAR, 16)
    free = [d for d in np.arange(-PITCH, 0.5, 0.02) if not pawl_poly(0.0, at).intersects(R(g + d))]
    assert free, "pawl never seats"
    a, b = g + max(free), g + max(free) + 0.02
    for _ in range(30):
        m = (a + b) / 2
        if pawl_poly(0.0, at).intersects(R(m)): b = m
        else: a = m
    print("seated free interval (deg rel. tip):", round(min(free), 2), "..", round(max(free), 2))
    return a


def body_poly(alpha_lo=ALPHA_IN):
    disc = Point(0, 0).buffer(R_BODY, 256).difference(Point(0, 0).buffer(R_BORE, 128))
    cut = []
    for at in PAWL_AT:
        sweep = unary_union([pawl_poly(a, at) for a in np.linspace(alpha_lo - 1, 1.0, 40)]).buffer(0.12, 16)
        A0, B0 = spring_ends(0.0, at), spring_ends(alpha_lo, at)
        hole = unary_union([LineString([spring_base(at), A0]).buffer(0.62, 12), LineString([spring_base(at), B0]).buffer(0.62, 12)])
        cut += [sweep, hole]
    return disc.difference(unary_union(cut))


SPR_F = 0.62                                     # spring seat on the pawl underside: fraction from pivot to tip


def spring_ends(alpha, at):
    """Point on the pawl underside where the spring pushes (moves with the pawl)."""
    P = np.array(pol(RP, 0.0)); Ti = np.array(pol(T_R - H_TIP, -DELTA)); A = P + SPR_F * (Ti - P)
    A = A + 0.0 * A                               # on the inner edge line
    q = affinity.rotate(Point(A), SIGN * alpha, origin=tuple(P)); q = affinity.rotate(q, at, origin=(0, 0))
    return (q.x, q.y)


def spring_base(at):
    a0 = spring_ends(0.0, 0.0); r = math.hypot(*a0); ang = math.degrees(math.atan2(a0[1], a0[0]))
    return pol(r - 3.2, ang + at)


def table(step=0.02):
    """alpha vs u = (PSI_L - psi) mod 10, u in [0, 10): coasting progress since the last snap."""
    L = lock_psi(); us = np.arange(0, PITCH, step); al = [pawl_angle(L - u) for u in us]
    return L, us, al


if __name__ == "__main__":
    import sys
    L, us, al = table(0.05)
    print("SIGN", SIGN, "lock psi", round(L, 4), "tip r seated", round(_tip_r(0), 3), "tip r at -12", round(_tip_r(-12), 3))
    i_snap = int(np.argmin(al)); print("deepest alpha", round(min(al), 3), "at u =", round(us[i_snap], 2), "-> free play (worst case) ~", round(us[i_snap], 2), "deg")
    print("seated until u =", round(us[next(i for i, a in enumerate(al) if a < -1e-6)], 2))
    bad = [u for u, a in zip(us, al) if a is None]; print("unresolved", len(bad))
    # overlap checks for all 3 pawls over two pitches + body
    B = body_poly(); worst = 1e9
    for u in np.arange(0, 2 * PITCH, 0.1):
        R = ring_at(L - u); a = pawl_angle(L - u)
        for at in PAWL_AT:
            p = pawl_poly(a, at); worst = min(worst, p.distance(R), p.distance(B))
            assert p.intersection(R).area < 1e-6 and p.intersection(B).area < 1e-6, (u, at)
        assert B.intersection(R).area < 1e-9
    print("min gap pawl-ring/body over 20 deg:", round(worst, 4), "mm; body-ring gap", round(B.distance(RING0), 3))
    # phase check: the three pawls give the same alpha
    for u in (1, 4, 7.5, 9.2): print("u", u, [round(pawl_angle(L - u, at), 3) for at in PAWL_AT])
    json.dump({"L": L, "step": 0.05, "alpha": al}, open(os.path.join(os.path.dirname(__file__), "pawl_table.json"), "w"))
