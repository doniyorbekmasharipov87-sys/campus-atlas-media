"""Timeline of IG-027 'The lighter weight wins the see-saw — why?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every shot is anchored to them.
Model: an oak lever beam (800 x 40 x 18 mm) on a steel axle through its centroid; brass hook weights hang from stirrups whose pins run
in a slot on the axle line, so the beam's own weight gives no torque and hanging weights act at their horizontal distance from the axle.
World: 1 m, z up, x along the beam (+x = right = light side), front = -y; axle at (0, 0, ZA). theta > 0 = right side down."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.30, 0.34, 0.36, 0.32, 0.34, 0.36, 0.30]
EST = [3.3, 3.5, 3.95, 5.1, 6.6, 5.45, 5.1, 3.3]


def _words(i):
    try: return json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return None


VLEN = [(_words(i)[-1]["end"] + 0.06) if _words(i) else e for i, e in enumerate(EST)]
VOICE = [0.12]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.70, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS
T1, T2, T3, T4, T5, T6, T7 = (VOICE[k] - 0.08 for k in range(1, 8))


def wtime(i, word, nth=0):
    ws = _words(i)
    if not ws: return VOICE[i] + 0.3
    k = 0
    for w in ws:
        if w["text"].lower().strip(".,!?:;").startswith(word.lower()):
            if k == nth: return VOICE[i] + w["start"]
            k += 1
    raise KeyError(word)


smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k

# ---- geometry / physics (calc.py)
G = 9.81
ZA = 0.42                       # axle height above the bench top
BL, BH, BT = 0.80, 0.040, 0.018  # beam length, height, thickness
MH, XH = 2.0, -0.10             # heavy weight 2 kg at 10 cm left
ML = 1.0                        # light weight 1 kg (position xl(t))
MB = 700 * BL * BH * BT; IB = MB * BL ** 2 / 12
TH_STOP = math.radians(10.0)    # rubber pads on the stop bar at x = +-5.8 cm
XSTOP = 0.058
PEND_L = 0.115; PEND_W = math.sqrt(G / PEND_L)   # stirrup pin -> weight centre, swing angular frequency


def alpha_at(xl): return (ML * G * xl + MH * G * XH) / (IB + MH * XH ** 2 + ML * xl ** 2)


T_PIN1 = wtime(2, "pin") - 0.12            # shot 2: pin slides out (0.30 s)
T_REL1 = T_PIN1 + 0.32                     # beam released
T_REP = wtime(2, "Here") - 0.10            # hard cut: replay from the release, slowed x4
SLOW = 4.0
T_MV0, T_MV1 = wtime(5, "Move"), wtime(5, "20") + 0.45          # light weight slides 30 -> 20 cm
T_PIN2 = wtime(5, "balances") - 0.45                            # pin out at 20 cm: the beam stays level
T_MV2, T_MV3 = wtime(5, "out") - 0.10, wtime(5, "out") + 0.45   # 20 -> 22 cm, then it tips
A1 = alpha_at(0.30)
T_STOP1 = math.sqrt(2 * TH_STOP / A1)      # 0.34 s real


def bounce(tau):
    """small rubber-stop rebound after contact (deg -> rad), tau = real seconds after contact"""
    if tau < 0: return 0.0
    return -math.radians(0.9) * math.exp(-9 * tau) * abs(math.sin(2 * math.pi * 5.5 * tau))


def tip(tau, a):
    """beam angle tau real seconds after release with constant angular acceleration a, onto the stop"""
    if tau <= 0: return 0.0
    ts = math.sqrt(2 * TH_STOP / a)
    if tau < ts: return 0.5 * a * tau * tau
    return TH_STOP + bounce(tau - ts)


def xl(t):
    """light weight position (m, + right)"""
    if t < T5 or t < T_MV0: return 0.30 if t < T5 else 0.30
    if t < T_MV1: return lerp(0.30, 0.20, smooth((t - T_MV0) / (T_MV1 - T_MV0)))
    if t < T_MV2: return 0.20
    if t < T_MV3: return lerp(0.20, 0.22, smooth((t - T_MV2) / (T_MV3 - T_MV2)))
    return 0.22


# shot 5 tipping: integrate once (pin out, torque appears when xl > 20 cm)
_ts = np.arange(T_MV2, DUR + 0.5, 1 / 600.0); _th = np.zeros_like(_ts); _w = 0.0; _hit = None
for k in range(1, len(_ts)):
    th = _th[k - 1]
    if _hit is None:
        _w += alpha_at(xl(_ts[k])) * (1 / 600.0); th = th + _w / 600.0
        if th >= TH_STOP: th = TH_STOP; _hit = _ts[k]
    else: th = TH_STOP + bounce(_ts[k] - _hit)
    _th[k] = max(0.0, th)
T_HIT2 = _hit


def theta(t):
    if t < T2: return 0.0
    if t < T_REP: return tip(t - T_REL1, A1)
    if t < T3: return tip((t - T_REP - 0.25) / SLOW, A1)
    if t < T5: return 0.0                                   # pin back in (new shot)
    if t < T_MV2: return 0.0
    return float(np.interp(t, _ts, _th))


def pin_out(t):
    """lock pin pulled distance (m) toward the camera"""
    if t < T2: return 0.0
    if t < T3: return 0.07 * smooth((t - T_PIN1) / 0.30) if t < T_REP else 0.07
    if t < T5: return 0.0
    return 0.07 * smooth((t - T_PIN2) / 0.30)


def swing_h(t):
    """heavy weight swing angle (rad, about y): just hung at frame 0 (shots 1-2), small kick on the hard stop"""
    s = 0.0
    if t < T3: s += math.radians(7.0) * math.exp(-0.55 * t) * math.cos(PEND_W * t + 0.4)
    if T2 <= t < T_REP and t > T_REL1 + T_STOP1: s += math.radians(-1.6) * math.exp(-1.2 * (t - T_REL1 - T_STOP1)) * math.sin(PEND_W * (t - T_REL1 - T_STOP1))
    return s


def swing_l(t):
    """light weight swing: small at the start, kick at the stop, lag while it slides"""
    s = 0.0
    if t < T3: s += math.radians(2.5) * math.exp(-0.5 * t) * math.cos(PEND_W * t + 1.9)
    if T2 <= t < T_REP and t > T_REL1 + T_STOP1:
        u = t - T_REL1 - T_STOP1; s += math.radians(3.5) * math.exp(-1.0 * u) * math.sin(PEND_W * u)
    if T_REP <= t < T3:
        u = (t - T_REP - 0.25) / SLOW - T_STOP1
        if u > 0: s += math.radians(3.5) * math.exp(-1.0 * u) * math.sin(PEND_W * u)
    if t >= T_MV0:                                          # lag while sliding (a = d2x/dt2 -> phi ~ -a/g), then free ringing
        h = 1 / 120; a = (xl(t + h) - 2 * xl(t) + xl(t - h)) / h ** 2
        s += max(-0.08, min(0.08, -a / G)) * 0.8
        for t0 in (T_MV1, T_MV3):
            if t > t0: s += math.radians(1.2) * math.exp(-1.0 * (t - t0)) * math.sin(PEND_W * (t - t0))
    if T_HIT2 and t > T_HIT2: u = t - T_HIT2; s += math.radians(2.0) * math.exp(-1.0 * u) * math.sin(PEND_W * u)
    return s


def beam_pt(x, z, t, y=0.0):
    """world point of beam-local (x, z) (z from the axle line)"""
    th = theta(t); c, s = math.cos(th), math.sin(th)
    return (x * c + z * s, y, ZA - x * s + z * c)


# ---- cameras (loc, target, lens, fstop); sensor 24 mm vertical
def cam_at(t):
    if t < T1:    # 3/4 front-left, push-in (both weights big in frame)
        u = smooth(t / T1); return (lerp(-0.62, -0.54, u), lerp(-0.82, -0.72, u), lerp(0.52, 0.50, u)), (0.06, 0.0, 0.28), 24.0, 7
    if t < T2:    # front, slight arc
        u = (t - T1) / (T2 - T1); return (lerp(0.02, 0.12, u), -1.08, 0.45), (0.08, 0.0, 0.28), 24.0, 9
    if t < T_REP:  # 3/4 front-right, lower
        u = (t - T2) / (T_REP - T2); return (lerp(0.64, 0.60, u), lerp(-0.76, -0.72, u), 0.42), (0.06, 0.0, 0.28), 24.0, 7
    if t < T3:    # replay: close on the light end, slowed x4
        u = (t - T_REP) / (T3 - T_REP); return (lerp(0.56, 0.52, u), -0.44, lerp(0.37, 0.36, u)), (0.24, 0.0, 0.28), 28.0, 5
    if t < T4:    # straight front, long lens (flat, for the distances)
        u = (t - T3) / (T4 - T3); return (0.08, lerp(-1.62, -1.55, u), 0.34), (0.08, 0.0, 0.31), 40.0, 14
    if t < T5:    # front-high, closer, centred between the weights
        u = (t - T4) / (T5 - T4); return (lerp(0.06, 0.12, u), lerp(-1.06, -1.00, u), 0.50), (0.10, 0.0, 0.33), 24.0, 9
    if t < T6:    # 3/4 right, along the beam to the sliding weight
        u = (t - T5) / (T6 - T5); return (lerp(0.68, 0.62, u), lerp(-0.72, -0.68, u), 0.47), (0.12, 0.0, 0.28), 25.0, 7
    u = (t - T6) / (DUR - T6); e = smooth(min(1.0, (t - T6) / 2.5))   # ending: slow arc front-left -> front, pull back
    return (lerp(-0.52, 0.14, u), lerp(-0.80, -1.08, e), lerp(0.50, 0.47, u)), (0.07, 0.0, 0.37), 24.0, 8


def project(t, p):
    loc, tgt, lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


if __name__ == "__main__":
    print("DUR", DUR, "NF", NF, "cuts", [round(x, 2) for x in (T1, T2, T_REP, T3, T4, T5, T6, T7)])
    print("rel1", round(T_REL1, 2), "stop1", round(T_STOP1, 3), "pin2", round(T_PIN2, 2), "hit2", T_HIT2 and round(T_HIT2, 2), "mv", round(T_MV0, 2), round(T_MV1, 2), round(T_MV2, 2), round(T_MV3, 2))
