"""Timeline of IG-020 'Why does a seat belt slide slowly but lock on a hard pull?' (Instagram Reel): native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every beat is anchored to word timings.
World: metres, z up. Spool axis = world Y, spool centre at the origin; the camera mostly looks from -Y (the mechanism side).
'Clock angle' c = -atan2(z, x) (clockwise as the camera sees it). Unreeling turns the spool +c. The webbing leaves the roll on
its left side, runs to the guide slot G on top of the housing and straight up to the latch plate.

Mechanism (simplified, generic webbing-sensitive emergency-locking retractor, no brand):
- spool + webbing roll between two steel frame plates; fixed ring with 20 internal ratchet teeth (housing side, gold);
- a pawl pivoted on the spool hub (teal) and a heavy inertia disc on the spool axis, coupled by a light pre-loaded spring;
- strap acceleration below the preload: the disc turns with the spool (lag 0); above it the disc lags, the lag (after the pin's
  slot clearance) swings the pawl out, the spool turns on until the pawl tip meets the next tooth face -> locked (geometric);
- vehicle sensor: steel ball in a cone cup under the disc; braking rolls it forward, it lifts a lever into the disc's outer teeth,
  the disc stops while the strap keeps turning the spool -> the same lag -> the same pawl -> locked.
Rules on screen (UN Regulation No. 16, type 4 retractor = EU 2018/629 §6.2.5.3): no lock below 0.8 g strap acceleration, lock at
3.0 g, within 50 mm of strap; vehicle-sensitive lock at 0.45 g deceleration. Model trigger 1.2 g (inside the limits, 'model')."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.22, 0.24, 0.22, 0.22, 0.22, 0.26, 0.24, 0.30, 0.30]
EST = [5.0, 4.2, 3.7, 3.1, 2.3, 5.6, 5.5, 3.3, 5.0, 3.2]
G = 9.81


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
T_YANK0 = wt(0, "Yank", default=2.7)
T_INSIDE = wt(2, "inside", default=0.35)
T_SPOOL2, T_TEETH2 = wt(2, "spool", default=2.0), wt(2, "teeth", default=3.3)
T_DISC3, T_SPRING3 = wt(3, "disc", default=1.5), wt(3, "spring", default=2.7)
T_GENTLE = wt(4, "gently", default=0.3)
T_LAGS, T_FLIPS, T_PAWL, T_CLICK, T_LOCKED = (wt(5, "lags", default=1.2), wt(5, "flips", default=2.8), wt(5, "pawl", default=3.1),
                                              wt(5, "Click", default=4.4), wt(5, "Locked", default=5.1))
T_BELOW, T_AT, T_MUST2 = wt(6, "below", default=0.9), wt(6, "At", default=4.0), wt(6, "must", 1, default=5.1)
T_BRAKE, T_BALL, T_ROLLS, T_TRIPS = wt(7, "braking", default=0.4), wt(7, "ball", default=1.9), wt(7, "rolls", default=2.1), wt(7, "trips", default=2.9)
T_ANS, T_SO = wt(8, "Answer", default=0.1), wt(8, "So", default=3.1)
T_THANK, T_LIKE = wt(9, "Thanks", default=0.1), wt(9, "Like", default=1.2)
T_CUT2 = T_INSIDE - 0.05                   # the cover comes off (hard cut to the cutaway)
HARD = [T_CUT2, T4, T5, T6, T7, T8]

smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k


def ramp(t, a, b, e=0.25):
    """0..1 over [a, b], constant speed in the middle, smooth ends"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    T = b - a; e = min(e, T / 2.01); v = 1.0 / (T - e); x = t - a
    if x < e: return v * x * x / (2 * e)
    if x > T - e: y = T - x; return 1.0 - v * y * y / (2 * e)
    return v * (x - e / 2)


