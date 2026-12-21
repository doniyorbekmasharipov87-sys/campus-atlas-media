"""Exact geometry of the hyperbolic slot. Units: cm, degrees for phi. No Blender needed.
Rod axis (turned by phi about z): x = A cos p - k z sin p,  y = A sin p + k z cos p,  k = tan(BETA) -> r^2 = A^2 + k^2 z^2 (hyperbola).
python3 geom.py = ledger + numerical collision check of the real solid rod against the real plate."""
import math
import numpy as np
A, BETA, ZT, ZB = 5.0, 45.0, 10.0, -10.2          # waist radius, lean, rod tip / foot height
RHO, CLR, T = 0.45, 0.20, 0.8                     # rod radius, clearance, plate thickness
PZ0, PZ1, PX = -8.6, 13.0, 13.0                   # plate bottom, top, half width
K = math.tan(math.radians(BETA)); W = RHO + CLR
def r_of(z): return math.sqrt(A * A + (K * z) ** 2)
def rod_pt(phi, z, s=1):                          # s=+1 / -1: the two mirrored families of the lattice
    p = math.radians(phi); return np.array([A * math.cos(p) - s * K * z * math.sin(p), A * math.sin(p) + s * K * z * math.cos(p), z])
def rod_dir(phi, s=1):
    p = math.radians(phi); d = np.array([-s * K * math.sin(p), s * K * math.cos(p), 1.0]); return d / np.linalg.norm(d)
def cross_z(phi):                                 # height at which the rod axis crosses the plate plane y = 0
    return -A * math.tan(math.radians(phi)) / K
PHI_IN = -math.degrees(math.atan(K * ZT / A))     # the tip reaches the plate plane
def rod_cloud(phi, ns=260, na=24, rings=(1.0, 0.7)):
    d = rod_dir(phi); u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(d, u)
    p0, p1 = rod_pt(phi, ZB), rod_pt(phi, ZT); s = np.linspace(0, 1, ns)[:, None]; ax = p0 + (p1 - p0) * s
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    return np.concatenate([ax + RHO * q * (math.cos(t) * u + math.sin(t) * v) for q in rings for t in a])
ZC = np.linspace(-13, ZT, 1500); RC = np.sqrt(A * A + (K * ZC) ** 2)
def gap(pts, kind):                               # smallest wall clearance of points lying inside the plate slab (negative = collision)
    q = pts[(np.abs(pts[:, 1]) <= T / 2) & (pts[:, 2] >= PZ0) & (pts[:, 2] <= PZ1)]
    if not len(q): return 9.0
    x, z = np.abs(q[:, 0]), q[:, 2]
    if kind == "curved": d = np.sqrt(np.min((x[:, None] - RC) ** 2 + (z[:, None] - ZC) ** 2, axis=1))
    else: d = np.where(z <= ZT, np.abs(x - A), np.hypot(x - A, z - ZT))
    return float(np.min(W - d))
def contact_phi():
    p = -90.0
    while gap(rod_cloud(p), "straight") > 0: p += 0.02
    return p - 0.02
if __name__ == "__main__":
    print("r(0) =", r_of(0), "| r(10) = %.3f" % r_of(10), "| tip enters at %.2f deg" % PHI_IN, "| rod length %.2f" % (np.linalg.norm(rod_pt(0, ZT) - rod_pt(0, ZB))))
    print("straightness of rod: 3 points on axis collinear, |cross| = %.1e" % np.linalg.norm(np.cross(rod_pt(33, 5) - rod_pt(33, -5), rod_pt(33, 9) - rod_pt(33, -5))))
    g = min(gap(rod_cloud(p), "curved") for p in np.arange(0, 360, 0.5)); print("curved slot, full turn: min clearance %.3f cm (>0 = never touches)" % g)
    print("straight slot of the same width: first contact at %.2f deg" % contact_phi())
    # could ANY single straight slot of this width work? best-fit line to the branch, max deviation:
    z = np.linspace(PZ0, ZT, 400); r = np.sqrt(A * A + z * z); best = min(max(abs((r - m * z - c)) / math.hypot(1, m)) for m in np.linspace(-.5, .6, 111) for c in np.linspace(5, 11, 121))
    print("best straight line misses the curve by up to %.2f cm > clearance %.2f" % (best, CLR))
