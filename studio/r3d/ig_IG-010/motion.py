"""Timeline of IG-010 'Why is there a bend under every sink?' (Instagram Reel): native 1080x1920, 60 fps, every frame rendered.
Bathroom sink in a full cutaway (everything cut on the plane y = 0, camera on the -y side): basin, chrome drain, tailpiece, 1 1/2-inch P-trap,
horizontal arm, PVC stack. Water levels are driven here (both legs of the U, slosh = damped U-tube oscillation T = 0.67 s, calc.py).
World unit = 1 m, z up."""
import math
import numpy as np
FPS, DUR = 60, 40.4
NF = int(round(DUR * FPS))
VOICE = [0.15, 2.15, 6.0, 9.2, 13.0, 18.2, 21.7, 26.6, 34.0]
# geometry (calc.py)
RO, RI = 0.020, 0.0175
XL, XR, RB, ZB = 0.0, 0.09, 0.045, 0.44
XC2, ZC2, RB2, ZARM, XSTK = 0.13, 0.46, 0.04, 0.50, 0.32
WEIR = ZARM - RI                     # 0.4825
DIP = ZB - (RB - RI)                 # 0.4125
ZDRAIN = 0.725                       # basin bottom at the drain
CUTS = [6.0, 13.0, 18.1, 21.6, 26.4, 33.8]          # 6.0 and 13.0 are camera phases (continuous), hard cuts at 18.1, 21.6, 26.4, 33.8
HARD = [18.1, 21.6, 26.4, 33.8]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

T_STOP = 7.0                         # tap closes ("stops")
TAP2_ON, TAP2_OFF = 32.30, 33.35     # refill ("pour in some water")
EVAP0, EVAP1 = 27.0, 30.2            # time-lapse evaporation
TRAP_HIDDEN = (18.1, 21.6)           # straight-pipe comparison


def straight(t): return TRAP_HIDDEN[0] <= t < TRAP_HIDDEN[1]


def tap_flow(t):
    """0..1 valve opening"""
    if t < T_STOP: return 1.0
    if TAP2_ON <= t < TAP2_OFF: return seg(t, TAP2_ON, TAP2_ON + 0.25)
    return 0.0


def stream_span(t):
    """faucet stream: (top fraction, bottom fraction) of the fall 0 = spout, 1 = basin; None if no water in the air"""
    g, H = 9.81, 0.225
    tf = math.sqrt(2 * H / g)                           # 0.21 s fall time
    def fr(dt): return min(1.0, 0.5 * g * dt * dt / H) if dt > 0 else 0.0
    if t < T_STOP: return (0.0, 1.0)
    if t < T_STOP + tf + 0.05: return (fr(t - T_STOP), 1.0)
    if TAP2_ON <= t < TAP2_OFF: return (0.0, fr(t - TAP2_ON) if t - TAP2_ON < tf else 1.0)
    if TAP2_OFF <= t < TAP2_OFF + tf + 0.05: return (fr(t - TAP2_OFF), 1.0)
    return None


def basin_water(t):
    """0..1 thickness of the swirling layer near the drain"""
    if t < T_STOP: return 1.0
    if t < T_STOP + 0.9: return 1 - seg(t, T_STOP + 0.1, T_STOP + 0.9)
    if TAP2_ON + 0.2 <= t < TAP2_OFF + 0.9: return min(seg(t, TAP2_ON + 0.2, TAP2_ON + 0.5), 1 - seg(t, TAP2_OFF + 0.1, TAP2_OFF + 0.9))
    return 0.0


def tail_stream(t):
    """water falling through the tailpiece: 0..1 (thickness)"""
    if t < T_STOP + 0.25: return 1.0
    if t < T_STOP + 1.0: return 1 - seg(t, T_STOP + 0.25, T_STOP + 1.0)
    if TAP2_ON + 0.3 <= t < TAP2_OFF + 1.0: return min(seg(t, TAP2_ON + 0.3, TAP2_ON + 0.45), 1 - seg(t, TAP2_OFF + 0.3, TAP2_OFF + 1.0))
    return 0.0


T_SETTLE = T_STOP + 0.95
OM, TAU, AMP = 2 * math.pi / 0.67, 0.75, 0.0055


def levels(t):
    """(inlet-leg level, outlet-leg level, arm flow depth 0..1, arm flow front x) - z in m"""
    if straight(t): return None
    flowing_full = WEIR + 0.004
    rest = WEIR - 0.0012
    if t < T_SETTLE:
        return flowing_full, flowing_full, 1.0, 0.0
    if t < EVAP0:
        u = t - T_SETTLE; a = AMP * math.exp(-u / TAU) * math.cos(OM * u)
        base = lerp(flowing_full, rest, seg(t, T_SETTLE, T_SETTLE + 0.25))
        dep = 1 - seg(t, T_SETTLE - 0.3, T_SETTLE + 0.9); front = seg(t, T_SETTLE - 0.3, T_SETTLE + 1.2)
        return base + a, min(base - a, WEIR + 0.002), dep, front
    low = DIP - 0.012
    if t < TAP2_ON + 0.45:
        z = lerp(rest, low, seg(t, EVAP0, EVAP1)); return z, z, 0.0, 1.0
    if t < TAP2_OFF + 0.9:
        z = lerp(low, flowing_full, seg(t, TAP2_ON + 0.45, TAP2_ON + 1.0))
        dep = seg(t, TAP2_ON + 0.8, TAP2_ON + 1.0) * (1 - seg(t, TAP2_OFF + 0.4, TAP2_OFF + 1.2)); front = 1 - seg(t, TAP2_ON + 0.8, TAP2_ON + 1.0) + seg(t, TAP2_OFF + 0.4, TAP2_OFF + 1.4)
        return z, z, dep, min(1.0, front)
    u = t - (TAP2_OFF + 0.9); a = AMP * 0.7 * math.exp(-u / TAU) * math.cos(OM * u)
    base = lerp(flowing_full, rest, seg(t, TAP2_OFF + 0.9, TAP2_OFF + 1.2))
    return base + a, min(base - a, WEIR + 0.002), 0.0, 1.0