# ---------------- geometry
R0, TW, WW = 0.0100, 0.0011, 0.048           # spool core radius, webbing thickness 1.1 mm, width 48 mm (typical)
COIL0 = 1.55                                  # webbing on the roll at payout 0 (m)
PLATE_Y = 0.0265                              # frame side plates at |y| 0.0255..0.0275
GUIDE = (-0.0262, 0.0500)                     # top guide slot (x, z)
LATCH_Z0 = 0.055                              # latch plate bottom z = LATCH_Z0 + payout
NT = 20; PITCH = 2 * math.pi / NT; FACE0 = math.radians(4.0)
RING_TIP, RING_ROOT, RING_OUT = 0.0186, 0.0216, 0.0262
RING_Y = (-0.0340, -0.0288)
HUB_R, HUB_Y = 0.0172, (-0.0312, -0.0290)
PAWL_Y = (-0.0338, -0.0314)
PIV_R, PIV_C = 0.0115, 0.0                    # pawl pivot (spool frame): radius, clock angle
PAWL_L = 0.0105
A_REST, BETA_MAX = math.radians(-85), math.radians(38)   # arm direction from the pivot (u radial, v = +c tangential)
DISC_R, DISC_TR, DISC_NT = 0.0104, 0.0117, 24
DPITCH = 2 * math.pi / DISC_NT
DISC_Y = (-0.0402, -0.0352)
SPR_R, SPR_Y = 0.0158, -0.0374
HUB_LUG, DISC_LUG = math.radians(150), math.radians(190)   # clock angles (spool / disc frame) of the spring ends
LAG_MAX = math.radians(11); LAG_FREE = 0.45 * LAG_MAX     # pin slot clearance before the pawl moves
# vehicle sensor (ball in a cone cup + lever with an up-turned finger), in the disc plane, under the disc
BALL_R, CONE = 0.0048, math.radians(24)
BALL0 = (0.0040, -0.0228)                     # ball centre at rest
LEV_PIV, LEV_L, LEV_TH, FINGER = (0.0130, -0.0187), 0.0160, 0.0014, 0.0006
LEV_Y = (-0.0433, -0.0417); FINGER_Y = (-0.0433, -0.0388); BALL_Y = -0.0425
COVER = dict(x=(-0.046, 0.048), z=(-0.052, 0.056), y=(-0.052, 0.034))


def coil_r(payout): return math.sqrt(R0 * R0 + max(0.0, COIL0 - payout) * TW / math.pi)


def spool_angle_of(payout):
    """theta(payout) = integral dL / R(L), 0 at payout 0"""
    F = lambda L: -2 * math.pi / TW * math.sqrt(R0 * R0 + max(0.0, COIL0 - L) * TW / math.pi)
    return F(payout) - F(0.0)


def payout_of_angle(th, lo=-0.5, hi=2.0):
    for _ in range(60):
        m = (lo + hi) / 2
        if spool_angle_of(m) < th: lo = m
        else: hi = m
    return (lo + hi) / 2


def pawl_local(beta):
    """pivot and tip in spool-local (u radial at PIV_C, v tangential +c)"""
    a = A_REST + beta; piv = np.array([PIV_R, 0.0]); tip = piv + PAWL_L * np.array([math.cos(a), math.sin(a)]); return piv, tip, a


def tip_polar(beta):
    _, tip, _ = pawl_local(beta); return math.hypot(*tip), PIV_C + math.atan2(tip[1], tip[0])


def ring_surface(c):
    """internal ratchet tooth: face at psi = 0 (tip -> root), ramp back to the root over 45 % of the pitch, flat root after"""
    psi = (c - FACE0) % PITCH; k = min(1.0, psi / (0.45 * PITCH)); return RING_TIP + (RING_ROOT - RING_TIP) * k


def pawl_clear(th, beta):
    r, c = tip_polar(beta); return r < ring_surface(th + c) - 0.0002


def next_face_angle(th, beta):
    """spool angle at which the pawl tip (swing beta) reaches the next tooth face ahead"""
    r, c = tip_polar(beta); cc = th + c; k = math.floor((cc - FACE0) / PITCH) + 1
    return FACE0 + k * PITCH - c


def beta_allowed(th, beta):
    """largest swing <= beta whose tip clears the ring teeth at spool angle th (the pawl rides the ramp)"""
    if pawl_clear(th, beta): return beta
    lo, hi = 0.0, beta
    for _ in range(30):
        m = (lo + hi) / 2
        if pawl_clear(th, m): lo = m
        else: hi = m
    return lo


