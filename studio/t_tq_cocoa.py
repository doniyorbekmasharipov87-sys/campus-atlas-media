"""TRAP QUIZ (Instagram, festive, 20 Dec 2026): which hot-cocoa mug holds more, filled to the top?
Tall mug 6 cm wide x 12 cm high vs wide mug 8 cm wide x 8 cm high (inside sizes, ideal cylinders).
V = pi r^2 h: tall pi*3*3*12 = 108 pi ~ 339 ml; wide pi*4*4*8 = 128 pi ~ 402 ml -> B, ~63 ml (~19 %) more.
Real-life line: a wide glass looks smaller -> check the millilitres, not the height.
0 s: two glossy mugs with steam + marshmallows on a warm gradient + question; A/B/C + countdown; width/height arrows;
base circle + half-width; multiplication cards with cocoa level rising; answer glow; label tip; thank-you card (outro variant D).
Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.12, lead=0.1, fix={"A,": "A,", "B!": "B!"}); at = WD.at
T = dict(which=at("which"), A=at("a"), B=at("b"), C=at("c"))
T["c3"] = at("three"); T["c2"] = at("two", after=T["c3"]); T["c1"] = at("one", after=T["c3"])
T["most"] = at("most"); T["tall"] = at("tall", after=T["most"] + 1.0); T["wide"] = at("wide", after=at("high"))
T["base"] = at("base"); T["half"] = at("half-width")
T["m1"] = at("three", after=T["half"]); T["r1"] = at("eight", after=T["half"])
T["m2"] = at("four", after=T["r1"]); T["r2"] = at("twenty-eight")
T["ans"] = at("answer"); T["check"] = at("so", after=T["ans"]); T["team"] = at("we're")
DUR = WD.dur + 0.2
BGI = gradient([(255, 232, 150), (255, 172, 112), (250, 112, 132), (176, 92, 190)], seed=21)
rnd = random.Random(8); SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), rnd.uniform(40, 100)) for _ in range(70)]
COCOA, COCOA_D, CREAM = (120, 66, 38), (80, 42, 22), (255, 248, 236)
MUG_A, MUG_B = (40, 120, 205), (215, 40, 62)
S = 36  # px per cm
BASE_Y = 1010
MUGS = {"A": dict(x0=130, w=6 * S, h=12 * S, col=MUG_A), "B": dict(x0=560, w=8 * S, h=8 * S, col=MUG_B)}

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def mug(im, m, t, fill, glow, ph):
    d = ImageDraw.Draw(im, "RGBA")
    x0, w, h, col = m["x0"], m["w"], m["h"], m["col"]; x1 = x0 + w; y1 = BASE_Y; y0 = y1 - h; e = 26
    d.ellipse([x0 - 10, y1 - 12, x1 + 40, y1 + 34], fill=(90, 30, 60, 80))                       # shadow
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.rounded_rectangle([x0 - 30, y0 - 40, x1 + 90, y1 + 30], radius=60, fill=(255, 240, 120, 190))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im, "RGBA")
    # handle
    hy0, hy1 = y0 + h * 0.22, y0 + h * 0.22 + min(170, h * 0.5)
    d.rounded_rectangle([x1 - 20, hy0, x1 + 62, hy1], radius=40, outline=shade(col, 0.8), width=22)
    # body
    d.rectangle([x0, y0, x1, y1 - e], fill=col)
    d.ellipse([x0, y1 - 2 * e, x1, y1], fill=col)
    d.rectangle([x0, y0, x0 + 20, y1 - e], fill=shade(col, 0.82)); d.rectangle([x1 - 26, y0, x1, y1 - e], fill=shade(col, 0.75))
    d.rounded_rectangle([x0 + 30, y0 + 30, x0 + 46, y1 - 50], radius=8, fill=(255, 255, 255, 90))  # gloss
    rs = random.Random(ph)
    for _ in range(int(w * h / 5200)):                                                            # snowflake print
        sx, sy = rs.uniform(x0 + 60, x1 - 40), rs.uniform(y0 + 50, y1 - 50); r = rs.uniform(7, 13)
        for a in range(3):
            ang = a * math.pi / 3
            d.line([(sx - r * math.cos(ang), sy - r * math.sin(ang)), (sx + r * math.cos(ang), sy + r * math.sin(ang))], fill=(255, 255, 255, 200), width=3)
    # rim + cocoa surface
    d.ellipse([x0, y0 - e, x1, y0 + e], fill=shade(col, 1.2), outline=shade(col, 0.7), width=4)
    lvl = y0 + (1 - fill) * (h - 2 * e)
    d.ellipse([x0 + 12, y0 - e + 8, x1 - 12, y0 + e - 8], fill=(60, 30, 40))                      # inside shadow
    if fill > 0.02:
        d.ellipse([x0 + 14, lvl - e + 10, x1 - 14, lvl + e - 10], fill=COCOA, outline=COCOA_D, width=3)
        if fill > 0.97:
            for k in range(3 if w < 300 else 4):                                                   # marshmallows
                mx = x0 + 50 + k * (w - 100) / max(1, (2 if w < 300 else 3)); my = lvl - 4 + 6 * math.sin(t * 2 + k)
                d.rounded_rectangle([mx - 22, my - 14, mx + 22, my + 14], radius=8, fill=CREAM, outline=(220, 200, 190), width=2)
    # steam
    if fill > 0.97:
        for k in range(3):
            sx = x0 + w * (0.3 + 0.2 * k); pts = []
            for j in range(9):
                yy = y0 - 40 - j * 14; xx = sx + 16 * math.sin(j * 0.5 - t * 3 + k * 2)
                pts.append((xx, yy))
            d.line(pts, fill=(255, 255, 255, 150), width=7, joint="curve")

def arrow_h(d, xa, xb, y, label, col):
    d.line([(xa, y), (xb, y)], fill=INK, width=5)
    for x, s in ((xa, 1), (xb, -1)): d.polygon([(x, y), (x + 18 * s, y - 11), (x + 18 * s, y + 11)], fill=INK)
    f = font("Bold", 44); tw = d.textlength(label, font=f); cx = (xa + xb) / 2
    d.rounded_rectangle([cx - tw / 2 - 16, y - 62, cx + tw / 2 + 16, y - 10], radius=16, fill=WHITE); d.text((cx - tw / 2, y - 60), label, font=f, fill=col)

def arrow_v(d, x, ya, yb, label, col, left=True):
    d.line([(x, ya), (x, yb)], fill=INK, width=5)
    for y, s in ((ya, 1), (yb, -1)): d.polygon([(x, y), (x - 11, y + 18 * s), (x + 11, y + 18 * s)], fill=INK)
    f = font("Bold", 44); tw = d.textlength(label, font=f); cy = (ya + yb) / 2
    bx = x - tw - 46 if left else x + 14
    d.rounded_rectangle([bx, cy - 30, bx + tw + 32, cy + 30], radius=16, fill=WHITE); d.text((bx + 16, cy - 27), label, font=f, fill=col)

def fill_of(key, t):
    """cocoa level: full at start; empties at 'base', refills while multiplying (m1 -> r1 for A, m2 -> r2 for B)."""
    if t < T["base"] - 0.1: return 1.0
    a, b = (T["m1"], T["r1"]) if key == "A" else (T["m2"], T["r2"])
    if t < a - 0.1: return max(0.0, 1 - (t - T["base"] + 0.1) / 0.5)
    return min(1.0, (t - a + 0.1) / max(0.3, b - a + 0.3))

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r, v) in SNOW:
        yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 170))
    ans = t >= T["ans"] - 0.1
    for k, ph in (("A", 3), ("B", 7)):
        bob = 5 * math.sin(t * 4 + (0 if k == "A" else 1.6)) if t < T["most"] else 0
        m = dict(MUGS[k]); m["x0"] = m["x0"]
        glow = (k == "B" and ans and t < T["team"]) or (k == "A" and T["m1"] - 0.1 <= t < T["m2"] - 0.1) or (k == "B" and T["m2"] - 0.1 <= t < T["ans"] - 0.1)
        sub = Image.new("RGBA", im.size, (0, 0, 0, 0)); mug(sub, m, t, fill_of(k, t), glow, ph)
        im.alpha_composite(sub, (0, int(bob)))
    d = ImageDraw.Draw(im, "RGBA")
    for lab, x, txt in (("A", 168, "tall"), ("B", 598, "wide")):
        d.ellipse([x - 34, 1066 - 34, x + 34, 1066 + 34], fill=INK); ctext(d, 1066 - 28, lab, font("Bold", 46), WHITE, x=x)
        d.text((x + 50, 1040), txt, font=font("Bold", 42), fill=INK)
    # measurements
    A, B = MUGS["A"], MUGS["B"]
    if T["tall"] - 0.1 <= t < T["ans"] - 0.1:
        arrow_h(d, A["x0"], A["x0"] + A["w"], BASE_Y - A["h"] - 60, "6 cm", MUG_A)
        if t >= at("twelve") - 0.1: arrow_v(d, A["x0"] - 22, BASE_Y - A["h"], BASE_Y, "12", MUG_A)
    if T["wide"] - 0.1 <= t < T["ans"] - 0.1:
        arrow_h(d, B["x0"], B["x0"] + B["w"], BASE_Y - B["h"] - 60, "8 cm", MUG_B)
        if t >= at("eight", 2) - 0.1: arrow_v(d, B["x0"] + B["w"] + 84, BASE_Y - B["h"], BASE_Y, "8", MUG_B, left=False)
    if T["base"] - 0.1 <= t < T["ans"] - 0.1:                                                    # base circle + half-width
        for m, r, col in ((A, "3", MUG_A), (B, "4", MUG_B)):
            cx = m["x0"] + m["w"] / 2; cy = BASE_Y - 26
            d.ellipse([m["x0"], cy - 26, m["x0"] + m["w"], cy + 26], outline=GOLD, width=6)
            if t >= T["half"] - 0.1:
                d.line([(cx, cy), (m["x0"] + m["w"], cy)], fill=GOLD, width=6)
                f = font("Bold", 40); d.rounded_rectangle([cx + 6, cy - 78, cx + 6 + d.textlength(r, font=f) + 26, cy - 30], radius=14, fill=GOLD)
                d.text((cx + 19, cy - 77), r, font=f, fill=INK)
    # header
    if not ans:
        ctext(d, 252, "Hot cocoa, filled to the top", font("Bold", 44), INK); badge(d, 318, "Which mug holds more?", font("Bold", 66), RED)
    else:
        ctext(d, 252, "Answer: B — the wide mug", font("Bold", 46), INK); badge(d, 318, "≈ 402 ml vs 339 ml", font("Bold", 64), GREEN)
    # lower zone
    if T["A"] - 0.1 <= t < T["most"] - 0.1:
        options(d, t, [("A", "the tall mug", T["A"]), ("B", "the wide mug", T["B"]), ("C", "the same", T["C"])], y0=1120, right=230)
        countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])), cx=935, cy=1210)
    elif T["most"] - 0.1 <= t < T["tall"] - 0.1:
        d.rounded_rectangle([110, 1140, W - 110, 1270], radius=30, fill=WHITE)
        ctext(d, 1168, "Most pick the tall one…", font("Bold", 54), INK)
    elif T["base"] - 0.1 <= t < T["m1"] - 0.1:
        d.rounded_rectangle([110, 1140, W - 110, 1270], radius=30, fill=WHITE)
        ctext(d, 1158, "base = circle", font("Bold", 46), INK); ctext(d, 1208, "half-width counts twice", font("Bold", 40), RED)
    elif T["m1"] - 0.1 <= t < T["ans"] - 0.1:
        d.rounded_rectangle([80, 1120, W - 80, 1200], radius=24, fill=WHITE)
        ctext(d, 1132, "3 × 3 × 12 = " + ("108" if t >= at("hundred") - 0.1 else "?"), font("Bold", 54), MUG_A)
        if t >= T["m2"] - 0.1:
            d.rounded_rectangle([80, 1215, W - 80, 1295], radius=24, fill=WHITE)
            ctext(d, 1227, "4 × 4 × 8 = " + ("128" if t >= T["r2"] - 0.1 else "?"), font("Bold", 54), MUG_B)
    elif T["ans"] - 0.1 <= t < T["check"] - 0.1:
        d.rounded_rectangle([110, 1130, W - 110, 1290], radius=30, fill=WHITE)
        ctext(d, 1148, "128 vs 108 (× π)", font("Bold", 52), INK); ctext(d, 1214, "≈ 60 ml more cocoa", font("Bold", 46), GREEN)
    elif T["check"] - 0.1 <= t < T["team"] - 0.1:
        u = ease(min(1, (t - T["check"] + 0.1) / 0.3)); y0 = 1130 + (1 - u) * 40
        d.rounded_rectangle([140, y0, W - 140, y0 + 160], radius=24, fill=(255, 236, 90), outline=INK, width=5)
        ctext(d, y0 + 22, "Check the ml,", font("Bold", 52), INK); ctext(d, y0 + 86, "not the height", font("Bold", 48), RED)
    elif t >= T["team"] - 0.1:
        u = ease(min(1, (t - T["team"] + 0.1) / 0.35)); y0 = 1120 + (1 - u) * 60
        d.rounded_rectangle([130, y0, W - 130, y0 + 185], radius=36, fill=WHITE)
        hx, hy = 235, y0 + 92; hr = 34 * (1 + 0.12 * math.sin(t * 8))
        d.ellipse([hx - hr, hy - hr, hx, hy], fill=RED); d.ellipse([hx, hy - hr, hx + hr, hy], fill=RED)
        d.polygon([(hx - hr, hy - hr / 2 + 2), (hx + hr, hy - hr / 2 + 2), (hx, hy + hr)], fill=RED)
        for k in range(5):                                                                         # sparkles
            a = t * 2 + k * 1.26; sx, sy = hx + 70 * math.cos(a), hy + 60 * math.sin(a); r = 6 + 3 * math.sin(t * 6 + k)
            d.polygon([(sx, sy - r * 2), (sx + r / 2, sy), (sx, sy + r * 2), (sx - r / 2, sy)], fill=GOLD)
        d.text((300, y0 + 30), "Thank you! ❤" if False else "Thank you!", font=font("Bold", 56), fill=INK)
        d.text((300, y0 + 100), "Like + Follow", font=font("Bold", 46), fill=RED)
    caption(d, WD, t, y=1385)
    ctext(d, 1495, "@campusatlaseurope · inside sizes, ideal cylinders", font("Medium", 30), (70, 25, 50))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("r1", 587), ("r2", 659), ("ans", 784), ("team", 880))]
    still = (0.0, 0.7, T["C"] + 0.3, T["most"] + 0.4, T["wide"] + 1.5, T["half"] + 0.5, T["r1"] + 0.3, T["r2"] + 0.4, T["ans"] + 0.6, T["check"] + 0.6, DUR - 0.3)
    render(frame, WD, wd, "tq_cocoa", pings, still, base=220.0, music_vol=0.09, pad_level=0.0, crf=22)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
