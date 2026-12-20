"""Drop-frame race (test short, black "night glow" style, 20 Dec 2026): from the same height, orange rolls off a table edge
at 1.0 m/s while blue is released from rest at the same instant. Ignoring air resistance both hit the floor together:
vertical motion is independent of horizontal speed. h = 1 m -> t = sqrt(2h/g) = sqrt(2/9.81) = 0.4515 s; orange lands 0.45 m out.
Structure (owner's 20 Dec brief): frame 0 = freeze just before the result (two contrasting balls + "Who lands first?"),
a new beat every 2-3 s (orange glow, blue glow, question, A/B/C chips), then the fall in slow motion with strobe ghosts every
0.05 s real time + glowing dashed lines linking equal heights (the "drop frame" proof), answer C, formula, thank-you card.
Black #000 background, faint perspective grid, floor reflection, bloom on the active element. No music, soft pings only.
Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import glowkit as gk
from studio import ease
from tq import Words, caption, render

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.08, lead=0.1, fix={"A:": "A", "B:": "B", "C:": "C"}); at = WD.at
T = dict(orange=at("orange"), blue=at("blue"), which=at("which"), A=at("a"), B=at("b"), C=at("c"), freeze=at("freeze"),
         look=at("look"), ans=at("c", 2), moving=at("moving"), new=at("new"))
DUR = WD.dur + 0.2
G, HM, V = 9.81, 1.0, 1.0                       # m/s^2, drop height (m), orange horizontal speed (m/s)
TF = math.sqrt(2 * HM / G)                      # real fall time 0.4515 s
FALL = T["ans"] - 0.25 - T["freeze"]            # screen seconds for the fall
SLOW = FALL / TF
PX = 660                                        # px per metre
R = 46
EDGE, TOP = 400, 576                            # table edge x, table top y
Y0, FLOOR = TOP - R, TOP - R + int(HM * PX)     # ball centre start / landing (centre)
FLOOR_LINE = FLOOR + R
XB = 905                                        # blue release x
X_START = 170
ORANGE, BLUE = (255, 140, 40), (70, 170, 255)
f_hook, f_opt, f_card = gk.font(gk.INTER_B, 74), gk.font(gk.INTER_B, 42), gk.font(gk.INTER_B, 50)

def state(t):
    """(orange x, orange y, blue y, real time since release)."""
    if t < T["freeze"]:
        u = t / T["freeze"]; return X_START + (EDGE - X_START) * u, Y0, Y0, None
    tr = min(TF, (t - T["freeze"]) / SLOW)
    return EDGE + V * tr * PX, Y0 + 0.5 * G * tr * tr * PX, Y0 + 0.5 * G * tr * tr * PX, tr

def ball(d, x, y, col, r=R, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    d.ellipse([x - r * 0.62, y - r * 0.7, x - r * 0.05, y - r * 0.2], fill=(255, 255, 255, int(a * 0.55)))

def frame(t):
    img = gk.canvas(); d = ImageDraw.Draw(img)
    gk.perspective_grid(d, horizon=470, floor_y=FLOOR_LINE)
    # table: dark slab with cyan edge, legs
    d.rectangle([60, TOP, EDGE, TOP + 26], fill=(30, 36, 44)); d.line([(60, TOP), (EDGE, TOP)], fill=gk.CYAN, width=3)
    for x in (95, EDGE - 40): d.rectangle([x, TOP + 26, x + 16, FLOOR_LINE], fill=(26, 30, 36))
    # release clamp for blue
    d.line([(XB, 450), (XB, Y0 - R - 14)], fill=(110, 116, 124), width=4)
    open_ = state(t)[3] is not None
    for s in (-1, 1):
        dx = (R + 16) if open_ else (R - 4)
        d.line([(XB, Y0 - R - 14), (XB + s * dx, Y0 - R + 12)], fill=gk.CYAN, width=6)
    gk.floor(d, FLOOR_LINE, tilt=0.0)
    ox, oy, by, tr = state(t)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    gl = gk.glow_layer()
    if tr is not None:                                                      # strobe ghosts + equal-height links
        k = 0
        while k * 0.05 <= tr + 1e-9:
            tk = k * 0.05; gy = Y0 + 0.5 * G * tk * tk * PX; gx = EDGE + V * tk * PX
            if t >= T["look"] - 0.2:
                for x in range(int(gx) + R + 8, XB - R - 8, 26): od.line([(x, gy), (x + 13, gy)], fill=(255, 196, 64, 150), width=3)
            ball(od, gx, gy, ORANGE, a=80); ball(od, XB, gy, BLUE, a=80); k += 1
        img.paste(ov, (0, 0), ov); ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    ball(od, ox, oy, ORANGE); ball(od, XB, by, BLUE)
    img.paste(ov, (0, 0), ov)
    hl_o = T["orange"] - 0.1 <= t < T["blue"] - 0.1 or tr is not None
    hl_b = T["blue"] - 0.1 <= t < T["which"] - 0.1 or tr is not None
    gk.glow_spot(gl, ox, oy, R + (10 if hl_o else 2), ORANGE if hl_o else gk.shade(ORANGE, 0.4))
    gk.glow_spot(gl, XB, by, R + (10 if hl_b else 2), BLUE if hl_b else gk.shade(BLUE, 0.4))
    landed = tr is not None and tr >= TF - 1e-6
    if landed and t < T["ans"] + 0.6:                                     # impact flash
        u = (t - (T["freeze"] + FALL)) / 0.6
        for x, c in ((ox, ORANGE), (XB, BLUE)): gk.glow_spot(gl, x, FLOOR_LINE, int(40 + 80 * u), gk.shade(c, max(0.0, 1 - u)))
    img = gk.add_glow(img, gl, radius=26, strength=1.1)
    gk.reflection(img, FLOOR_LINE, height=220, alpha=0.25)
    d = ImageDraw.Draw(img)
    # top: beat chip + hook
    beats = [(0, "same height", "height"), (T["orange"] - 0.1, "orange rolls off", "orange"), (T["blue"] - 0.1, "blue just drops", "blue"),
             (T["which"] - 0.1, "no air resistance", "no air"), (T["freeze"] - 0.1, f"slow motion ×{SLOW:.0f}", f"×{SLOW:.0f}"),
             (T["look"] - 0.1, "same height, every frame", "every frame"), (T["ans"] - 0.15, "sideways ≠ slower fall", "≠")]
    txt, kw = [b for b in beats if t >= b[0]][-1][1:]
    gk.chip(d, txt, kw, kcol=gk.GOLD, y=280)
    hook = "Who lands first?" if t < T["ans"] - 0.15 else "Together!"
    tw = d.textlength(hook, font=f_hook); d.text(((gk.W - tw) / 2, 350), hook, font=f_hook, fill=gk.WHITE if t < T["ans"] - 0.15 else gk.GOLD)
    d.text((EDGE + 14, TOP + 40), "1 m", font=gk.font(gk.INTER_IT, 34), fill=(120, 126, 134))
    # bottom: options -> formula -> thank-you
    if T["A"] - 0.1 <= t < T["ans"] - 0.15:
        opts = [("A  orange", ORANGE, T["A"]), ("B  blue", BLUE, T["B"]), ("C  together", gk.WHITE, T["C"])]
        x = 75
        for s, c, t0 in opts:
            if t < t0 - 0.1: continue
            w = d.textlength(s, font=f_opt) + 44; u = ease(min(1, (t - t0 + 0.1) / 0.25))
            d.rounded_rectangle([x, 1300 + (1 - u) * 30, x + w, 1362 + (1 - u) * 30], radius=31, outline=c, width=4)
            d.text((x + 22, 1307 + (1 - u) * 30), s, font=f_opt, fill=c); x += w + 22
    elif T["ans"] - 0.15 <= t < T["new"] - 0.1:
        gk.tex_row(img, [(r"$h=\frac{1}{2}gt^2$", gk.WHITE), (r"$\Rightarrow\ t=0.45\,\mathrm{s}$", gk.GOLD)], 1320, size=40)
    elif t >= T["new"] - 0.1:
        u = ease(min(1, (t - T["new"] + 0.1) / 0.35)); y0 = 1270 + (1 - u) * 50
        d.rounded_rectangle([170, y0, gk.W - 170, y0 + 110], radius=55, outline=(255, 72, 64), width=4)
        hx, hy, hr = 245, y0 + 55, 26 * (1 + 0.12 * math.sin(t * 8))
        d.ellipse([hx - hr, hy - hr, hx, hy], fill=(255, 72, 64)); d.ellipse([hx, hy - hr, hx + hr, hy], fill=(255, 72, 64))
        d.polygon([(hx - hr, hy - hr / 2 + 2), (hx + hr, hy - hr / 2 + 2), (hx, hy + hr)], fill=(255, 72, 64))
        d.text((300, y0 + 26), "Thank you!  Subscribe", font=f_card, fill=gk.WHITE)
    caption(d, WD, t, y=1395, ink=(28, 30, 40), size=54)
    gk.handle(d, y=1490)
    return img

if __name__ == "__main__":
    land = T["freeze"] + FALL
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("freeze", 330), ("new", 880))] + [(land, 196, 0.5), (T["ans"], 784, 0.25)]
    still = (0.0, 1.2, T["blue"] + 0.3, T["C"] + 0.4, T["freeze"] + FALL * 0.5, T["look"] + 0.6, land + 0.2, T["moving"] + 0.5, DUR - 0.1)
    render(frame, WD, wd, "df_droprace", pings, still, base=196.0, music_vol=0.09, pad_level=0.0, crf=22)
    print(round(DUR, 2), "slow", round(SLOW, 2), {k: round(v, 2) for k, v in T.items()})
