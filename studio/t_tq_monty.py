"""TRAP QUIZ (YouTube, new rules 18 Dec 2026): Monty Hall. Three doors, a car behind one; you pick door 1, the host (who knows) opens
door 3 = goat. Stay or switch? -> switch wins 2/3, stay 1/3. 0–2 s: three big glossy doors + question; 5 s: door 3 swings open (goat) =
visual change in the 5–8 s window; quick reveal at the end; last frame = three closed doors again (loops to frame 0).
Inputs in workdir: voice.mp3 + w.json (edge_words.py, free)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, panel, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1] if len(sys.argv) > 1 else "."
WD = Words(f"{wd}/w.json", speed=1.15, lead=0.1)
at = WD.at
T = dict(pick=at("pick"), host=at("host"), goat=at("goat"), most=at("most"))
T.update(A=at("a", after=T["most"]), B=at("b"), C=at("c"))
T.update(c3=at("three", after=T["C"]), c2=at("two", after=T["C"]))
T.update(c1=at("one", after=T["c2"]))
T.update(sw=at("switch", after=T["c1"]), wins=at("wins"), first=at("first"), hands=at("hands"), would=at("would"))
DUR = WD.dur + 0.4
fT, fB, fO = font("Bold", 84), font("Bold", 54), font("Bold", 46)
BGI = gradient([(255, 140, 90), (255, 110, 150), (190, 120, 255), (120, 170, 255)], seed=4)
DOORS = [dict(x=200, col=(230, 60, 70), n="1"), dict(x=540, col=(40, 130, 240), n="2"), dict(x=880, col=(30, 170, 110), n="3")]
DW, DH, DY = 280, 470, 520          # door width/height/top
CAR, GOAT = 1, 2                    # prize behind door 2 (index), goat behind 3

def car(d, cx, cy, s=1.0):
    d.rounded_rectangle([cx - 110 * s, cy - 20 * s, cx + 110 * s, cy + 45 * s], radius=22 * s, fill=(240, 50, 60))
    d.rounded_rectangle([cx - 65 * s, cy - 70 * s, cx + 60 * s, cy - 10 * s], radius=26 * s, fill=(240, 50, 60))
    d.rounded_rectangle([cx - 52 * s, cy - 60 * s, cx - 5 * s, cy - 18 * s], radius=10 * s, fill=(190, 230, 255))
    d.rounded_rectangle([cx + 3 * s, cy - 60 * s, cx + 48 * s, cy - 18 * s], radius=10 * s, fill=(190, 230, 255))
    for wx in (-62, 62):
        d.ellipse([cx + (wx - 28) * s, cy + 20 * s, cx + (wx + 28) * s, cy + 76 * s], fill=(35, 35, 45))
        d.ellipse([cx + (wx - 12) * s, cy + 36 * s, cx + (wx + 12) * s, cy + 60 * s], fill=(200, 200, 210))
    d.ellipse([cx + 92 * s, cy - 8 * s, cx + 108 * s, cy + 8 * s], fill=(255, 230, 120))

def goat(d, cx, cy, s=1.0):
    d.ellipse([cx - 80 * s, cy - 20 * s, cx + 60 * s, cy + 55 * s], fill=(245, 245, 240))           # body
    for lx in (-55, -25, 15, 40): d.rounded_rectangle([cx + lx * s, cy + 40 * s, cx + (lx + 14) * s, cy + 100 * s], radius=6 * s, fill=(230, 230, 225))
    d.ellipse([cx + 40 * s, cy - 75 * s, cx + 105 * s, cy - 5 * s], fill=(245, 245, 240))           # head
    d.polygon([(cx + 55 * s, cy - 70 * s), (cx + 40 * s, cy - 115 * s), (cx + 68 * s, cy - 75 * s)], fill=(150, 120, 90))
    d.polygon([(cx + 85 * s, cy - 72 * s), (cx + 92 * s, cy - 118 * s), (cx + 98 * s, cy - 70 * s)], fill=(150, 120, 90))
    d.ellipse([cx + 78 * s, cy - 50 * s, cx + 88 * s, cy - 40 * s], fill=INK)
    d.polygon([(cx + 75 * s, cy - 8 * s), (cx + 95 * s, cy - 8 * s), (cx + 85 * s, cy + 22 * s)], fill=(220, 220, 215))  # beard

def door(im, k, openness, t, chosen=False):
    D = DOORS[k]; x0, y0 = D["x"] - DW / 2, DY
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([x0 - 14, y0 - 14, x0 + DW + 14, y0 + DH + 8], radius=22, fill=(60, 40, 70, 255))   # frame
    d.rectangle([x0, y0, x0 + DW, y0 + DH], fill=(170, 215, 255, 255))                                        # room behind
    if openness > 0.02:
        if k == CAR: car(d, D["x"], y0 + DH - 110, 1.0)
        else: goat(d, D["x"] - 25, y0 + DH - 140, 1.15)
    w = DW * (1 - 0.85 * ease(openness))
    if w > 4:
        leaf = Image.new("RGBA", (DW, DH), (0, 0, 0, 0)); ld = ImageDraw.Draw(leaf)
        for i in range(DH):  # glossy vertical gradient
            k2 = 1.18 - 0.35 * i / DH; ld.line([(0, i), (DW, i)], fill=tuple(min(255, int(c * k2)) for c in D["col"]) + (255,))
        ld.rounded_rectangle([30, 40, DW - 30, DH / 2 - 15], radius=16, outline=(255, 255, 255, 120), width=6)
        ld.rounded_rectangle([30, DH / 2 + 15, DW - 30, DH - 40], radius=16, outline=(255, 255, 255, 120), width=6)
        ld.ellipse([DW - 56, DH / 2 - 14, DW - 28, DH / 2 + 14], fill=GOLD + (255,))
        ctext(ld, 90, D["n"], font("Bold", 120), (255, 255, 255, 255), x=DW / 2)
        leaf = leaf.resize((int(w), DH))
        im.alpha_composite(leaf, (int(x0), int(y0)))
    if chosen:
        d = ImageDraw.Draw(im, "RGBA"); p = 0.5 + 0.5 * math.sin(t * 6)
        d.rounded_rectangle([x0 - 22, y0 - 22, x0 + DW + 22, y0 + DH + 16], radius=26, outline=(255, 230, 80, int(160 + 95 * p)), width=10)
        ctext(d, y0 + DH + 22, "your pick", font("Bold", 36), WHITE, x=D["x"])

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    if t < T["most"]:
        ctext(d, 245, "3 doors. 1 car. 2 goats.", fB, INK); badge(d, 325, "Stay or switch?", fT, RED)
    elif t < T["sw"]:
        ctext(d, 245, "Most people say: doesn't matter", font("Bold", 48), INK); badge(d, 325, "Comment A, B or C!", fT, RED)
    elif t < T["would"]:
        ctext(d, 245, "Answer: B — SWITCH", fB, INK); badge(d, 325, "wins 2 out of 3", fT, GREEN)
    else:
        ctext(d, 245, "3 doors. 1 car. 2 goats.", fB, INK); badge(d, 325, "Would you switch?", fT, RED)
    o3 = ease(min(1, max(0, (t - T["host"] - 0.4) / 0.6))) if t < T["would"] + 0.2 else max(0, 1 - (t - T["would"] - 0.2) / 0.5)
    o2 = ease(min(1, max(0, (t - T["sw"] - 0.2) / 0.6))) if t < T["would"] + 0.2 else max(0, 1 - (t - T["would"] - 0.2) / 0.5)
    chosen = T["pick"] <= t < T["would"] + 0.2
    for k, o in ((0, 0.0), (1, o2), (2, o3)): door(im, k, o, t, chosen=(k == 0 and chosen))
    d = ImageDraw.Draw(im, "RGBA")
    if T["host"] - 0.1 <= t < T["goat"] + 1.5:
        ctext(d, 1065, "the host knows — he opens a goat door", font("Bold", 38), WHITE)
    if T["A"] <= t < T["sw"]:
        options(d, t, [("A", "stay with door 1", T["A"]), ("B", "switch to door 2", T["B"]), ("C", "no difference", T["C"])], y0=1070)
        countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])), cy=1150)
    elif T["wins"] <= t < T["would"]:
        y0 = 1100; panel(d, y0, y0 + 210)
        u = ease(min(1, (t - T["wins"]) / 0.8))
        d.rounded_rectangle([130, y0 + 30, 130 + 820 * u, y0 + 100], radius=22, fill=(230, 220, 235))
        d.rounded_rectangle([130, y0 + 30, 130 + 273 * u, y0 + 100], radius=22, fill=(230, 60, 70))
        d.rounded_rectangle([403, y0 + 30, 403 + 547 * u, y0 + 100], radius=22, fill=GREEN) if u > 0.34 else None
        d.text((150, y0 + 42), "stay 1/3", font=fO, fill=WHITE)
        if u > 0.5: d.text((430, y0 + 42), "switch 2/3", font=fO, fill=WHITE)
        if T["first"] <= t < T["hands"] - 0.5: ctext(d, y0 + 125, "door 1 was right only 1 time in 3", font("Bold", 40), INK)
        if t >= T["hands"] - 0.5: ctext(d, y0 + 125, "the open door hands you the other 2/3", font("Bold", 38), GREEN)
    caption(d, WD, t, y=1360)
    ctext(d, 1495, "@campusatlaseurope", font("Medium", 32), (60, 30, 80))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("goat", 330), ("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("sw", 784), ("wins", 659))]
    still = (0.0, 1.0, T["goat"] + 0.4, T["B"] + 0.5, T["sw"] + 0.8, T["first"] + 0.5, T["hands"] + 0.5, DUR - 0.1)
    render(frame, WD, wd, "tq_monty", pings, still, base=196.0)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
