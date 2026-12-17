"""Uzbek TikTok: 'Qorong'ida sizni ko'rishadimi?' — pedestrian reflector (heijastin) in Finland: 50 m vs 300+ m,
Tieliikennelaki 13 §, knee height both sides, phone-flash test. Workdir: voice.mp3 + w.json (Scribe word times).
Sources: liikenneturva.fi (law 13 §, knee height), If / Moottori 2017 (≈50 m vs ≈350 m in low beams), finlex.fi."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
LEAD = 0.25
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words:
    w["start"] += LEAD; w["end"] += LEAD
    w["text"] = w["text"].replace("o'", "o‘").replace("g'", "g‘").replace("O'", "O‘").replace("G'", "G‘")
def at(prefix, after=0.0):
    for w in words:
        if w["start"] >= after and w["text"].lower().startswith(prefix.lower()): return w["start"]
    raise KeyError(prefix)
T = dict(s1=at("Birinchi"))
T["no"] = at("reflektorsiz"); T["yes"] = at("reflektor", T["no"] + 0.5); T["times"] = at("Bu", T["yes"])
T["s2"] = at("Ikkinchi"); T["law"] = at("piyoda", T["s2"]); T["s3"] = at("Uchinchi"); T["knee"] = at("Tizza")
T["sides"] = at("shunda", T["knee"]); T["old"] = at("Eski"); T["dull"] = at("Yaltiramasa"); T["euro"] = at("Reflektor", T["dull"])
T["share"] = at("Finlyandiyada", T["euro"])
DUR = words[-1]["end"] + 1.6

chunks, cur = [], []
for w in words:
    cur.append(w)
    if w["text"][-1:] in ".?!,:" or len(cur) >= 4: chunks.append(cur); cur = []
if cur: chunks.append(cur)

rnd = random.Random(7)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6), rnd.uniform(25, 70)) for _ in range(110)]
PX0, PY0, PX1, PY1 = 90, 460, W - 90, 1195
PW, PH = PX1 - PX0, PY1 - PY0

def bg():
    y = np.linspace(0, 1, H)[:, None]; top, bot = np.array([14, 110, 120]), np.array([110, 196, 120])
    return Image.fromarray((top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8))
BG = bg()

def night():
    y = np.linspace(0, 1, PH)[:, None]; top, bot = np.array([18, 26, 70]), np.array([40, 52, 110])
    im = Image.fromarray((top * (1 - y) + bot * y)[:, None, :].repeat(PW, 1).reshape(PH, PW, 3).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    hz = 300  # horizon
    d.rectangle([0, hz, PW, PH], fill=(28, 34, 58))
    d.polygon([(PW / 2 - 20, hz), (PW / 2 + 20, hz), (PW - 40, PH), (40, PH)], fill=(52, 56, 74))
    for k in range(8):  # centre dashes
        a, b = k / 8, (k + 0.5) / 8
        ya, yb = hz + (PH - hz) * a ** 1.6, hz + (PH - hz) * b ** 1.6
        d.polygon([(PW / 2 - 2 - 8 * a, ya), (PW / 2 + 2 + 8 * a, ya), (PW / 2 + 2 + 8 * b, yb), (PW / 2 - 2 - 8 * b, yb)], fill=(230, 220, 160))
    for x in range(0, PW, 70):  # snowy verge
        d.ellipse([x - 50, hz - 22, x + 60, hz + 26], fill=(225, 235, 250))
    for i in range(9):  # pines
        x = 30 + i * 105 + (20 if i % 2 else 0); s = 0.7 + 0.25 * (i % 3)
        d.polygon([(x, hz - 150 * s), (x - 45 * s, hz), (x + 45 * s, hz)], fill=(14, 60, 60))
    # headlight cones
    cone = Image.new("L", (PW, PH), 0); cd = ImageDraw.Draw(cone)
    cd.polygon([(PW / 2 - 300, PH), (PW / 2 + 300, PH), (PW / 2 + 70, hz + 40), (PW / 2 - 70, hz + 40)], fill=95)
    cone = cone.filter(ImageFilter.GaussianBlur(28))
    im.paste(Image.new("RGB", (PW, PH), (255, 236, 150)), (0, 0), cone)
    return im
NIGHT = night()

def glow_star(d, cx, cy, r, t, col=(255, 140, 30)):
    for k in range(6, 0, -1):
        rr = r * (1 + 0.35 * k) * (1 + 0.05 * math.sin(4 * t))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (18,))
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5 + 0.15 * math.sin(1.5 * t)
        rr = r if i % 2 == 0 else r * 0.48
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 200, 60), outline=(255, 255, 230), width=4)
    d.ellipse([cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22], fill=(255, 255, 220))

def person(d, x, y, s, col, refl=0, t=0.0, both=True):
    """Simple walker; y = feet. refl>0 draws glowing reflectors at knee height."""
    d.ellipse([x - 26 * s, y - 330 * s, x + 26 * s, y - 278 * s], fill=col)
    d.rounded_rectangle([x - 38 * s, y - 272 * s, x + 38 * s, y - 120 * s], radius=int(20 * s), fill=col)
    sw = 0.35 * math.sin(3 * t)
    for sgn in (-1, 1):
        d.line([x + sgn * 14 * s, y - 125 * s, x + sgn * 14 * s + sgn * 22 * s * sw, y], fill=col, width=int(26 * s))
        d.line([x + sgn * 36 * s, y - 260 * s, x + sgn * 52 * s, y - 150 * s], fill=col, width=int(18 * s))
    if refl > 0:
        for sgn in ((-1, 1) if both else (1,)):
            rx = x + sgn * 52 * s + 6 * s * math.sin(2.5 * t + sgn); ry = y - 85 * s
            d.line([x + sgn * 40 * s, y - 150 * s, rx, ry - 20 * s], fill=(230, 230, 230), width=3)
            glow_star(d, rx, ry, 22 * s * refl, t)

def panel(t):
    im = NIGHT.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, sp in SNOW:
        yy = (y + sp * t) % PH; xx = (x + 10 * math.sin(0.6 * t + y)) % PW
        d.ellipse([xx - r * 0.6, yy - r * 0.6, xx + r * 0.6, yy + r * 0.6], fill=(255, 255, 255, 170))
    if t < T["s1"]:  # hook: dark walker vs glowing walker
        person(d, 230, 600, 1.15, (36, 42, 70), t=t)
        person(d, 670, 600, 1.15, (250, 225, 170), refl=1.3, t=t)
        d.rounded_rectangle([110, 618, 350, 700], radius=20, fill=(0, 0, 0, 120)); d.text((150, 628), "50 m", font=font("Black", 56), fill=(180, 190, 215))
        d.rounded_rectangle([520, 618, 820, 700], radius=20, fill=(255, 150, 30)); d.text((550, 628), "300+ m", font=font("Black", 56), fill=(40, 20, 0))
    elif t < T["s2"]:  # distances
        d.rounded_rectangle([30, 40, PW - 30, 600], radius=26, fill=(10, 14, 40, 205))
        d.text((60, 60), "Yaqin chiroqlarda ko‘rinish", font=font("Bold", 40), fill=(220, 230, 255))
        x0, x1 = 90, PW - 70; sc = (x1 - x0) / 350
        d.line([x0, 520, x1, 520], fill=(200, 210, 240), width=4)
        for m in range(0, 351, 50):
            xx = x0 + m * sc; d.line([xx, 508, xx, 532], fill=(200, 210, 240), width=3)
            tw = d.textlength(f"{m}", font=font("Bold", 26)); d.text((xx - tw / 2, 540), f"{m}", font=font("Bold", 26), fill=(200, 210, 240))
        # car at 0
        d.rounded_rectangle([x0 - 60, 470, x0 + 10, 510], radius=12, fill=(240, 80, 90)); d.ellipse([x0 + 2, 478, x0 + 22, 498], fill=(255, 240, 170))
        if t >= T["no"]:
            u = ease((t - T["no"]) / 0.8)
            d.rounded_rectangle([x0, 170, x0 + 50 * sc * u, 250], radius=16, fill=(150, 155, 175))
            person(d, x0 + 50 * sc * u + 30, 330, 0.25, (60, 66, 90), t=t)
            d.text((x0 + 120, 175), "reflektorsiz ≈ 50 m", font=font("Black", 50), fill=(220, 225, 240))
        if t >= T["yes"]:
            u = ease((t - T["yes"]) / 1.2)
            d.rounded_rectangle([x0, 330, x0 + 300 * sc * u, 420], radius=16, fill=(255, 150, 30))
            d.rounded_rectangle([x0 + 300 * sc * u - 6, 330, x0 + 350 * sc * u, 420], radius=16, fill=(255, 150, 30, 110))
            d.text((x0 + 20, 345), "reflektor bilan 300+ m", font=font("Black", 50), fill=(40, 20, 0))
            glow_star(d, x0 + 330 * sc * u, 300, 26, t)
        if t >= T["times"]:
            u = ease((t - T["times"]) / 0.5)
            d.rounded_rectangle([60, 625, PW - 60, 715], radius=24, fill=(255, 220, 70, int(250 * u)))
            s = "≈ 6× uzoqdan → ko‘proq vaqt"; tw = d.textlength(s, font=font("Black", 42))
            d.text(((PW - tw) / 2, 646), s, font=font("Black", 42), fill=(40, 30, 0, int(255 * u)))
    elif t < T["s3"]:  # law card
        u = ease((t - T["s2"]) / 0.5)
        d.rounded_rectangle([60, 90 + 40 * (1 - u), PW - 60, 640 + 40 * (1 - u)], radius=26, fill=(255, 253, 246))
        oy = 40 * (1 - u)
        d.text((110, 130 + oy), "FINLYANDIYA QONUNI", font=font("Bold", 34), fill=(90, 100, 110))
        d.text((110, 180 + oy), "Tieliikennelaki · 13 §", font=font("Black", 60), fill=(20, 110, 100))
        d.line([110, 270 + oy, PW - 110, 270 + oy], fill=(210, 210, 210), width=3)
        if t >= T["law"]:
            k = ease((t - T["law"]) / 1.2)
            d.rounded_rectangle([100, 300 + oy, 100 + (PW - 200) * k, 560 + oy], radius=18, fill=(255, 200, 60, 90))
        lines = ["Piyoda qorong‘ida,", "odatda, reflektor", "ishlatishi kerak."]
        for i, s in enumerate(lines):
            d.text((120, 315 + i * 80 + oy), s, font=font("Black", 60), fill=(30, 35, 40))
        glow_star(d, PW - 150, 660, 50, t)
    elif t < T["old"]:  # knee height, both sides
        person(d, PW / 2, 640, 1.45, (230, 240, 255), refl=1.1 if t >= T["knee"] else 0, t=t)
        if t >= T["knee"]:
            u = ease((t - T["knee"]) / 0.5); ky = 640 - 85 * 1.45
            d.line([60, ky, PW / 2 - 110, ky], fill=(255, 220, 80, int(255 * u)), width=5)
            d.text((60, ky - 130), "tizza", font=font("Black", 52), fill=(255, 220, 80, int(255 * u)))
        if t >= T["sides"]:
            u = ease((t - T["sides"]) / 0.6)
            for sgn in (-1, 1):
                cx = PW / 2 + sgn * 85 * 1.45; cy = 640 - 85 * 1.45
                for k in range(3):
                    rr = 60 + 55 * k * u
                    d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 150 if sgn < 0 else -30, 210 if sgn < 0 else 30, fill=(255, 200, 80, int(220 * u)), width=6)
            d.text((PW / 2 - 230, 60), "har tomondan ko‘rinadi", font=font("Black", 46), fill=(255, 255, 255, int(255 * u)))
    elif t < T["euro"]:  # phone flash test
        d.rounded_rectangle([90, 120, 330, 600], radius=40, fill=(30, 30, 36), outline=(200, 200, 210), width=6)
        d.rounded_rectangle([110, 160, 310, 560], radius=24, fill=(60, 70, 110))
        fl = (math.sin(6 * t) > 0.6)
        d.ellipse([255, 132, 285, 152], fill=(255, 255, 255) if fl else (120, 120, 120))
        if fl:
            d.polygon([(285, 142), (PW - 60, 60), (PW - 60, 620)], fill=(255, 255, 220, 50))
        good = t < T["dull"]
        if good:
            glow_star(d, 640, 330, 110, t)
            d.text((470, 520), "✓ yaltiradi", font=font("Black", 54), fill=(120, 255, 170))
        else:
            pts = [(640 + (110 if i % 2 == 0 else 53) * math.cos(-math.pi / 2 + i * math.pi / 5), 330 + (110 if i % 2 == 0 else 53) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
            d.polygon(pts, fill=(120, 110, 90), outline=(150, 150, 150), width=4)
            d.text((440, 520), "✗ xira → yangi", font=font("Black", 54), fill=(255, 140, 140))
    else:  # price vs life
        glow_star(d, PW / 2, 300, 150, t)
        u = ease((t - T["euro"]) / 0.5)
        d.rounded_rectangle([120, 520, PW - 120, 660], radius=30, fill=(255, 220, 70, int(250 * u)))
        s = "bir necha € = hayot"; tw = d.textlength(s, font=font("Black", 64))
        d.text(((PW - tw) / 2, 552), s, font=font("Black", 64), fill=(40, 30, 0, int(255 * u)))
    return im

PHASES = ["s1", "s2", "s3", "old", "euro"]
def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, sp in SNOW:
        yy = (y + sp * t) % H; xx = x + 8 * math.sin(0.7 * t + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 110))
    def ct(y, s, f, col):
        tw = d.textlength(s, font=f); d.text(((W - tw) / 2 + 3, y + 3), s, font=f, fill=(0, 40, 35, 150)); d.text(((W - tw) / 2, y), s, font=f, fill=col)
    ct(252, "QORONG‘IDA", font("Black", 96), (255, 255, 255))
    ct(356, "SIZNI KO‘RISHADIMI?", font("Black", 70), (255, 225, 80))
    p = panel(t)
    for k in PHASES:  # 0.3 s crossfade at each phase change
        if T[k] <= t < T[k] + 0.3:
            p = Image.blend(panel(T[k] - 0.01), p, (t - T[k]) / 0.3); break
    mask = Image.new("L", (PW, PH), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, PW - 1, PH - 1], radius=28, fill=255)
    d.rounded_rectangle([PX0 + 10, PY0 + 14, PX1 + 10, PY1 + 14], radius=28, fill=(0, 50, 40, 90))
    im.paste(p, (PX0, PY0), mask)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([PX0, PY0, PX1, PY1], radius=28, outline=(255, 255, 255), width=5)
    if t >= T["share"] - 0.2:
        u = ease((t - T["share"] + 0.2) / 0.45)
        d.rounded_rectangle([70, 1215, W - 70, 1345], radius=28, fill=(20, 60, 55, int(235 * u)))
        for y, s, f, c in ((1228, "Manba:", font("Bold", 32), (200, 255, 240)), (1270, "liikenneturva.fi · finlex.fi", font("Black", 46), (255, 255, 255))):
            tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y), s, font=f, fill=c + (int(255 * u),))
    ch = None
    for c in chunks:
        if c[0]["start"] - 0.05 <= t <= c[-1]["end"] + 0.25: ch = c
    if ch:
        f = font("Black", 52); parts = [w["text"] for w in ch]; total = d.textlength(" ".join(parts), font=f)
        if total > W - 160: f = font("Black", 42); total = d.textlength(" ".join(parts), font=f)
        d.rounded_rectangle([(W - total) / 2 - 30, 1365, (W + total) / 2 + 30, 1460], radius=24, fill=(0, 0, 0, 150))
        x = (W - total) / 2
        for w, s in zip(ch, parts):
            col = (255, 225, 80) if w["start"] <= t <= w["end"] + 0.05 else (255, 255, 255)
            d.text((x, 1385), s, font=f, fill=col); x += d.textlength(s + " ", font=f)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        for s in (0.0, 1.0, T["no"] + 1, T["times"] + 1, T["law"] + 1.5, T["sides"] + 1, T["old"] + 1, T["dull"] + 0.8, T["euro"] + 1, DUR - 0.5):
            frame(s).save(f"{wd}/st_{int(s*10):03d}.png")
        print(DUR, T); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    pings = [(T[k], f, 0.18) for k, f in (("s1", 659), ("yes", 880), ("s2", 784), ("s3", 880), ("old", 587), ("euro", 988))]
    m = synth(DUR, pings, base=146.83, pad_level=0.03, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice.mp3", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.25[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/uz_reflector.mp4"], check=True)
    print(DUR, T)
