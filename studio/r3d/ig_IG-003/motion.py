"""Timeline of IG-003 'Which point of a rolling bike wheel is standing still?' (Instagram Reel): 42.5 s, native 60 fps, 2550 frames.
Real speed 18 km/h = 5 m/s, wheel outer radius R = 0.336 m (700x25C). Slow motion is a time map tau(t) (real seconds) with rate s(t);
the hub is at X = X0(shot) + V * tau, the wheel angle is X / R (rolling without slipping, exact)."""
import math
import numpy as np
FPS, DUR = 60, 42.5
NF = int(round(DUR * FPS))
V_, R = 5.0, 0.336
SPOT_HALF = 0.050          # gold paint spot: +-0.050 rad (+-17 mm on the tread)
VALVE_A = math.pi * 0.62
VOICE = [0.15, 6.60, 11.35, 17.95, 24.50, 31.15, 35.65]
shot_bounds = [0.0, 6.5, 24.3, 31.0, 35.5, DUR]
CUTS = shot_bounds[1:-1]
SHOTS = [(0.0, 6.5, "REAL SPEED · 18 km/h"), (6.5, 8.2, "SLOWING DOWN…"), (8.2, 24.3, "SLOW MOTION ×10"),
         (24.3, 31.0, "SLOW MOTION ×10 … ×50"), (31.0, 35.5, "PHOTO · SHUTTER 1/250 s"), (35.5, DUR, "")]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
T_CUSP = 27.75             # the spot touches the road (shot 2)
T_CLICK = 31.80            # shutter click (shot 3), on "photos"
TURN = 2 * math.pi * R


def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2


def rate(t):
    """real seconds per video second"""
    k = shot(t)
    if k == 0: return 1.0
    if k == 1: return lerp(1.0, 0.1, seg(t, 6.5, 8.2))
    if k == 2:
        d = abs(t - T_CUSP); return lerp(0.02, 0.1, smooth((d - 0.35) / 1.5))
    if k == 3: return 0.1 if t < T_CLICK else 0.0
    return 0.0


_cache = {}


def _tau_table(k):
    if k not in _cache:
        a, b = shot_bounds[k], shot_bounds[k + 1]; ts = np.linspace(a - 0.2, b + 0.2, 4001); r = np.array([rate(min(max(x, a), b - 1e-9)) for x in ts])
        tau = np.concatenate([[0], np.cumsum((r[1:] + r[:-1]) / 2 * np.diff(ts))]); _cache[k] = (ts, tau)
    return _cache[k]


def real_time(t, k=None):
    k = shot(t) if k is None else k; ts, tau = _tau_table(k); return float(np.interp(t, ts, tau))


# hub position per shot: X0 chosen so the gold spot touches the road at the right moments
def _x0(k):
    if k == 2: return 3 * TURN - V_ * real_time(T_CUSP, 2)          # spot at the bottom exactly at T_CUSP, x = 3 turns = 6.333 m
    if k == 3: return 1.00 - V_ * real_time(T_CLICK, 3)              # wheel centred at x = 1.00 when the shutter clicks
    return 0.0


def hub_x_t(t, k=None):
    k = shot(t) if k is None else k
    if k == 3 and t > T_CLICK: t = T_CLICK                           # photo: frozen exactly at the click
    return _x0(k) + V_ * real_time(t, k)


def exposure(t):
    """(camera half-exposure in video seconds, wheel half-exposure in real seconds); 180 deg shutter, or the 1/60 s photo"""
    if shot(t) == 3 and t >= T_CLICK: return (0.0, 1 / 500)          # 1/250 s photo
    return (1 / 240, rate(t) / 240)


def train_x(t): return 0.25 * (t - 37.6)                             # slow roll, 0.25 m/s on screen


