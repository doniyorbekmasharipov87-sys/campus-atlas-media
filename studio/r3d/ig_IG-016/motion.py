"""Timeline of IG-016 'Two equal cookies — why does one look bigger?' (Ebbinghaus illusion), Instagram Reel, native 1080x1920, 60 fps.
Voice line starts come from the real Edge voice lengths (voice/v*/w.json) + fixed gaps; every move is anchored to word times.
World: table z = 0, metres. Group 1 (top of the screen, +y): centre butter cookie + 5 big chocolate cookies. Group 2 (bottom, -y):
identical centre cookie + 8 mini chocolate cookies. Plates scene at x = PX (cut-in during line 5). Top-down shots use an ORTHOGRAPHIC
camera (equal sizes everywhere in the frame: no perspective trick); the edge-to-edge proof uses a perspective macro camera."""
import math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GAPS = [0.30, 0.25, 0.55, 0.40, 0.35, 0.40, 0.45]
WJ = [json.load(open(os.path.join(HERE, "voice", f"v{i}", "w.json")))["words"] for i in range(8)]
VLEN = [w[-1]["end"] + 0.06 for w in WJ]
VOICE = [0.10]
for i, g in enumerate(GAPS): VOICE.append(VOICE[-1] + VLEN[i] + g)
DUR = VOICE[-1] + VLEN[-1] + 0.70
NF = int(round(DUR * FPS)); DUR = NF / FPS


def wt(sec, word, nth=0, end=False):
    k = 0
    for w in WJ[sec]:
        if w["text"].lower().strip(".,!?:;").startswith(word.lower()):
            if k == nth: return VOICE[sec] + (w["end"] if end else w["start"])
            k += 1
    raise KeyError(word)


smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
smoother = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smoother((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k

# ---- geometry (m)
R_C = 0.030                     # centre cookies: diameter 60 mm (identical)
R_BIG, R_MINI = 0.050, 0.013    # neighbours: 100 mm and 26 mm chocolate cookies
D_BIG, D_MINI = 0.092, 0.049    # centre-to-centre distance of the rings (gaps 12 mm and 6 mm)
N_BIG, N_MINI = 5, 8
H_C = 0.0095                    # cookie thickness (top of the dome)
G1 = (0.0, 0.122); G2 = (0.0, -0.118)
PX = 1.2                        # plates scene x
PL_BIG, PL_SMALL = 0.140, 0.095 # plate radii: 28 cm and 19 cm plates
P1 = (PX, 0.120); P2 = (PX, -0.150)
PLATE_TOP = 0.0105              # top of the plate well (cookie rests here)

# ---- key times
T_LEAVE = wt(1, "leave") - 0.10
T_SLIDE = wt(2, "same") + 0.30
T_SLIDE = max(T_SLIDE, wt(3, "Slide") - 0.05)
T_SIDE = wt(3, "Edge") - 0.12               # cut to the side macro (edge-to-edge proof)
T_SLIDE_END = T_SIDE - 0.10
T_BACK = VOICE[4] - 0.08                    # cut back to top-down
T_UNSTACK0, T_UNSTACK1 = T_BACK + 0.15, T_BACK + 1.45
T_RETURN0 = wt(4, "Only") - 0.05; T_RETURN1 = T_RETURN0 + 1.5
T_GIANT = wt(4, "next") - 0.25; T_MINI = wt(4, "next", 1) - 0.25
T_NAME = VOICE[5] - 0.05
T_PLATES = wt(5, "dinner") - 0.10           # cut to the plates
T_MOON = VOICE[6] - 0.10                    # cut back to the cookie groups (ending)
CTA = VOICE[7]
CUTS = [T_SIDE, T_BACK, T_PLATES, T_MOON]


def neighbours():
    """list of (group, k, rest_x, rest_y, radius, angle)"""
    out = []
    for k in range(N_BIG):
        a = math.pi / 2 + 2 * math.pi * k / N_BIG + 0.31
        out.append((1, k, G1[0] + D_BIG * math.cos(a), G1[1] + D_BIG * math.sin(a), R_BIG, a))
    for k in range(N_MINI):
        a = 2 * math.pi * k / N_MINI + 0.2
        out.append((2, k, G2[0] + D_MINI * math.cos(a), G2[1] + D_MINI * math.sin(a), R_MINI, a))
    return out


NB = neighbours()


def nb_offsets(t, grp, k):
    """(radial intro offset, sideways exit offset) of a neighbour from its rest place (m). Intro: slides in along its radius, already moving
    at frame 0. Exit at 'leave' and return at 'Only': each half of a ring slides sideways as one rigid block (left half left, right half
    right) so no two cookies ever touch; minis go first, the big cookies follow."""
    st = 0.10 * k if grp == 1 else 0.06 * k
    o_in = 0.022 if grp == 1 else 0.015
    rad = o_in * (1 - seg(t, -0.9 + st * 0.6, 1.25 + st * 0.6))
    far = 0.36 if grp == 1 else 0.30
    lv = T_LEAVE + (0.45 if grp == 1 else 0.0); rt = T_RETURN0 + (0.0 if grp == 1 else 0.75)
    side = 0.0
    if t >= lv: side = far * seg(t, lv, lv + 1.3)
    if t >= rt: side = far * (1 - seg(t, rt, rt + 1.45))
    return rad, side


def nb_offset(t, grp, k):
    r, s = nb_offsets(t, grp, k); return r + s


def nb_pose(t, grp, k, rx, ry, a):
    rad, side = nb_offsets(t, grp, k); gx = G1[0] if grp == 1 else G2[0]
    sx = -1.0 if rx < gx else 1.0
    return (rx + rad * math.cos(a) + side * sx, ry + rad * math.sin(a), 0.0)


def mover(t):
    """the bottom centre cookie (group 2): lifted onto the top one (stacked, z = H_C) and back. returns (x, y, z)"""
    lift = H_C + 0.007
    def path(u):   # u 0..1 from G2 on the table to the stack on G1
        z_up = lift * smooth(u / 0.25); mv = smoother((u - 0.2) / 0.6); z_dn = smooth((u - 0.8) / 0.2)
        return (G1[0], lerp(G2[1], G1[1], mv), z_up + (H_C - lift) * z_dn)
    if t < T_SLIDE or t >= T_UNSTACK1: return (G2[0], G2[1], 0.0)
    if t < T_UNSTACK0: return path((t - T_SLIDE) / (T_SLIDE_END - T_SLIDE)) if t < T_SLIDE_END else (G1[0], G1[1], H_C)
    u = (t - T_UNSTACK0) / (T_UNSTACK1 - T_UNSTACK0)
    def back(u):   # from the stack up, across, down to G2
        z_up = H_C + (lift - H_C) * smooth(u / 0.25); mv = smoother((u - 0.2) / 0.6); z_dn = smooth((u - 0.8) / 0.2)
        return (G1[0], lerp(G1[1], G2[1], mv), z_up * (1 - z_dn))
    return back(u)


def plate_cookie_z(t, which):
    """cookies lowered onto the plates at the start of the plates shot"""
    a = T_PLATES + (0.10 if which == 1 else 0.40)
    return PLATE_TOP + 0.045 * (1 - seg(t, a - 0.6, a + 0.55))


# ---- cameras. Top-down orthographic: (cx, cy, scale = frame height in m, psi = rotation about z, deg). Side: perspective.
def topdown(t):
    full = (0.0, 0.0, 0.80)
    if t < T_SIDE:
        cx, cy, s = full; psi = lerp(-4.0, 2.0, smooth(t / T_SIDE))
        s = lerp(0.83, 0.79, seg(t, -0.5, 3.0))
        k = seg(t, wt(2, "Without") - 0.2, T_SLIDE + 0.2)             # zoom in on the two lonely cookies
        s = lerp(s, 0.66, k)
        return cx, cy, s, psi
    if t < T_PLATES:
        u = (t - T_BACK) / (T_PLATES - T_BACK)
        cx, cy, s = 0.0, 0.0, lerp(0.66, 0.80, seg(t, T_RETURN0 - 0.2, T_RETURN1))
        psi = lerp(2.0, -3.0, u)
        kg = seg(t, T_GIANT, T_GIANT + 0.9); km = seg(t, T_MINI, T_MINI + 0.9); kb = seg(t, T_NAME - 0.1, T_NAME + 1.0)
        cx, cy, s = lerp(cx, G1[0], kg), lerp(cy, G1[1] - 0.01, kg), lerp(s, 0.50, kg)
        cx, cy, s = lerp(cx, G2[0], km), lerp(cy, G2[1] + 0.035, km), lerp(s, 0.42, km)
        cx, cy, s = lerp(cx, 0.0, kb), lerp(cy, 0.0, kb), lerp(s, 0.80, kb)
        return cx, cy, s, psi
    if t < T_MOON:
        u = (t - T_PLATES) / (T_MOON - T_PLATES)
        return PX, -0.048, lerp(0.84, 0.79, smooth(u)), lerp(-3.0, 3.0, u)
    u = (t - T_MOON) / (DUR - T_MOON)
    return 0.0, 0.0, lerp(0.86, 0.80, smooth(u)), lerp(3.0, -3.0, u)


def side_cam(t):
    """perspective macro of the stack on G1 from the front-left, slow orbit; returns loc, target, lens"""
    u = (t - T_SIDE) / (T_BACK - T_SIDE)
    phi = 0.0; el = math.radians(lerp(27, 19, smooth(u))); dist = lerp(0.62, 0.57, smooth(u))
    tgt = (G1[0], G1[1] - 0.026, 0.006)
    loc = (tgt[0] + dist * math.sin(phi) * math.cos(el), tgt[1] - dist * math.cos(phi) * math.cos(el), tgt[2] + dist * math.sin(el))
    return loc, tgt, lerp(0.170, 0.158, smooth(u))     # ORTHOGRAPHIC: frame height in m (no perspective: ruler and cookies at one scale)


def is_side(t): return T_SIDE <= t < T_BACK


def project(t, p):
    """world point -> screen pixel (x, y) for the active camera"""
    p = np.array(p, float)
    if not is_side(t):
        cx, cy, s, psi = topdown(t); ps = math.radians(psi); ppm = 1920 / s
        X = np.array([math.cos(ps), math.sin(ps)]); Y = np.array([-math.sin(ps), math.cos(ps)]); d = p[:2] - np.array([cx, cy])
        return (540 + ppm * (d @ X), 960 - ppm * (d @ Y))
    loc, tgt, s = side_cam(t); loc, tgt = np.array(loc), np.array(tgt); ppm = 1920 / s
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - tgt
    return (540 + ppm * (d @ xc), 960 - ppm * (d @ yc))


if __name__ == "__main__":
    print("DUR", round(DUR, 3), "NF", NF, "VOICE", [round(v, 2) for v in VOICE])
    print("LEAVE", round(T_LEAVE, 2), "SLIDE", round(T_SLIDE, 2), round(T_SLIDE_END, 2), "SIDE", round(T_SIDE, 2), "BACK", round(T_BACK, 2),
          "RETURN", round(T_RETURN0, 2), "GIANT", round(T_GIANT, 2), "MINI", round(T_MINI, 2), "PLATES", round(T_PLATES, 2), "MOON", round(T_MOON, 2), "CTA", round(CTA, 2))
    for tt in np.arange(T_SLIDE - 0.1, T_UNSTACK1 + 0.1, 0.25): print(round(tt, 2), [round(x, 4) for x in mover(tt)])
