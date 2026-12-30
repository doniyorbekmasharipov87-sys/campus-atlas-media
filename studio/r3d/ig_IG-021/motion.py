"""Timeline + geometry of IG-021 'The escalator climbs - why don't the steps tilt?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; beats are anchored to word timings.
World: metres, z up, x = travel direction (up), y = across the escalator (camera mostly at -y, side view).

Model (generic escalator, no brand): 30 deg incline, rise 3.0 m, step pitch = tread depth 0.40 m (KONE / EN 115-1: 3 flat
steps = 1200 mm), step width 1.0 m, speed 0.5 m/s (real speed). Every step is a rigid body with
- the STEP AXLE A (chain wheels, teal, outer track) on the step-chain path P(s) (closed loop: bottom flat, concave curve R 1.5 m,
  30 deg incline, convex curve R 1.5 m, top flat, turnaround R 0.5 m, return run = working run moved 1.0 m down, turnaround);
- the TRAILER WHEELS B = A + R(phi) V (gold, inner track). On the whole working run phi = 0 (tread level) -> the trailer path is the
  chain path SHIFTED by the constant vector V: two parallel tracks on the slope; at the curves their vertical gap changes
  (slope: Vz - Vx tan30 = -0.053 m, flat: +0.12 m) -> the steps go flat at the landings. Around the turnarounds the step turns
  with the chain wheel (phi 0 -> pi), on the return run it rides upside down (phi = pi).
- the curved riser = arc of radius p (0.40 m) about the step's own rear tread edge, so the tread end of the neighbour always sits on
  it (cleats in the grooves) - checked for all relative positions by check_overlap()."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.22, 0.26, 0.22, 0.24, 0.24, 0.24, 0.26, 0.26, 0.30]
EST = [4.6, 5.9, 3.5, 4.9, 5.0, 4.2, 5.1, 3.9, 4.6, 3.3]


def _words(i):
    try: return json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"]
    except Exception: return None


WJ = [_words(i) for i in range(len(EST))]
VLEN = [(w[-1]["end"] + 0.06) if w else e for w, e in zip(WJ, EST)]
VOICE = [0.10]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = round(VOICE[-1] + VLEN[-1] + 0.60, 2)
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, default=None):
    k = 0
    for w in (WJ[sec] or []):
        if w["text"].lower().strip('.,!?:;').startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    if default is not None: return VOICE[sec] + default
    raise KeyError(word)


T1, T2, T3, T4, T5, T6, T7, T8, T9 = (VOICE[k] - 0.08 for k in range(1, 10))
T_CUT = wt(2, "off", default=1.0) + 0.05          # side panel removed (hard cut to the cutaway)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def ramp(t, a, b, e=0.25):
    if t <= a: return 0.0
    if t >= b: return 1.0
    T = b - a; e = min(e, T / 2.01); v = 1.0 / (T - e); x = t - a
    if x < e: return v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 - v * y * y / (2 * e)
    return v * (x - e / 2)


# ---------------- geometry (m)
P = 0.40; ANG = math.radians(30); H = 3.0; RL = RU = 1.5; RS = 24 * (0.40 / 3) / (2 * math.pi); SPEED = 0.5; WID = 1.0
WHR = 0.05                                     # wheel radius (100 mm wheels)
V = np.array([0.30, 0.0])                     # trailer wheel centre relative to the step axle (step frame, phi = 0)
TREAD = (-0.03, 0.37, 0.26)                    # tread from u0 to u1 at height zt above the axle (depth 0.40)
E_REAR = np.array([TREAD[1], TREAD[2]])        # rear (uphill) tread edge = centre of the neighbour's riser arc
Y_CHAIN, Y_TRAIL = 0.580, 0.528                # |y| of chain wheels (outer track) and trailer wheels (inner track)
DX_C = RL * math.sin(ANG); DZ_C = RL * (1 - math.cos(ANG))
X_INC0 = DX_C; X_INC1 = DX_C + (H - 2 * DZ_C) / math.tan(ANG); X_TOP = X_INC1 + DX_C
_flat = 1.30
_work = lambda f: 2 * f + 2 * RL * ANG + (H - 2 * DZ_C) / math.sin(ANG)
NSTEP = int(round((2 * _work(_flat) + 2 * math.pi * RS) / P))
FLAT = (NSTEP * P - 2 * math.pi * RS - 2 * (2 * RL * ANG + (H - 2 * DZ_C) / math.sin(ANG))) / 4
XB0, XT1 = -FLAT, X_TOP + FLAT
TURN_DT = TURN_DB = 0.16                      # the trailer track keeps the step level for the first/last part of a turnaround
EASE = lambda u: max(0.0, min(1.0, u))
COMB_T, COMB_B = XT1 - 0.10, XB0 + 0.40          # comb lines (top / bottom landing)


def work_xz(s):
    """chain path of the working run from the bottom (x = XB0) to the top (x = XT1); returns x, z, heading"""
    L = [FLAT, RL * ANG, (H - 2 * DZ_C) / math.sin(ANG), RU * ANG, FLAT]
    if s < L[0]: return XB0 + s, 0.0, 0.0
    s -= L[0]
    if s < L[1]: a = s / RL; return RL * math.sin(a), RL * (1 - math.cos(a)), a
    s -= L[1]
    if s < L[2]: return X_INC0 + s * math.cos(ANG), DZ_C + s * math.sin(ANG), ANG
    s -= L[2]
    if s < L[3]: a = ANG - s / RU; return X_TOP - RU * math.sin(a), H - RU * (1 - math.cos(a)), a
    s -= L[3]; return X_TOP + s, H, 0.0


WORK_L = _work(FLAT); LOOP = NSTEP * P


def chain(s):
    """axle point, heading, step orientation phi along the closed loop (s = 0 at the bottom-landing start of the working run)"""
    s = s % LOOP
    if s < WORK_L: x, z, h = work_xz(s); return np.array([x, z]), h, 0.0
    s -= WORK_L
    if s < math.pi * RS:                        # top turnaround (clockwise as seen from -y: centre below)
        a = s / RS; return np.array([XT1 + RS * math.sin(a), H - RS + RS * math.cos(a)]), -a, math.pi * EASE((a / math.pi - TURN_DT) / (1 - TURN_DT))
    s -= math.pi * RS
    if s < WORK_L:                              # return run: working path moved 2 RS down, run backwards, steps upside down
        x, z, h = work_xz(WORK_L - s); return np.array([x, z - 2 * RS]), h + math.pi, math.pi
    s -= WORK_L; a = s / RS                     # bottom turnaround (centre (XB0, -RS))
    return np.array([XB0 - RS * math.sin(a), -RS - RS * math.cos(a)]), math.pi - a, math.pi + math.pi * EASE(a / math.pi / (1 - TURN_DB))


def rot(phi):
    """step frame -> world rotation in the xz plane; positive phi = the step turns forward (clockwise as seen from -y)"""
    c, s_ = math.cos(phi), math.sin(phi); return np.array([[c, s_], [-s_, c]])


def step_pts(k, t):
    """axle A, orientation phi of step k at time t"""
    A, h, phi = chain(k * P + SPEED * t + S0); return A, phi


S0 = 0.0                                       # loop phase at t = 0


def to_world(A, phi, uv): return A + rot(phi) @ np.asarray(uv, float)


# ---- side profile of one step (step frame, axle at origin) for overlap checks and the scene mesh
def riser_arc(n=24, r=None, a0=-0.02, a1=math.radians(33.5)):
    r = r or P - 0.005
    return [E_REAR + r * np.array([-math.cos(a), -math.sin(a)]) for a in np.linspace(a0, a1, n)]


def profile():
    """closed side outline: tread top (front to rear), rear nose, yoke underside to the trailer boss, axle boss, riser arc up"""
    u0, u1, zt = TREAD; ra = riser_arc()
    pts = [np.array(q) for q in ((u1 - 0.002, zt), (u1 - 0.002, zt - 0.028), (0.30, 0.205), (0.322, 0.012), (0.316, -0.016), (0.28, -0.016),
                                  (0.10, 0.03), (0.03, -0.016), (-0.012, -0.016))]
    pts += [p for p in ra[::-1] if p[1] < zt - 0.002]
    pts += [np.array([u0, zt])]
    return np.array(pts)


def check_floor(nt=400):
    """highest step outline point under the landing floor plates (beyond the comb lines); must stay below the tread level"""
    pr = profile(); worst = -9
    for t in np.linspace(0, LOOP / SPEED, nt, endpoint=False):
        for k in range(NSTEP):
            A, ph = step_pts(k, t); W = np.array([to_world(A, ph, q) for q in pr])
            m = W[:, 0] > COMB_T; worst = max(worst, (W[m, 1] - (H + TREAD[2])).max() if m.any() else -9)
            m = W[:, 0] < COMB_B; worst = max(worst, (W[m, 1] - TREAD[2]).max() if m.any() else -9)
    return worst


def check_overlap(nt=240):
    """max penetration of neighbour step outlines over the whole loop (polygon point tests); returns worst (t, k, n_inside)"""
    from matplotlib.path import Path as MP
    pr = profile(); worst = (0, None, None)
    # shrink test points slightly (contact = touching edges)
    c = pr.mean(0); inner = c + (pr - c) * 0.97
    for t in np.linspace(0, LOOP / SPEED, nt, endpoint=False):
        for k in range(NSTEP):
            A1, p1 = step_pts(k, t); A2, p2 = step_pts((k + 1) % NSTEP, t)
            poly2 = MP(np.array([to_world(A2, p2, q) for q in pr]))
            pts1 = np.array([to_world(A1, p1, q) for q in inner])
            n = int(poly2.contains_points(pts1).sum())
            poly1 = MP(np.array([to_world(A1, p1, q) for q in pr])); pts2 = np.array([to_world(A2, p2, q) for q in c + (pr - c) * 0.97])
            n += int(poly1.contains_points(pts2).sum())
            if n > worst[0]: worst = (n, round(float(t), 2), k)
    return worst


# ---- handrail loop (side view path), at y = +-0.60, height 0.90 m above the step nose line on the working run
HR_Y, HR_H, HR_R = 0.60, 0.90, 0.32


def hr_path(n=900):
    top = [np.array(work_xz(s)[:2]) + np.array([0, TREAD[2] + HR_H]) for s in np.linspace(0.45, WORK_L - 0.45, n)]
    a0, a1 = top[0], top[-1]; pts = list(top)
    for a in np.linspace(0, math.pi, 60)[1:]: pts.append(a1 + np.array([HR_R * math.sin(a), -HR_R + HR_R * math.cos(a)]))
    bot = [p - np.array([0, 2 * HR_R]) for p in top[::-1]]; pts += bot
    for a in np.linspace(0, math.pi, 60)[1:-1]: pts.append(a0 + np.array([-HR_R * math.sin(a), -HR_R - HR_R * math.cos(a)]))
    return np.array(pts)


# ---------------- the mug rides on one step through the hook (hidden from the cutaway on)
MUG_STEP = 0
def mug_on(t): return t < T_CUT


# ---------------- camera
def _cam(loc, tgt, lens): return (tuple(loc), tuple(tgt)), lens


def follow(k, t, du=0.17, dz=0.06):
    A, phi = step_pts(k, t); w = to_world(A, phi, (du, dz)); return np.array([w[0], 0.0, w[1]])


FOCUS_STEP = NUM_STEP = 0     # set below: the step the macro shot rides with


def cam_raw(t):
    if t < T1:                       # hook: looking up the escalator from the bottom landing, slow push
        k = ramp(t, 0.0, T1, 0.8)
        return _cam((lerp(-0.75, -0.45, k), -0.20, lerp(1.05, 1.20, k)), (lerp(2.6, 2.8, k), 0.12, lerp(1.70, 1.85, k)), 22)
    if t < T_CUT:                    # choices: dolly up beside the mug
        k = ramp(t, T1, T_CUT, 0.8)
        m = follow(MUG_STEP, t, 0.17, 0.30)
        return _cam((lerp(-0.45, m[0] - 2.4, k), lerp(-0.20, -0.45, k), lerp(1.20, m[2] + 0.95, k)), (lerp(2.8, m[0] + 0.6, k), lerp(0.12, 0.06, k), lerp(1.85, m[2] + 0.05, k)), lerp(22, 26, k))
    if t < T3:                       # cutaway: side view of the incline (both tracks, chain, wheels)
        k = ramp(t, T_CUT, T3, 0.6)
        return _cam((lerp(2.9, 3.1, k), lerp(-4.2, -3.9, k), lerp(1.75, 1.85, k)), (lerp(2.9, 3.1, k), 0.0, lerp(1.45, 1.55, k)), 35)
    if t < T4:                       # macro: the camera rides with one step
        f = follow(FOCUS_STEP, t, 0.17, 0.05); k = ramp(t, T3, T4, 0.6)
        return _cam((f[0] - 0.02, lerp(-2.35, -2.15, k), f[2] + 0.32), (f[0] + 0.04, -0.30, f[2] - 0.04), 35)
    if t < T5:                       # parallel tracks: medium side view, slight angle
        k = ramp(t, T4, T5, 0.6)
        return _cam((lerp(2.6, 2.4, k), lerp(-3.4, -3.6, k), lerp(1.95, 1.85, k)), (lerp(2.8, 2.7, k), 0.0, lerp(1.35, 1.30, k)), 35)
    if t < T6:                       # top transition: tracks change spacing, steps go flat into the floor
        k = ramp(t, T5, T6, 0.6)
        return _cam((lerp(5.70, 5.80, k), lerp(-3.5, -3.3, k), lerp(3.2, 3.15, k)), (5.80, 0.0, lerp(2.62, 2.60, k)), 25)
    if t < T7:                       # numbers: two steps on the slope, front-side view
        k = ramp(t, T6, T7, 0.6)
        f = follow(NUM_STEP, t, 0.17, 0.26)
        return _cam((f[0] - 0.04, lerp(-2.6, -2.45, k), f[2] + 0.45), (f[0] - 0.04, 0.0, f[2] + 0.02), 30)
    if t < T8:                       # under the floor: turnaround at the top, steps turn over
        k = ramp(t, T7, T8, 0.6)
        return _cam((lerp(7.55, 7.45, k), lerp(-3.9, -3.75, k), lerp(2.62, 2.57, k)), (lerp(7.45, 7.40, k), 0.0, lerp(2.47, 2.42, k)), 30)
    k = ramp(t, T8, DUR, 0.8)        # answer + thanks: wide 3/4 view up the escalator
    return _cam((lerp(-2.6, -2.9, k), lerp(-0.60, -0.50, k), lerp(2.1, 2.05, k)), (lerp(2.0, 1.9, k), 0.05, lerp(1.55, 1.5, k)), 26)


def cam_at(t):
    (loc, tgt), lens = cam_raw(t); return (loc, tgt), lens


def cutaway(t): return t >= T_CUT and t < T8      # near side panel + near balustrade removed
def floor_cut(t): return T7 <= t < T8            # top floor plate cut open (turnaround shot)


def project(t, p):
    (loc, tgt), lens = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def _pick_steps():
    """mug step: on the lower incline at t = 0; focus step: mid-incline in the middle of the macro beat"""
    global MUG_STEP, FOCUS_STEP, NUM_STEP, S0
    best = None
    for k in range(NSTEP):
        A, phi = step_pts(k, 0.0)
        if phi == 0.0 and A[0] > 0.75 and (best is None or A[0] < best[1]): best = (k, A[0])
    MUG_STEP = best[0]
    tm = (T3 + T4) / 2; best = None
    for k in range(NSTEP):
        A, phi = step_pts(k, tm)
        if phi == 0.0 and abs(A[0] - 3.0) < (best[1] if best else 9): best = (k, abs(A[0] - 3.0))
    FOCUS_STEP = best[0]
    best = None
    for k in range(NSTEP):
        A, phi = step_pts(k, T6)
        if phi == 0.0 and abs(A[0] - 1.6) < (best[1] if best else 9): best = (k, abs(A[0] - 1.6))
    NUM_STEP = best[0]


_pick_steps()

if __name__ == "__main__":
    print("DUR", DUR, "NF", NF, "T", [round(x, 2) for x in (T1, T2, T3, T4, T5, T6, T7, T8, T9)], "T_CUT", round(T_CUT, 2))
    print("NSTEP", NSTEP, "FLAT", round(FLAT, 4), "LOOP", round(LOOP, 3), "X_TOP", round(X_TOP, 3), "XT1", round(XT1, 3))
    print("mug step", MUG_STEP, step_pts(MUG_STEP, 0)[0], "at T_CUT", step_pts(MUG_STEP, T_CUT)[0], "focus", FOCUS_STEP)
    print("riser on slope", P * math.sin(ANG), "track gap slope", V[1] - V[0] * math.tan(ANG), "flat", V[1])
    print("overlap worst", check_overlap(160), "floor poke (m)", round(check_floor(), 4))
