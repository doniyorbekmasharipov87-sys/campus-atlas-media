"""LIVE LAB (YouTube): a skater spins faster without a push. Ideal model: angular momentum L = I*w conserved (no external torque);
arms in -> inertia I halves -> spin rate doubles (1 -> 2 turns/s); spin energy E = L^2/(2I) doubles (muscle work).
Top-down rink with festive lights, real-time rotation from the integrated w(t), live dashboard (I, w, I*w, energy, w graph).
Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe)."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, ease
from tq import Words, gradient, ctext, badge, panel, caption, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1] if len(sys.argv) > 1 else "."
WD = Words(f"{wd}/w.json", speed=1.18)
at = WD.at
T = dict(watch=at("watch"), wide=at("wide"), pulls=at("pulls"), two=at("two"), nobody=at("nobody"), why=at("why"),
         bring=at("bring"), half=at("half"), doubles=at("doubles"), free=at("free"), muscles=at("muscles"), up=at("up"),
         what=at("what"), opens=at("opens"))
DUR = WD.dur
PINK, BLUE, PURPLE, ORANGE = (230, 50, 140), (40, 110, 240), (120, 70, 220), (255, 130, 30)
fT, fB, fO = font("Bold", 84), font("Bold", 54), font("Bold", 46)
CX, CY = 540, 735

def arms(t):  # 1 = wide, 0 = in
    a = 1.0
    if t >= T["pulls"]: a = 1 - ease((t - T["pulls"]) / 1.1)
    if t >= T["opens"]: a = ease((t - T["opens"]) / 1.1)
    return a
def inertia(a): return 0.5 + 0.5 * a
# integrate spin angle: w = L / I with L = 1 turn/s * I0(=1)
ts = np.arange(0, DUR + 1, 1 / (FPS * 4)); wv = np.array([1 / inertia(arms(x)) for x in ts])
ang = np.concatenate([[0], np.cumsum(wv[:-1]) / (FPS * 4)]) * 2 * math.pi
def theta(t): return float(np.interp(t, ts, ang))
def omega(t): return 1 / inertia(arms(t))

def background():
    im = gradient([(255, 150, 120), (255, 200, 150), (255, 225, 190)], seed=3, dots=0)
    d = ImageDraw.Draw(im, "RGBA")
    # ice rink (top view)
    d.rounded_rectangle([40, 440, W - 40, 1030], radius=120, fill=(120, 160, 210))
    ice = Image.new("RGB", (W - 100, 560)); idr = ImageDraw.Draw(ice)
    for y in range(560): idr.line([(0, y), (W, y)], fill=(int(225 + 20 * y / 560), int(240 + 10 * y / 560), 255))
    m = Image.new("L", ice.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ice.width - 1, 559], radius=100, fill=255)
    im.paste(ice, (50, 455), m); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(7)
    for _ in range(26):  # skate scratches
        r = rnd.randint(60, 380); a0 = rnd.uniform(0, 360)
        d.arc([CX - r, CY - r * 0.55, CX + r, CY + r * 0.55], a0, a0 + rnd.uniform(30, 120), fill=(190, 210, 235, 160), width=2)
    for k in range(5): d.arc([CX - 130 - k * 8, CY - 130 - k * 8, CX + 130 + k * 8, CY + 130 + k * 8], 0, 360, fill=(200, 220, 245, 90), width=2)
    return im.filter(ImageFilter.GaussianBlur(0.6))
BGI = background()
LIGHTS = [(60 + i * (W - 120) / 23, 448) for i in range(24)] + [(60 + i * (W - 120) / 23, 1022) for i in range(24)]
LCOL = [(255, 60, 60), (255, 200, 40), (60, 200, 90), (60, 140, 255), (230, 80, 220)]

def skater(d, t):
    th, a = theta(t), arms(t)
    def P(r, phi): return CX + r * math.cos(th + phi), CY + r * math.sin(th + phi)
    # motion ghosts of arms
    for k in range(1, 7):
        thk = theta(t - k * 0.025)
        for s in (1, -1):
            L = 70 + 175 * arms(t - k * 0.025); bend = (1 - arms(t - k * 0.025)) * 1.05
            hx, hy = CX + L * math.cos(thk + s * (math.pi / 2 - bend)), CY + L * math.sin(thk + s * (math.pi / 2 - bend))
            d.ellipse([hx - 16, hy - 16, hx + 16, hy + 16], fill=PINK + (int(120 - k * 17),))
    # skirt (dress) with pleats
    d.ellipse([CX - 92, CY - 92, CX + 92, CY + 92], fill=(200, 30, 120))
    for k in range(12):
        x1, y1 = P(92, k * math.pi / 6); d.line([(CX, CY), (x1, y1)], fill=(240, 90, 170), width=4)
    # red marker on the skirt edge
    mx, my = P(84, 0.0); d.ellipse([mx - 17, my - 17, mx + 17, my + 17], fill=RED, outline=WHITE, width=4)
    # arms
    for s in (1, -1):
        L = 70 + 175 * a; bend = (1 - a) * 1.05
        sx, sy = P(46, s * math.pi / 2); hx, hy = CX + L * math.cos(th + s * (math.pi / 2 - bend)), CY + L * math.sin(th + s * (math.pi / 2 - bend))
        d.line([(sx, sy), (hx, hy)], fill=(250, 205, 175), width=26)
        d.line([(sx, sy), ((sx + hx) / 2, (sy + hy) / 2)], fill=(200, 30, 120), width=30)
        d.ellipse([hx - 18, hy - 18, hx + 18, hy + 18], fill=(250, 205, 175))
    # shoulders + head (bun)
    d.ellipse([CX - 58, CY - 40, CX + 58, CY + 40], fill=(225, 45, 135))
    d.ellipse([CX - 34, CY - 34, CX + 34, CY + 34], fill=(95, 55, 35)); bx, by = P(26, math.pi)
    d.ellipse([bx - 16, by - 16, bx + 16, by + 16], fill=(70, 40, 25)); gx, gy = P(18, math.pi)
    d.ellipse([gx - 7, gy - 7, gx + 7, gy + 7], fill=GOLD)

def dashboard(d, t):
    y0 = 1045; panel(d, y0, 1325)
    a = arms(t); I = inertia(a); w = 1 / I
    d.text((115, y0 + 16), f"spin: {w:.2f} turns/s", font=font("Bold", 46), fill=PINK)
    rows = [("inertia I", I, 1.0, BLUE, f"{I:.2f}"), ("spin rate ω", w, 2.0, PINK, f"{w:.2f}"), ("I × ω", I * w, 2.0, GREEN, f"{I*w:.2f}")]
    if t >= T["free"]: rows.append(("energy ½Iω²", 0.5 * I * w * w / 0.5, 2.0, ORANGE, f"×{I*w*w:.2f}"))
    for i, (lab, v, vmax, col, txt) in enumerate(rows):
        y = y0 + 76 + i * 40
        d.text((115, y), lab, font=font("Bold", 30), fill=INK)
        d.rounded_rectangle([330, y + 4, 330 + 230, y + 32], radius=12, fill=(232, 236, 245))
        d.rounded_rectangle([330, y + 4, 330 + 230 * min(1, v / vmax), y + 32], radius=12, fill=col)
        d.text((572, y), txt, font=font("Bold", 30), fill=col)
    # live graph of spin rate
    gx0, gy0, gw, gh = 690, y0 + 30, 260, 190
    d.rounded_rectangle([gx0 - 10, gy0 - 10, gx0 + gw + 10, gy0 + gh + 10], radius=16, fill=(245, 247, 252))
    for lv in (1, 2):
        yy = gy0 + gh - (lv / 2.2) * gh; d.line([(gx0, yy), (gx0 + gw, yy)], fill=(210, 215, 230), width=2)
        d.text((gx0 + 4, yy - 30), f"{lv}/s", font=font("Medium", 24), fill=(120, 125, 150))
    pts = [(gx0 + gw * x / DUR, gy0 + gh - (omega(x) / 2.2) * gh) for x in np.linspace(0, t, 80)] if t > 0.05 else []
    if len(pts) > 1: d.line(pts, fill=PINK, width=6)
    if pts: d.ellipse([pts[-1][0] - 9, pts[-1][1] - 9, pts[-1][0] + 9, pts[-1][1] + 9], fill=PINK)
    ctext(d, y0 + 250, "ideal model: no friction · arms in = half the inertia", font("Medium", 26), (110, 115, 140))

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    for i, (x, y) in enumerate(LIGHTS):
        on = 0.55 + 0.45 * math.sin(t * 5 + i * 0.9); c = LCOL[i % 5]
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=c + (int(70 * on),)); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=c)
    if t < T["watch"] - 0.3:
        ctext(d, 245, "No push. No help.", fB, INK); badge(d, 325, "Faster spin?", fT, RED)
    elif t < T["pulls"]:
        ctext(d, 245, "Arms wide:", fB, INK); badge(d, 325, "1 turn per second", fT, BLUE)
    elif t < T["why"]:
        ctext(d, 245, "Arms in… nobody pushed!", fB, INK); badge(d, 325, "2 turns per second", fT, PINK)
    elif t < T["free"]:
        ctext(d, 245, "Inertia × spin rate = constant", fB, INK); badge(d, 325, "½ inertia → 2× spin", fT, GREEN)
    elif t < T["what"]:
        ctext(d, 245, "Not free energy:", fB, INK); badge(d, 325, "muscles add the energy", fT, ORANGE)
    else:
        ctext(d, 245, "Now she opens her arms…", fB, INK); badge(d, 325, "What happens? Comment!", fT, RED)
    skater(d, t)
    n = int(theta(t) / (2 * math.pi))
    d.rounded_rectangle([70, 470, 330, 540], radius=22, fill=(255, 255, 255, 230)); d.text((92, 480), f"turns: {n}", font=fO, fill=INK)
    dashboard(d, t)
    caption(d, WD, t, y=1352)
    ctext(d, 1495, "@campusatlaseurope", font("Medium", 32), (120, 60, 40))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.22) for k, f in (("wide", 523), ("pulls", 659), ("two", 784), ("half", 587), ("doubles", 784), ("free", 494), ("opens", 440))]
    still = (0.0, 0.5, T["wide"] + 0.8, T["pulls"] + 0.6, T["two"] + 0.5, T["doubles"] + 0.5, T["up"] + 0.3, T["opens"] + 1.4)
    render(frame, WD, wd, "ll_skater", pings, still, base=196.0)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
