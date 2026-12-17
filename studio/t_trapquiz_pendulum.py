"""TRAP QUIZ (YouTube): double the string -> time x sqrt(2) (0.5 m: 1.42 s, 1.0 m: 2.01 s; T = 2*pi*sqrt(L/g), small swings, no air).
Pendulums swing in REAL time with their true periods. Bright teal->lemon gradient, karaoke captions.
Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe words)."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

SPEED, LEAD = 1.25, 0.12
wd = sys.argv[1] if len(sys.argv) > 1 else "."
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words:
    w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD
def at(token, nth=1):
    k = 0
    for w in words:
        if w["text"].lower().rstrip(".,;:?!") == token.lower():
            k += 1
            if k == nth: return w["start"]
    raise KeyError(token)
T = dict(two=at("two"), A=at("a", 2), B=at("b"), C=at("c"), c3=at("three"), c2=at("two", 2), c1=at("one", 5), ans=at("answer"),
         n142=at("1.42"), n201=at("2.01"), root=at("square"), n141=at("1.41"), want=at("want"), four=at("four"), end=at("did"))
DUR = words[-1]["end"] + 1.8

INK, RED, GREEN, WHITE = (25, 30, 60), (235, 45, 70), (30, 160, 95), (255, 255, 255)
BLUE, ORANGE = (40, 110, 240), (255, 120, 30)
fT, fB, fO, fC, fS = font("Bold", 86), font("Bold", 56), font("Bold", 50), font("Bold", 58), font("Medium", 32)
G = 9.81; PX = 470  # pixels per metre
PEN = [dict(L=0.5, x=330, col=BLUE, name="0.5 m"), dict(L=1.0, x=750, col=ORANGE, name="1 m")]
for p in PEN: p["T"] = 2 * math.pi * math.sqrt(p["L"] / G)
TOPY, TH0 = 470, math.radians(17)

def gradient():
    y = np.linspace(0, 1, H)[:, None]
    top, mid, bot = np.array([80, 215, 210]), np.array([170, 230, 160]), np.array([255, 235, 120])
    g = np.where(y < 0.5, top * (1 - 2 * y) + mid * 2 * y, mid * (2 - 2 * y) + bot * (2 * y - 1))
    im = Image.fromarray(g[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(5)
    for _ in range(60):  # soft bokeh dots
        x, y0, r = rnd.randint(0, W), rnd.randint(450, 1450), rnd.randint(6, 22)
        d.ellipse([x - r, y0 - r, x + r, y0 + r], fill=(255, 255, 255, 50))
    return im.filter(ImageFilter.GaussianBlur(3))
BGI = gradient()

def ball(r, col):
    D = r * 2 + 40; im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); c = D / 2
    yy, xx = np.mgrid[0:D, 0:D]; rr = np.hypot(xx - c, yy - c)
    sh = np.clip(1.25 - 0.6 * np.hypot(xx - c + r * 0.35, yy - c + r * 0.4) / r, 0.5, 1.3)
    a = np.clip((r - rr) * 2, 0, 1) * 255
    glow = np.clip(1 - (rr - r) / 20, 0, 1) * (rr > r) * 90
    rgb = np.stack([np.clip(np.array(col)[i] * sh, 0, 255) for i in range(3)], -1)
    rgb[rr > r] = col
    return Image.fromarray(np.dstack([rgb, np.maximum(a, glow)]).astype(np.uint8), "RGBA")
BALLS = [ball(46, p["col"]) for p in PEN]

def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)
def badge(d, y, s, f, bg, fg=WHITE):
    tw = d.textlength(s, font=f); d.rounded_rectangle([(W - tw) / 2 - 30, y - 10, (W + tw) / 2 + 30, y + f.size + 22], radius=24, fill=bg)
    ctext(d, y, s, f, fg)

def caption(d, t):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,;?!": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ch in chunks:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            f = fC if tw < 940 else font("Bold", int(58 * 940 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 1350
            d.rounded_rectangle([x - 28, y - 14, x + tw + 28, y + f.size + 22], radius=26, fill=INK)
            for w in ch:
                d.text((x, y), w["text"], font=f, fill=(255, 220, 60) if w["start"] <= t <= w["end"] + 0.1 else WHITE)
                x += d.textlength(w["text"] + " ", font=f)
            return

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    if t < T["A"]:
        ctext(d, 240, "Double the string…", fB, INK); badge(d, 320, "Double the time?", fT, RED)
    elif t < T["ans"]:
        ctext(d, 240, "1 m vs 0.5 m: the long one takes…", font("Bold", 48), INK); badge(d, 320, "Comment A, B or C!", fT, RED)
    elif t < T["want"]:
        ctext(d, 240, "Most people say double. It's B!", fB, INK); badge(d, 320, "only ×1.41 (√2)", fT, GREEN)
    else:
        ctext(d, 240, "Want double the time?", fB, INK); badge(d, 320, "4× the length", fT, GREEN)
    # support bar
    d.rounded_rectangle([170, TOPY - 22, 910, TOPY + 4], radius=12, fill=INK)
    for i, p in enumerate(PEN):
        th = TH0 * math.cos(2 * math.pi * t / p["T"])
        Lp = p["L"] * PX; bx, by = p["x"] + Lp * math.sin(th), TOPY + Lp * math.cos(th)
        for k in range(1, 9):  # motion trail
            tk = t - k * 0.035; thk = TH0 * math.cos(2 * math.pi * tk / p["T"])
            tx, ty = p["x"] + Lp * math.sin(thk), TOPY + Lp * math.cos(thk); r = 30 - k * 2.5
            d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=p["col"] + (int(110 - k * 12),))
        d.line([(p["x"], TOPY), (bx, by)], fill=(60, 60, 80), width=5)
        d.ellipse([p["x"] - 10, TOPY - 10, p["x"] + 10, TOPY + 10], fill=WHITE)
        im.paste(BALLS[i], (int(bx - BALLS[i].width / 2), int(by - BALLS[i].height / 2)), BALLS[i])
        d = ImageDraw.Draw(im, "RGBA")
        n = int(t / p["T"])
        lab_y = TOPY + Lp + 55 if i == 0 else TOPY + 30
        lx = p["x"] - 150 if i == 0 else p["x"] + 150
        if i == 1: lx = 945
        tag = f"{p['name']}"
        tw = d.textlength(tag, font=fO); d.rounded_rectangle([lx - tw / 2 - 16, lab_y - 6, lx + tw / 2 + 16, lab_y + 62], radius=18, fill=p["col"])
        ctext(d, lab_y, tag, fO, WHITE, x=lx)
        ctext(d, lab_y + 72, f"swings: {n}", font("Bold", 34), INK, x=lx)
    # lower panel
    if T["A"] <= t < T["ans"]:
        opts = [("A", "yes, twice as long", T["A"]), ("B", "about 1.5 times", T["B"]), ("C", "exactly the same", T["C"])]
        for i, (L, txt, t0) in enumerate(opts):
            if t < t0: continue
            y = 1050 + i * 92; d.rounded_rectangle([90, y, W - 270, y + 78], radius=22, fill=WHITE)
            d.ellipse([110, y + 12, 164, y + 66], fill=RED); ctext(d, y + 13, L, fO, WHITE, x=137)
            d.text((190, y + 12), txt, font=fO, fill=INK)
        for n, t0 in ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])):
            if t0 <= t < t0 + 0.95:
                u = (t - t0) / 0.9; cx, cy = 900, 1145
                d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=WHITE)
                d.arc([cx - 70, cy - 70, cx + 70, cy + 70], -90, -90 + 360 * (1 - u), fill=RED, width=14)
                ctext(d, cy - 50, str(n), font("Bold", 90), INK, x=cx)
    elif T["ans"] <= t < T["root"]:
        y0 = 1040; d.rounded_rectangle([90, y0, W - 90, y0 + 270], radius=30, fill=WHITE)
        ctext(d, y0 + 15, "one full swing (there and back)", font("Bold", 40), (110, 110, 140))
        for i, (p, t0, val) in enumerate(((PEN[0], T["n142"], "1.42 s"), (PEN[1], T["n201"], "2.01 s"))):
            if t < t0: continue
            u = ease(min(1, (t - t0) / 0.8)); y = y0 + 80 + i * 90; full = 640 * (1.42 if i == 0 else 2.01) / 2.01
            d.rounded_rectangle([130, y, 130 + full * u, y + 70], radius=22, fill=p["col"])
            d.text((150, y + 8), f"{p['name']}: {val}", font=fO, fill=WHITE)
    elif T["root"] <= t < T["want"]:
        y0 = 1040; d.rounded_rectangle([90, y0, W - 90, y0 + 270], radius=30, fill=WHITE)
        ctext(d, y0 + 20, "time grows with √length", fB, INK)
        if t >= T["n141"] - 1.2: ctext(d, y0 + 110, "2× length → √2 ≈ 1.41× time", fO, RED)
        if t >= T["n141"] + 0.6: ctext(d, y0 + 190, "2.01 ÷ 1.42 = 1.41 ✓".replace("✓", ""), fO, GREEN)
    elif T["want"] <= t < T["end"]:
        y0 = 1040; d.rounded_rectangle([90, y0, W - 90, y0 + 270], radius=30, fill=WHITE)
        ctext(d, y0 + 25, "0.5 m → 1.42 s", fB, BLUE)
        if t >= T["four"]: ctext(d, y0 + 130, "2 m → 2.84 s  (2×)", fB, GREEN)
    elif t >= T["end"]:
        y0 = 1080; d.rounded_rectangle([90, y0, W - 90, y0 + 200], radius=30, fill=WHITE)
        ctext(d, y0 + 25, "Did you guess B?", fB, INK); ctext(d, y0 + 110, "Tell us in the comments", fO, RED)
    caption(d, t)
    ctext(d, 1495, "@campusatlaseurope", fS, (40, 90, 90))
    return im

if __name__ == "__main__":
    out = f"{wd}/trapquiz_pendulum.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/voice_fast.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("ans", 784), ("four", 660))]
    music = synth(DUR, pings, base=146.83, pad_level=0.035, path=f"{wd}/music.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice_fast.wav", "-i", music, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.7, T["B"] + 0.5, T["c2"] + 0.3, T["n201"] + 1, T["n141"] + 1, T["four"] + 1, T["end"] + 0.5):
        frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, {k: round(v, 2) for k, v in T.items()})
