"""HiddenFinland (prepared + delivered via Drive; NOT scheduled by Claude): the Declaration of Christmas Peace in Turku.
Facts checked 18 Dec 2026: Christmas Eve 12:00, Old Great Square, balcony of the Brinkkala house (since 1886); cathedral bell strikes twelve
before the reading; tradition since the 1300s, almost unbroken; radio since 1935, live TV since 1983; the warning of harsher punishment has
had no legal significance since 1889 (Finnish Heritage Agency living-heritage wiki; University of Turku news).
All visuals drawn in code (no photos, no AI imagery). Workdir: voice.mp3 (ElevenLabs v3) + w.json (Scribe)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, panel, caption, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1] if len(sys.argv) > 1 else "."
WD = Words(f"{wd}/w.json", speed=1.1, fix={"Brinkkälä": "Brinkkala"})
at = WD.at
T = dict(towhat=at("what"), turku=at("turku"), bell=at("bell"), balcony=at("balcony"), scroll=at("scroll"), custom=at("custom"),
         radio=at("radio"), tv=at("tv"), families=at("families"), warns=at("warns"), line=at("line"), where=at("where"))
DUR = WD.dur
NAVY, BRICK, COPPER, YEL = (25, 45, 90), (175, 70, 55), (80, 170, 150), (245, 200, 80)
fT, fB, fO = font("Bold", 80), font("Bold", 52), font("Bold", 44)
rnd = random.Random(4)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6), rnd.uniform(25, 60)) for _ in range(110)]
CROWD = [(rnd.uniform(60, W - 60), rnd.uniform(1000, 1075), rnd.choice([(230, 60, 70), (40, 120, 220), (250, 190, 40), (40, 160, 100), (200, 80, 190), (250, 120, 40)])) for _ in range(70)]
CROWD.sort(key=lambda c: c[1])

def scene():
    im = gradient([(120, 185, 245), (190, 200, 245), (255, 205, 185), (255, 230, 200)], seed=2, dots=0); d = ImageDraw.Draw(im, "RGBA")
    # low winter sun glow
    for r in range(260, 0, -20): d.ellipse([820 - r, 520 - r, 820 + r, 520 + r], fill=(255, 230, 160, 10))
    # cathedral tower (left, behind)
    d.rectangle([90, 520, 250, 1000], fill=BRICK); d.rectangle([90, 520, 250, 540], fill=(150, 55, 45))
    d.polygon([(80, 525), (170, 445), (260, 525)], fill=COPPER); d.line([(170, 445), (170, 440)], fill=(90, 90, 90), width=6)
    d.ellipse([162, 432, 178, 448], fill=GOLD)
    for wy in (700, 820): d.rounded_rectangle([145, wy, 195, wy + 80], radius=25, fill=(110, 40, 35))
    # Brinkkala house: yellow facade
    d.rectangle([270, 600, 1010, 1010], fill=YEL); d.polygon([(250, 605), (640, 470), (1030, 605)], fill=(120, 80, 70))
    d.polygon([(262, 600), (640, 478), (1018, 600)], outline=WHITE, width=10)  # snow on roof
    for row, wy in enumerate((650, 810)):
        for k in range(6):
            wx = 320 + k * 115
            if row == 1 and k in (2, 3): continue
            d.rectangle([wx, wy, wx + 70, wy + 110], fill=WHITE); d.rectangle([wx + 8, wy + 8, wx + 62, wy + 102], fill=(120, 170, 220))
            d.line([(wx + 35, wy + 8), (wx + 35, wy + 102)], fill=WHITE, width=5); d.line([(wx + 8, wy + 55), (wx + 62, wy + 55)], fill=WHITE, width=5)
            d.rectangle([wx - 6, wy - 12, wx + 76, wy - 4], fill=WHITE)
    # door + balcony
    d.rectangle([555, 800, 725, 1010], fill=(250, 235, 200)); d.rounded_rectangle([590, 830, 690, 1010], radius=48, fill=(120, 70, 50))
    d.rectangle([520, 770, 760, 790], fill=WHITE)
    for k in range(11): d.line([(528 + k * 22, 735), (528 + k * 22, 772)], fill=WHITE, width=5)
    d.line([(520, 735), (760, 735)], fill=WHITE, width=7)
    # ground: snowy square
    d.rectangle([0, 1005, W, 1090], fill=(240, 245, 255))
    return im.filter(ImageFilter.GaussianBlur(0.7))
BGI = scene()

def clock(d, t, cx=170, cy=600, r=44):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=(60, 40, 30), width=5)
    u = ease(min(1, max(0, (t - T["turku"]) / 2.2))); mins = 55 + 5 * u          # 11:55 -> 12:00
    ma = math.radians(mins * 6 - 90); ha = math.radians((11 + mins / 60) * 30 - 90)
    d.line([(cx, cy), (cx + 0.8 * r * math.cos(ma), cy + 0.8 * r * math.sin(ma))], fill=INK, width=5)
    d.line([(cx, cy), (cx + 0.55 * r * math.cos(ha), cy + 0.55 * r * math.sin(ha))], fill=INK, width=7)

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    clock(d, t)
    if T["bell"] - 0.3 <= t < T["balcony"] + 1:
        for k in range(3):
            ph = ((t - T["bell"]) * 1.2 + k / 3) % 1; r = 50 + 160 * ph
            d.arc([170 - r, 600 - r, 170 + r, 600 + r], -60, 60, fill=(255, 200, 60, int(255 * (1 - ph))), width=8)
    # reader on the balcony with scroll
    d.ellipse([622, 690, 658, 726], fill=(240, 200, 170)); d.rounded_rectangle([612, 722, 668, 770], radius=14, fill=NAVY)
    if t >= T["scroll"] - 0.2:
        u = ease(min(1, (t - T["scroll"] + 0.2) / 0.8)); d.rectangle([668, 728, 668 + 46 * u, 760], fill=(250, 240, 210)); d.ellipse([660, 722, 676, 766], fill=(220, 190, 140))
    # crowd with lanterns
    for i, (x, y, c) in enumerate(CROWD):
        bob = 3 * math.sin(t * 2 + i)
        d.ellipse([x - 22, y - 30 + bob, x + 22, y + 14 + bob], fill=c); d.ellipse([x - 13, y - 48 + bob, x + 13, y - 22 + bob], fill=(245, 210, 185))
        d.pieslice([x - 15, y - 58 + bob, x + 15, y - 30 + bob], 180, 360, fill=c)
        if i % 6 == 0:
            gl = 0.6 + 0.4 * math.sin(t * 6 + i); d.ellipse([x + 16, y - 40, x + 40, y - 16], fill=(255, 210, 80, int(220 * gl)))
    for x, y, r, v in SNOW:
        yy = (y + t * v) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 170))
    # top text
    if t < T["turku"]:
        ctext(d, 245, "Christmas Eve, 12:00", fB, INK); badge(d, 325, "Why does Finland listen?", fT, RED)
    elif t < T["custom"]:
        ctext(d, 245, "Turku · Old Great Square", fB, INK); badge(d, 325, "Declaration of Christmas Peace", fT, GREEN)
    elif t < T["warns"]:
        ctext(d, 245, "A custom from the 1300s", fB, INK); badge(d, 325, "almost unbroken", fT, NAVY)
    elif t < T["where"]:
        ctext(d, 245, "The old text warns…", fB, INK); badge(d, 325, "break the peace = harsher", fT, RED)
    else:
        ctext(d, 245, "Where will you be", fB, INK); badge(d, 325, "at noon on 24 December?", fT, RED)
    # lower panels
    if T["turku"] <= t < T["scroll"]:
        panel(d, 1110, 1300); ctext(d, 1130, "Turku – Finland's oldest city", fO, INK)
        ctext(d, 1200, "the cathedral bell strikes 12", fO, (180, 70, 50) if t >= T["bell"] else (150, 150, 160))
    elif T["scroll"] <= t < T["custom"]:
        panel(d, 1110, 1300); ctext(d, 1130, "from the Brinkkala balcony", fO, INK); ctext(d, 1200, "a scroll is read aloud", fO, GREEN)
    elif T["custom"] <= t < T["warns"]:
        panel(d, 1100, 1310)
        items = [("1300s", "custom begins", T["custom"]), ("1935", "on the radio", T["radio"]), ("1983", "live on TV", T["tv"])]
        for i, (yr, lab, t0) in enumerate(items):
            if t < t0 - 0.2: continue
            x = 220 + i * 320; d.ellipse([x - 16, 1140, x + 16, 1172], fill=(RED, NAVY, GREEN)[i])
            if i: d.line([(x - 304, 1156), (x - 16, 1156)], fill=(200, 205, 215), width=6)
            ctext(d, 1190, yr, fB, INK, x=x); ctext(d, 1255, lab, font("Medium", 32), (90, 95, 110), x=x)
    elif T["warns"] <= t < T["where"]:
        panel(d, 1110, 1300); ctext(d, 1130, "“punished more harshly”", fO, RED)
        if t >= T["line"] - 0.3: ctext(d, 1200, "no legal force since 1889", fO, GREEN)
    elif t >= T["where"]:
        panel(d, 1110, 1300); ctext(d, 1130, "Tell us in the comments", fO, INK); ctext(d, 1205, "Hyvää joulua! · Merry Christmas!", fO, RED)
    caption(d, WD, t)
    ctext(d, 1495, "@HiddenFinland", font("Medium", 32), (60, 70, 110))
    return im

if __name__ == "__main__":
    pings = [(T["bell"] + k * 0.45, 392, 0.3) for k in range(4)] + [(T[k], 523, 0.2) for k in ("scroll", "radio", "tv", "line", "where")]
    still = (0.0, 0.7, T["bell"] + 0.8, T["scroll"] + 1, T["radio"] + 0.5, T["tv"] + 1, T["line"] + 1, T["where"] + 1)
    render(frame, WD, wd, "hf_christmas_peace", pings, still, base=146.83, crf=22)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
