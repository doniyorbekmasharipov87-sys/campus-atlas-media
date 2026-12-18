"""XMAS TRAP QUIZ (Instagram): how many arms does a snowflake have? A 5 / B 6 / C 8 -> B, six.
Facts: ordinary ice (Ih) has a hexagonal lattice; the crystal grows fastest from its six corners -> six arms 60 deg apart;
the arms look alike because they grow at the same time in the same air; the most elaborate stars (dendrites) grow near -15 C
at high humidity (K. Libbrecht, Caltech snowcrystals.com; NOAA). Procedural glowing snowflake, bright sky->pink gradient.
Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, panel, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1] if len(sys.argv) > 1 else "."
WD = Words(f"{wd}/w.json", speed=1.25, fix={"everyone": "every one"})
at = WD.at
T = dict(most=at("most"), trap=at("trap"))
T.update(A=at("a", after=T["trap"]), B=at("b"), C=at("c"), c3=at("three"))
T.update(c2=at("two", after=T["c3"]), c1=at("one", after=T["c3"]))
T.update(ans=at("it's", after=T["c1"]), hexa=at("hexagon"), corners=at("corners"), sixty=at("60"), secret=at("secret"),
         moment=at("moment"), fanciest=at("fanciest"), fifteen=at("15"), did=at("did"), send=at("send"))
DUR = WD.dur
BLUE, ICE, LILAC = (40, 110, 240), (190, 235, 255), (120, 80, 220)
fT, fB, fO = font("Bold", 84), font("Bold", 54), font("Bold", 48)
BGI = gradient([(70, 175, 255), (150, 170, 255), (215, 165, 245), (255, 195, 200)], seed=11)
SNOW = [(random.Random(i).uniform(0, W), random.Random(i + 50).uniform(0, H), random.Random(i + 9).uniform(3, 8)) for i in range(80)]
CX, CY, R = 540, 745, 265

def flake_layer(grow, rot, side=1.0, hl=None):
    """grow 0..1 arm length; side 0..1 side-branch growth; hl = set of arm indices to tint gold."""
    S = 2 * R + 120; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
    L = R * grow
    def seg(a, x0, y0, l, w, col):
        x1, y1 = x0 + l * math.cos(a), y0 + l * math.sin(a); d.line([(x0, y0), (x1, y1)], fill=col, width=int(w)); return x1, y1
    for k in range(6):
        a = rot + k * math.pi / 3; col = GOLD + (255,) if hl and k in hl else (255, 255, 255, 255)
        seg(a, c, c, L, 16, col)
        for j, (pos, frac) in enumerate(((0.32, 0.36), (0.52, 0.3), (0.7, 0.22), (0.86, 0.12))):
            if grow < pos: continue
            bx, by = c + L * pos * math.cos(a), c + L * pos * math.sin(a)
            lb = R * frac * side * min(1, (grow - pos) / 0.25)
            for s in (-1, 1):
                ex, ey = seg(a + s * math.pi / 3, bx, by, lb, 10 - j * 1.5, col)
                if lb > 30: seg(a, bx + (ex - bx) * 0.5, by + (ey - by) * 0.5, lb * 0.35, 6, col)  # tiny twigs
        tx, ty = c + L * math.cos(a), c + L * math.sin(a)
        d.regular_polygon((tx, ty, 13 * grow + 2), 6, rotation=math.degrees(rot), fill=col)
    hexr = 70 * min(1, grow * 2)
    if hexr > 4:
        d.regular_polygon((c, c, hexr), 6, rotation=math.degrees(rot) + 30, fill=(225, 245, 255, 255), outline=(255, 255, 255, 255))
        d.regular_polygon((c, c, hexr * 0.55), 6, rotation=math.degrees(rot) + 30, outline=(150, 205, 255, 255), width=5)
    glow = im.filter(ImageFilter.GaussianBlur(16)); tint = Image.new("RGBA", im.size, (120, 220, 255, 0)); tint.putalpha(glow.getchannel("A"))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(tint); out.alpha_composite(tint); out.alpha_composite(im)
    return out

def mini_hex_lattice(d, x0, y0, t):
    for r in range(2):
        for q in range(12):
            cx = x0 + q * 62 + (31 if r % 2 else 0); cy = y0 + r * 54
            d.regular_polygon((cx, cy, 34), 6, rotation=30, outline=BLUE, width=4)
            pulse = 0.5 + 0.5 * math.sin(t * 4 + q + r)
            d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(235, 60, 70))
            for a in (0.9, 2.3):
                hx, hy = cx + 16 * math.cos(a + pulse * 0.2), cy - 16 * math.sin(a + pulse * 0.2)
                d.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=(255, 255, 255), outline=(120, 120, 150))

def crystal_icon(d, x, y, kind, s=1.0):
    if kind == "plate": d.regular_polygon((x, y, 46 * s), 6, rotation=30, fill=ICE, outline=BLUE, width=4)
    elif kind == "needle":
        for dx in (-22, 0, 22): d.rounded_rectangle([x + dx - 7, y - 50 * s, x + dx + 7, y + 50 * s], radius=6, fill=ICE, outline=BLUE, width=3)
    else:
        for k in range(6):
            a = k * math.pi / 3; d.line([(x, y), (x + 52 * s * math.cos(a), y + 52 * s * math.sin(a))], fill=BLUE, width=7)
            for p in (0.5,):
                bx, by = x + 52 * s * p * math.cos(a), y + 52 * s * p * math.sin(a)
                for sg in (-1, 1): d.line([(bx, by), (bx + 18 * s * math.cos(a + sg * 1.05), by + 18 * s * math.sin(a + sg * 1.05))], fill=BLUE, width=5)

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r in SNOW:
        yy = (y + t * 45 * r / 5) % H; xx = x + 14 * math.sin(t + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 150))
    # top text
    if t < T["most"]:
        ctext(d, 245, "Every snowflake is different…", fB, INK); badge(d, 325, "Same number of arms?", fT, RED)
    elif t < T["A"]:
        ctext(d, 245, "Most people guess 8…", fB, INK); badge(d, 325, "It's a trap!", fT, RED)
    elif t < T["ans"]:
        ctext(d, 245, "How many arms?", fB, INK); badge(d, 325, "Comment A, B or C!", fT, RED)
    elif t < T["secret"]:
        ctext(d, 245, "Answer: B", fB, INK); badge(d, 325, "SIX arms, 60° apart", fT, GREEN)
    elif t < T["fanciest"]:
        ctext(d, 245, "Why do the arms match?", fB, INK); badge(d, 325, "Same moment, same air", fT, BLUE)
    elif t < T["did"]:
        ctext(d, 245, "The fanciest stars grow at", fB, INK); badge(d, 325, "−15 °C + humid air", fT, LILAC)
    else:
        ctext(d, 245, "Did you guess B?", fB, INK); badge(d, 325, "Send it to a snow lover", fT, RED)
    # flake
    rot = 0.25 * t; grow, side, hl = 1.0, 1.0, None
    if T["secret"] <= t < T["fanciest"]:
        u = (t - T["secret"] - 0.6) / 3.2; grow = 0.15 + 0.85 * ease(max(0, min(1, u))); side = grow
    if T["ans"] <= t < T["secret"]:
        hl = set(range(min(6, int((t - T["ans"]) / 0.25) + 1)))
    wob = (0.88 if T["ans"] <= t < T["secret"] else 1.0) * (1 + 0.03 * math.sin(t * 3))
    cy = CY + 8 if T["ans"] <= t < T["secret"] else CY
    fl = flake_layer(grow, rot, side, hl)
    if wob != 1: fl = fl.resize((int(fl.width * wob), int(fl.height * wob)), Image.BILINEAR)
    im.paste(fl, (int(CX - fl.width / 2), int(cy - fl.height / 2)), fl); d = ImageDraw.Draw(im, "RGBA")
    if T["ans"] <= t < T["secret"]:
        for k in range(6):
            if k in (hl or ()):
                a = rot + k * math.pi / 3; x, y = CX + (R * 0.88 + 34) * math.cos(a), cy + (R * 0.88 + 34) * math.sin(a)
                d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=GREEN); ctext(d, y - 24, str(k + 1), fO, WHITE, x=x)
    if T["sixty"] - 0.3 <= t < T["secret"]:
        a0 = math.degrees(rot); d.arc([CX - 150, cy - 150, CX + 150, cy + 150], a0, a0 + 60, fill=RED, width=10)
        am = rot + math.pi / 6; ctext(d, cy + 185 * math.sin(am) - 28, "60°", fO, RED, x=CX + 185 * math.cos(am))
    # lower panels
    if T["A"] <= t < T["ans"]:
        options(d, t, [("A", "5 arms", T["A"]), ("B", "6 arms", T["B"]), ("C", "8 arms", T["C"])])
        countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])))
    elif T["hexa"] - 0.3 <= t < T["secret"]:
        panel(d, 1050, 1320); ctext(d, 1062, "water molecules in ice → hexagons", font("Bold", 40), INK)
        mini_hex_lattice(d, 166, 1142, t)
        if t >= T["corners"]: ctext(d, 1270, "fastest growth at the 6 corners", font("Bold", 34), RED)
    elif T["moment"] - 0.4 <= t < T["fanciest"]:
        panel(d, 1080, 1310); ctext(d, 1100, "all 6 arms grow together", fB, INK)
        ctext(d, 1180, "falling through the same air", fO, BLUE); ctext(d, 1245, "→ they copy each other", fO, GREEN)
    elif T["fanciest"] <= t < T["did"]:
        panel(d, 1040, 1320)
        for i, (x, kind, lab, t0) in enumerate(((230, "plate", "−2 °C", T["fanciest"]), (540, "needle", "−5 °C", T["fanciest"] + 0.5),
                                                 (850, "star", "−15 °C", T["fifteen"]))):
            if t < t0: continue
            crystal_icon(d, x, 1130, kind, 1.0 + (0.15 if kind == "star" else 0))
            ctext(d, 1195, lab, fO, LILAC if kind == "star" else INK, x=x)
            ctext(d, 1252, {"plate": "plates", "needle": "needles", "star": "stars"}[kind], font("Medium", 34), (90, 90, 120), x=x)
    elif t >= T["did"]:
        panel(d, 1090, 1290); ctext(d, 1110, "Most say 8 → it's 6", fB, INK); ctext(d, 1195, "Comment your letter!", fO, RED)
    caption(d, WD, t)
    ctext(d, 1495, "@campusatlaseurope", font("Medium", 32), (60, 50, 110))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("ans", 784), ("sixty", 660), ("fifteen", 700))]
    still = (0.0, 0.7, T["B"] + 0.5, T["c2"] + 0.3, T["ans"] + 1.6, T["corners"] + 0.8, T["sixty"] + 0.5, T["moment"] + 1, T["fifteen"] + 1, T["did"] + 0.6)
    render(frame, WD, wd, "tq_snowflake", pings, still, base=174.61)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
