"""TRAP QUIZ (Instagram, festive, 20 Dec 2026): unit price. Small box 3 gingerbread cookies for EUR 2.40 vs big box 5 for EUR 4.25.
2.40 / 3 = 0.80 per cookie; 4.25 / 5 = 0.85 per cookie -> A, the small box is cheaper per cookie (big is not always cheaper).
Real-life line: shop shelf labels show the unit price (EU Directive 98/6/EC requires the unit price, e.g. per kg, next to the selling
price) -> compare that, not the box size. 0 s: two glossy tins with cookies in windows + swinging price tags + snow + question;
A/B/C + countdown; division cards; answer; shelf-label card; thank-you card (outro variant E: share + follow).
Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.15, lead=0.1, fix={"A:": "A", "B:": "B", "C:": "C"}); at = WD.at
T = dict(which=at("which"), most=at("most"), divide=at("divide"), d1=at("two", 3), d2=at("four", 2), ans=at("answer"),
         costs=at("costs"), check=at("check"), send=at("send"))
T.update(A=at("a"), B=at("b"), C=at("c"), c3=at("three", 2), c2=at("two", 2), c1=at("one"),
         e80=at("eighty"), e85=at("eighty-five"))
DUR = WD.dur + 0.2
BGI = gradient([(255, 214, 140), (255, 160, 120), (240, 120, 150), (150, 120, 220)], seed=9)
rnd = random.Random(5); SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), rnd.uniform(40, 100)) for _ in range(70)]
BROWN, DARKB, ICING = (190, 110, 50), (120, 62, 25), (255, 250, 240)
TIN_A, TIN_B = (40, 120, 200), (210, 40, 60)

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def ginger(d, cx, cy, s, t, ph):
    """gingerbread man, s = scale (height ~ 2.2 s), gentle wobble."""
    a = 0.12 * math.sin(t * 3 + ph)
    def R(x, y): return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    body = [R(-0.35 * s, -0.45 * s), R(0.35 * s, -0.45 * s), R(0.95 * s, -0.25 * s), R(0.95 * s, 0.05 * s), R(0.4 * s, 0.05 * s),
            R(0.62 * s, 1.0 * s), R(0.25 * s, 1.1 * s), R(0, 0.55 * s), R(-0.25 * s, 1.1 * s), R(-0.62 * s, 1.0 * s), R(-0.4 * s, 0.05 * s),
            R(-0.95 * s, 0.05 * s), R(-0.95 * s, -0.25 * s)]
    d.polygon(body, fill=BROWN, outline=DARKB)
    hx, hy = R(0, -0.85 * s); hr = 0.48 * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=BROWN, outline=DARKB, width=2)
    for ex in (-0.17, 0.17):
        x, y = R(ex * s, -0.92 * s); d.ellipse([x - 0.07 * s, y - 0.07 * s, x + 0.07 * s, y + 0.07 * s], fill=ICING)
    x, y = R(0, -0.7 * s); d.arc([x - 0.2 * s, y - 0.15 * s, x + 0.2 * s, y + 0.1 * s], 20, 160, fill=ICING, width=max(2, int(0.06 * s)))
    for by in (-0.25, 0.0, 0.25):
        x, y = R(0, by * s); d.ellipse([x - 0.07 * s, y - 0.07 * s, x + 0.07 * s, y + 0.07 * s], fill=(230, 50, 70))
    for sx in (-1, 1):
        x0, y0 = R(sx * 0.62 * s, -0.22 * s); x1, y1 = R(sx * 0.8 * s, -0.05 * s); d.line([(x0, y0), (x1, y1)], fill=ICING, width=max(2, int(0.06 * s)))

def tin(d, x0, y0, x1, y1, col, n, t, glow):
    sh = 22
    d.rounded_rectangle([x0 + sh, y0 + sh, x1 + sh, y1 + sh], radius=34, fill=(90, 30, 60, 70))
    if glow: d.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], radius=44, fill=(255, 240, 120, 150))
    d.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=col, outline=shade(col, 0.6), width=4)
    d.rounded_rectangle([x0 + 14, y0 + 12, x1 - 14, y0 + 40], radius=14, fill=shade(col, 1.25))        # gloss band
    d.rounded_rectangle([x0 - 10, y0 - 34, x1 + 10, y0 + 6], radius=18, fill=shade(col, 0.85), outline=shade(col, 0.55), width=4)  # lid
    wx0, wy0, wx1, wy1 = x0 + 26, y0 + 60, x1 - 26, y1 - 26
    d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=22, fill=(255, 238, 205), outline=GOLD, width=5)
    cols = 3 if n == 3 else 3; rows = 1 if n == 3 else 2
    s = 46 if n == 3 else 40
    pos = [(i, 0) for i in range(3)] if n == 3 else [(i, 0) for i in range(3)] + [(0.5, 1), (1.5, 1)]
    for k, (i, j) in enumerate(pos):
        cx = wx0 + (wx1 - wx0) * (i + 0.5) / cols
        cy = (wy0 + wy1) / 2 + (0 if rows == 1 else (j - 0.5) * (wy1 - wy0) * 0.5) - 6
        ginger(d, cx, cy, s * (0.85 if rows == 2 else 1), t, k + n)
    d.line([(x0 + 30, y0 + 50), (x0 + 60, y0 + 20)], fill=(255, 255, 255, 120), width=6)

def tag(im, x, y, label, price, t, ph, col):
    """price tag hanging from a string at (x, y), swinging."""
    tw, th = 300, 150
    tg = Image.new("RGBA", (tw + 40, th + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(tg)
    cx = (tw + 40) // 2
    d.line([(cx, 0), (cx, 60)], fill=(80, 40, 30), width=4)
    d.rounded_rectangle([20, 56, 20 + tw, 56 + th], radius=26, fill=WHITE, outline=col, width=6)
    d.ellipse([cx - 9, 64, cx + 9, 82], fill=col)
    f1, f2 = font("Bold", 40), font("Bold", 62)
    w1 = d.textlength(label, font=f1); d.text((cx - w1 / 2, 86), label, font=f1, fill=INK)
    w2 = d.textlength(price, font=f2); d.text((cx - w2 / 2, 130), price, font=f2, fill=col)
    ang = 7 * math.sin(t * 2.2 + ph)
    r = tg.rotate(ang, resample=Image.BICUBIC, center=(cx, 0), expand=False)
    im.alpha_composite(r, (int(x - cx), int(y)))

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r, v) in SNOW:
        yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 170))
    gA = (T["d1"] - 0.1 <= t < T["d2"] - 0.1) or (T["ans"] - 0.1 <= t < T["check"])
    gB = T["d2"] - 0.1 <= t < T["ans"] - 0.1 or (T["most"] - 0.1 <= t < T["divide"])
    # wiggle on frame 0 / each beat
    bob = 6 * math.sin(t * 4)
    tin(d, 80, 760 + bob, 470, 1010 + bob, TIN_A, 3, t, gA)
    tin(d, 540, 700 - bob, 1000, 1010 - bob, TIN_B, 5, t, gB)
    tag(im, 275, 450, "3 cookies", "€2.40", t, 0.0, TIN_A)
    tag(im, 770, 400, "5 cookies", "€4.25", t, 1.7, TIN_B)
    d = ImageDraw.Draw(im, "RGBA")
    for lab, x, y in (("A", 128, 1050), ("B", 588, 1050)):
        d.ellipse([x - 34, y - 34, x + 34, y + 34], fill=INK); ctext(d, y - 28, lab, font("Bold", 46), WHITE, x=x)
    d.text((176, 1026), "small box", font=font("Bold", 40), fill=INK); d.text((636, 1026), "big box", font=font("Bold", 40), fill=INK)
    if t < T["ans"] - 0.1:
        ctext(d, 252, "Price per gingerbread cookie", font("Bold", 44), INK); badge(d, 318, "Which box is cheaper?", font("Bold", 66), RED)
    else:
        ctext(d, 252, "Answer: A — the small box", font("Bold", 46), INK); badge(d, 318, "80 c vs 85 c per cookie", font("Bold", 64), GREEN)
    if t < T["A"] - 0.1:
        pass
    elif T["A"] - 0.1 <= t < T["most"] - 0.1:
        options(d, t, [("A", "the small box", T["A"]), ("B", "the big box", T["B"]), ("C", "the same", T["C"])], y0=1110, right=230)
        countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])), cx=935, cy=1200)
    elif T["most"] - 0.1 <= t < T["divide"] - 0.1:
        d.rounded_rectangle([110, 1130, W - 110, 1260], radius=30, fill=WHITE)
        ctext(d, 1158, "Most grab the big box…", font("Bold", 54), INK)
    elif T["divide"] - 0.1 <= t < T["check"] - 0.1:
        if t >= T["d1"] - 0.1:
            d.rounded_rectangle([80, 1110, W - 80, 1190], radius=24, fill=WHITE)
            s = "€2.40 ÷ 3 = " + ("€0.80" if t >= T["e80"] - 0.1 else "?")
            ctext(d, 1122, s, font("Bold", 54), TIN_A)
        else:
            ctext(d, 1130, "÷ divide ÷", font("Bold", 60), WHITE)
        if t >= T["d2"] - 0.1:
            d.rounded_rectangle([80, 1205, W - 80, 1285], radius=24, fill=WHITE)
            s = "€4.25 ÷ 5 = " + ("€0.85" if t >= T["e85"] - 0.1 else "?")
            ctext(d, 1217, s, font("Bold", 54), TIN_B)
    elif T["check"] - 0.1 <= t < T["send"] - 0.1:
        u = ease(min(1, (t - T["check"] + 0.1) / 0.3)); y0 = 1110 + (1 - u) * 40
        d.rounded_rectangle([140, y0, W - 140, y0 + 190], radius=18, fill=(255, 236, 90), outline=INK, width=5)   # shelf label
        d.text((180, y0 + 22), "Gingerbread 5 pcs", font=font("Bold", 40), fill=INK)
        d.text((600, y0 + 30), "unit price ↓", font=font("Bold", 36), fill=RED)
        d.text((180, y0 + 82), "€4.25", font=font("Bold", 80), fill=INK)
        d.rounded_rectangle([560, y0 + 92, W - 170, y0 + 162], radius=16, fill=RED)
        ctext(d, y0 + 102, "€0.85 / pc", font("Bold", 44), WHITE, x=(560 + W - 170) // 2)
    else:
        u = ease(min(1, (t - T["send"] + 0.1) / 0.35)); y0 = 1110 + (1 - u) * 60
        d.rounded_rectangle([130, y0, W - 130, y0 + 185], radius=36, fill=WHITE)
        hx, hy = 235, y0 + 92; hr = 34 * (1 + 0.12 * math.sin(t * 8))
        d.ellipse([hx - hr, hy - hr, hx, hy], fill=RED); d.ellipse([hx, hy - hr, hx + hr, hy], fill=RED)
        d.polygon([(hx - hr, hy - hr / 2 + 2), (hx + hr, hy - hr / 2 + 2), (hx, hy + hr)], fill=RED)
        d.text((300, y0 + 30), "Send to a friend", font=font("Bold", 52), fill=INK)
        d.text((300, y0 + 98), "Thank you! + Follow", font=font("Bold", 44), fill=RED)
    caption(d, WD, t, y=1385)
    ctext(d, 1495, "@campusatlaseurope · same cookies in both boxes", font("Medium", 30), (70, 25, 50))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("e80", 587), ("e85", 659), ("ans", 784), ("send", 880))]
    still = (0.0, 1.0, T["C"] + 0.3, T["most"] + 0.4, T["e80"] + 0.3, T["e85"] + 0.4, T["ans"] + 0.4, T["check"] + 0.6, DUR - 0.1)
    render(frame, WD, wd, "tq_cookies", pings, still, base=220.0, music_vol=0.09, pad_level=0.0, crf=22)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
