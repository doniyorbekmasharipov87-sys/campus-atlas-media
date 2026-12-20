"""Tautochrone — Physics Puzzle #2 (YouTube, black "night glow" style, 20 Dec 2026).
Three balls start at different heights on ONE cycloid ramp (x = a(θ - sin θ), y = a(1 - cos θ), a = 0.5 m) and all reach the
bottom at the same moment. Arc length from the bottom s = 4a·cos(θ/2) obeys s'' = -(g/4a)·s (simple harmonic), so from ANY start
the time to the bottom is a quarter period: T = π·sqrt(a/g) = π·sqrt(0.5/9.81) = 0.709 s (ideal frictionless slide; rolling
balls also arrive together, only ×sqrt(7/5) slower). Huygens found this (1659) and used cycloidal cheeks on pendulum clocks
(Horologium Oscillatorium, 1673).
Structure: frame 0 = three glowing balls + question; light pulse runs down the rail from the first frame; beat every 2-3 s;
release in slow motion with strobe ghosts every 0.1 s real time + gold dashed links between equal-time ghosts; answer C;
formula; real-life line (pendulum clocks); "Follow for #3" card. Inputs: voice.mp3 + w.json (edge_words.py)."""
import math, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import glowkit as gk
from studio import ease
from tq import Words, caption, render

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.1, lead=0.1); at = WD.at
T = dict(orange=at("orange"), blue=at("blue"), green=at("green"), which=at("which"), A=at("a"), B=at("b"), C=at("c"),
         go=at("go"), look=at("look"), arrive=at("arrive"), ans=at("c", 2), cyc=at("cycloid"), huy=at("huygens"))
DUR = WD.dur
G, A_M = 9.81, 0.5
OMEGA = math.sqrt(G / (4 * A_M))
TB = math.pi / (2 * OMEGA)                       # 0.709 s to the bottom from any start
FALL = T["arrive"] + 0.15 - T["go"]
SLOW = FALL / TB
PX, TH_MAX, TOP, R = 420, 3.75, 620, 30
X0 = (gk.W - A_M * (TH_MAX - math.sin(TH_MAX)) * PX) / 2
BALLS = [("orange", (255, 140, 40), 0.92), ("blue", (70, 170, 255), 0.60), ("green", (110, 215, 110), 0.28)]
f_hook, f_opt, f_card, f_ser = gk.font(gk.INTER_B, 70), gk.font(gk.INTER_B, 40), gk.font(gk.INTER_B, 50), gk.font(gk.INTER_B, 30)
FLOOR_Y = TOP + int(2 * A_M * PX) + 34


def curve(th):
    return X0 + A_M * (th - math.sin(th)) * PX, TOP + A_M * (1 - math.cos(th)) * PX


def ball_xy(th):
    """Ball centre sits on the rail, offset R along the inward normal."""
    x, y = curve(th)
    nx, ny = math.sin(th), -(1 - math.cos(th)); n = math.hypot(nx, ny) or 1.0
    if n < 1e-6: nx, ny, n = 1.0, 0.0, 1.0
    return x + R * nx / n, y + R * ny / n


def theta_at(frac, tr):
    s = frac * math.cos(OMEGA * min(tr, TB))       # s / 4a
    return 2 * math.acos(max(-1.0, min(1.0, s)))


def real_time(t):
    return None if t < T["go"] else min(TB, (t - T["go"]) / SLOW)


def ball(d, x, y, col, a=255):
    d.ellipse([x - R, y - R, x + R, y + R], fill=col + (a,))
    d.ellipse([x - R * 0.62, y - R * 0.7, x - R * 0.05, y - R * 0.2], fill=(255, 255, 255, int(a * 0.55)))


