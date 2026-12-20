"""Gear Puzzles #2 (YouTube, 20 Dec 2026): three equal gears that all mesh with each other (closed ring of 3).
Yellow turns clockwise -> blue anticlockwise -> red clockwise, but red also touches yellow and must turn anticlockwise:
contradiction, the ring jams. Any closed ring of an ODD number of externally meshing gears locks (each contact flips the direction).
21 teeth each: 60 deg between contacts = 3.5 teeth, so every pair meshes tooth-into-gap (checked by geometry below).
0 s: glossy gears trembling + question; 5-9 s A/B/C cards; arrows build the chain; red gets two opposite arrows -> JAM shake;
answer C; thank-you/subscribe card (variant A); last frame = frame 0 layout (loop). Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.18, lead=0.1, fix={"A:": "A", "B:": "B", "C:": "C"}); at = WD.at
T = dict(which=at("which"), A=at("a"), B=at("b"), C=at("c"), watch=at("watch"), blue=at("blue"), red1=at("red", 2),
         wants=at("wants"), ans=at("c", 2), odd=at("odd"), new=at("new"))
DUR = WD.dur + 0.2
BGI = gradient([(120, 215, 255), (170, 200, 255), (255, 190, 210), (255, 225, 150)], seed=31)
N, K = 21, 7.6
R = K * N                                   # pitch radius
YEL, BLU, REDG = (255, 190, 30), (40, 130, 240), (230, 50, 70)
CX, CY = 540, 810
s = 2 * R                                   # centre distance
CEN = {"Y": (CX, CY - s / math.sqrt(3)), "B": (CX - s / 2, CY + s / (2 * math.sqrt(3))), "R": (CX + s / 2, CY + s / (2 * math.sqrt(3)))}
def phi(a, b): return math.atan2(CEN[b][1] - CEN[a][1], CEN[b][0] - CEN[a][0])
ANG = {"Y": phi("Y", "B"), "B": phi("B", "Y") + math.pi / N, "R": phi("R", "Y")}
COL = {"Y": YEL, "B": BLU, "R": REDG}

def gear_img(col):
    ro, ri = R + 15, R - 15; S = int(2 * ro + 14)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
    pts = []
    for k in range(N):
        a = 2 * math.pi * k / N; h = math.pi / N
        for da, rr in ((-0.62 * h, ri - 2), (-0.34 * h, ro), (0.34 * h, ro), (0.62 * h, ri - 2)):
            pts.append((c + rr * math.cos(a + da), c + rr * math.sin(a + da)))
    d.polygon(pts, fill=tuple(int(v * 0.72) for v in col))
    d.ellipse([c - ri + 5, c - ri + 5, c + ri - 5, c + ri - 5], fill=col)
    d.ellipse([c - ri * 0.74, c - ri * 0.74, c + ri * 0.74, c + ri * 0.74], fill=tuple(min(255, v + 50) for v in col))
    d.ellipse([c - ri * 0.62, c - ri * 0.66, c - ri * 0.05, c - ri * 0.3], fill=(255, 255, 255, 110))     # gloss
    for k in range(5):                                                                                      # spokes holes
        a = 2 * math.pi * k / 5 + 0.3; x, y = c + 0.45 * ri * math.cos(a), c + 0.45 * ri * math.sin(a)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=tuple(int(v * 0.6) for v in col))
    d.ellipse([c - 20, c - 20, c + 20, c + 20], fill=(60, 60, 80)); d.ellipse([c - 8, c - 8, c + 8, c + 8], fill=(200, 200, 215))
    return im
IMG = {k: gear_img(COL[k]) for k in COL}
SH = Image.new("RGBA", IMG["Y"].size, (0, 0, 0, 0)); ImageDraw.Draw(SH).ellipse([10, 22, SH.width - 2, SH.height + 6], fill=(40, 30, 80, 60))

def put(im, k, ang, dx=0, dy=0):
    g = IMG[k].rotate(-math.degrees(ang), resample=Image.BICUBIC); cx, cy = CEN[k]
    im.alpha_composite(SH, (int(cx - g.width / 2 + 8 + dx), int(cy - g.height / 2 + 8 + dy)))
    im.alpha_composite(g, (int(cx - g.width / 2 + dx), int(cy - g.height / 2 + dy)))

def arrow(d, cx, cy, r, sign, col, a0, width=12):
    pts = [(cx + r * math.cos(math.radians(a0 + sign * k * 7)), cy + r * math.sin(math.radians(a0 + sign * k * 7))) for k in range(11)]
    d.line(pts, fill=WHITE, width=width + 8); d.line(pts, fill=col, width=width)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]; ang = math.atan2(y2 - y1, x2 - x1)
    tri = [(x2 + 30 * math.cos(ang), y2 + 30 * math.sin(ang)), (x2 + 22 * math.cos(ang + 2.3), y2 + 22 * math.sin(ang + 2.3)),
           (x2 + 22 * math.cos(ang - 2.3), y2 + 22 * math.sin(ang - 2.3))]
    d.polygon(tri, fill=col, outline=WHITE)

rnd = random.Random(5); SPARK = [(rnd.uniform(70, W - 70), rnd.uniform(270, 1480), rnd.uniform(0, 6.28), rnd.uniform(4, 9)) for _ in range(40)]

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for (x, y, p, r) in SPARK:                                    # twinkling sparkles: motion from frame 0
        a = int(90 + 90 * math.sin(2.5 * t + p)); rr = r * (0.7 + 0.3 * math.sin(3 * t + p))
        d.polygon([(x, y - 2.2 * rr), (x + rr * 0.5, y), (x, y + 2.2 * rr), (x - rr * 0.5, y)], fill=(255, 255, 255, a))
        d.polygon([(x - 2.2 * rr, y), (x, y + rr * 0.5), (x + 2.2 * rr, y), (x, y - rr * 0.5)], fill=(255, 255, 255, a))
    jam = T["ans"] - 0.15 <= t < T["new"]
    tr = 0.035 * math.sin(t * 9) if t < T["watch"] else 0.0       # yellow "tries" to turn (tiny tremble, teeth stay meshed)
    for k in ("Y", "B", "R"):
        dx = dy = 0
        if jam: dx, dy = 5 * math.sin(t * 47 + len(k)), 4 * math.cos(t * 53 + 2 * len(k))
        put(im, k, ANG[k] + (tr if k == "Y" else -tr if k == "B" else 0), dx, dy)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([70, 255, 425, 315], radius=18, fill=INK); d.text((92, 262), "Gear Puzzles #2", font=font("Bold", 36), fill=GOLD)
    if t < T["ans"] - 0.15:
        ctext(d, 340, "Which way does RED turn?", font("Bold", 62), INK)
    else:
        badge(d, 335, "C: it can't turn — JAM!", font("Bold", 62), GREEN)
    yx, yy = CEN["Y"]; bx, by = CEN["B"]; rx, ry = CEN["R"]
    arrow(d, yx, yy, R + 52, +1, INK, -105)                       # yellow clockwise (given)
    if t >= T["blue"] - 0.1: arrow(d, bx, by, R + 52, -1, BLU, 200)
    if t >= T["red1"] - 0.1 and t < T["new"]: arrow(d, rx, ry, R + 52, +1, BLU, -20)
    if t >= T["wants"] - 0.1 and t < T["new"]:
        arrow(d, rx, ry, R + 52, -1, (240, 120, 0), 115)
        if int(t * 4) % 2 == 0 or t >= T["ans"]:
            d.ellipse([rx - 46, ry - 46, rx + 46, ry + 46], fill=WHITE); ctext(d, ry - 40, "?!", font("Bold", 64), RED, x=rx)
    if T["A"] <= t < T["watch"]:
        options(d, t, [("A", "clockwise ↻", T["A"]), ("B", "anticlockwise ↺", T["B"]), ("C", "it can't turn", T["C"])], y0=1112, right=200)
    elif T["watch"] <= t < T["ans"] - 0.15:
        d.rounded_rectangle([90, 1125, W - 90, 1320], radius=30, fill=WHITE)
        ctext(d, 1140, "every contact flips the turn", font("Bold", 46), INK)
        n = 1 + (t >= T["blue"]) + (t >= T["red1"]) + (t >= T["wants"])
        ctext(d, 1220, "  →  ".join(["↻", "↺", "↻", "↺"][:n]), font("Bold", 64), (240, 120, 0) if n == 4 else BLU)
    elif T["ans"] - 0.15 <= t < T["new"]:
        d.rounded_rectangle([90, 1125, W - 90, 1320], radius=30, fill=WHITE)
        ctext(d, 1140, "3 gears in a ring = odd", font("Bold", 50), INK); ctext(d, 1220, "odd ring → always locks", font("Bold", 50), RED)
    elif t >= T["new"]:
        u = ease(min(1, (t - T["new"]) / 0.35)); y0 = 1130 + (1 - u) * 60
        d.rounded_rectangle([150, y0, W - 150, y0 + 175], radius=36, fill=WHITE)
        hx, hy = 255, y0 + 88; hr = 34 * (1 + 0.12 * math.sin(t * 8))
        d.ellipse([hx - hr, hy - hr, hx, hy], fill=RED); d.ellipse([hx, hy - hr, hx + hr, hy], fill=RED)
        d.polygon([(hx - hr, hy - hr / 2 + 2), (hx + hr, hy - hr / 2 + 2), (hx, hy + hr)], fill=RED)
        d.text((320, y0 + 30), "Thank you!", font=font("Bold", 52), fill=INK)
        d.text((320, y0 + 95), "Like + Subscribe", font=font("Bold", 44), fill=RED)
    caption(d, WD, t, y=1385)
    ctext(d, 1495, "@campusatlaseurope · ideal gears, all teeth meshed", font("Medium", 30), (50, 40, 90))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("blue", 392), ("red1", 440), ("wants", 330), ("ans", 784), ("new", 880))]
    still = (0.0, 1.0, T["C"] + 0.4, T["blue"] + 0.4, T["wants"] + 0.6, T["ans"] + 0.3, T["new"] + 0.8, DUR - 0.1)
    render(frame, WD, wd, "gp_ring", pings, still, base=196.0, music_vol=0.09, pad_level=0.0, crf=22)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
