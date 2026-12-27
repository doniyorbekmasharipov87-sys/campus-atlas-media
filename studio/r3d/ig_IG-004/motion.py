"""Timeline of IG-004 'The wheel spins forwards - why does the video show it going backwards?' (Instagram Reel): 43.3 s, native 60 fps,
2598 frames. Car wheel 205/55 R16 (rolling circumference C = 1.9852 m), 5-spoke alloy, filmed at 60 fps with a 1/1000 s shutter.
Every frame is the true state at its own instant (the render IS the camera sampling): wheel angle theta = 360 * X / C (deg),
X = road distance travelled. Slow motion is a real-time map tau(t). Car drives +x, camera on the -y side (wheel turns clockwise on screen)."""
import math
import numpy as np
FPS, DUR = 60, 43.3
NF = int(round(DUR * FPS))
C = 1.9852                       # m, 205/55 R16 nominal: pi * 631.9 mm
RT = C / (2 * math.pi)          # 0.31595 m rolling radius (no slip)
NSP = 5
V_FREEZE = 60 / NSP * C * 3.6    # 85.76 km/h
VOICE = [0.15, 3.95, 8.50, 12.15, 18.20, 24.00, 30.95, 36.30]
shot_bounds = [0.0, 8.4, 12.05, 23.95, 36.2, DUR]
CUTS = shot_bounds[1:-1]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
# shot 2 (explanation, slowed): photo 1 held, true motion photo 1 -> 2 (slowed x174), photo 2 held, then a photo slide-show
P1_END, P2_AT, SLIDE0, SLIDE_DT = 12.50, 15.40, 21.50, 0.40
# shot 3: speed ramp to the freeze, orbit, faster, then true motion slowed x100
R0, R1, H0, H1, F0, F1, SLOW3 = 24.0, 25.0, 25.5, 30.6, 31.0, 32.0, 33.30


def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2


def speed3(t):
    """km/h in shot 3 (video time = real time until SLOW3)"""
    if t < R1: return lerp(80.0, V_FREEZE, seg(t, R0, R1))
    if t < F0: return V_FREEZE
    return lerp(V_FREEZE, 92.0, seg(t, F0, F1))


def _int(fn, a, b, n=3000):
    if b <= a: return 0.0
    x = np.linspace(a, b, n); y = np.array([fn(v) for v in x]); return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


_X3 = {}
def x3(t):
    """road distance (m) in shot 3; slow motion x100 after SLOW3"""
    a = shot_bounds[3]
    if t <= SLOW3:
        key = round(t, 5)
        if key not in _X3: _X3[key] = _int(lambda v: speed3(v) / 3.6, a, t, 2000)
        return _X3[key]
    return x3(SLOW3) + 92.0 / 3.6 * (t - SLOW3) / 100.0


def photo_tau(t):
    """shot 2: real time tau (s) after photo 1, or the held photo instant"""
    if t < P1_END: return 0.0
    if t < P2_AT: return (t - P1_END) / (P2_AT - P1_END) / 60.0
    if t < SLIDE0: return 1 / 60
    return (1 + min(5, int((t - SLIDE0) / SLIDE_DT) + 1)) / 60.0 if t >= SLIDE0 + SLIDE_DT * 0 else 1 / 60


def photo_no(t):
    """number of the photo on screen in shot 2 (None while moving between photos)"""
    if t < P1_END: return 1
    if t < P2_AT: return None
    if t < SLIDE0: return 2
    return 2 + min(5, int((t - SLIDE0) / SLIDE_DT) + 1)


def state(t):
    """(road distance X in m, km/h shown, half-exposure in real seconds, n_spokes, slow factor or None)"""
    k = shot(t)
    if k in (0, 1):
        return 80 / 3.6 * t, 80.0, 1 / 2000, 5, None
    if k == 2:
        tau = photo_tau(t); X = 80 / 3.6 * (shot_bounds[2] + tau)
        moving = P1_END <= t < P2_AT
        return X, 80.0, (1 / 2000 if moving else 0.0) * (1 / 174 if moving else 1), 5, (174 if moving else 0)
    if k == 3:
        return x3(t), speed3(min(t, SLOW3)), (1 / 2000) / (100 if t > SLOW3 else 1), 5, (100 if t > SLOW3 else None)
    return 30 / 3.6 * t, 30.0, 1 / 2000, 6, None


def theta(X):
    """wheel angle (deg) for road distance X (rolling without slipping); top moves +x"""
    return 360.0 * X / C


def rate(t):
    """real seconds per video second (for blur and SFX)"""
    k = shot(t)
    if k == 2: return 1 / 174 if P1_END <= t < P2_AT else 0.0
    if k == 3 and t > SLOW3: return 0.01
    return 1.0


# cameras: (loc, target), lens mm, f-stop  -- sensor 24 mm vertical
HUB = np.array([0.0, 0.0, RT])
def _orb(phi_deg, dist, h, tz, lens):
    p = math.radians(phi_deg); return ((dist * math.sin(p), -dist * math.cos(p), h), (0.0, 0.0, tz)), lens, 5.6


def cam_at(t):
    k = shot(t)
    if k == 0:   # 3/4 front, slow push-in
        u = seg(t, 0.0, 8.4); return _orb(lerp(24, 16, u), lerp(2.45, 2.15, u), lerp(0.62, 0.52, u), lerp(0.47, 0.43, u), 35)
    if k == 1:   # side-on (the view the overlays explain)
        u = seg(t, 8.4, 12.05); return _orb(lerp(3, 0, u), lerp(2.35, 2.2, u), 0.46, 0.46, 35)
    if k == 2:   # side-on close, slow push
        u = (t - 12.05) / (23.95 - 12.05); return _orb(0, lerp(2.0, 1.86, u), 0.30, 0.30, 35)
    if k == 3:
        if t < SLOW3:  # rear 3/4 -> orbit to front 3/4 while the wheel is frozen
            return _orb(lerp(-28, 26, seg(t, H0, H1)), lerp(2.3, 2.1, seg(t, H0, H1)), 0.55, 0.44, 35)
        u = seg(t, SLOW3, 36.2); return _orb(lerp(-4, 0, u), lerp(1.95, 1.85, u), 0.31, 0.31, 35)
    u = (t - 36.2) / (DUR - 36.2); return _orb(lerp(-22, -12, u), lerp(2.3, 2.05, u), 0.50, 0.44, 35)


def wheel_angle(t):
    """total wheel angle (deg, unwrapped) at video time t (+ half exposure offsets in real seconds handled by the caller via X)"""
    X = state(t)[0]; return theta(X) + phase(shot(t))


def phase(k):
    # shot 2: spoke 0 (gold) at 300 deg (upper left) in photo 1 -> +67.2 deg -> 7.2 deg in photo 2; spoke 4 (red) lands at 295.2 = 4.8 deg behind
    if k == 2: return 300.0 - theta(80 / 3.6 * shot_bounds[2])
    if k == 3: return 300.0 - theta(x3(SLOW3)) + 0.0   # slow-motion part starts with the gold spoke at 300 deg
    return 0.0
