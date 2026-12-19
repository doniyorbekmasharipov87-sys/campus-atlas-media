"""Gear Puzzles #1 (YouTube, 19 Dec 2026): A = 12T -> 24T, B = 12T -> 18T idler -> 24T. Same driver speed.
Output speed: A 12/24 = 1/2 (reversed); B (12/18)(18/24) = 1/2 (same direction as the driver: two external contacts flip it twice).
0 s: two glossy gear trains already turning slowly + question; 5-8 s: speed meters appear on both outputs (real new info);
answer C in the last ~2 s; loops (gears keep turning). Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.15, lead=0.1); at = WD.at
T = dict(b=at("b"), which=at("which"), A=at("a"), B=at("b", 2), C=at("c"), watch=at("watch"), extra=at("extra", 2),
         ans=at("c", 2))
DUR = WD.dur + 0.3
BGI = gradient([(255, 210, 120), (255, 160, 140), (180, 150, 255), (120, 200, 255)], seed=21)
K = 5.6                                   # px per tooth (pitch radius = K*N)
W_IN = 2 * math.pi / 6.0                  # driver: one turn per 6 s
RA, RB = 600, 905                         # row centres y
X0 = 300

def gear_img(N, col):
    r = K * N; ro, ri = r + 13, r - 13; S = int(2 * ro + 12)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
    pts = []
    for k in range(N):
        a = 2 * math.pi * k / N; h = math.pi / N
        for da, rr in ((-0.62 * h, ri - 2), (-0.36 * h, ro), (0.36 * h, ro), (0.62 * h, ri - 2)):
            pts.append((c + rr * math.cos(a + da), c + rr * math.sin(a + da)))
    d.polygon(pts, fill=tuple(int(v * 0.75) for v in col))
    d.ellipse([c - ri + 4, c - ri + 4, c + ri - 4, c + ri - 4], fill=col)
    d.ellipse([c - ri * 0.72, c - ri * 0.72, c + ri * 0.72, c + ri * 0.72], fill=tuple(min(255, v + 45) for v in col))
    d.ellipse([c - 16, c - 16, c + 16, c + 16], fill=(60, 60, 80))
    d.rounded_rectangle([c + ri * 0.25, c - 9, c + ri * 0.9, c + 9], radius=9, fill=WHITE)          # white mark
    lab = f"{N}"; f = font("Bold", 34 if N > 12 else 28); tw = d.textlength(lab, font=f)
    d.text((c - tw / 2, c - ri * 0.55 - f.size / 2), lab, font=f, fill=WHITE)
    return im

G = {}
def put(im, N, col, cx, cy, ang):
    key = (N, col)
    if key not in G: G[key] = gear_img(N, col)
    g = G[key].rotate(-math.degrees(ang), resample=Image.BICUBIC)
    im.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))

def arrow(d, cx, cy, r, sign, col):
    a0 = -120 if sign > 0 else -60
    pts = [(cx + r * math.cos(math.radians(a0 + sign * k * 6)), cy + r * math.sin(math.radians(a0 + sign * k * 6))) for k in range(10)]
    d.line(pts, fill=col, width=10)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]; ang = math.atan2(y2 - y1, x2 - x1)
    d.polygon([(x2 + 22 * math.cos(ang), y2 + 22 * math.sin(ang)), (x2 + 16 * math.cos(ang + 2.3), y2 + 16 * math.sin(ang + 2.3)),
               (x2 + 16 * math.cos(ang - 2.3), y2 + 16 * math.sin(ang - 2.3))], fill=col)

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([70, 255, 410, 315], radius=18, fill=INK); d.text((92, 262), "Gear Puzzles #1", font=font("Bold", 36), fill=GOLD)
    if t < T["ans"]: ctext(d, 335, "Which output is faster?", font("Bold", 66), INK)
    else: badge(d, 335, "C: SAME speed, opposite way", font("Bold", 58), GREEN)
    th = W_IN * t
    r12, r18, r24 = K * 12, K * 18, K * 24
    # row A: 12 -> 24
    xa2 = X0 + r12 + r24
    put(im, 12, (235, 70, 80), X0, RA, th); put(im, 24, (40, 140, 240), xa2, RA, -th * 12 / 24 + math.pi / 24)
    # row B: 12 -> 18 -> 24
    xb2 = X0 + r12 + r18; xb3 = xb2 + r18 + r24
    put(im, 12, (235, 70, 80), X0, RB, th); put(im, 18, (250, 180, 40), xb2, RB, -th * 12 / 18 + math.pi / 18)
    put(im, 24, (40, 180, 110), xb3, RB, th * 12 / 24)
    d = ImageDraw.Draw(im, "RGBA")
    for y, L in ((RA, "A"), (RB, "B")):
        d.ellipse([60, y - 120, 120, y - 60], fill=INK); ctext(d, y - 116, L, font("Bold", 40), WHITE, x=90)
    if t >= T["watch"] - 0.2:
        arrow(d, xa2, RA, r24 + 40, -1, RED); arrow(d, xb3, RB, r24 + 40, +1, GREEN); arrow(d, X0, RB, r12 + 34, +1, INK); arrow(d, X0, RA, r12 + 34, +1, INK)
    if t >= T["b"] - 0.1 and t < T["A"]:
        badge(d, 1085, "B has an extra 18-tooth gear", font("Bold", 48), (250, 150, 30))
    if T["A"] <= t < T["watch"]:
        options(d, t, [("A", "top output", T["A"]), ("B", "bottom output", T["B"]), ("C", "same speed", T["C"])], y0=1075)
    elif t >= T["watch"]:
        d.rounded_rectangle([90, 1075, W - 90, 1310], radius=30, fill=WHITE)
        ctext(d, 1090, "A:  12/24 = 1/2", font("Bold", 50), INK)
        if t >= T["extra"] - 0.2: ctext(d, 1160, "B:  12/18 × 18/24 = 1/2", font("Bold", 50), INK)
        if t >= T["extra"] + 1.0: ctext(d, 1235, "the 18s cancel out", font("Bold", 42), GREEN)
    caption(d, WD, t, y=1360)
    ctext(d, 1495, "@campusatlaseurope · same driver speed", font("Medium", 30), (60, 30, 80))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("watch", 392), ("ans", 784))]
    still = (0.0, 1.0, T["b"] + 0.5, T["C"] + 0.3, T["watch"] + 0.5, T["extra"] + 1.2, T["ans"] + 0.3, DUR - 0.2)
    render(frame, WD, wd, "gp_idler", pings, still, base=196.0)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