# ---------------- vehicle sensor kinematics
def ball_pos(u, trav=None):
    d = (BALL_TRAVEL if trav is None else trav) * u; return (BALL0[0] + d * math.cos(CONE), BALL0[1] + d * math.sin(CONE))   # forward = +x


def lever(u, trav=None):
    """lever angle a (rad, from +x; the arm runs left from the pivot) resting on the ball; tip of the up-turned finger"""
    bx, bz = ball_pos(u, trav); px, pz = LEV_PIV
    dx, dz = bx - px, bz - pz; d = math.hypot(dx, dz); off = math.asin(min(1.0, (BALL_R + LEV_TH / 2) / d))
    a = math.atan2(dz, dx) % (2 * math.pi) - off
    end = (px + LEV_L * math.cos(a), pz + LEV_L * math.sin(a))
    nrm = (-math.sin(a), math.cos(a))                    # perpendicular; for a ~ 160 deg it points down-left -> flip to 'up'
    if nrm[1] < 0: nrm = (-nrm[0], -nrm[1])
    tip = (end[0] + nrm[0] * (FINGER + LEV_TH / 2), end[1] + nrm[1] * (FINGER + LEV_TH / 2)); return a, end, tip


def _solve_travel(r_want=None):
    r_want = r_want or (DISC_R + 0.0005)
    lo, hi = 0.0, 0.008
    for _ in range(40):
        m = (lo + hi) / 2
        if math.hypot(*lever(1.0, m)[2]) > r_want: lo = m
        else: hi = m
    return (lo + hi) / 2


BALL_TRAVEL = _solve_travel()
LEV_TIP_C = -math.atan2(lever(1.0)[2][1], lever(1.0)[2][0])       # clock angle of the finger when up


def lever_tip_r(u): return math.hypot(*lever(u)[2])


# ---------------- choreography -> per-frame state tables
V_SLOW = 0.06


def _yank(p0, v0, a, th0=0.0):
    """real-time yank from payout p0 (speed v0, acceleration a): the pawl swings out in ~6 ms (t_sw), rides the ramp if it must,
    and the spool turns on until the tip meets the next tooth face. Returns (lock time after start, lock payout)."""
    t_sw = 0.006; p_e = p0 + v0 * t_sw + 0.5 * a * t_sw ** 2
    th_e = spool_angle_of(p_e) + th0
    th_l = next_face_angle(th_e, BETA_MAX)
    p_l = payout_of_angle(th_l - th0); s = p_l - p0
    return (-v0 + math.sqrt(v0 * v0 + 2 * a * s)) / a, p_l


A_GENTLE = 0.06                                # m/s^2 (0.006 g) in the gentle pull
A_YANK, A_RULE = 6.0 * G, 3.5 * G              # model yanks (hook / slow motion: 6 g; rules demo: 3.5 g)
W5 = math.radians(5.0)                         # spool speed on screen during the slow motion (deg/s)
W7 = math.radians(30.0)                        # spool speed on screen in the vehicle-sensor demo


