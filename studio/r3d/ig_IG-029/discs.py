"""Disc geometry of IG-029 (generic single-lever ceramic cartridge, own model, mm). Lower disc fixed with HOT (-x front), COLD (+x front)
and OUT (back) holes; upper disc carries a hollow (recess in its underside) that always bridges to OUT. Lever lift alpha -> the upper
disc slides towards the front by s = H_STEM * sin(alpha); lever turn psi -> the upper disc (with slider and lever) turns by psi about
the cartridge axis. Open area = hollow  ∩  inlet hole (shapely). Temperature model: equal supply pressures, flow through each inlet
proportional to its open area -> T = (A_hot * T_HOT + A_cold * T_COLD) / (A_hot + A_cold)."""
import math
from shapely.geometry import box, Point
from shapely import affinity
R_DISC = 12.5
H_STEM = 15.0
T_HOT, T_COLD = 60.0, 10.0


def rbox(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=16)


HOT = rbox(-7.2, -7.9, -2.0, -3.3, 1.2)
COLD = rbox(2.0, -7.9, 7.2, -3.3, 1.2)
OUT = rbox(-6.5, 0.8, 6.5, 7.4, 2.0)
HOLLOW0 = rbox(-4.6, -2.6, 4.6, 9.6, 2.2)          # in upper-disc coordinates


def hollow(s, psi):
    """hollow outline in lower-disc (world) coordinates for slide s (mm, towards -y) and turn psi (deg, CCW from above)"""
    return affinity.rotate(affinity.translate(HOLLOW0, 0, -s), psi, origin=(0, 0))


def slide(alpha): return H_STEM * math.sin(math.radians(alpha))


def state(alpha, psi):
    h = hollow(slide(alpha), psi)
    ah, ac, ao = h.intersection(HOT).area, h.intersection(COLD).area, h.intersection(OUT).area
    a_in = ah + ac
    T = (ah * T_HOT + ac * T_COLD) / a_in if a_in > 1e-6 else None
    return dict(s=slide(alpha), a_hot=ah, a_cold=ac, a_out=ao, a_in=a_in, flow=min(a_in, ao), T=T, poly=h)


A_FULL = state(19.47, 0.0)["flow"]
if __name__ == "__main__":
    print("hole areas hot/cold/out", round(HOT.area, 2), round(COLD.area, 2), round(OUT.area, 2))
    for a in (0, 5, 10, 15, 19.47):
        st = state(a, 0); print(f"lift {a:5.2f} deg  slide {st['s']:.2f} mm  hot {st['a_hot']:.2f} cold {st['a_cold']:.2f} out {st['a_out']:.2f} mm2  flow {st['flow']:.2f}  T {st['T']}")
    for p in (-35, -25, -15, 0, 15, 25, 35):
        st = state(19.47, p); print(f"turn {p:4d}  hot {st['a_hot']:.2f} cold {st['a_cold']:.2f} out {st['a_out']:.2f} flow {st['flow']:.2f}  T {st['T'] if st['T'] is None else round(st['T'],1)}")
