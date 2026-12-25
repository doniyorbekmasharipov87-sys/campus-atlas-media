"""Kinematic chain-fountain model (CAE-B50-DS001). Metres, z up, floor z = 0. Pure numpy, no Blender.
Steady state of Biggins & Warner: the moving chain follows a FIXED inverted catenary z = H + c - a cosh((x-b)/a) from the pickup point
P0 = (0, 0, H) down to the floor; every bead slides along it at v. In the pot the chain lies in coiled layers (Archimedean spirals,
in/out alternating) and is taken from the top layer; on the floor it is laid in the same way around the landing point.
Bead j (j = 0 first out of the pot) has left the pile when D(tau) >= j p, D = chain length pulled out. Between the take-off bead and the
catenary, and between the catenary and the lay point, the path is a cubic Bezier (tangent-continuous). Beads stay one pitch apart
along the path, so links never stretch; positions in the piles never change while at rest."""
import math, numpy as np
G, H1, ALPHA, BETA = 9.81, 1.00, 0.12, 0.11
V = math.sqrt(G * H1 / (1 - ALPHA - BETA)); C = ALPHA * V * V / G; A = 0.015
B = A * math.acosh(C / A); W = B + A * math.acosh((C + H1) / A); H2 = C - A
P = 0.006; RB = 0.00225                         # pitch, ball radius
H = H1                                          # pickup point height above the floor
CUP_R_IN, CUP_DEPTH, CUP_WALL = 0.0465, 0.125, 0.0045
RIM_Z = H + 0.012                               # cup rim 12 mm above the pickup point P0
CUP_BOT = RIM_Z - CUP_DEPTH                     # inner bottom
LAYER_DZ, RING_DR = 0.0046, 0.0049              # > ball diameter 4.5 mm: no overlap between layers / turns
def spiral_layers(r_out, r_in, n_layers, z0, cx, cy, top_down):
    """beads at pitch P along stacked Archimedean spirals; returns (N,3) and tangent (N,3). top_down: index 0 = top layer"""
    pts, tans = [], []
    turns = (r_out - r_in) / RING_DR
    for L in range(n_layers):
        outward = (L % 2 == 1)
        # sample the spiral densely, then resample at pitch P
        th = np.linspace(0, turns * 2 * np.pi, 6000)
        r = r_out - RING_DR * th / (2 * np.pi); ph = th + 0.7
        if outward: r = r[::-1]; ph = ph[::-1]          # retrace inward layer's spiral outward: continuous at the layer step
        xy = np.stack([cx + r * np.cos(ph), cy + r * np.sin(ph)], 1)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        s = np.arange(0, seg[-1], P)
        x = np.interp(s, seg, xy[:, 0]); y = np.interp(s, seg, xy[:, 1])
        z = np.full_like(x, z0 + L * LAYER_DZ)
        q = np.stack([x, y, z], 1); pts.append(q)
    return pts
def build_piles(pot_len=26.0, floor_cap=30.0):
    """pot: list of beads in consumption order (top layer first). floor: lay slots in order (bottom layer first)."""
    pot_layers = spiral_layers(CUP_R_IN - RB - 0.0006, 0.0115, 40, CUP_BOT + RB + 0.0003, 0.0, 0.0, True)
    pts = np.concatenate(pot_layers); n = int(pot_len / P); pts = pts[:n]          # bottom layer first ...
    pot = pts[::-1].copy()                                                          # ... reversed: top layer first, continuous
    floor_layers = spiral_layers(0.062, 0.006, 30, RB + 0.0002, W, 0.0, False)
    fl = np.concatenate(floor_layers)[: int(floor_cap / P)]
    return pot, fl
POT, FLOOR = build_piles()
def catenary(n=900):
    """fixed arch from P0 down to z = cut height; returns points ordered pot -> floor"""
    x = np.linspace(0, W, n * 4); z = H + C - A * np.cosh((x - B) / A)
    return np.stack([x, np.zeros_like(x), z], 1)
CAT = catenary()
def resample(path, spacing):
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    return seg
def bez(p0, p1, p2, p3, n=200):
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * p3
def pile_tangent(arr, j):
    j = int(min(max(j, 1), len(arr) - 2)); t = arr[j + 1] - arr[j - 1]; n = np.linalg.norm(t); return t / n if n > 0 else np.array([1.0, 0, 0])