def frame(t):
    img = gk.canvas(); d = ImageDraw.Draw(img)
    gk.perspective_grid(d, horizon=560, floor_y=FLOOR_Y)
    pts = [curve(TH_MAX * k / 240) for k in range(241)]
    d.polygon(pts + [(pts[-1][0], FLOOR_Y), (pts[0][0], FLOOR_Y)], fill=(22, 27, 34))      # ramp body
    gl = gk.glow_layer(); gd = ImageDraw.Draw(gl)
    d.line(pts, fill=gk.CYAN, width=4)
    gd.line(pts, fill=gk.shade(gk.CYAN, 0.35), width=6)
    gk.floor(d, FLOOR_Y, tilt=0.0)
    tr = real_time(t)
    if tr is None:                                                                      # light pulse running down the rail
        u = (t * 0.55) % 1.0; th = 0.2 + (math.pi - 0.2) * u
        px, py = curve(th); gk.glow_spot(gl, px, py, 16, gk.CYAN)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    if tr is not None:                                                                  # strobe ghosts + equal-time links
        k = 0
        while k * 0.1 <= tr + 1e-9:
            gs = [ball_xy(theta_at(fr, k * 0.1)) for _, _, fr in BALLS]
            if t >= T["look"] - 0.2 and k > 0:
                for (x1, y1), (x2, y2) in zip(gs, gs[1:]):
                    n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 22))
                    for j in range(0, n, 2):
                        a0, a1 = j / n, min(1, (j + 1) / n)
                        od.line([(x1 + (x2 - x1) * a0, y1 + (y2 - y1) * a0), (x1 + (x2 - x1) * a1, y1 + (y2 - y1) * a1)], fill=(255, 196, 64, 150), width=3)
            for (_, c, _), (gx, gy) in zip(BALLS, gs): ball(od, gx, gy, c, a=70)
            k += 1
    cur = [ball_xy(theta_at(fr, tr or 0.0)) for _, _, fr in BALLS]
    for (_, c, _), (x, y) in zip(BALLS, cur): ball(od, x, y, c)
    if tr is None:                                                                      # release pins
        for (x, y) in cur: od.line([(x - R - 10, y - R - 6), (x + R + 10, y - R - 6)], fill=(150, 156, 164, 255), width=5)
    img.paste(ov, (0, 0), ov)
    beat_of = {"orange": T["orange"], "blue": T["blue"], "green": T["green"]}
    order = [T["orange"], T["blue"], T["green"], T["which"]]
    for (name, c, _), (x, y) in zip(BALLS, cur):
        t0 = beat_of[name]; t1 = order[order.index(t0) + 1]
        hl = t0 - 0.1 <= t < t1 - 0.1 or tr is not None
        gk.glow_spot(gl, x, y, R + (12 if hl else 3), c if hl else gk.shade(c, 0.45))
    arrived = tr is not None and tr >= TB - 1e-6
    t_land = T["go"] + FALL
    if arrived and t < t_land + 0.7:
        u = (t - t_land) / 0.7; bx, by = ball_xy(math.pi)
        gk.glow_spot(gl, bx, by, int(40 + 110 * u), gk.shade(gk.GOLD, max(0.0, 1 - u)))
    img = gk.add_glow(img, gl, radius=24, strength=1.1)
    gk.reflection(img, FLOOR_Y, height=200, alpha=0.22)
    d = ImageDraw.Draw(img)
    # top: series tag, beat chip, hook
    d.text((70, 252), "PHYSICS PUZZLE #2", font=f_ser, fill=gk.CYAN)
    beats = [(0, "one curved ramp", "curved"), (T["orange"] - 0.1, "orange starts high", "orange"), (T["blue"] - 0.1, "blue in the middle", "blue"),
             (T["green"] - 0.1, "green near the bottom", "green"), (T["which"] - 0.1, "no friction, same ramp", "same ramp"),
             (T["go"] - 0.1, f"slow motion ×{SLOW:.1f}", f"×{SLOW:.1f}"), (T["look"] - 0.1, "same moment, every frame", "same moment"),
             (T["cyc"] - 0.1, "cycloid = tautochrone", "tautochrone"), (T["huy"] - 0.15, "Huygens · pendulum clocks", "pendulum clocks")]
    txt, kw = [b for b in beats if t >= b[0]][-1][1:]
    gk.chip(d, txt, kw, kcol=gk.GOLD, y=300, size=42)
    if t < T["ans"] - 0.15:
        for i, s in enumerate(("Which ball reaches", "the bottom first?")):
            tw = d.textlength(s, font=f_hook); d.text(((gk.W - tw) / 2, 365 + i * 82), s, font=f_hook, fill=gk.WHITE)
    else:
        s = "All together!"; tw = d.textlength(s, font=f_hook); d.text(((gk.W - tw) / 2, 400), s, font=f_hook, fill=gk.GOLD)
    if tr is not None:                                                                  # real-time clock
        s = f"t = {tr:.2f} s"; f = gk.font(gk.INTER_IT, 40); tw = d.textlength(s, font=f)
        d.text(((gk.W - tw) / 2, FLOOR_Y + 36), s, font=f, fill=gk.GOLD if arrived else (200, 206, 214))
    # bottom: options -> formula -> follow card
    end_card = DUR - 0.8
    if T["A"] - 0.1 <= t < T["ans"] - 0.15:
        opts = [("A  orange", BALLS[0][1], T["A"]), ("B  green", BALLS[2][1], T["B"]), ("C  together", gk.WHITE, T["C"])]
        widths = [d.textlength(s, font=f_opt) + 44 for s, _, _ in opts]; x = (gk.W - sum(widths) - 44) / 2
        for (s, c, t0), w in zip(opts, widths):
            if t >= t0 - 0.1:
                u = ease(min(1, (t - t0 + 0.1) / 0.25)); yy = 1225 + (1 - u) * 30
                d.rounded_rectangle([x, yy, x + w, yy + 60], radius=30, outline=c, width=4)
                d.text((x + 22, yy + 6), s, font=f_opt, fill=c)
            x += w + 22
    elif T["ans"] - 0.15 <= t < end_card:
        if t >= T["cyc"] - 0.1:
            gk.tex_row(img, [(r"$T=\pi\sqrt{a/g}$", gk.WHITE), (r"$=0.71\,\mathrm{s}$", gk.GOLD)], 1255, size=40)
        else:
            s = "C  together"; w = d.textlength(s, font=f_opt) + 44; x = (gk.W - w) / 2
            d.rounded_rectangle([x, 1225, x + w, 1285], radius=30, fill=gk.GOLD); d.text((x + 22, 1231), s, font=f_opt, fill=(20, 20, 24))
    elif t >= end_card:
        u = ease(min(1, (t - end_card) / 0.3)); y0 = 1215 + (1 - u) * 40
        s = "Follow for #3  ▶"; w = d.textlength(s, font=f_card) + 80; x = (gk.W - w) / 2
        d.rounded_rectangle([x, y0, x + w, y0 + 100], radius=50, outline=gk.CYAN, width=4)
        d.text((x + 40, y0 + 22), s, font=f_card, fill=gk.WHITE)
    caption(d, WD, t, y=1395, ink=(28, 30, 40), size=54)
    gk.handle(d, y=1490)
    return img


if __name__ == "__main__":
    land = T["go"] + FALL
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("go", 330))] + [(land, 196, 0.5), (T["ans"], 784, 0.25)]
    still = (0.0, 0.3, T["blue"] + 0.3, T["C"] + 0.4, T["go"] + FALL * 0.5, T["look"] + 0.4, land + 0.2, T["cyc"] + 0.6, DUR - 0.3)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        for s in still: frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    else:
        render(frame, WD, wd, "tautochrone", pings, still, base=196.0, music_vol=0.09, pad_level=0.0, crf=22)
    print(round(DUR, 2), "slow", round(SLOW, 2), "TB", round(TB, 3), {k: round(v, 2) for k, v in T.items()})
