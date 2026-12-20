"""TRAP QUIZ (Instagram, festive, 20 Dec 2026): two gift boxes with the same volume (64 unit cubes): cube 4x4x4 vs flat 8x4x2.
Wrapping paper = surface area: cube 6 x 16 = 96 squares; flat box 2*(8*4) + 2*(8*2) + 2*(4*2) = 64 + 32 + 16 = 112 squares -> B needs 16 more.
Real-life line (true for boxes of equal volume): the closer a box is to a cube, the less paper it needs (no overlap allowance).
0 s: two glossy gift boxes with unit grid + bows wiggling + snow + question; options/countdown; faces glow as they're counted; reveal;
thank-you/follow card (variant C). Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.12, lead=0.1, fix={"A:": "A", "B:": "B", "C:": "C"}); at = WD.at
T = dict(which=at("which"), c3=at("three"), c2=at("two", 2), count=at("count"), n96=at("96"), flat=at("flat", 2),
         n112=at("112"), closer=at("closer"), got=at("got"))
T.update(A=at("a", after=T["which"]), B=at("b", after=T["which"]), C=at("c", after=T["which"]), c1=at("one", after=T["c2"]),
         n64=at("64", after=T["flat"]), n32=at("32"), n16=at("16", after=T["flat"]), ans=at("b", after=T["n112"]))
DUR = WD.dur + 0.2
BGI = gradient([(255, 200, 120), (255, 150, 140), (255, 185, 205), (170, 215, 255)], seed=7)
U = 52
C30, S30 = math.cos(math.radians(30)), 0.5
rnd = random.Random(11); SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), rnd.uniform(40, 100)) for _ in range(70)]

def P(o, x, y, z): return (o[0] + (x - y) * C30 * U, o[1] + (x + y) * S30 * U - z * U)

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def box(d, o, L, Wd, Hh, paper, grid, ribbon, t, glow=None):
    """o = screen point of the hidden back-top corner origin; L along x (right-down), Wd along y (left-down), Hh up."""
    top = [P(o, 0, 0, Hh), P(o, L, 0, Hh), P(o, L, Wd, Hh), P(o, 0, Wd, Hh)]
    right = [P(o, L, 0, Hh), P(o, L, Wd, Hh), P(o, L, Wd, 0), P(o, L, 0, 0)]       # x = L face (end, Wd x Hh)
    left = [P(o, 0, Wd, Hh), P(o, L, Wd, Hh), P(o, L, Wd, 0), P(o, 0, Wd, 0)]      # y = Wd face (long side, L x Hh)
    sh = [P(o, 0, Wd, 0), P(o, L, Wd, 0), P(o, L, 0, 0)]
    d.polygon([(x + 18, y + 14) for x, y in [P(o, 0, 0, 0)] + sh], fill=(80, 30, 60, 60))
    faces = (("top", top, 1.12), ("left", left, 0.92), ("right", right, 0.72))
    for name, poly, k in faces:
        col = shade(paper, k)
        if glow == name: col = shade((255, 235, 120), k + 0.05)
        d.polygon(poly, fill=col)
    gc = grid + (150,)
    for i in range(1, L):  d.line([P(o, i, 0, Hh), P(o, i, Wd, Hh)], fill=gc, width=2); d.line([P(o, i, Wd, Hh), P(o, i, Wd, 0)], fill=gc, width=2)
    for j in range(1, Wd): d.line([P(o, 0, j, Hh), P(o, L, j, Hh)], fill=gc, width=2); d.line([P(o, L, j, Hh), P(o, L, j, 0)], fill=gc, width=2)
    for k in range(1, Hh): d.line([P(o, 0, Wd, k), P(o, L, Wd, k)], fill=gc, width=2); d.line([P(o, L, Wd, k), P(o, L, 0, k)], fill=gc, width=2)
    for poly in (top, left, right): d.line(poly + [poly[0]], fill=shade(paper, 0.55), width=3)
    # ribbon cross on top + down the visible faces
    rc = ribbon
    d.line([P(o, L / 2, 0, Hh), P(o, L / 2, Wd, Hh), P(o, L / 2, Wd, 0)], fill=rc, width=14)
    d.line([P(o, 0, Wd / 2, Hh), P(o, L, Wd / 2, Hh), P(o, L, Wd / 2, 0)], fill=shade(rc, 0.85), width=14)
    # bow (wiggles)
    bx, by = P(o, L / 2, Wd / 2, Hh); w = 1 + 0.08 * math.sin(t * 5 + L)
    for sgn in (-1, 1):
        d.ellipse([bx + sgn * 8 - (34 * w if sgn < 0 else 0), by - 34, bx + sgn * 8 + (34 * w if sgn > 0 else 0), by + 4], fill=rc, outline=shade(rc, 0.7), width=3)
    d.ellipse([bx - 11, by - 22, bx + 11, by], fill=shade(rc, 0.8))
    return top, left, right

OA = (245, 660)          # cube origin (back-top corner)
OB = (648, 556)          # flat box origin
REDP, GRNP = (225, 40, 60), (30, 150, 95)

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r, v) in SNOW:
        yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 170))
    gA = "all" if T["count"] <= t < T["flat"] else None
    gB = "top" if T["n64"] - 0.1 <= t < T["n32"] - 0.1 else "left" if T["n32"] - 0.1 <= t < T["n16"] - 0.1 else "right" if T["n16"] - 0.1 <= t < T["n112"] else None
    box(d, OA, 4, 4, 4, REDP, (255, 215, 90), GOLD, t, glow=("top" if gA and int((t - T["count"]) * 3) % 3 == 0 else "left" if gA and int((t - T["count"]) * 3) % 3 == 1 else "right" if gA else None))
    box(d, OB, 8, 4, 2, GRNP, (255, 255, 255), (235, 45, 70), t, glow=gB)
    d = ImageDraw.Draw(im, "RGBA")
    if t < T["ans"]:
        ctext(d, 252, "Same inside: 64 little cubes", font("Bold", 44), INK); badge(d, 318, "Which needs more wrap?", font("Bold", 64), RED)
    else:
        ctext(d, 252, "Answer: B — the flat box", font("Bold", 46), INK); badge(d, 318, "112 vs 96 → +16 squares", font("Bold", 62), GREEN)
    for lab, x, y, dim in (("A", 110, 950, "4 × 4 × 4"), ("B", 560, 950, "8 × 4 × 2")):
        d.ellipse([x - 38, y - 38, x + 38, y + 38], fill=INK); ctext(d, y - 30, lab, font("Bold", 50), WHITE, x=x)
        d.text((x + 52, y - 26), dim, font=font("Bold", 44), fill=INK)
    if t >= T["n96"] - 0.1:
        d.rounded_rectangle([70, 1010, 470, 1080], radius=22, fill=WHITE); ctext(d, 1020, "6 × 16 = 96", font("Bold", 46), REDP, x=275)
    if t >= T["n64"] - 0.1:
        parts = ["64"] + (["+ 32"] if t >= T["n32"] - 0.1 else []) + (["+ 16"] if t >= T["n16"] - 0.1 else []) + (["= 112"] if t >= T["n112"] - 0.1 else [])
        d.rounded_rectangle([510, 1010, 1010, 1080], radius=22, fill=WHITE); ctext(d, 1020, " ".join(parts), font("Bold", 46), GRNP, x=760)
    if T["A"] <= t < T["count"]:
        options(d, t, [("A", "the cube", T["A"]), ("B", "the long flat box", T["B"]), ("C", "the same", T["C"])], y0=1100, right=230)
        countdown(d, t, ((3, T["c3"] - 0.6), (2, T["c2"] - 0.2), (1, T["c1"] + 0.15)), cx=935, cy=1190)
    elif T["closer"] - 0.1 <= t < T["got"]:
        d.rounded_rectangle([90, 1100, W - 90, 1310], radius=30, fill=WHITE)
        ctext(d, 1120, "closer to a cube", font("Bold", 56), INK); ctext(d, 1205, "= less paper", font("Bold", 56), GREEN)
    elif t >= T["got"]:
        u = ease(min(1, (t - T["got"]) / 0.35)); y0 = 1120 + (1 - u) * 60
        d.rounded_rectangle([150, y0, W - 150, y0 + 175], radius=36, fill=WHITE)
        hx, hy = 255, y0 + 88; hr = 34 * (1 + 0.12 * math.sin(t * 8))
        d.ellipse([hx - hr, hy - hr, hx, hy], fill=RED); d.ellipse([hx, hy - hr, hx + hr, hy], fill=RED)
        d.polygon([(hx - hr, hy - hr / 2 + 2), (hx + hr, hy - hr / 2 + 2), (hx, hy + hr)], fill=RED)
        d.text((320, y0 + 30), "Thank you!", font=font("Bold", 52), fill=INK)
        d.text((320, y0 + 95), "Like + Follow", font=font("Bold", 44), fill=RED)
    caption(d, WD, t, y=1385)
    ctext(d, 1495, "@campusatlaseurope · 1 square = 1 cube face, no overlap", font("Medium", 30), (80, 30, 50))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("n96", 587), ("n112", 659), ("ans", 784), ("got", 880))]
    still = (0.0, 1.0, T["C"] + 0.3, T["count"] + 0.5, T["n96"] + 0.3, T["n32"] + 0.3, T["n16"] + 0.3, T["ans"] + 0.4, T["closer"] + 0.5, DUR - 0.1)
    render(frame, WD, wd, "tq_wrap", pings, still, base=220.0, music_vol=0.09, pad_level=0.0, crf=22)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
