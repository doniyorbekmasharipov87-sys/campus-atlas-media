"""HiddenFinland (prepared + delivered via Drive; NOT scheduled by Claude): Suomenlinna by HSL ferry.
Facts checked 19 Dec 2026: ferry 19 from the east side of Market Square in front of the Presidential Palace, ~15 min, every day year-round
(winter at least 1/h); zone A, AB single €3.30 / 90 min (hsl.fi Suomenlinna page); outdoor sights free, ~800 residents, open every day,
winter: follow the Blue Route signposts, dress warmly (suomenlinna.fi FAQ); building began 1748, named Sveaborg 1750, Suomenlinna May 1918,
UNESCO 1991 (suomenlinna.fi History). All visuals drawn in code (no photos, no AI imagery). Workdir: voice.mp3 (ElevenLabs v3) + w.json (Scribe)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, panel, caption, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.1); at = WD.at
T = dict(real=at("real"), market=at("market"), fifteen=at("15"), every=at("every"), ticket=at("ticket", 2), free=at("free"),
         live=at("live"), sve=at("sveaborg"), unesco=at("unesco"), blue=at("blue"), would=at("would"))
DUR = WD.dur
NAVY, SEA = (25, 45, 90), (40, 110, 170)
fT, fB, fO = font("Bold", 76), font("Bold", 50), font("Bold", 44)
rnd = random.Random(9)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6), rnd.uniform(25, 60)) for _ in range(100)]
ICE = [(rnd.uniform(0, W), rnd.uniform(930, 1080), rnd.uniform(30, 90)) for _ in range(26)]

def scene():
    im = gradient([(120, 170, 240), (200, 185, 240), (255, 190, 170), (255, 215, 180)], seed=3, dots=0); d = ImageDraw.Draw(im, "RGBA")
    for r in range(240, 0, -20): d.ellipse([540 - r, 640 - r, 540 + r, 640 + r], fill=(255, 225, 160, 10))
    # left shore: Market Square, Presidential Palace (pale), Cathedral dome on the hill
    d.polygon([(0, 905), (0, 700), (380, 700), (420, 905)], fill=(235, 240, 250))
    d.rectangle([30, 560, 120, 700], fill=(245, 245, 240)); d.ellipse([30, 500, 120, 590], fill=(120, 190, 170))
    d.rectangle([68, 470, 82, 505], fill=(220, 200, 120))
    d.rectangle([140, 600, 380, 760], fill=(240, 220, 170)); d.polygon([(130, 605), (260, 560), (390, 605)], fill=(110, 130, 150))
    for k in range(5):
        for row in (630, 690): d.rectangle([160 + k * 44, row, 186 + k * 44, row + 38], fill=(120, 160, 210))
    d.rectangle([0, 860, 420, 905], fill=(200, 205, 215))                         # quay
    # right island: fortress walls + church/lighthouse
    d.polygon([(640, 905), (700, 760), (1080, 740), (1080, 905)], fill=(225, 235, 245))
    d.polygon([(700, 905), (740, 800), (1080, 790), (1080, 905)], fill=(150, 120, 100))       # stone wall
    for k in range(8): d.line([(745 + k * 45, 805), (735 + k * 45, 900)], fill=(120, 95, 80), width=3)
    d.rectangle([880, 610, 940, 790], fill=(235, 230, 220)); d.polygon([(870, 612), (910, 540), (950, 612)], fill=(120, 190, 170))
    d.ellipse([898, 560, 922, 584], fill=(255, 220, 90))
    d.rectangle([980, 700, 1080, 795], fill=(245, 215, 160))
    # sea
    d.rectangle([0, 905, W, 1095], fill=SEA)
    for x, y, r in ICE: d.ellipse([x - r, y - r * 0.18, x + r, y + r * 0.18], fill=(225, 240, 250, 230))
    return im.filter(ImageFilter.GaussianBlur(0.6))
BGI = scene()

def ferry(d, t):
    u = ease(min(1, max(0, (t - 0.0) / max(1.0, T["every"])))) if t < T["would"] - 1.5 else 1 - ease((t - (T["would"] - 1.5)) / 1.4)
    x = 300 + 380 * u; y = 945 + 4 * math.sin(t * 2.5)
    d.polygon([(x - 120, y), (x + 120, y), (x + 95, y + 42), (x - 95, y + 42)], fill=(30, 60, 120))
    d.rectangle([x - 90, y - 50, x + 80, y], fill=WHITE); d.rectangle([x - 60, y - 85, x + 40, y - 50], fill=(250, 250, 250))
    for k in range(5): d.rectangle([x - 80 + k * 32, y - 40, x - 60 + k * 32, y - 18], fill=(120, 170, 220))
    d.rectangle([x - 20, y - 115, x + 5, y - 85], fill=(230, 60, 70))
    ctext(d, y - 82, "19", font("Bold", 28), NAVY, x=x - 10)
    for k in range(4):  # wake
        wx = x - 140 - k * 50 * (1 if u < 1 else -1); d.line([(wx, y + 30), (wx - 30, y + 36)], fill=(230, 245, 255), width=4)

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    ferry(d, t)
    for x, y, r, v in SNOW:
        yy = (y + t * v) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 170))
    if t < T["market"]:
        ctext(d, 245, "Helsinki · Suomenlinna", fB, INK); badge(d, 325, "A sea fortress for €3.30?", fT, RED)
    elif t < T["free"]:
        ctext(d, 245, "Market Square → Suomenlinna", fB, INK); badge(d, 325, "HSL ferry 19 · ~15 min", fT, NAVY)
    elif t < T["sve"]:
        ctext(d, 245, "Walking the fortress", fB, INK); badge(d, 325, "free · ~800 residents", fT, GREEN)
    elif t < T["blue"]:
        ctext(d, 245, "Sveaborg → Suomenlinna", fB, INK); badge(d, 325, "UNESCO World Heritage", fT, (40, 110, 200))
    else:
        ctext(d, 245, "Winter tip", fB, INK); badge(d, 325, "follow the blue signs", fT, (40, 110, 200))
    if T["market"] <= t < T["every"]:
        panel(d, 1110, 1300); ctext(d, 1130, "pier: east side of Market Square", fO, INK); ctext(d, 1200, "in front of the Presidential Palace", font("Bold", 40), (90, 95, 110))
    elif T["every"] <= t < T["free"]:
        panel(d, 1110, 1300); ctext(d, 1130, "every day, all year", fO, INK)
        if t >= T["ticket"] - 0.3: ctext(d, 1200, "AB ticket €3.30 · 90 min", fO, GREEN)
    elif T["free"] <= t < T["sve"]:
        panel(d, 1110, 1300); ctext(d, 1130, "outdoor sights: free entry", fO, GREEN)
        if t >= T["live"] - 0.5: ctext(d, 1200, "building began in 1748", fO, INK)
    elif T["sve"] <= t < T["blue"]:
        panel(d, 1100, 1310)
        items = [("1748", "building", T["sve"] - 1.6), ("1918", "Suomenlinna", T["sve"] + 0.8), ("1991", "UNESCO", T["unesco"])]
        for i, (yr, lab, t0) in enumerate(items):
            if t < t0: continue
            x = 220 + i * 320; d.ellipse([x - 16, 1140, x + 16, 1172], fill=(RED, NAVY, GREEN)[i])
            if i: d.line([(x - 304, 1156), (x - 16, 1156)], fill=(200, 205, 215), width=6)
            ctext(d, 1190, yr, fB, INK, x=x); ctext(d, 1255, lab, font("Medium", 32), (90, 95, 110), x=x)
    elif t >= T["blue"]:
        panel(d, 1110, 1300); ctext(d, 1130, "not all paths are cleared in winter", font("Bold", 38), INK)
        ctext(d, 1200, "Would you take this ferry?" if t >= T["would"] - 0.3 else "dress warmly!", fO, RED)
    caption(d, WD, t)
    ctext(d, 1495, "@HiddenFinland", font("Medium", 32), (60, 70, 110))
    return im

if __name__ == "__main__":
    pings = [(T[k], 523, 0.2) for k in ("market", "every", "free", "sve", "unesco", "blue", "would")]
    still = (0.0, 0.7, T["market"] + 1, T["ticket"] + 1, T["live"] + 1, T["unesco"] + 1, T["would"] + 0.5, DUR - 0.2)
    render(frame, WD, wd, "hf_suomenlinna", pings, still, base=146.83, crf=22)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