def build_tables():
    n = NF; ts = np.arange(n) / FPS
    S = {k: np.zeros(n) for k in ("pay", "th", "lag", "beta", "ball", "acc")}
    S["locked"] = np.zeros(n, bool); S["disc_stop"] = np.zeros(n, bool); S["slow"] = np.zeros(n)
    ev = {}
    # E0 hook (real time): glide, 6 g yank, lock, hold, retract into the cutaway
    P0 = 0.030; p_y = P0 + V_SLOW * T_YANK0
    tL0, pL0 = _yank(p_y, V_SLOW, A_YANK); ev["hook"] = (T_YANK0 + tL0, (pL0 - p_y) * 1000)
    P_R = 0.120; T_R1 = T_CUT2 + 0.6
    # E1/E2 cutaway glide (0.018 m/s) continuing into the gentle pull from T4 (0.006 g)
    def glide12(t):
        p1 = P_R + 0.018 * (t - T_R1)
        if t <= T4: return p1, 0.0
        d = t - T4; return p1 + 0.5 * A_GENTLE * d * d, A_GENTLE / G
    # E3 slow motion: the lock falls exactly on 'Click'
    th_click = FACE0 + 40 * PITCH - tip_polar(BETA_MAX)[1]
    # E4 rules (real time): gentle glide then a 3.5 g yank; lock just before the second 'must'
    T_RY = T_MUST2 - 0.12; P_RULE = 0.30
    # E5 vehicle sensor (slow motion): spool phase chosen so that the disc is caught right after 'trips'
    T_ENG = T_TRIPS - 0.20
    for i, t in enumerate(ts):
        lag = beta = ball = acc = 0.0; locked = False; slow = 0.0; th = None; p = None
        if t < T_R1 and t < T3:
            if t < T_YANK0: p = P0 + V_SLOW * t
            else:
                d = t - T_YANK0
                if d < tL0: p = p_y + V_SLOW * d + 0.5 * A_YANK * d * d; acc = A_YANK / G; lag = LAG_MAX; beta = BETA_MAX * smooth(d / 0.006)
                elif t < T1 + 0.40: p = pL0; locked = True; beta = BETA_MAX; lag = LAG_MAX * 0.6
                else:
                    k = ramp(t, T1 + 0.40, T_R1, 0.5); p = lerp(pL0, P_R, k); beta = BETA_MAX * (1 - smooth((t - T1 - 0.40) / 0.25))
        elif t < T5:
            p, acc = glide12(t)
        elif t < T6:
            # the spool accelerates from rest (alpha), the heavy disc follows with a quarter of it until the pin reaches the end of
            # its slot (lag = LAG_MAX), then it is dragged along; the lag swings the pawl out; the spool stops at the ring face
            slow = 1.0; ta = T5 + 0.10; al = 0.0533; kap = 0.25; tc = min(max(t, ta), T_CLICK)
            th = th_click - 0.5 * al * ((T_CLICK - ta) ** 2 - (tc - ta) ** 2)
            lag = min(LAG_MAX, 0.5 * al * (1 - kap) * (tc - ta) ** 2)
            beta = BETA_MAX * smooth((lag - LAG_FREE) / (LAG_MAX - LAG_FREE)); locked = t >= T_CLICK; acc = A_YANK / G
        elif t < T7:
            gl = lambda d: (0.5 * 0.3 * d * d if d < 0.4 else 0.024 + 0.12 * (d - 0.4))         # 0 -> 0.12 m/s in 0.4 s
            t_stop = T_AT - 0.30
            if "rule" not in ev:
                # slow to rest by t_stop (0.4 s), rest, then the yank
                p_s = P_RULE + gl(t_stop - 0.4 - T6) + 0.024
                tL, pL = _yank(p_s, 0.0, A_RULE); ev["rule"] = (T_RY + tL, (pL - p_s) * 1000, p_s, pL, tL)
            _, _, p_s, pL, tL = ev["rule"]
            if t < t_stop - 0.4: d = t - T6; p = P_RULE + gl(d); acc = 0.03 if d < 0.4 else 0.0
            elif t < t_stop: e = t - (t_stop - 0.4); p = P_RULE + gl(t_stop - 0.4 - T6) + 0.12 * e - 0.15 * e * e; acc = 0.03
            elif t < T_RY: p = p_s
            else:
                d = t - T_RY
                if d < tL: p = p_s + 0.5 * A_RULE * d * d; acc = A_RULE / G; lag = LAG_MAX; beta = BETA_MAX * smooth(d / 0.006)
                else: p = pL; locked = True; beta = BETA_MAX; lag = LAG_MAX * 0.6; acc = A_RULE / G
        elif t < T8:
            slow = 2.0
        else:
            slow = 0.0; p = 0.53 - 0.010 * (t - T8)
        if th is None and p is not None: th = spool_angle_of(p)
        if p is None and th is not None: p = payout_of_angle(th)
        S["pay"][i] = np.nan if p is None else p; S["th"][i] = np.nan if th is None else th
        S["lag"][i] = lag; S["beta"][i] = beta; S["ball"][i] = ball; S["acc"][i] = acc; S["locked"][i] = locked; S["slow"][i] = slow
    # E5: the strap turns the spool slowly (W_A) while the ball rolls and the lever finger rises into a GAP of the disc's outer teeth;
    # the next tooth flank meets the finger (catch) -> the disc stops; the occupant load then pulls the spool on faster (W_B), the lag
    # builds, the pawl swings out after the slot clearance and the spool locks at the next ring face.
    idx = [i for i in range(n) if T7 <= ts[i] < T8]
    ball_t = lambda t: smooth((t - (T_ROLLS - 0.10)) / (T_TRIPS - 0.05 - (T_ROLLS - 0.10)))
    tt = np.arange(T7, T8, 0.001); t_cross = next(x for x in tt if lever_tip_r(ball_t(x)) < DISC_TR)
    W_A = math.radians(10.0)
    q_cross = math.radians(2.0)                        # disc-frame angle above the flank when the finger enters the tooth zone
    # spool (= disc) angle at t_cross: LEV_TIP_C - th = k*DPITCH + q_cross
    best = None
    for kd in range(30, 90):
        th_ds_ = LEV_TIP_C - kd * DPITCH; th_l_ = next_face_angle(th_ds_ + LAG_MAX + math.radians(0.5), BETA_MAX)
        if best is None or th_l_ - th_ds_ < best[1] - best[0]: best = (th_ds_, th_l_)
    th_ds, th_l = best; th_cross = th_ds - q_cross; t_catch = t_cross + q_cross / W_A
    W_B = (th_l - th_ds) / 0.42
    thf = lambda t: th_cross + W_A * (t - t_cross) if t < t_catch else th_ds + W_B * (t - t_catch)
    p_b = 0.50; th0 = thf(T7)
    for i in idx:
        t = ts[i]; thw = thf(t)
        if thw >= th_l: thw = th_l; S["locked"][i] = True
        thd = min(thw, th_ds)
        lag = thw - thd; S["disc_stop"][i] = lag > 1e-6; S["ball"][i] = ball_t(t)
        S["th"][i] = thw; S["lag"][i] = lag; S["beta"][i] = BETA_MAX * smooth((lag - LAG_FREE) / (LAG_MAX - LAG_FREE))
        S["pay"][i] = p_b + (thw - th0) * coil_r(p_b)
    tl = [ts[i] for i in idx if S["locked"][i]]; ev["veh"] = (tl[0] if tl else None, math.degrees(th_l - th_ds), t_cross, t_catch, math.degrees(W_B))
    S["veh"] = (th_ds, th_l)
    for i, t in enumerate(ts):
        if t >= T8: S["ball"][i] = 0.0
        if not S["locked"][i]: S["beta"][i] = beta_allowed(S["th"][i], S["beta"][i])
    ev["clock"] = (T_CLICK,)
    return ts, S, ev