def seal_open(t):
    L = levels(t); return L is not None and max(L[0], L[1]) < DIP


# ring: dropped at 2.90 s, clinks on the drain flange, falls through the tailpiece, sinks to the bottom of the U
RING_T0 = 2.90
RING_R = 0.0095


def ring_state(t):
    """(x, z, tilt_deg, spin_deg) of the ring centre, or None before it is dropped"""
    if t < RING_T0: return None
    g = 9.81; z0 = 1.12; t1 = math.sqrt(2 * (z0 - (ZDRAIN + 0.004)) / g)        # free fall to the flange
    if t < RING_T0 + t1:
        u = t - RING_T0; return (0.0, z0 - 0.5 * g * u * u, 70 + 200 * u, 340 * u)
    u = t - RING_T0 - t1; zt = ZDRAIN + 0.004
    v0 = 1.2; za = levels(t)[0] if levels(t) else WEIR
    t2 = (-(v0) + math.sqrt(v0 * v0 + 2 * g * (zt - za))) / g                    # through the air in the tailpiece
    if u < t2: return (0.0, zt - v0 * u - 0.5 * g * u * u, 85, 340 * t1 + 120 * u)
    w = u - t2; vs = 0.30                                                          # sinking in water ~0.3 m/s (model)
    zbot = ZB - RB - RI + 0.0024
    d1 = za - (ZB)                                                                  # straight part of the inlet leg
    if w * vs < d1: return (-(RI - RING_R - 0.0028) * min(1.0, w * vs / d1), za - w * vs, lerp(85, 90, min(1.0, w * vs / d1)), 0)
    s = (w * vs - d1) / RB                                                          # slide along the bend (rad)
    s = min(s, math.pi / 2); ang = math.pi + s
    rr = RB + RI - RING_R - 0.0028
    x = (XL + RB) - rr * math.cos(s); z = ZB - rr * math.sin(s)
    tilt = 90.0
    return (x, z, tilt, 0)


# camera keys: (t, phi_deg, dist, tx, tz, dz); hard cuts at HARD
KEYS = [[(0.0, -8, 1.32, 0.10, 0.56, 0.08), (6.0, -3, 1.18, 0.09, 0.54, 0.06), (9.2, 0, 0.72, 0.06, 0.44, 0.02), (13.0, 3, 0.70, 0.07, 0.44, 0.02), (18.1, 7, 0.80, 0.17, 0.45, 0.03)],
        [(18.1, -5, 1.25, 0.11, 0.63, 0.06), (21.6, -2, 1.30, 0.09, 0.65, 0.06)],
        [(21.6, 8, 0.95, 0.08, 0.48, 0.03), (26.4, -4, 0.80, 0.06, 0.45, 0.02)],
        [(26.4, 0, 0.66, 0.06, 0.44, 0.02), (33.8, 4, 0.62, 0.06, 0.435, 0.02)],
        [(33.8, -12, 1.45, 0.10, 0.56, 0.10), (DUR, 8, 1.35, 0.10, 0.55, 0.08)]]


def cam_at(t):
    blk = 0
    for i, h in enumerate(HARD):
        if t >= h: blk = i + 1
    ks = KEYS[blk]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0] or b is ks[-1]:
            u = seg(t, a[0], b[0])
            if blk == len(HARD) and t > (a[0] + b[0]) / 2:          # CTA: keep the max camera speed to the end (no frozen last second)
                u = 0.5 + 1.5 * (t - (a[0] + b[0]) / 2) / (b[0] - a[0])
            v = [lerp(p, q, u) for p, q in zip(a[1:], b[1:])]; break
    phi, dist, tx, tz, dz = v; p = math.radians(phi)
    return ((tx + dist * math.sin(p), -dist * math.cos(p), tz + dz), (tx, 0.0, tz)), 35, 8.0


# centre-line of the drain line (x, z) for overlays: drain -> inlet leg -> U -> outlet leg -> crown bend -> arm -> stack
def trap_path(n=200):
    P = [(0.0, 0.70), (0.0, ZB)]
    for a in np.linspace(math.pi, 2 * math.pi, 40): P.append((XL + RB + RB * math.cos(a), ZB + RB * math.sin(a)))
    P.append((XR, ZC2))
    for a in np.linspace(math.pi, math.pi / 2, 20): P.append((XC2 + RB2 * math.cos(a), ZC2 + RB2 * math.sin(a)))
    P.append((XSTK - 0.028, ZARM)); return np.array(P)
