"""Strong Shapes #1 (YouTube, 19 Dec 2026): four identical gift boxes stacked off a table edge. Ideal harmonic overhang:
top box 1/2, next 1/4, 1/6, 1/8 of a box length -> total 25/24 > 1 (each sub-stack's centre of mass sits exactly on the edge below).
0 s: glossy gift boxes flush at the edge + dashed "1 box" line + question; 5-8 s: first box slides out (real new info) with the red
centre-of-mass dot; answer in the last second; boxes slide back flush -> loops to frame 0. Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.1, lead=0.1); at = WD.at
T = dict(A=at("a"), B=at("b"), C=at("c"), top=at("top"), quarter=at("quarter"), sixth=at("sixth"), eighth=at("eighth"),
         add=at("add"), ans=at("c", 2), more=at("more", 2))
DUR = WD.dur + 0.3
BGI = gradient([(120, 200, 255), (170, 150, 255), (255, 150, 190), (255, 200, 120)], seed=11)
L, BH, EDGE, TOP = 360, 115, 420, 930          # box length/height px, table edge x, table top y
COLS = [(235, 60, 80), (40, 150, 240), (40, 180, 110), (250, 170, 30)]   # top -> bottom
FINAL = [L / 2 + L / 4 + L / 6 + L / 8, L / 4 + L / 6 + L / 8, L / 6 + L / 8, L / 8]   # right-edge overhang of each box (top->bottom)
CUE = ["top", "quarter", "sixth", "eighth"]

def shift(t):
    """Overhang (px) of each box's right edge; boxes move as a sub-stack: sliding step k moves boxes 0..k together."""
    steps = [L / 2, L / 4, L / 6, L / 8]; out = [0.0] * 4
    back = 1 - ease((t - (DUR - 0.55)) / 0.5) if t > DUR - 0.55 else 1.0
    # cumulative: after cue k, boxes 0..k have offsets relative to box k+1 (or the table) as in the ideal stack
    rel = [0.0] * 4
    for k in range(4):
        u = ease((t - T[CUE[k]] + 0.05) / 0.7) if t >= T[CUE[k]] - 0.05 else 0.0
        rel[k] = steps[k] * u
    for j in range(4):                       # box j overhang = sum of rel offsets of j and the boxes below it
        out[j] = sum(rel[j:]) * back
    return out

def gift(d, x0, y0, col, k):
    x1, y1 = x0 + L, y0 + BH
    d.rounded_rectangle([x0 + 6, y0 + 10, x1 + 6, y1 + 10], radius=12, fill=(40, 30, 60, 70))       # soft shadow
    d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=col)
    d.rounded_rectangle([x0 + 8, y0 + 6, x1 - 8, y0 + 26], radius=8, fill=tuple(min(255, c + 60) for c in col) + (160,))  # gloss
    rx = x0 + L / 2 - 14; d.rectangle([rx, y0, rx + 28, y1], fill=(255, 240, 200))                                  # ribbon
    d.rectangle([x0, y0 + BH / 2 - 10, x1, y0 + BH / 2 + 10], fill=(255, 240, 200))
    if k == 0:  # bow on the top box
        cx = x0 + L / 2
        d.ellipse([cx - 60, y0 - 40, cx - 4, y0 + 6], fill=(255, 230, 90)); d.ellipse([cx + 4, y0 - 40, cx + 60, y0 + 6], fill=(255, 230, 90))
        d.ellipse([cx - 14, y0 - 16, cx + 14, y0 + 10], fill=(240, 180, 40))

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([70, 255, 420, 315], radius=18, fill=INK); d.text((92, 262), "Strong Shapes #1", font=font("Bold", 36), fill=GOLD)
    if t < T["ans"]:
        ctext(d, 335, "Past one whole box?", font("Bold", 70), INK)
    else:
        badge(d, 340, "YES: 25/24 of a box!", font("Bold", 70), GREEN)
    # table (wood) and the '1 box' line
    d.rectangle([0, TOP, EDGE, TOP + 150], fill=(170, 105, 60)); d.rectangle([0, TOP, EDGE, TOP + 18], fill=(205, 140, 85))
    for y in range(TOP + 40, TOP + 150, 34): d.line([(0, y), (EDGE, y + 6)], fill=(150, 90, 50), width=3)
    lx = EDGE + L
    for y in range(500, TOP + 130, 28): d.line([(lx, y), (lx, y + 14)], fill=(255, 255, 255), width=5)
    ctext(d, TOP + 60, "1 box", font("Bold", 40), WHITE, x=lx - 90)
    d.line([(EDGE, TOP + 40), (lx - 70, TOP + 40)], fill=WHITE, width=4); d.polygon([(lx - 70, TOP + 30), (lx - 50, TOP + 40), (lx - 70, TOP + 50)], fill=WHITE)
    off = shift(t)
    for k in range(3, -1, -1):
        y0 = TOP - (4 - k) * BH; x0 = EDGE + off[k] - L
        gift(d, x0, y0, COLS[k], k)
    # centre-of-mass dot of the moving sub-stack while sliding
    for k, cue in enumerate(CUE):
        nxt = T[CUE[k + 1]] if k < 3 else T["add"]
        if T[cue] <= t < nxt:
            com = sum(EDGE + off[j] - L / 2 for j in range(k + 1)) / (k + 1); y = TOP - (4 - k) * BH + BH / 2
            d.ellipse([com - 16, y - 16, com + 16, y + 16], fill=RED, outline=WHITE, width=4)
            edge_x = EDGE + off[k + 1] if k < 3 else EDGE
            d.line([(edge_x, y + BH / 2), (edge_x, y + BH / 2 + 26)], fill=RED, width=5)
            frac = ["1/2", "1/4", "1/6", "1/8"][k]
            badge(d, 1085, f"+ {frac} box   (balance point on the edge)", font("Bold", 42), INK)
    if T["add"] <= t < DUR - 0.6:
        tip = EDGE + off[0]
        d.rounded_rectangle([90, 1080, W - 90, 1300], radius=30, fill=WHITE)
        ctext(d, 1100, "1/2 + 1/4 + 1/6 + 1/8", font("Bold", 58), INK)
        ctext(d, 1185, "= 25/24  >  1", font("Bold", 64), GREEN if t >= T["ans"] else RED)
        if t >= T["ans"]:
            d.line([(tip, 470), (tip, TOP + 130)], fill=GREEN, width=6); ctext(d, 455, "+1/24", font("Bold", 34), GREEN, x=tip + 40)
    if T["A"] <= t < T["top"]:
        options(d, t, [("A", "no way", T["A"]), ("B", "exactly one box", T["B"]), ("C", "yes, more", T["C"])], y0=1075)
    if t >= DUR - 0.7:
        d.rounded_rectangle([200, 1080, W - 200, 1200], radius=34, fill=RED); ctext(d, 1098, "Follow for #2 ▶", font("Bold", 64), WHITE)
    caption(d, WD, t, y=1360)
    ctext(d, 1495, "@campusatlaseurope · 4 identical boxes, no glue", font("Medium", 30), (60, 30, 80))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("top", 392), ("quarter", 440), ("sixth", 494), ("eighth", 523), ("ans", 784))]
    still = (0.0, 1.0, T["C"] + 0.3, T["top"] + 0.6, T["sixth"] + 0.5, T["add"] + 0.5, T["ans"] + 0.3, DUR - 0.3)
    render(frame, WD, wd, "ss_giftblocks", pings, still, base=174.6)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