TS, ST, EV = build_tables()


def state(t):
    i = min(NF - 1, max(0, int(round(t * FPS))))
    return {k: (v[i] if isinstance(v, np.ndarray) else v) for k, v in ST.items()}


def disc_angle(t):
    s = state(t); return s["th"] - s["lag"]


# ---------------- camera
def _cam(loc, tgt, lens): return (tuple(loc), tuple(tgt)), lens


def orbit(target, dist, az, el, lens):
    a, e = math.radians(az), math.radians(el)
    return _cam((target[0] + dist * math.cos(e) * math.sin(a), target[1] - dist * math.cos(e) * math.cos(a), target[2] + dist * math.sin(e)), target, lens)


def tip_world(t):
    s = state(t); r, c = tip_polar(s["beta"]); cc = s["th"] + c
    return (r * math.cos(-cc), PAWL_Y[0] - 0.0004, r * math.sin(-cc))


def cam_raw(t):
    if t < T1:                       # hook: whole retractor + belt + latch plate, slow push in, tilt following the latch
        # frame from the housing bottom to the top of the latch plate: the camera pulls back as the belt comes out
        k = ramp(t, 0.0, T1, 0.6); tp = LATCH_Z0 + _hook_pay(t) + 0.050; lo = COVER["z"][0] - 0.012
        H = (tp - lo) * 1.30 + 0.05; zc = (tp + lo) / 2 + 0.010
        return orbit((-0.006, 0.0, zc), H / (2 * math.tan(math.radians(16.7))), lerp(-24, -19, k), lerp(9, 11, k), 40)
    if t < T_CUT2:                   # prediction: closer to the housing, belt winding back in
        k = ramp(t, T1, T_CUT2, 0.6); return orbit((-0.006, 0.0, lerp(0.10, 0.045, k)), lerp(0.60, 0.40, k), lerp(-18, -34, k), lerp(12, 20, k), 40)
    if t < T3:                       # cutaway overview
        k = ramp(t, T_CUT2, T3, 0.6); return orbit((-0.004, -0.012, lerp(0.006, 0.002, k)), lerp(0.29, 0.24, k), lerp(-36, -28, k), lerp(26, 22, k), 40)
    if t < T4:                       # disc + spring macro
        k = ramp(t, T3, T4, 0.6); return orbit((0.0, -0.036, lerp(0.004, 0.002, k)), lerp(0.17, 0.13, k), lerp(-16, -10, k), lerp(12, 9, k), 40)
    if t < T5:                       # gentle pull: front view of the mechanism
        k = ramp(t, T4, T5, 0.5); return orbit((0.0, -0.034, 0.0), lerp(0.150, 0.140, k), lerp(-5, 1, k), lerp(7, 5, k), 40)
    if t < T6:                       # slow motion: push in towards the pawl tip at the lock
        k = ramp(t, T5, T6, 0.8); tp = TIP_CLICK
        tg = (lerp(0.0, tp[0], k), -0.034, lerp(0.0, tp[2], k)); return orbit(tg, lerp(0.150, 0.100, k), lerp(-3, -9, k), lerp(5, 8, k), 40)
    if t < T7:                       # rules: medium view, mechanism + belt
        k = ramp(t, T6, T7, 0.6); return orbit((-0.008, -0.018, lerp(0.028, 0.030, k)), lerp(0.36, 0.33, k), lerp(-26, -20, k), lerp(18, 16, k), 40)
    if t < T8:                       # vehicle sensor macro
        k = ramp(t, T7, T8, 0.6); return orbit((0.003, -0.037, lerp(-0.012, -0.014, k)), lerp(0.150, 0.125, k), lerp(-10, -4, k), lerp(5, 3, k), 40)
    k = ramp(t, T8, DUR, 0.8); return orbit((-0.006, -0.010, lerp(0.012, 0.020, k)), lerp(0.30, 0.34, k), lerp(-36, -26, k), lerp(22, 18, k), 40)


