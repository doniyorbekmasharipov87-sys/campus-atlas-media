"""Timeline + shutter kinematics of the focal-plane shutter Short (CAE-B50-DS014). 44.8 s, native 60 fps, 2688 frames. World unit = 1 mm.
Shutter model: two curtains of 5 blades each; blade i hangs on a lever pair of length R[i] keyed to two shafts 4.6 mm apart (parallelogram),
so every blade translates (never rotates): centre = pivot + R[i]·(cos θ, sin θ). Leading edges move at a uniform 6 mm/ms (simplified)."""
import math
FPS, DUR = 60, 44.8
NF = int(round(DUR * FPS))
VOICE = [0.20, 4.45, 9.15, 15.70, 19.70, 27.05, 33.15, 38.95]
shot_bounds = [0.0, 4.3, 9.0, 16.4, 19.6, 27.0, 33.2, 38.8, DUR]
CUTS = shot_bounds[1:-1]
SHOTS = [(0.0, 4.3, "REAR VIEW · CAMERA + FAN"), (4.3, 9.0, "EXPLODED VIEW"), (9.0, 16.4, "MACRO · SLOW MOTION ×500"),
         (16.4, 19.6, "MACRO · SHUTTER RE-COCKING"), (19.6, 27.0, "MACRO · SLOW MOTION ×1000"), (27.0, 33.2, "MACRO · ROW TIMING · SLOW ×1000"),
         (33.2, 38.8, "REAR VIEW · THE PHOTO"), (38.8, DUR, "")]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
# ---------------------------------------------------------------- shutter geometry (shutter-local x right, z up; aperture 36 x 24 centred)
AW, AH = 36.0, 24.0
BH, BT = 8.0, 0.2                        # blade height, thickness
R = [8.0, 13.25, 18.5, 23.75, 29.0]      # pin radii on the arms
SHAFT_DZ = 2.3                           # the two shafts sit 2.3 mm above/below the pivot line; pins 2.3 mm above/below the blade centre -> parallelogram
XP = -55.0                               # lever shafts x (shaft 2 is 3 mm below/above shaft 1)
ZF, ZR = -16.5, 16.5                     # pivot heights: front (first) curtain below, rear (second) curtain above
SMAX = 25.1 / R[-1]                      # sin(theta) when a curtain is spread: leading edge at +-12.6
THMAX = math.asin(SMAX)
BX0, BX1 = -1.5, 72.0                    # blade extent along x relative to its first pin
V_MM_PER_MS = 6.0                        # leading-edge speed (model): 24 mm in 4 ms
E_TOP, E_BOT = 12.6, -12.5               # front edge spread / collapsed ; rear edge 12.5 -> -12.6
def front_edge_theta(e): return math.asin(max(0.0, min(1.0, (e - (ZF + BH / 2)) / R[-1])))   # e = top edge of the outer blade
def rear_edge_theta(e): return math.asin(max(0.0, min(1.0, ((ZR - BH / 2) - e) / R[-1])))  # e = bottom edge of the outer blade
# ---------------------------------------------------------------- firing events: (start time on screen, exposure time ms, slow factor)
FIRES = [(10.2, 8.0, 500.0), (21.6, 1.0, 1000.0), (27.9, 1.0, 1000.0)]
COCKS = [(16.7, 18.1), (27.1, 27.75)]    # re-cocking: both curtains driven back (front spreads, rear folds)
def edges(t):
    """(front edge z, rear edge z, index of the active firing or -1)"""
    st = None
    for k, (ts, ex, sl) in enumerate(FIRES):
        if t >= ts: st = (k, ts, ex, sl)
    ef, er = E_TOP, ZR - BH / 2                   # cocked: front spread, rear folded (edge 12.5)
    if st:
        k, ts, ex, sl = st; tau = (t - ts) / sl      # real ms -> here in s*1000/sl ... tau in s of real time
        ms = tau * 1000.0
        ef = max(E_BOT, E_TOP - V_MM_PER_MS * ms); er = min(12.5, max(-12.6, E_TOP - V_MM_PER_MS * max(0.0, ms - ex)))
        for (c0, c1) in COCKS:                       # a re-cock after this firing drives both back
            if c0 > ts and t >= c0:
                u = seg(t, c0, c1); ef = lerp(E_BOT, E_TOP, u); er = lerp(-12.6, 12.5, u)
        return ef, er, k
    return ef, er, -1
def row_exposure(t, z):
    """fraction (0..1) of the active firing's exposure this sensor row (height z, mm) has received; rows fade out while re-cocking"""
    ef, er, k = edges(t)
    if k < 0: return 0.0
    ts, ex, sl = FIRES[k]
    for (c0, c1) in COCKS:
        if c0 > ts and t >= c0: return 0.0
    tF = ts + (E_TOP - z) / V_MM_PER_MS / 1000.0 * sl           # front edge passes the row
    tR = ts + (ex + (E_TOP - z) / V_MM_PER_MS) / 1000.0 * sl     # rear edge passes the row
    return max(0.0, min(t, tR) - tF) / (ex / 1000.0 * sl)
# ---------------------------------------------------------------- camera body explode + fan
LENS_OUT = 75.0
def lens_y(t): return LENS_OUT * seg(t, 4.6, 6.0) * (t < 33.2)
def halves_x(t): return 85.0 * seg(t, 5.6, 7.2) * (t < 33.2)
def sensor_y(t): return -32.0 * seg(t, 7.0, 8.2) * (t < shot_bounds[2])   # slides back in the exploded shot only (back in place from the macro cut on)
FAN_REAL, FAN_SLOW = 20.0, 40.0          # rev/s in the story; drawn slowed x40
def fan_angle(t): return 2 * math.pi * FAN_REAL / FAN_SLOW * t
def lcd_on(t): return seg(t, 0.62, 0.9)
if __name__ == "__main__":
    print(NF, round(math.degrees(THMAX), 2))
    for t in (10.2, 11.0, 12.3, 14.2, 15.0, 16.4, 17.4, 18.2, 21.0, 22.0, 23.0, 26.2, 27.5, 30, 33.2):
        ef, er, k = edges(t); print(t, round(ef, 2), round(er, 2), k, round(er - ef, 2), [round(row_exposure(t, z), 2) for z in (11.5, 0, -11.5)])
