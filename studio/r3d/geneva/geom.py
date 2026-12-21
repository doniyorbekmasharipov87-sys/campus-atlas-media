"""GENEVA DRIVE (film projector) geometry, ledger and collision check.  python3 geom.py
1 unit = 2 mm. Plane coordinates (u, v) = (z up, x right); positive angle = u -> v = clockwise seen from the front (-y)."""
import math, numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely import affinity
from shapely.ops import unary_union
N = 4; R = 10.0; C = R / math.sin(math.pi / N)          # slots, crank radius, centre distance
RP, SL = 1.45, 1.50                                     # pin radius, half slot width
RW = C * math.cos(math.pi / N)                          # wheel radius: pin enters exactly along the slot
TIP = 0.95; RL = R - SL - TIP                           # locking radius of the drive disc
FPS_FILM = 24.0
PITCH, FRAME = 4.75 / 2, 19.0 / 2; ZT = 16; RS = ZT * PITCH / (2 * math.pi)   # perforation pitch, 4 perforations = 1 frame, 16-tooth sprocket
rot = lambda g, a, o=(0, 0): affinity.rotate(g, a, origin=o)
def rel(a):                                             # a: drive angle in deg from the line of centres, |a| <= 45 -> wheel angle 0..90
    b = math.atan2(R * math.sin(math.radians(-a)), C - R * math.cos(math.radians(a))); return 45 - math.degrees(b)
def wheel_angle(th):                                    # total wheel angle (deg) for total drive angle th (deg); pin on the line of centres at th = 0, 360, ...
    k = math.floor((th + 180) / 360); a = th - 360 * k
    return 90 * k + (0 if a <= -45 else 90 if a >= 45 else rel(a))
def ratio(a):                                           # wheel speed / drive speed
    c = math.cos(math.radians(a)); L = R / C; return L * (c - L) / (1 - 2 * L * c + L * L) if abs(a) < 45 else 0.0
def wheel(clear=0.04):                                  # wheel at angle 0: slots at 45, 135, ...; hollows at 0, 90, ...
    g = Point(0, 0).buffer(RW - 0.12, 96)
    for k in range(4):
        a = 45 + 90 * k; s = LineString([(C - R, 0), (RW + 4, 0)]).buffer(SL, 24); g = g.difference(rot(s, a))
        h = Point(C * math.cos(math.radians(90 * k)), C * math.sin(math.radians(90 * k))).buffer(RL + clear, 128); g = g.difference(h)
    return g.buffer(-0.12, 8).buffer(0.12, 8)
def pin(th): a = math.radians(-th); return Point(R * math.cos(a), R * math.sin(a)).buffer(RP, 32)      # drive frame -> world, drive centre = origin
def placed(th): return affinity.translate(rot(wheel(), wheel_angle(th)), C, 0)                          # wheel centre at (C, 0)
def lock():                                             # drive's locking disc = full disc minus everything the wheel sweeps
    sw = unary_union([rot(affinity.translate(rot(wheel(0.04), wheel_angle(a)), C, 0), a) for a in np.arange(-47, 47.01, 0.5)]).buffer(0.10)
    g = Point(0, 0).buffer(RL, 128).difference(sw); g = max(g.geoms, key=lambda q: q.area) if g.geom_type != "Polygon" else g
    return g.buffer(-0.15, 8).buffer(0.15, 8).simplify(0.004)
if __name__ == "__main__":
    print(f"r={R*2} mm, C={C*2:.3f} mm, wheel R={RW*2:.2f} mm, lock R={RL*2:.2f} mm, sprocket pitch R={RS*2:.3f} mm")
    T = 1000 / FPS_FILM; print(f"drive {FPS_FILM*60:.0f} rpm, cycle {T:.3f} ms: moving 90/360 -> {T/4:.3f} ms, still {T*.75:.3f} ms; film 19 mm x 24 = {19*24/1000:.3f} m/s mean, 90 min = {19*24*5400/1e6:.2f} km")
    print("peak wheel/drive speed", ratio(0), "check r/(C-r)", R / (C - R)); a = np.linspace(-45, 45, 9001); print("integral of ratio", np.trapezoid([ratio(x) for x in a], a))
    print(f"peak film speed {ratio(0)*FPS_FILM*2*math.pi*RS*2/1000:.2f} m/s")
    W, L = wheel(), lock(); ov = ol = 0; gl = 9; play = 0
    for th in np.arange(-180, 180, 0.5):
        w = placed(th); l = rot(L, -th); p = pin(th); ov = max(ov, w.intersection(p).area); ol = max(ol, w.intersection(l).area)
        if abs(th) > 47: gl = min(gl, w.distance(l))
    print("max overlap pin/wheel", ov, "lock/wheel", ol, "min lock gap at rest", gl, "units (x2 mm)")
    for th in (60, 180, 300):                            # play of the locked wheel
        l = rot(L, -th); d = next(x for x in np.arange(0, 10, 0.05) if affinity.translate(rot(W, x), C, 0).intersection(l).area > 1e-4); print("locked at", th, "deg: wheel can turn only", round(d, 2), "deg")