def _hook_pay(t):
    """payout the hook camera follows: smooth envelope (no jerk at the yank)"""
    p_end = 0.030 + V_SLOW * T_YANK0 + EV["hook"][1] / 1000
    p = 0.030 + V_SLOW * t
    return min(p, p_end) if t < T_YANK0 + 0.6 else p_end


def cam_at(t):
    (loc, tgt), lens = cam_raw(t); return (loc, tgt), lens, 6.0


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * 1920
    return (540 + f * (d @ xc) / z, 960 - f * (d @ yc) / z)


def cover_on(t): return t < T_CUT2


TIP_CLICK = tip_world(T_CLICK + 0.05)


if __name__ == "__main__":
    print("DUR", DUR, "NF", NF, "T", [round(x, 2) for x in (T1, T2, T3, T4, T5, T6, T7, T8, T9)])
    print("events", EV)
    print("tip rest r", round(tip_polar(0)[0] * 1000, 2), "mm, out r", round(tip_polar(BETA_MAX)[0] * 1000, 2), "mm; ring tip", RING_TIP * 1000)
    print("lever finger rest r", round(lever_tip_r(0) * 1000, 2), "up r", round(lever_tip_r(1) * 1000, 2), "travel", round(BALL_TRAVEL*1000,2), "disc tooth tip", DISC_TR * 1000)
    print("veh dstop/lock", [round(math.degrees(x), 1) for x in ST["veh"]])
    for t in np.arange(0, DUR, 0.5):
        s = state(t); print(f"{t:5.1f} pay {s['pay']:.3f} th {math.degrees(s['th']):8.1f} lag {math.degrees(s['lag']):5.1f} beta {math.degrees(s['beta']):5.1f} ball {s['ball']:.2f} L {int(s['locked'])} clear {pawl_clear(s['th'], s['beta']) or s['locked']}")
