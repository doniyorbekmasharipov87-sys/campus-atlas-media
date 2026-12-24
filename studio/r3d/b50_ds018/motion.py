"""Timeline + kinematics of the freehub Short (screen time t, 60 fps). Angles in degrees; FORWARD = +rotation about +Y (clockwise on screen).
Real speeds: wheel 20 km/h on a 2.10 m tyre = 2.646 rev/s = 952.4 deg/s; cassette 16 T, chainring 32 T (pedals turn at half the cassette speed).
Shown speed = real x SLOW (labelled). Ratchet rule (geom.py): psi = ring angle relative to the freehub; coasting lowers psi, a pawl drops at every
10 deg; the freehub can never overtake the ring by more than the next lock value -> catch, and from then on the wheel turns with the freehub.
python3 motion.py -> table of events (catches, snaps) and checks."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, DUR = 60, 41.6; NF = int(round(DUR * FPS))
A_, B_, C_, D_, E_, F_ = CUTS = [5.4, 11.3, 21.8, 27.4, 33.3, 37.0]
VOICE = [0.10, 5.50, 11.40, 22.00, 27.60, 33.50, 37.20]
W = 20 / 3.6 / 2.10 * 360                         # 952.4 deg/s real wheel speed
PITCH = 10.0
_T = json.load(open(os.path.join(HERE, "pawl_table.json"))); L0 = _T["L"]; ALPHA = np.array(_T["alpha"]); STEP = _T["step"]


def slow(t):
    if t < A_: return 1 / 4
    if t < D_: return 1 / 40
    if t < E_: return 1.0                          # wheel held, cassette turned by hand (real time)
    return 1 / 4


def sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def sm_int(u):                                     # integral of sm from 0 to u (u in [0,1])
    u = min(1.0, max(0.0, u)); return u ** 3 - u ** 4 / 2


DT = 1 / 1200


def simulate(GC=1.5, GE=1.3, back=29.85):
    """Returns arrays over t: phi_f (freehub/cassette, forward deg), psi, engaged flag, events."""
    n = int(DUR / DT) + 2; t_ = np.arange(n) * DT
    pf = np.zeros(n); ps = np.zeros(n); eng = np.zeros(n, bool); wh = np.zeros(n)   # wh = wheel shown speed (deg/s)
    phi_f, psi, en = 0.0, L0, True; w_h = W / 4; ev = []
    for i, t in enumerate(t_):
        k = slow(t)
        # --- commanded freehub speed (deg/s on screen) and free-wheel speed
        if t < A_:
            w_free = W * k; w_f = W * k * (1 - sm((t - 0.9) / 0.55))                # pedals stop at 0.9 s
        elif t < C_ + 0.25:
            w_free = W * k; w_f = 0.0
        elif t < D_:
            w_free = W * k; w_f = W * k * GC * sm((t - C_ - 0.25) / 0.8)
        elif t < E_:                                                                 # wheel held still; hand turns the cassette
            w_free = 0.0
            if t < 28.0: w_f = 0.0
            elif t < 29.6: w_f = -back / 1.6 * 6 * ((t - 28.0) / 1.6) * (1 - (t - 28.0) / 1.6)   # back-pedal 'back' deg (smooth)
            elif t < 29.9: w_f = 0.0
            else: w_f = 'fwd'
        elif t < E_ + 1.55:
            w_free = W * k; w_f = 0.0
        else:
            w_free = W * k; w_f = W * k * GE * sm((t - E_ - 1.55) / 0.7)
        if t >= E_ and i > 0 and t - DT < E_: en = False                             # cut: coasting starts in the wide shot
        # --- integrate
        if w_f == 'fwd':                                                             # slow forward turn until the pawl catches (D_ demo)
            if en: dphi = 0.0
            else: dphi = 4.2 * DT
            w_h = 0.0
        else: dphi = w_f * DT
        if en and dphi / DT < w_free - 1e-6: en = False; ev.append((t, "free"))          # freehub slower than the wheel -> pawls let go
        if en:
            if D_ <= t < E_: w_h = 0.0
            else: w_h = dphi / DT if w_f != 'fwd' else 0.0
            phi_f += dphi
        else:
            if not (D_ <= t < E_): w_h = w_free
            else: w_h = 0.0
            new = psi + dphi - w_h * DT
            ceil_ = L0 + PITCH * math.ceil((psi - L0) / PITCH - 1e-9)                 # next lock at or above psi
            if new >= ceil_ and dphi > w_h * DT:                                      # catch
                new = ceil_; en = True; ev.append((t, "catch"))
            elif math.ceil((new - L0) / PITCH - 1e-9) < math.ceil((psi - L0) / PITCH - 1e-9):
                ev.append((t, "snap"))                                                # passed a crest going down (coasting)
            psi = new; phi_f += dphi
        pf[i], ps[i], eng[i], wh[i] = phi_f, psi, en, w_h
    return t_, pf, ps, eng, wh, ev


def solve():
    """Choose the pedal ramps so the catches land on the words 'catches' (23.53 s) and 'drive' (35.61 s)."""
    def first(ev, a, b, kind="catch"): return next((t for t, k in ev if k == kind and a <= t < b), None)
    lo, hi = 1.02, 3.0
    for _ in range(22):
        g = (lo + hi) / 2; ev = simulate(GC=g)[5]; tc = first(ev, C_, D_)
        if tc is None or tc > 23.53: lo = g
        else: hi = g
    GC = (lo + hi) / 2; lo, hi = 1.02, 3.0
    for _ in range(22):
        g = (lo + hi) / 2; ev = simulate(GC=GC, GE=g)[5]; tc = first(ev, E_, DUR)
        if tc is None or tc > 35.61: lo = g
        else: hi = g
    return GC, (lo + hi) / 2


def alpha_of(psi):
    u = (L0 - psi) % PITCH; i = u / STEP; a = int(i); f = i - a; a0 = ALPHA[a % len(ALPHA)]; a1 = ALPHA[(a + 1) % len(ALPHA)]
    if a + 1 >= len(ALPHA): a1 = 0.0                                               # just after the snap: seated again
    return float(a0 + (a1 - a0) * f)


_C = None


def state(t):
    """(phi_f deg, psi deg, engaged, wheel speed shown deg/s) at screen time t."""
    global _C
    if _C is None:
        p = os.path.join(HERE, "motion_cache.npz")
        if os.path.exists(p): z = np.load(p); _C = [z[k] for k in ("t", "pf", "ps", "en", "wh")]
        else:
            GC, GE = solve(); r = simulate(GC, GE); _C = list(r[:5]); np.savez(p, t=r[0], pf=r[1], ps=r[2], en=r[3], wh=r[4], GC=GC, GE=GE)
    i = min(len(_C[0]) - 1, max(0, int(round(t / DT))))
    return float(_C[1][i]), float(_C[2][i]), bool(_C[3][i]), float(_C[4][i])


if __name__ == "__main__":
    p = os.path.join(HERE, "motion_cache.npz")
    if os.path.exists(p): os.remove(p)
    GC, GE = solve(); t_, pf, ps, en, wh, ev = simulate(GC, GE)
    np.savez(p, t=t_, pf=pf, ps=ps, en=en, wh=wh, GC=GC, GE=GE)
    print("GC", round(GC, 4), "GE", round(GE, 4))
    for c in [0] + CUTS: i = int(c / DT); print(f"t={c:5.2f} phi_f={pf[i]:9.2f} psi={ps[i]:8.3f} engaged={en[i]} wheel={wh[i]:7.2f} deg/s")
    for a, b in zip([0] + CUTS, CUTS + [DUR]):
        e = [(round(t, 3), k) for t, k in ev if a <= t < b]; print(f"[{a}-{b}] snaps={sum(k == 'snap' for _, k in e)}", [x for x in e if x[1] != 'snap'][:6], [x[0] for x in e if x[1] == 'snap'][:8])
    # demo: forward free play in the 'wheel held' shot
    i0, i1 = int(29.9 / DT), int(E_ / DT) - 1; j = next(i for i in range(i0, i1) if en[i]); print("free play turned before catch:", round(pf[j] - pf[i0], 3), "deg at t =", round(t_[j], 3))
    print("psi monotone violations while engaged:", int(np.sum(np.abs(np.diff(ps)[en[1:] & en[:-1]]) > 1e-9)))
