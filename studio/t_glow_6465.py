"""Glow-3D "impossible claim" test (YouTube, 20 Dec 2026): 64 = 65? An 8x8 square cut into 2 triangles (legs 8, 3) and
2 trapezoids (parallel sides 5 and 3, height 5) is rebuilt into a 5x13 rectangle that seems to hold 65 squares.
Truth: the triangle slope is 3/8 = 0.375, the trapezoid slope 2/5 = 0.4, so the "diagonal" is two broken lines and a thin
parallelogram (0,0)-(5,2)-(13,5)-(8,3) stays empty; its area = |5*3 - 2*8| = 1 square. 5, 8, 13 are Fibonacci numbers
(8*8 - 5*13 = -1, Cassini's identity), which is why the gap is so thin. Every piece moves rigidly (translation, quarter turn).
Night-glow look: black, faint perspective grid, gradient slabs with a lit side, reflection, bloom on the active element;
one continuous scene with a camera zoom on the diagonal. No music, soft pings. Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import glowkit as gk
from studio import ease
from tq import Words, caption, render

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.15, lead=0.1, fix={"A:": "A", "B:": "B", "C:": "C"}); at = WD.at
T = dict(cut=at("cut"), s65=at("sixty-five"), where=at("where"), A=at("a"), B=at("b"), C=at("c"), look=at("look"),
         one=at("one"), other=at("other"), match=at("match"), gap=at("gap", 2), ans=at("answer"), got=at("got"))
DUR = WD.dur + 0.2
U = 56
SQ0 = (540 - 4 * U, 500)                 # screen top-left of the square (8x8)
RC0 = (540 - 6.5 * U, 1000)              # screen top-left of the rectangle (13x5)
# pieces in square coords (y up, 0..8) and their rigid moves into the rectangle (y up, 0..5): (rotate CW?, offset)
PIECES = [
    ("Ta", [(0, 0), (8, 0), (8, 3)], False, (0, 0), gk.GRADIENT[0]),
    ("Tb", [(0, 0), (8, 3), (0, 3)], False, (5, 2), gk.GRADIENT[1]),
    ("Z1", [(0, 3), (5, 3), (3, 8), (0, 8)], True, (-3, 5), gk.GRADIENT[3]),
    ("Z2", [(5, 3), (8, 3), (8, 8), (3, 8)], True, (5, 8), gk.GRADIENT[4]),
]
def sq_scr(p): return (SQ0[0] + p[0] * U, SQ0[1] + (8 - p[1]) * U)
def rc_scr(p): return (RC0[0] + p[0] * U, RC0[1] + (5 - p[1]) * U)
def target(pts, rot, off):
    return [((y if rot else x) + off[0], (-x if rot else y) + off[1]) for x, y in pts]

MOVE0 = T["cut"] + 0.1
MOVES = [MOVE0 + 0.35 * i for i in range(4)]       # staggered starts, each 1.0 s
def piece_pts(i, t):
    name, pts, rot, off, col = PIECES[i]
    a = [sq_scr(p) for p in pts]; b = [rc_scr(p) for p in target(pts, rot, off)]
    u = ease(max(0.0, min(1.0, (t - MOVES[i]) / 1.0)))
    if u <= 0: return a
    if u >= 1: return b
    ca = (sum(p[0] for p in a) / len(a), sum(p[1] for p in a) / len(a)); cb = (sum(p[0] for p in b) / len(b), sum(p[1] for p in b) / len(b))
    ang = (math.pi / 2 if rot else 0.0) * u            # screen y is down -> CW in maths = +90 deg on screen
    c = (ca[0] + (cb[0] - ca[0]) * u, ca[1] + (cb[1] - ca[1]) * u - 160 * math.sin(math.pi * u))
    out = []
    for x, y in a:
        dx, dy = x - ca[0], y - ca[1]
        out.append((c[0] + dx * math.cos(ang) - dy * math.sin(ang), c[1] + dx * math.sin(ang) + dy * math.cos(ang)))
    return out
GAP = [rc_scr(p) for p in [(0, 0), (5, 2), (13, 5), (8, 3)]]

def zoom_at(t):
    z1 = ease(max(0.0, min(1.0, (t - T["look"] + 0.2) / 0.8)))
    z0 = ease(max(0.0, min(1.0, (t - T["ans"] + 0.3) / 0.5)))
    return 1 + 0.32 * (z1 - z0)

def slab(d, pts, col, active, depth=12):
    side = [(x, y + depth) for x, y in pts]
    for k in range(len(pts)):                      # lit side walls
        p, q = pts[k], pts[(k + 1) % len(pts)]
        d.polygon([p, q, side[(k + 1) % len(pts)], side[k]], fill=gk.shade(col, 0.45))
    d.polygon(pts, fill=gk.shade(col, 0.92 if active else 0.78))
    d.line(pts + [pts[0]], fill=gk.shade(col, 1.35), width=3)

def unit_grid(d, pts_world_to_scr, n_x, n_y, col):
    for i in range(n_x + 1): d.line([pts_world_to_scr((i, 0)), pts_world_to_scr((i, n_y))], fill=col, width=1)
    for j in range(n_y + 1): d.line([pts_world_to_scr((0, j)), pts_world_to_scr((n_x, j))], fill=col, width=1)

def scene(t):
    img = gk.canvas(); d = ImageDraw.Draw(img)
    gk.perspective_grid(d, horizon=430, floor_y=1330)
    gl = gk.glow_layer(); gd = ImageDraw.Draw(gl)
    moved = [t >= MOVES[i] + 1.0 for i in range(4)]
    # empty square outline + ghost rectangle outline
    sqc = [sq_scr(p) for p in [(0, 0), (8, 0), (8, 8), (0, 8)]]
    if not (T["look"] - 0.4 <= t < T["ans"] + 0.2): d.line(sqc + [sqc[0]], fill=(70, 80, 90), width=2)
    rcc = [rc_scr(p) for p in [(0, 0), (13, 0), (13, 5), (0, 5)]]
    for k in range(4):
        p, q = rcc[k], rcc[(k + 1) % 4]; L = math.dist(p, q); n = int(L // 18)
        for s in range(0, n, 2):
            a0, a1 = s / n, min(1, (s + 1) / n)
            d.line([(p[0] + (q[0] - p[0]) * a0, p[1] + (q[1] - p[1]) * a0), (p[0] + (q[0] - p[0]) * a1, p[1] + (q[1] - p[1]) * a1)], fill=(110, 120, 130), width=2)
    for i in range(4):
        pts = piece_pts(i, t); col = PIECES[i][4]
        active = MOVES[i] <= t < MOVES[i] + 1.0
        slab(d, pts, col, active)
        if active: gd.polygon(pts, fill=gk.shade(col, 0.8))
    # unit grid on top of the pieces (where they sit)
    if not any(moved): unit_grid(d, sq_scr, 8, 8, (0, 0, 0))
    if all(moved): unit_grid(d, rc_scr, 13, 5, (0, 0, 0))
    # the gap
    if t >= T["one"] - 0.2:
        d.line([rc_scr((0, 0)), rc_scr((8, 3))], fill=gk.GRADIENT[0] if t < T["other"] - 0.1 else (120, 120, 120), width=4)
        if t >= T["other"] - 0.1: d.line([rc_scr((0, 0)), rc_scr((5, 2))], fill=gk.GOLD, width=4)
    if t >= T["match"] - 0.1:
        pulse = 0.6 + 0.4 * math.sin((t - T["match"]) * 7)
        d.polygon(GAP, fill=gk.RED); gd.polygon(GAP, fill=gk.shade(gk.RED, pulse))
        gd.line(GAP + [GAP[0]], fill=gk.RED, width=14)
    img = gk.add_glow(img, gl, radius=22, strength=1.2)
    return img

f_big, f_hook, f_opt, f_lab = gk.font(gk.INTER_B, 120), gk.font(gk.INTER_B, 76), gk.font(gk.INTER_B, 40), gk.font(gk.INTER_B, 64)

def frame(t):
    sc = scene(t)
    z = zoom_at(t)
    if z > 1.001:                                  # camera push-in on the rectangle centre
        cx, cy = rc_scr((6.5, 2.5))
        w, h = gk.W / z, gk.H / z
        x0, y0 = cx - w / 2, cy - h * 0.6
        sc = sc.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((gk.W, gk.H), Image.BICUBIC)
    img = sc
    gk.reflection(img, 1330, height=150, alpha=0.18) if z <= 1.001 else None
    d = ImageDraw.Draw(img)
    beats = [(0, "8 × 8 square", "8 × 8"), (T["cut"] - 0.1, "4 pieces, same pieces", "same"), (T["s65"] - 0.1, "5 × 13 rectangle", "5 × 13"),
             (T["where"] - 0.1, "where is the extra one?", "extra"), (T["look"] - 0.1, f"zoom ×{z:.1f} on the diagonal", f"×{z:.1f}"),
             (T["one"] - 0.1, "slope 3/8 = 0.375", "3/8"), (T["other"] - 0.1, "slope 2/5 = 0.400", "2/5"),
             (T["match"] - 0.1, "gap area = 1 square", "= 1"), (T["got"] - 0.1, "5, 8, 13: Fibonacci", "Fibonacci")]
    txt, kw = [b for b in beats if t >= b[0]][-1][1:]
    gk.chip(d, txt, kw, kcol=gk.GOLD, y=280)
    hook = "64 = 65 ?" if t < T["ans"] - 0.1 else "64 + 1 gap"
    tw = d.textlength(hook, font=f_hook); d.text(((gk.W - tw) / 2, 352), hook, font=f_hook, fill=gk.WHITE if t < T["ans"] - 0.1 else gk.GOLD)
    if z <= 1.001:
        moved = t >= MOVES[3] + 1.0
        lab = "64" if t < MOVES[0] + 0.3 else ""
        if lab:
            tw = d.textlength(lab, font=f_lab); d.text((540 - tw / 2, SQ0[1] + 4 * U - 38), lab, font=f_lab, fill=gk.WHITE)
        r65 = "65 ?" if not moved else "65 !"
        if t < T["ans"] - 0.1:
            tw = d.textlength(r65, font=f_lab); d.text((540 - tw / 2, RC0[1] + 2.5 * U - 38), r65, font=f_lab, fill=gk.GOLD if moved else (150, 156, 164))
    if T["A"] - 0.1 <= t < T["look"] - 0.1:
        opts = [("A stretched", gk.GRADIENT[0], T["A"]), ("B hidden gap", gk.CYAN, T["B"]), ("C really 65", gk.GOLD, T["C"])]
        x = 70
        for s, c, t0 in opts:
            if t < t0 - 0.1: continue
            w = d.textlength(s, font=f_opt) + 40; u = ease(min(1, (t - t0 + 0.1) / 0.25))
            d.rounded_rectangle([x, 1305 + (1 - u) * 30, x + w, 1365 + (1 - u) * 30], radius=30, outline=c, width=4)
            d.text((x + 20, 1311 + (1 - u) * 30), s, font=f_opt, fill=c); x += w + 18
    elif T["ans"] + 0.2 <= t < T["got"] - 0.1:
        gk.tex_row(img, [(r"$|5\cdot3-2\cdot8|=1$", gk.WHITE), (r"$\Rightarrow\ \mathrm{B}$", gk.GOLD)], 1335, size=40)
    elif t >= T["got"] - 0.1:
        u = ease(min(1, (t - T["got"] + 0.1) / 0.35)); y0 = 1296 + (1 - u) * 50
        d.rounded_rectangle([150, y0, gk.W - 150, y0 + 96], radius=48, outline=gk.RED, width=4)
        hx, hy, hr = 225, y0 + 50, 26 * (1 + 0.12 * math.sin(t * 8))
        d.ellipse([hx - hr, hy - hr, hx, hy], fill=gk.RED); d.ellipse([hx, hy - hr, hx + hr, hy], fill=gk.RED)
        d.polygon([(hx - hr, hy - hr / 2 + 2), (hx + hr, hy - hr / 2 + 2), (hx, hy + hr)], fill=gk.RED)
        d.text((280, y0 + 19), "Thank you!  Subscribe", font=gk.font(gk.INTER_B, 50), fill=gk.WHITE)
    caption(d, WD, t, y=1410, ink=(28, 30, 40), size=54)
    gk.handle(d, y=1492)
    return img

if __name__ == "__main__":
    pings = [(MOVES[i] + 1.0, 523 + 60 * i, 0.2) for i in range(4)] + [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("match", 330), ("ans", 784), ("got", 880))]
    still = (0.0, MOVES[1] + 0.5, T["s65"] + 0.8, T["C"] + 0.3, T["look"] + 0.9, T["other"] + 0.3, T["match"] + 0.4, T["ans"] + 0.5, DUR - 0.1)
    render(frame, WD, wd, "glow_6465", pings, still, base=196.0, music_vol=0.09, pad_level=0.0, crf=22)
    print(round(DUR, 2), {k: round(v, 2) for k, v in T.items()})
