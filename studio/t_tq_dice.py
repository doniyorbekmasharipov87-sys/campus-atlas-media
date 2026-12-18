"""XMAS TRAP QUIZ (YouTube): two fair dice — is 7 more likely than 8, or a tie? -> A, 7: 6/36 = 16.7% vs 8: 5/36 = 13.9%.
Glossy red + green festive dice tumble in frame 0; then a live 6x6 grid of all 36 equally likely ordered pairs.
Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe)."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, panel, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1] if len(sys.argv) > 1 else "."
WD = Words(f"{wd}/w.json", speed=1.22)
at = WD.at
T = dict(tie=at("tie"), trap=at("trap"))
T.update(A=at("a", after=T["trap"]), B=at("b"), C=at("c"), c3=at("three"))
T.update(c2=at("two", after=T["c3"]), c1=at("one", after=T["c3"]), ans=at("answer"))
T.update(seven=at("seven", after=T["ans"]), eight=at("eight", after=T["ans"]), n36=at("36"), p17=at("17*"),
         totals=at("totals"), single=at("single"), which=at("which"))
DUR = WD.dur
DRED, DGREEN, BLUE = (220, 40, 55), (25, 150, 85), (40, 110, 240)
fT, fB, fO = font("Bold", 86), font("Bold", 54), font("Bold", 48)
BGI = gradient([(255, 110, 100), (255, 165, 90), (255, 215, 110), (255, 240, 170)], seed=21)
SNOW = [(random.Random(i).uniform(0, W), random.Random(i + 50).uniform(0, H), random.Random(i + 9).uniform(3, 7)) for i in range(60)]
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}

def die(size, col, n):
    S = int(size * 1.3); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = (S - size) / 2
    # side (depth) + face gradient + highlight
    d.rounded_rectangle([o + size * 0.06, o + size * 0.08, o + size * 1.06, o + size * 1.08], radius=size * 0.2, fill=tuple(int(c * 0.6) for c in col) + (255,))
    face = Image.new("RGBA", (size, size)); fd = ImageDraw.Draw(face)
    for y in range(size):
        k = 1.25 - 0.45 * y / size; fd.line([(0, y), (size, y)], fill=tuple(min(255, int(c * k)) for c in col) + (255,))
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=size * 0.2, fill=255); face.putalpha(m)
    im.alpha_composite(face, (int(o), int(o))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([o + size * 0.1, o + size * 0.06, o + size * 0.9, o + size * 0.22], radius=size * 0.08, fill=(255, 255, 255, 70))
    r = size * 0.085
    for px, py in PIPS[n]:
        cx, cy = o + size / 2 + px * size * 0.27, o + size / 2 + py * size * 0.27
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255)); d.ellipse([cx - r * 0.6, cy - r * 0.4, cx + r * 0.5, cy + r * 0.6], fill=(235, 235, 245, 255))
    return im

def shadowed(im, spr, cx, cy, rot=0):
    if rot: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.getchannel("A").point(lambda a: a * 0.3)); sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.paste((120, 40, 20), (int(cx - spr.width / 2 + 14), int(cy - spr.height / 2 + 24)), sh)
    im.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)

def sparkle(d, x, y, r, a):
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=(255, 255, 255, a))

DICE_CACHE = {}
def die_c(size, col, n):
    k = (size, col, n)
    if k not in DICE_CACHE: DICE_CACHE[k] = die(size, col, n)
    return DICE_CACHE[k]

GX, GY, CS = 290, 565, 86   # grid origin, cell size
def grid(im, d, t):
    for i in range(6):
        shadowed(im, die_c(66, DRED, i + 1), GX - 62, GY + i * CS + CS / 2)
        shadowed(im, die_c(66, DGREEN, i + 1), GX + i * CS + CS / 2, GY - 62)
    d = ImageDraw.Draw(im, "RGBA")
    n7 = int(max(0, min(6, (t - T["seven"] - 0.2) / 0.35 + 1))) if t >= T["seven"] else 0
    n8 = int(max(0, min(5, (t - T["eight"] - 0.1) / 0.3 + 1))) if t >= T["eight"] else 0
    k7 = k8 = 0
    for r in range(6):
        for c in range(6):
            s = r + c + 2; x, y = GX + c * CS, GY + r * CS; fill, fg = (255, 255, 255, 215), INK
            if s == 7:
                k7 += 1
                if k7 <= n7: fill, fg = GOLD + (255,), INK
            if s == 8:
                k8 += 1
                if k8 <= n8: fill, fg = BLUE + (255,), WHITE
            if t >= T["single"] and t < T["which"]:
                pul = 0.5 + 0.5 * math.sin(t * 6 + r + c); fill = (255, 255, 255, int(200 + 55 * pul)); fg = INK
            d.rounded_rectangle([x + 4, y + 4, x + CS - 4, y + CS - 4], radius=16, fill=fill)
            ctext(d, y + 17, str(s), font("Bold", 42), fg, x=x + CS / 2)
    return d, n7, n8

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r in SNOW:
        yy = (y + t * 40 * r / 5) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 140))
    if t < T["tie"] - 0.6:
        ctext(d, 245, "Two dice. Which is more likely?", fB, INK); badge(d, 325, "7 or 8… or a tie?", fT, RED)
    elif t < T["A"]:
        ctext(d, 245, "Most people say: a tie", fB, INK); badge(d, 325, "It's a trap!", fT, RED)
    elif t < T["ans"]:
        ctext(d, 245, "Which total comes up more?", fB, INK); badge(d, 325, "Comment A, B or C!", fT, RED)
    elif t < T["totals"]:
        ctext(d, 245, "Answer: A", fB, INK); badge(d, 325, "7 wins: 6 ways vs 5", fT, GREEN)
    elif t < T["which"]:
        ctext(d, 245, "Totals are not equally likely…", fB, INK); badge(d, 325, "but every pair is: 1/36", fT, BLUE)
    else:
        ctext(d, 245, "Your turn:", fB, INK); badge(d, 325, "Which total has ONE way?", fT, RED)
    if t < T["ans"]:
        # tumbling dice, settle on 3+4 = 7 and 5+3 = 8 alternately (visual only)
        for i, (col, x0) in enumerate(((DRED, 360), (DGREEN, 720))):
            ph = t * 2.2 + i * 1.3; hop = abs(math.sin(ph)) * 70
            n = (int(t * 3 + i * 2) % 6) + 1
            sz = 250 + int(10 * math.sin(t * 3 + i))
            shadowed(im, die_c(sz, col, n), x0, 700 - hop, rot=18 * math.sin(ph * 0.9 + i))
        d = ImageDraw.Draw(im, "RGBA")
        for k in range(7):
            a = int(200 * (0.5 + 0.5 * math.sin(t * 5 + k * 1.7)))
            sparkle(d, 140 + k * 135, 520 + 90 * math.sin(k * 2.1), 16 + 6 * (k % 3), a)
        if t >= T["A"]:
            options(d, t, [("A", "7 is more likely", T["A"]), ("B", "8 is more likely", T["B"]), ("C", "it's a tie", T["C"])])
            countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])))
    else:
        d, n7, n8 = grid(im, d, t)
        if not (T["n36"] <= t < T["totals"]): ctext(d, GY + 6 * CS + 10, "all 36 pairs (red + green)", font("Bold", 36), INK)
        if T["seven"] <= t < T["n36"]:
            y0 = 1160; d.rounded_rectangle([140, y0, 520, y0 + 110], radius=26, fill=GOLD); ctext(d, y0 + 22, f"7: {n7} ways", fB, INK, x=330)
            if t >= T["eight"]:
                d.rounded_rectangle([560, y0, 940, y0 + 110], radius=26, fill=BLUE); ctext(d, y0 + 22, f"8: {n8} ways", fB, WHITE, x=750)
        elif T["n36"] <= t < T["totals"]:
            y0 = 1128; d.rounded_rectangle([100, y0, W - 100, y0 + 190], radius=28, fill=WHITE)
            u = ease(min(1, (t - T["n36"]) / 1.0))
            for i, (lab, p, col) in enumerate((("7", 6 / 36, GOLD), ("8", 5 / 36, BLUE))):
                y = y0 + 22 + i * 82; L = 560 * p / (6 / 36) * u
                d.text((130, y + 2), lab, font=fB, fill=INK)
                d.rounded_rectangle([190, y, 190 + L, y + 66], radius=20, fill=col)
                if t >= T["p17"] - 0.2: d.text((190 + L + 16, y + 6), f"{p*100:.1f}%", font=fO, fill=INK)
        elif t >= T["which"]:
            y0 = 1160; d.rounded_rectangle([140, y0, W - 140, y0 + 110], radius=26, fill=WHITE); ctext(d, y0 + 24, "Answer in the comments", fO, RED)
    caption(d, WD, t)
    ctext(d, 1495, "@campusatlaseurope", font("Medium", 32), (110, 40, 30))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("ans", 784), ("seven", 660), ("eight", 587), ("p17", 700))]
    still = (0.0, 0.7, T["B"] + 0.5, T["c2"] + 0.3, T["seven"] + 2.5, T["eight"] + 1.8, T["p17"] + 0.8, T["single"] + 0.5, T["which"] + 1)
    render(frame, WD, wd, "tq_dice", pings, still, base=164.81)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