AL = 0.17                  # arrow length for 18 km/h
def arrows(t, X):
    """(name, tail, signed length, visible) of the velocity arrows (fixed in space at top / hub / bottom, in front of the wheel)"""
    if shot(t) != 1 and not (shot(t) == 2 and False): pass
    k = shot(t)
    if not (k == 1 and t > 8.6) and not (k == 1): return []
    y = -0.10; out = []
    g_h = seg(t, 9.10, 9.55)                                         # hub: "The hub moves with the bike"
    out.append(("ht", (X, y, R), AL * g_h, g_h > 0.01))
    g_tr = seg(t, 11.40, 11.85)                                      # everything rides forward: top and bottom too
    g_sp = seg(t, 12.15, 12.65)                                      # "also spins": spin arrows
    g_gold = seg(t, 15.35, 15.75)                                    # "thirty-six": sum = 2v
    show_top = g_gold < 1.0
    out.append(("tt", (X, y, 2 * R + 0.016), AL * g_tr, g_tr > 0.01 and show_top))
    out.append(("ts", (X + AL * g_tr, y, 2 * R + 0.016), AL * g_sp, g_sp > 0.01 and show_top))
    out.append(("tg", (X, y, 2 * R + 0.016), 2 * AL * g_gold, g_gold > 0.01))
    canc = seg(t, 20.35, 21.30)                                      # "cancels it exactly"
    out.append(("bt", (X, y, 0.036), AL * g_tr * (1 - canc), g_tr > 0.01 and canc < 0.995))
    out.append(("bs", (X, y, 0.016), -AL * g_sp * (1 - canc), g_sp > 0.01 and canc < 0.995))
    return out


def zero_dot(t):
    if shot(t) != 1: return 0.0
    return 0.017 * seg(t, 21.30, 21.75)


def spot_pos(X):
    """world position of the gold spot (tread centre) for hub x = X"""
    b = X / R
    return np.array([X - R * math.sin(b), 0.0, R - R * math.cos(b)])


def trail_pts(t):
    if shot(t) != 2: return None
    a = shot_bounds[2]; ts = np.linspace(a, t, max(2, int((t - a) * 120)))
    P = np.array([spot_pos(hub_x_t(x, 2)) for x in ts]); P[:, 1] = -0.022                  # just outside the tyre face (camera side)
    P[:, 2] = np.maximum(P[:, 2], 0.0) + 0.0030
    return P


def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return (tgt[0] + dist * math.cos(el) * math.sin(az), tgt[1] - dist * math.cos(el) * math.cos(az), tgt[2] + dist * math.sin(el)), tgt


def cam_bike(t):
    """((loc, target), lens mm, f-stop)"""
    k = shot(t); X = hub_x_t(t)
    if k == 0:                       # tracking 3/4 front-low view swinging to the side
        u = t / shot_bounds[1]
        return orbit(lerp(-38, -8, smooth(u)), lerp(8, 5, u), lerp(2.15, 2.40, u), (X + 0.04, 0.0, 0.36)), 35, 8.0
    if k == 1:                       # side view, tracking the hub
        u = seg(t, 6.5, 24.3)
        return orbit(lerp(-3, 3, u), lerp(3, 2, u), lerp(2.45, 2.38, u), (X + 0.10, -0.05, 0.357)), 35, 11.0
    if k == 2:                       # wide tracking -> macro at the landing point (static) -> pull back to show the arch
        xc = 3 * TURN; u1 = seg(t, 24.3, 26.9); u2 = seg(t, 29.0, 30.9)
        wt = (X + 0.06, 0.0, 0.357); wl = (X + 0.06, -2.35, 0.40)
        mt = (xc, 0.0, 0.045); ml = (xc - 0.06, -0.62, 0.075)
        bt = (xc + 0.62, 0.0, 0.40); bl = (xc + 0.62, -4.6, 0.50)
        L = lambda p, q, w: tuple(lerp(p[i], q[i], w) for i in range(3))
        loc = L(L(wl, ml, u1), bl, u2); tgt = L(L(wt, mt, u1), bt, u2)
        return (loc, tgt), lerp(lerp(35, 42, u1), 35, u2), lerp(lerp(11.0, 9.0, u1), 16.0, u2)
    if k == 3:                       # static 'photographer' view, slow push-in after the click
        u = seg(t, T_CLICK, 35.5)
        return ((1.00, lerp(-2.45, -2.15, u), 0.40), (1.00, 0.0, 0.357)), 35, 11.0
    return ((0, -2, 0.4), (0, 0, 0.3)), 35, 11.0


def cam_train(t):
    u = seg(t, 35.5, DUR); X = train_x(t)
    return orbit(lerp(-22, -12, u), lerp(4, 6, u), lerp(3.75, 3.55, u), (X + 0.05, 0.0, 0.10)), 35, 14.0


if __name__ == "__main__":
    for t in (0, 6.5, 8.2, 12, 24.3, 27.75, 30.9, 31.0, 31.8, 35.4):
        print(t, shot(t), round(rate(t), 3), round(real_time(t), 4), round(hub_x_t(t), 3), [round(x, 4) for x in spot_pos(hub_x_t(t))])


def spp_for(t, base):
    """more samples where the 1/250 s photo blur needs them"""
    return max(base, 8) if (shot(t) == 3 and t >= T_CLICK - 0.2) else base
