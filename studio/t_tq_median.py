"""TRAP QUIZ / Data Trap (Instagram, 19 Dec 2026): five coin stacks 2,3,4,5,6 -> mean 4, median 4. The last stack grows to 66:
mean = 80/5 = 16, median still 4 (sorted middle value). Glossy gold coin stacks on a mint->yellow gradient; the camera zooms out as the
big stack grows (nothing cut off); gold dashed 'average' line moves 4 -> 16; the middle stack is framed. Year-round (non-festive) test."""
import math, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.1, lead=0.1); at = WD.at
T = dict(avg=at("average"), mid=at("middle"), grows=at("grows"), jumps=at("jumps"), what=at("what"), A=at("a"), B=at("b"), C=at("c"),
         median=at("median"), sal=at("salaries"), send=at("send"))
T["c3"] = at("three", after=T["C"]); T.update(c2=at("two", after=T["c3"]), c1=at("one", after=T["c3"]), ans=at("b", after=T["c3"]))
DUR = WD.dur + 0.3
BGI = gradient([(90, 220, 190), (150, 230, 170), (255, 230, 120), (255, 190, 110)], seed=41)
BASE = 1050; XS = [180, 360, 540, 720, 900]; CW = 150

def grow(t): return ease((t - T["grows"]) / 1.6) if t >= T["grows"] else 0.0

def vals(t):
    g = grow(t); return [2, 3, 4, 5, 6 + 60 * g]

def ch(t):  # coin thickness (zoom-out)
    return 60 - 51.4 * grow(t)

def stack(d, x, n, h, t, glow=False):
    full = int(n); frac = n - full
    for k in range(full + (1 if frac > 0.05 else 0)):
        y = BASE - k * h
        d.ellipse([x - CW / 2, y - h * 0.55, x + CW / 2, y + h * 0.55], fill=(190, 130, 20))
        d.rectangle([x - CW / 2, y - h, x + CW / 2, y], fill=(225, 165, 35))
        d.ellipse([x - CW / 2, y - h - h * 0.55, x + CW / 2, y - h + h * 0.55], fill=(255, 210, 70))
        if h > 20: d.ellipse([x - CW / 2 + 18, y - h - h * 0.35, x + CW / 2 - 18, y - h + h * 0.35], outline=(255, 240, 160), width=3)
    top = BASE - n * h
    if glow: d.rounded_rectangle([x - CW / 2 - 14, top - 30, x + CW / 2 + 14, BASE + 30], radius=20, outline=RED, width=8)
    return top

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    v = vals(t); h = ch(t); g = grow(t)
    if t < T["ans"]:
        if t < T["grows"]: ctext(d, 250, "Average 4 · middle 4", font("Bold", 50), INK); badge(d, 320, "Now ONE stack grows…", font("Bold", 64), RED)
        else: ctext(d, 250, "Average jumps to 16", font("Bold", 50), INK); badge(d, 320, "What happens to the middle?", font("Bold", 58), RED)
    else:
        ctext(d, 250, "Answer: B — still 4", font("Bold", 50), INK); badge(d, 320, "Median ignores the giant", font("Bold", 62), GREEN)
    d.rectangle([60, BASE + 20, W - 60, BASE + 40], fill=(120, 80, 30))
    for i, x in enumerate(XS):
        top = stack(d, x, v[i], h, t, glow=(i == 2 and t >= T["mid"]))
        if i == 4 and v[i] > 20: ctext(d, top + 10, str(int(round(v[i]))), font("Bold", 56), INK, x=x - 150)
        else: ctext(d, top - 70, str(int(round(v[i]))), font("Bold", 48), INK, x=x)
    mean = sum(v) / 5
    if t >= T["avg"] - 0.1:
        y = BASE - mean * h
        for x0 in range(70, W - 70, 40): d.line([(x0, y), (x0 + 22, y)], fill=(160, 60, 200), width=6)
        d.rounded_rectangle([70, y - 62, 330, y - 10], radius=16, fill=(160, 60, 200))
        ctext(d, y - 58, f"average {mean:.0f}" if g in (0, 1) else f"average {mean:.1f}", font("Bold", 38), WHITE, x=200)
    if t >= T["mid"]:
        ctext(d, BASE + 50, "middle", font("Bold", 38), RED, x=540)
    if T["A"] <= t < T["ans"]:
        options(d, t, [("A", "sixteen", T["A"]), ("B", "still four", T["B"]), ("C", "sixty-six", T["C"])], y0=1110, right=300)
        countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])), cy=1200)
    elif t >= T["median"]:
        d.rounded_rectangle([90, 1110, W - 90, 1330], radius=30, fill=WHITE)
        ctext(d, 1125, "2 · 3 · [4] · 5 · 66", font("Bold", 56), INK)
        ctext(d, 1210, "mean 80 ÷ 5 = 16 · median 4", font("Bold", 44), GREEN)
        if t >= T["sal"] - 0.2: ctext(d, 1270, "why pay is reported as a median", font("Bold", 34), (90, 90, 110))
    caption(d, WD, t, y=1365)
    ctext(d, 1495, "@campusatlaseurope", font("Medium", 30), (60, 60, 40))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("grows", 523), ("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("ans", 784))]
    still = (0.0, 1.0, T["mid"] + 0.5, T["grows"] + 1.8, T["C"] + 0.3, T["ans"] + 0.4, T["sal"] + 0.5, DUR - 0.2)
    render(frame, WD, wd, "tq_median", pings, still, base=220.0)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
