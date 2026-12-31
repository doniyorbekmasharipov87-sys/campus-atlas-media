"""Timeline + mechanism kinematics of IG-028 'How does a click pen remember: out, then in?' Instagram Reel, native 1080x1920, 60 fps.
Units: MILLIMETRES. The pen stands upright in a lab clamp, tip down, axis = world z, nose opening at z = 0, paper at z = PAPER_Z.
Generic push-push mechanism (own design, model only): barrel ribs with a short NOTCH and a long CHANNEL, a rotator (2 fins) on top
of the refill, a plunger (button) with 4 saw teeth, return spring near the tip. One click = 90 deg of rotator turn (as in Parker's
patent US3205863A: 'rotated through an angle of 90 degrees' per actuation, half a revolution per out-and-in cycle).
Angles: theta in degrees about +z from +x (camera looks from -y, so theta = 90 is the back wall). Fin position phi = its leading
(+theta) top corner. Rib bottoms: ramp 12->90 (rises s), notch wall at 90, ramp 90->168, channel 168..192 (period 180).
Plunger underside: saw tooth rising towards +theta, walls at 45 + 90k. Every height is solved from contact, no interpenetration."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.35, 0.60, 0.50, 0.45, 0.50, 0.50]
WJ = [json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"] for i in range(7)]
VLEN = [w[-1]["end"] + 0.06 for w in WJ]
VOICE = [0.10]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = VOICE[-1] + VLEN[-1] + 0.75
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, end=False):
    k = 0
    for w in WJ[sec]:
        if w["text"].lower().strip(".,!?:;").startswith(word.lower()):
            if k == nth: return VOICE[sec] + (w["end"] if end else w["start"])
            k += 1
    raise KeyError(word)


clamp = lambda u: max(0.0, min(1.0, u))
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(clamp(u))
smoother = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(clamp(u))
seg = lambda t, a, b: smoother((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

# ---------------- geometry (mm)
B0 = 104.0            # lowest rib edge
S = 1.2               # ramp rise
RAMP = 78.0           # ramp length (deg)
FINW = 20.0           # fin angular width (deg)
SP = 0.9              # plunger tooth height
RIB_TOP = B0 + 4.8
ZN = B0 + S           # rotator top at rest in the notch   -> tip OUT
ZC = B0 + 4.2         # rotator top at rest in the channel -> tip IN (travel 3.0 mm)
ZLOW = B0 - 0.45      # bottom of a click
REFILL_L = ZN + 2.0   # tip z = zf - REFILL_L : OUT -> -2.0 mm, IN -> +1.0 mm
R_RIB_IN, R_BAR_IN, R_BAR_OUT = 2.75, 3.6, 5.0
R_HUB, R_FIN = 2.2, 3.5
R_PL_IN, R_PL_OUT = 1.6, 2.6
BAR_TOP = 118.0; LIP_Z = 116.0
PAPER_Z = -9.0
BTN_OFF = 15.6        # button exterior starts at P + BTN_OFF


def rib_bottom(th):
    """lowest edge of the ribs at angle th (deg); None inside a channel"""
    a = th % 180.0
    if a < 12.0 or a > 168.0: return None
    if a < 90.0: return B0 + S * (a - 12.0) / RAMP
    return B0 + S * (a - 90.0) / RAMP


def u_pl(th):
    """plunger underside height above its origin at angle th (saw teeth, wall at 45 + 90k, valley just below the wall)"""
    return SP * (((th - 45.0 - 1e-4) % 90.0) + 1e-4) / 90.0


def plunger_z(zf, phi):
    """plunger origin height resting on the fins (max over the fin top span of fin_top - underside)"""
    ths = np.linspace(phi - FINW, phi, 41)
    top = zf - S * (phi - ths) / RAMP
    return float(max(tp - u_pl(t) for tp, t in zip(top, ths))) + 0.03


# ---------------- clicks: (start, press s, hold s, release s); state 0 = IN (channel, phi = 188 mod 180), 1 = OUT (notch, phi = 90 mod 180)
T_POPS = wt(0, "pops"); T_HIDES = wt(0, "hides"); T_SAME = wt(0, "Same"); T_OPP = wt(0, "opposite")
T_A = VOICE[1]; T_B = wt(1, "B"); T_TURNS = wt(1, "turns")
T_LOOK = VOICE[2]; T_SPRING = wt(2, "spring"); T_REFILL = wt(2, "refill"); T_UNDER = wt(2, "Under"); T_NOTCHED = wt(2, "notched"); T_ROT = wt(2, "rotator")
T_PUSH = VOICE[3]; T_TEETH = wt(3, "teeth"); T_LETGO = wt(3, "Let"); T_SLOPES = wt(3, "slopes"); T_FURTHER = wt(3, "further")
T_FINS = VOICE[4]; T_NOTCH = wt(4, "notch"); T_OUT = wt(4, "out"); T_NEXT = wt(4, "Next"); T_SLIDE = wt(4, "slide"); T_CHAN = wt(4, "channel"); T_HIDES2 = wt(4, "hides")
T_ANS = VOICE[5]; T_QUARTER = wt(5, "quarter"); T_PARKER = wt(5, "Parker"); T_FOUR = wt(5, "Four"); T_FULL = wt(5, "full"); T_HOW = wt(5, "How")
CTA = VOICE[6]; T_LIKE = wt(6, "Like")

CLICKS = [
    (T_POPS - 0.16, 0.12, 0.05, 0.13),           # hook: tip pops out on "pops"
    (T_HIDES - 0.20, 0.12, 0.05, 0.14),          # hides
    (T_SAME + 0.55, 0.12, 0.05, 0.13),           # out (seen at the top: button sinks)
    (T_OPP + 0.15, 0.12, 0.05, 0.14),            # in  (button rises)
    (wt(1, "back") - 0.05, 0.12, 0.05, 0.13),     # 'flips back and forth': out ...
    (wt(1, "forth") + 0.02, 0.12, 0.05, 0.14),    # ... and in again (state stays IN for the cutaway)
    (T_PUSH + 0.05, 1.75, 0.55, 1.75),           # slowed x~12: teeth twist, slopes twist -> notch (OUT)
    (T_NEXT - 0.05, 0.90, 0.25, 1.70),           # slowed: next click -> long channel (IN)
    (T_FOUR - 0.80, 0.11, 0.04, 0.13),           # four real-speed clicks = one full turn
    (T_FOUR - 0.38, 0.11, 0.04, 0.13),
    (T_FOUR + 0.04, 0.11, 0.04, 0.13),
    (T_FOUR + 0.46, 0.11, 0.04, 0.13),
    (CTA + 0.95, 0.12, 0.05, 0.13),              # end: out
]


def _release_phi(phi1, zf):
    a = phi1 % 180.0; base = phi1 - a
    if abs(a - 45.0) < 1:                        # -> notch at 90
        return base + min(90.0, max(a, 12.0 + RAMP * (zf - B0) / S))
    p = max(a, 90.0 + RAMP * (zf - B0) / S)      # -> channel
    if p >= 168.0: p = min(188.0, 168.0 + FINW * max(0.0, zf - B0 - S) / (S * FINW / RAMP))
    return base + p


def mech(t):
    """(zf rotator top, phi deg, P plunger origin, pressing 0..1 for the finger) at time t"""
    phi, zf, state = 188.0 - 180.0, ZC, 0
    for (c0, tp, th, tr) in CLICKS:
        z_rest = zf; phi0 = phi
        phi1 = phi0 + ((45.0 - phi0) % 90.0 or 90.0)
        z_end = ZN if state == 0 else ZC
        if t < c0: break
        if t < c0 + tp:
            k = smooth((t - c0) / tp); zf = lerp(z_rest, ZLOW, k)
            p = clamp((B0 - 0.02 - zf) / (B0 - 0.02 - ZLOW)); phi = phi0 + (phi1 - phi0) * smooth(p)
            return zf, phi, plunger_z(zf, phi), 1.0
        if t < c0 + tp + th: return ZLOW, phi1, plunger_z(ZLOW, phi1), 1.0
        if t < c0 + tp + th + tr:
            k = smooth((t - c0 - tp - th) / tr); zf = lerp(ZLOW, z_end, k); phi = _release_phi(phi1, zf)
            return zf, phi, plunger_z(zf, phi), 1.0 - k
        zf = z_end; phi = _release_phi(phi1, z_end); state = 1 - state
    return zf, phi, plunger_z(zf, phi), 0.0


def tip_z(t): return mech(t)[0] - REFILL_L
def state_out(t): return mech(t)[0] < (ZN + ZC) / 2
def button_top(t): return mech(t)[2] + BTN_OFF + 8.0


# ---------------- cutaway, map
T_CUT0, T_CUT1 = T_LOOK + 0.05, T_LOOK + 1.15
T_MAP0, T_MAP1 = T_ROT + 0.25, T_ROT + 0.75
T_MAPX0 = T_HOW - 0.75; T_MAPX1 = T_MAPX0 + 0.45
T_CLOSE0, T_CLOSE1 = T_MAPX1, T_MAPX1 + 1.0
def cut_open(t): return seg(t, T_CUT0, T_CUT1) * (1 - seg(t, T_CLOSE0, T_CLOSE1))
def front_offset(t):
    k = cut_open(t); ky = smooth(k / 0.35); kx = smooth((k - 0.25) / 0.75)
    return (-46.0 * kx, -12.0 * ky, 0.0)      # the front half first moves straight towards the camera (clear of the parts), then out to the left
def map_scale(t): return smoother((t - T_MAP0) / (T_MAP1 - T_MAP0)) * (1 - smoother((t - T_MAPX0) / (T_MAPX1 - T_MAPX0)))

MK = 1.2; MAP_Y = -6.5; MAP_Z0 = 91.0; MAP_C = 90.0; MAP_TH = (-35.0, 215.0); R_MAP = 3.1
def map_xz(th, z): return MK * math.radians(th - MAP_C) * R_MAP, MAP_Z0 + MK * (z - B0)
MAP_XHALF = map_xz(MAP_TH[1], 0)[0]

# ---------------- camera: cubic Hermite (Catmull-Rom tangents) through keys (t, target, dist, az, el, lens) -> never frozen
KEYS = [
    (0.00, (0, 0, -1.0), 34.0, -74.0, 8.0, 50.0),
    (2.30, (0, 0, 0.5), 37.0, -86.0, 10.0, 50.0),
    (T_HIDES + 0.25, (0, 0, 6.0), 44.0, -92.0, 11.0, 50.0),
    (T_HIDES + 0.80, (0, 0, 72.0), 215.0, -100.0, 12.0, 50.0),
    (T_SAME + 0.45, (0, 0, 113.0), 74.0, -108.0, 14.0, 50.0),
    (T_A - 0.10, (0, 0, 114.0), 66.0, -124.0, 16.0, 50.0),
    (T_TURNS, (0, 0, 111.0), 72.0, -138.0, 18.0, 50.0),
    (T_LOOK - 1.20, (0, 0, 62.0), 190.0, -116.0, 10.0, 50.0),
    (T_LOOK + 0.05, (0, 0, 13.0), 54.0, -96.0, 6.0, 50.0),
    (T_UNDER - 0.10, (0, 0, 15.0), 50.0, -86.0, 4.0, 50.0),
    (T_UNDER + 0.65, (0, 0, 66.0), 150.0, -91.0, 6.0, 50.0),
    (T_ROT + 0.10, (0, 0, 106.0), 50.0, -95.0, 8.0, 50.0),
    (T_PUSH + 0.40, (0, 0, 100.2), 71.0, -92.0, 5.0, 50.0),
    (T_FINS + 0.20, (0, 0, 100.2), 70.0, -87.0, 6.0, 50.0),
    (T_ANS + 0.30, (0, 0, 100.4), 71.0, -93.0, 5.0, 50.0),
    (T_HOW - 0.80, (0, 0, 100.6), 70.0, -88.0, 6.0, 50.0),
    (T_CLOSE1 + 0.30, (0, 0, 80.0), 205.0, -110.0, 12.0, 50.0),
    (CTA + 1.20, (0, 0, 82.0), 196.0, -124.0, 14.0, 50.0),
    (DUR, (0, 0, 84.0), 190.0, -134.0, 15.0, 50.0),
]


def _herm(t):
    ts = [k[0] for k in KEYS]
    vals = [np.array([*k[1], k[2], k[3], k[4], k[5]], dtype=float) for k in KEYS]
    i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t, side="right")) - 1))
    t0, t1 = ts[i], ts[i + 1]; h = t1 - t0; u = clamp((t - t0) / h)
    def tan(j):
        if j == 0: return (vals[1] - vals[0]) / (ts[1] - ts[0])
        if j == len(ts) - 1: return (vals[-1] - vals[-2]) / (ts[-1] - ts[-2])
        return (vals[j + 1] - vals[j - 1]) / (ts[j + 1] - ts[j - 1])
    m0, m1 = tan(i) * h, tan(i + 1) * h
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
    return h00 * vals[i] + h10 * m0 + h01 * vals[i + 1] + h11 * m1


def camera(t):
    v = _herm(t); tgt = v[:3]; d, az, el, lens = v[3], v[4] + 0.35 * math.sin(t * 0.9), v[5], v[6]
    a, e = math.radians(az), math.radians(el)
    loc = tgt + d * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    return tuple(loc), tuple(tgt), lens


def project(t, p):
    """world point -> pixel (x, y) in the 1080x1920 frame (pinhole, sensor 36 mm fit vertical)"""
    loc, tgt, lens = camera(t)
    loc = np.array(loc); fw = np.array(tgt) - loc; fw /= np.linalg.norm(fw)
    up0 = np.array((0, 0, 1.0)); rt = np.cross(fw, up0); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    v = np.array(p) - loc; zc = v @ fw
    if zc <= 1e-4: return None
    f_px = lens / 36.0 * 1920
    return (540 + f_px * (v @ rt) / zc, 960 - f_px * (v @ up) / zc)


if __name__ == "__main__":
    print("VOICE", [round(v, 2) for v in VOICE], "DUR", round(DUR, 3), "NF", NF)
    for c in CLICKS: print("click", round(c[0], 2))
    for t in np.arange(0, DUR, 0.25):
        zf, phi, P, pr = mech(t); print(f"{t:5.2f} zf {zf:7.3f} phi {phi:7.2f} P {P:7.3f} tip {zf-REFILL_L:6.2f} out {state_out(t)}")
