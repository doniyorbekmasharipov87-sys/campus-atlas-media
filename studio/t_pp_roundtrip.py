"""Physics Puzzle #1 (YouTube, 19 Dec 2026): round trip 60 km out at 30 km/h, back at 60 km/h. Average = 120 km / 3 h = 40 km/h, not 45.
0 s: glossy red car already rolling out of a snowy village + question; 5-8 s: trip clock opens (out 2 h vs back 1 h = real new info);
answer B in the last ~2 s; car returns home so the last frame loops to frame 0. Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.12, lead=0.1, fix={"2 hours": "2 hours.", "1": "1.", "3 hours": "3 hours.", "B": "B:", "40": "40,", "45": "45!"}); at = WD.at
T = dict(A=at("a"), B=at("b"), C=at("c"), watch=at("watch"), going=at("going"), coming=at("coming"),
         tot=at("120"), ans=at("b", 2))
DUR = WD.dur + 0.2
OUT = T["coming"] - 0.1                     # car drives out 0..OUT (slow), back in OUT/2 (twice as fast)
BACK_END = OUT + OUT / 2
XH, XT, RY = 175, 905, 805                  # home x, town x, road y (car wheel line)
ORANGE, BLUE = (250, 140, 30), (40, 130, 240)

def scene_bg():
    im = gradient([(120, 200, 255), (190, 225, 255), (255, 214, 170), (255, 236, 210)], seed=4, dots=0)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([880, 445, 980, 545], fill=(255, 230, 120)); d.ellipse([868, 433, 992, 557], outline=(255, 240, 170, 120), width=10)
    for k, (col, base, amp, ph) in enumerate([((150, 205, 235), 640, 70, 0.4), ((120, 190, 150), 700, 55, 1.7), ((90, 170, 120), 745, 35, 3.1)]):
        pts = [(x, base - amp * (0.5 + 0.5 * math.sin(x / 150 + ph))) for x in range(0, W + 20, 20)]
        d.polygon(pts + [(W, 790), (0, 790)], fill=col)
        for x, y in pts[::3]:
            d.ellipse([x - 26, y - 8, x + 26, y + 8], fill=(255, 255, 255, 150))      # snow on hill tops
    d.rectangle([0, 780, W, 880], fill=(70, 75, 95)); d.rectangle([0, 778, W, 786], fill=(240, 240, 250))
    d.rectangle([0, 872, W, 880], fill=(240, 240, 250))
    for x in range(20, W, 90): d.rounded_rectangle([x, 827, x + 50, 835], radius=4, fill=(255, 220, 80))
    d.rectangle([0, 880, W, 905], fill=(245, 250, 255))
    rnd = random.Random(7)
    for x in (60, 300, 640, 1010):                                          # small decorated fir trees
        h = rnd.randint(110, 150); y = 778
        d.polygon([(x, y - h), (x - 42, y - 8), (x + 42, y - 8)], fill=(30, 130, 80))
        d.polygon([(x, y - h), (x - 16, y - h * 0.55), (x + 16, y - h * 0.55)], fill=(245, 250, 255))
        for _ in range(5):
            bx, by = x + rnd.randint(-28, 28), y - rnd.randint(20, int(h * 0.6))
            d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=rnd.choice([(235, 45, 70), GOLD, (80, 170, 255)]))
    for x, lab, col in ((XH, "HOME  0 km", (235, 45, 70)), (XT, "TOWN  60 km", BLUE)):   # signposts
        d.rectangle([x - 5, 600, x + 5, 778], fill=(90, 70, 60))
        f = font("Bold", 30); tw = d.textlength(lab, font=f)
        d.rounded_rectangle([x - tw / 2 - 16, 552, x + tw / 2 + 16, 600], radius=12, fill=col); d.text((x - tw / 2, 558), lab, font=f, fill=WHITE)
    return im.filter(ImageFilter.GaussianBlur(0.6))

BG = scene_bg()
SNOW = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(420, 900), random.Random(i + 7).uniform(2, 5)) for i in range(70)]

def car(im, cx, t, facing):
    L = Image.new("RGBA", (360, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L, "RGBA")
    bob = 2 * math.sin(t * 18)
    d.ellipse([30, 170, 330, 196], fill=(0, 0, 0, 70))                                    # shadow
    d.rounded_rectangle([20, 85 + bob, 340, 160 + bob], radius=34, fill=(215, 30, 55))     # body
    d.rounded_rectangle([30, 92 + bob, 330, 112 + bob], radius=10, fill=(255, 110, 120))   # highlight
    d.polygon([(95, 88 + bob), (135, 35 + bob), (245, 35 + bob), (290, 88 + bob)], fill=(195, 25, 50))
    d.polygon([(110, 85 + bob), (142, 45 + bob), (185, 45 + bob), (185, 85 + bob)], fill=(170, 225, 255))
    d.polygon([(198, 85 + bob), (198, 45 + bob), (240, 45 + bob), (275, 85 + bob)], fill=(170, 225, 255))
    d.line([(150, 50 + bob), (165, 50 + bob)], fill=WHITE, width=4)
    d.ellipse([318, 102 + bob, 342, 122 + bob], fill=(255, 240, 150))                      # headlight
    d.rectangle([18, 105 + bob, 30, 125 + bob], fill=(255, 80, 40))                        # tail light
    for wx in (90, 270):
        d.ellipse([wx - 34, 126, wx + 34, 194], fill=(30, 30, 40)); d.ellipse([wx - 18, 142, wx + 18, 178], fill=(200, 205, 215))
        a = -t * 14
        for k in range(4):
            aa = a + k * math.pi / 2; d.line([(wx, 160), (wx + 16 * math.cos(aa), 160 + 16 * math.sin(aa))], fill=(90, 90, 100), width=4)
    if facing < 0: L = L.transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(L, (int(cx - 180), RY - 190))

def car_state(t):
    if t < OUT: u = t / OUT; return XH + (XT - XH) * u, +1, 30, 2 * u
    if t < BACK_END: u = (t - OUT) / (OUT / 2); return XT - (XT - XH) * u, -1, 60, 2 + u
    return XH, +1, 0, 3.0

def frame(t):
    im = BG.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for i, (x, y, r) in enumerate(SNOW):
        yy = 420 + (y - 420 + t * 40 * (1 + r / 5)) % 480; xx = x + 12 * math.sin(t + i)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 210))
    cx, face, v, hrs = car_state(t)
    car(im, cx, t, face); d = ImageDraw.Draw(im, "RGBA")
    if v:
        f = font("Bold", 38); s = f"{v} km/h"; tw = d.textlength(s, font=f); bx = min(max(cx, 140), W - 140)
        d.rounded_rectangle([bx - tw / 2 - 18, 470, bx + tw / 2 + 18, 524], radius=16, fill=ORANGE if v == 30 else BLUE)
        d.text((bx - tw / 2, 476), s, font=f, fill=WHITE)
    d.rounded_rectangle([70, 255, 440, 315], radius=18, fill=INK); d.text((92, 262), "Physics Puzzle #1", font=font("Bold", 36), fill=GOLD)
    if t < T["ans"]: ctext(d, 335, "Average speed = 45?", font("Bold", 74), INK)
    else: badge(d, 335, "B: 40 km/h, not 45!", font("Bold", 66), GREEN)
    if t < T["watch"]:
        options(d, t, [("A", "45 km/h", 0.0), ("B", "40 km/h", 0.15), ("C", "50 km/h", 0.3)], y0=1010, right=330)
        for L, k in (("A", "A"), ("B", "B"), ("C", "C")):
            if T[k] <= t < T[k] + 0.6: d.rounded_rectangle([86, 1006 + "ABC".index(L) * 92, W - 326, 1092 + "ABC".index(L) * 92], radius=24, outline=GOLD, width=6)
    elif t >= T["watch"]:
        d.rounded_rectangle([80, 960, W - 80, 1320], radius=30, fill=WHITE)
        ctext(d, 975, "TRIP CLOCK", font("Bold", 40), INK)
        x0, x1, y0 = 130, W - 130, 1050; hw = (x1 - x0) / 3
        d.rounded_rectangle([x0, y0, x1, y0 + 64], radius=20, fill=(230, 232, 240))
        shown = hrs if t < BACK_END else 3.0
        if t >= T["going"] - 0.2 and t < BACK_END: shown = max(shown, 0)
        o = min(shown, 2.0); b = max(0.0, min(shown - 2.0, 1.0))
        if o > 0: d.rounded_rectangle([x0, y0, x0 + hw * o, y0 + 64], radius=20, fill=ORANGE)
        if b > 0: d.rounded_rectangle([x0 + 2 * hw, y0, x0 + 2 * hw + hw * b, y0 + 64], radius=20, fill=BLUE)
        for k in range(4):
            d.line([(x0 + k * hw, y0 + 70), (x0 + k * hw, y0 + 86)], fill=INK, width=4)
            ctext(d, y0 + 90, f"{k} h", font("Bold", 32), INK, x=x0 + k * hw)
        if t >= T["going"] - 0.1: ctext(d, y0 + 4, "out: 2 h", font("Bold", 42), WHITE if o > 1.0 else INK, x=x0 + hw)
        if t >= T["coming"] - 0.1: ctext(d, y0 + 4, "back: 1 h", font("Bold", 38), WHITE if b > 0.6 else INK, x=x0 + 2.5 * hw)
        if t >= T["tot"] - 0.1: ctext(d, 1205, "120 km ÷ 3 h = 40 km/h", font("Bold", 56), GREEN if t >= T["ans"] else INK)
        elif t >= T["going"] - 0.1: ctext(d, 1215, "same 60 km, slower = longer", font("Bold", 44), (120, 90, 60))
    caption(d, WD, t, y=1360)
    if t > DUR - 0.75:
        badge(d, 1440, "Follow for Physics Puzzle #2 →", font("Bold", 40), INK)
    else:
        ctext(d, 1495, "@campusatlaseurope · no stops, same road", font("Medium", 30), (90, 60, 40))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("going", 392), ("ans", 784))]
    still = (0.0, 1.0, T["B"] + 0.5, T["going"] + 0.5, T["coming"] + 0.5, T["tot"] + 0.5, T["ans"] + 0.3, DUR - 0.3)
    render(frame, WD, wd, "pp_roundtrip", pings, still, base=174.6)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