def floor_top(nlaid):
    """height of the top of the floor coil after nlaid beads"""
    return FLOOR[min(len(FLOOR) - 1, max(0, nlaid - 1)), 2] + RB
def flight_path(D):
    """path (dense polyline) from the take-off bead to the lay point, for D metres pulled out; returns (path, cumulative length)"""
    jt = D / P; j0 = int(math.floor(jt)); fr = jt - j0
    tk = POT[min(j0, len(POT) - 1)] * (1 - fr) + POT[min(j0 + 1, len(POT) - 1)] * fr       # take-off point slides along the coil
    tt = -pile_tangent(POT, j0)                                                             # chain leaves towards the previous (already lifted) bead
    tt[2] = 0.0; tt /= max(1e-9, np.linalg.norm(tt))
    # catenary part: from P0 down to cut height zc (above the floor coil)
    ncut = int(max(0, (D - 2.0) / P))                                                     # rough laid count (refined below)
    zc = 0.085 + floor_top(ncut)
    cat = CAT[CAT[:, 2] >= zc]
    t0 = cat[1] - cat[0]; t0 /= np.linalg.norm(t0)
    up = np.linalg.norm(cat[0] - tk)
    pick = bez(tk, tk + tt * 0.007 + np.array([0, 0, 0.014]), cat[0] - t0 * min(0.05, 0.45 * up), cat[0], 160)
    seg_len = lambda q: np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    L1 = seg_len(pick)[-1] + seg_len(cat)[-1]
    # lay point: laid length = D - L_flight (iterate twice)
    Lf = 0.12
    for _ in range(3):
        lam = D - (L1 + Lf); m = lam / P; m0 = int(math.floor(m)); fm = m - m0
        if m0 < 0: lp = FLOOR[0]; lt = pile_tangent(FLOOR, 1)
        else:
            lp = FLOOR[min(m0, len(FLOOR) - 2)] * (1 - fm) + FLOOR[min(m0 + 1, len(FLOOR) - 1)] * fm; lt = pile_tangent(FLOOR, m0)
        lt = lt.copy(); lt[2] = 0; lt /= max(1e-9, np.linalg.norm(lt))
        e = cat[-1]; te = cat[-1] - cat[-2]; te /= np.linalg.norm(te)
        drop = e[2] - lp[2]
        low = bez(e, e + te * 0.45 * drop, lp + lt * 0.015 + np.array([0, 0, 0.010]), lp, 160)
        Lf = seg_len(low)[-1]
    path = np.concatenate([pick, cat[1:], low[1:]]); cum = seg_len(path)
    return path, cum, max(0.0, D - cum[-1])
def beads(D):
    """(N,3) positions of all beads in display order j = 0..N-1 (floor end first) for pulled length D; also tangent for rods"""
    path, cum, lam = flight_path(D)
    n = len(POT); j = np.arange(n); d = D - j * P                                    # distance of bead j past the take-off point
    out = np.empty((n, 3))
    inpile = d < 0; out[inpile] = POT[inpile]
    fly = (d >= 0) & (d <= cum[-1])
    for k in range(3): out[fly, k] = np.interp(d[fly], cum, path[:, k])
    onfl = d > cum[-1]
    jj = j[onfl]; out[onfl] = FLOOR[np.minimum(jj, len(FLOOR) - 1)]                 # bead j rests at floor slot j (laid in order)
    return out
if __name__ == "__main__":
    print(f"V {V:.3f} C {C:.4f} B {B:.4f} W {W:.4f} H2 {H2:.4f}; pot beads {len(POT)} floor slots {len(FLOOR)}")
    print("pot top z", POT[0, 2], "bottom", POT[-1, 2], "rim", RIM_Z, "cup bottom", CUP_BOT)
    print("floor coil layer len (m)", round(len(FLOOR) * P / 30, 2))
PL_EDGE, PL_HALF = 0.053, 0.16                  # stone plinth: front face x = 53 mm (cup outer wall at 51 mm), half depth in y
PL_TOP = CUP_BOT - 0.012                        # cup base 12 mm thick
