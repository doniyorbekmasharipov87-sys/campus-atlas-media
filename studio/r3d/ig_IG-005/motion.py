"""Timeline of IG-005 'Leave the fridge door open - does the kitchen get colder or warmer?' (Instagram Reel).
World: 1 m units, z up. Fridge 0.60 W x 0.66 D x 1.80 H, front at y = -0.33, door hinged on the LEFT (x = -0.30), counters on the left,
back wall at y = +0.47 (hidden = cutaway while the camera is behind the fridge). Native 1080x1920, 60 fps, every frame rendered."""
import math
FPS = 60
VOICE = [0.15, 4.65, 10.15, 15.85, 23.30, 31.45]
DUR = 37.6
NF = int(round(DUR * FPS))
shot_bounds = [0.0, 4.55, 10.0, 15.6, 23.2, 31.35, DUR]
CUTS = [4.55, 23.2]                       # hard cuts (the other boundaries are continuous camera moves)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
FX0, FX1, FY0, FY1, FH = -0.30, 0.30, -0.33, 0.33, 1.80
T_PANEL = (10.55, 11.45)                  # cutaway: right side panel slides out and away
T_IN = 12.35                              # 'pumps heat': room heat (gold) starts flowing into the open cabinet
T_LOOP = 12.9                             # refrigerant dots start circulating
T_OUT = 13.9                              # hot air (red) rises from the back coils ('out through the coils')
T_BULB = 29.25                            # 'light bulb' - pendant lamp switches on
T_WALL_BACK = 23.2                        # back wall visible again from here (front view)


def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2


def door_angle(t):
    """degrees open; already moving at frame 0 (30 deg), fully open 100 deg at 2.1 s, stays open all day"""
    return 30 + 70 * seg(t, -0.6, 2.1)


# camera keys: (t, loc, target, lens)
CAM = [
    (0.00, (1.55, -2.55, 1.35), (0.00, -0.30, 0.92), 30),
    (4.55, (1.25, -2.05, 1.25), (0.00, -0.30, 0.90), 30),
    # S1 low floor view, cold air pouring onto the floor, then orbit round the right side to the back
    (4.551, (1.10, -2.15, 0.30), (-0.05, -0.50, 0.42), 24),
    (8.40, (0.95, -1.90, 0.32), (-0.05, -0.50, 0.42), 24),
    (10.00, (2.25, 1.20, 1.60), (0.00, -0.05, 0.95), 26),
    # S2 right-rear 3/4: cutaway, heat in at the front, out at the back
    (15.60, (2.40, 0.80, 1.50), (0.00, -0.08, 0.95), 26),
    # S3 numbers: push to the compressor (100 W), front (200 W), back coil (300 W)
    (16.20, (1.85, 0.75, 0.85), (0.02, 0.10, 0.45), 28),
    (17.90, (1.25, 0.85, 0.50), (0.02, 0.20, 0.20), 28),
    (19.00, (1.95, 0.05, 1.15), (0.00, -0.25, 0.80), 26),
    (20.70, (1.95, -0.10, 1.10), (0.00, -0.30, 0.85), 26),
    (21.60, (2.00, 1.20, 1.35), (0.00, 0.25, 0.95), 26),
    (23.199, (2.05, 1.35, 1.40), (0.00, 0.25, 0.95), 26),
    # S4 whole kitchen from the front-right: net +100 W, the lamp comparison
    (23.20, (2.10, -2.80, 1.75), (-0.35, -0.05, 1.05), 24),
    (31.35, (1.80, -3.25, 1.70), (-0.40, -0.05, 1.05), 24),
    (DUR, (1.35, -3.45, 1.65), (-0.40, -0.05, 1.05), 24),
]


def cam_at(t):
    if 8.40 < t < 10.00:                  # orbit round the right side on an arc about the fridge (never brushes past the side panel)
        (_, la, ga, fa), (_, lb, gb, fb) = CAM[3], CAM[4]; k = seg(t, 8.40, 10.00)
        ra, rb = math.hypot(la[0], la[1]), math.hypot(lb[0], lb[1]); aa, ab = math.atan2(la[1], la[0]), math.atan2(lb[1], lb[0])
        r = lerp(ra, rb, k) + 0.35 * math.sin(math.pi * k); an = lerp(aa, ab, k)
        loc = (r * math.cos(an), r * math.sin(an), lerp(la[2], lb[2], k))
        return (loc, tuple(lerp(x, y, k) for x, y in zip(ga, gb))), lerp(fa, fb, k)
    for (ta, la, ga, fa), (tb, lb, gb, fb) in zip(CAM, CAM[1:]):
        if ta <= t <= tb:
            k = seg(t, ta, tb) if tb - ta > 0.01 else 1.0
            return (tuple(lerp(a, b, k) for a, b in zip(la, lb)), tuple(lerp(a, b, k) for a, b in zip(ga, gb))), lerp(fa, fb, k)
    _, l, g, f = CAM[-1]
    return (l, g), f


def wall_visible(t):
    return not (8.9 < t < T_WALL_BACK)


def panel_off(t):
    """right side panel of the cabinet: 0 = in place, 1 = slid away (cutaway); back in place for the front shots"""
    if t < T_PANEL[0] or t >= T_WALL_BACK: return 0.0
    return seg(t, *T_PANEL)


if __name__ == "__main__":
    for t in (0, 1, 2, 4.6, 9, 10, 12, 16, 18, 20, 22, 24, 30, 38):
        print(t, shot(t), round(door_angle(t), 1), cam_at(t))
