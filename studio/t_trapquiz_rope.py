"""TRAP QUIZ: rope around the Earth + 1 m -> gap 1/(2*pi) = 15.9 cm (same for a football or the Sun).
Bright sky gradient, glowing globe, karaoke captions. Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe words)."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

SPEED, LEAD = 1.3, 0.12
wd = sys.argv[1] if len(sys.argv) > 1 else "."
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words:
    w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD
def at(token, nth=1):
    k = 0
    for w in words:
        if w["text"].lower().strip(".,;:?!'") == token.lower():
            k += 1
            if k == nth: return w["start"]
    raise KeyError(token)
T = dict(wrap=at("wrap"), add=at("add"), lift=at("lift"), gap=at("how"), A=at("a", 2), B=at("b"), C=at("c"),
         comment=at("comment"), c3=at("three"), c2=at("two"), c1=at("one", 3), ans=at("answer"), n16=at("16"),
         formula=at("rope's"), lifts=at("lifts"), twist=at("twist"), football=at("football"), sun=at("sun"), end=at("did"))
DUR = words[-1]["end"] + 1.8

INK, RED, GREEN, WHITE = (25, 30, 60), (235, 45, 70), (40, 170, 100), (255, 255, 255)
fT, fB, fO, fC, fS = font("Bold", 86), font("Bold", 56), font("Bold", 50), font("Bold", 58), font("Medium", 32)

def gradient():
    y = np.linspace(0, 1, H)[:, None]
    top, mid, bot = np.array([110, 200, 255]), np.array([190, 170, 255]), np.array([255, 190, 160])
    g = np.where(y < 0.5, top * (1 - 2 * y) + mid * 2 * y, mid * (2 - 2 * y) + bot * (2 * y - 1))
    g = g[:, None, :].repeat(W, 1).reshape(H, W, 3)
    im = Image.fromarray(g.astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(7)
    for _ in range(9):  # soft clouds
        cx, cy, s = rnd.randint(0, W), rnd.randint(480, 1050), rnd.randint(40, 80)
        for k in range(4):
            d.ellipse([cx + k * s * 0.7 - s, cy - s * (0.6 + 0.3 * (k % 2)), cx + k * s * 0.7 + s, cy + s * 0.5], fill=(255, 255, 255, 60))
    return im.filter(ImageFilter.GaussianBlur(2))
BGI = gradient()

EC, ER = (540, 760), 245
def globe():
    D = ER * 2 + 120; im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = D / 2
    for k in range(40, 0, -1):  # glow
        d.ellipse([c - ER - k, c - ER - k, c + ER + k, c + ER + k], fill=(255, 255, 220, int(5 * (1 - k / 40) ** 2 * 8)))
    yy, xx = np.mgrid[0:D, 0:D]; r = np.hypot(xx - c, yy - c) / ER
    shade = np.clip(1.15 - 0.55 * np.hypot(xx - c + ER * 0.35, yy - c + ER * 0.35) / ER, 0.45, 1.15)
    ocean = np.stack([30 * shade, 120 * shade, 230 * shade, (r <= 1) * 255], -1)
    rnd = np.random.default_rng(3); land = np.zeros((D, D))
    for _ in range(14):
        px, py, s = rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), rnd.uniform(0.12, 0.3)
        land += np.exp(-(((xx - c) / ER - px) ** 2 + ((yy - c) / ER - py) ** 2) / s ** 2)
    m = (land > 0.9) & (r <= 1)
    ocean[m, 0], ocean[m, 1], ocean[m, 2] = 60 * shade[m], 190 * shade[m], 90 * shade[m]
    g = Image.fromarray(np.clip(ocean, 0, 255).astype(np.uint8), "RGBA")
    im.alpha_composite(g); return im
GLOBE = globe()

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

def cat(d, x, y, s, col=INK):  # simple walking cat silhouette, feet at y
    d.ellipse([x - 60 * s, y - 55 * s, x + 50 * s, y - 15 * s], fill=col)              # body
    d.ellipse([x + 35 * s, y - 75 * s, x + 80 * s, y - 35 * s], fill=col)              # head
    d.polygon([(x + 40 * s, y - 66 * s), (x + 46 * s, y - 90 * s), (x + 58 * s, y - 72 * s)], fill=col)
    d.polygon([(x + 60 * s, y - 72 * s), (x + 74 * s, y - 90 * s), (x + 78 * s, y - 64 * s)], fill=col)
    for fx in (-45, -25, 15, 35): d.rectangle([x + fx * s, y - 22 * s, x + (fx + 9) * s, y], fill=col)
    d.line([(x - 58 * s, y - 45 * s), (x - 90 * s, y - 80 * s)], fill=col, width=max(3, int(8 * s)))

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im)
    # --- title (frame 0 already has the question) ---
    if t < T["A"]:
        ctext(d, 240, "Rope around the Earth", fB, INK)
        badge(d, 320, "+1 metre. How high?", fT, RED)
    elif t < T["ans"]:
        ctext(d, 240, "+1 m of rope lifts it by…", fB, INK)
        badge(d, 320, "Comment A, B or C!", fT, RED)
    elif t < T["twist"]:
        ctext(d, 240, "Most people say A. It's B!", fB, INK)
        badge(d, 320, "≈ 16 cm gap", fT, GREEN)
    else:
        ctext(d, 240, "Same rule for ANY ball", fB, INK)
        badge(d, 320, "always +16 cm", fT, GREEN)
    # --- globe + rope ---
    if t < T["twist"]:
        spin = int(t * 3) % 8
        im.paste(GLOBE, (EC[0] - GLOBE.width // 2, EC[1] - GLOBE.height // 2 + int(4 * math.sin(t * 1.7))), GLOBE)
        lift = 0.0
        if t >= T["lift"]: lift = 26 * ease(min(1, (t - T["lift"]) / 1.4))
        r = ER + 4 + lift; pulse = 1 + (0.5 * math.sin(t * 8) if T["add"] <= t < T["lift"] + 1.5 else 0)
        d.ellipse([EC[0] - r, EC[1] - r, EC[0] + r, EC[1] + r], outline=RED, width=int(10 * pulse))
        a = t * 0.9  # small bead travelling along the rope
        bx, by = EC[0] + r * math.cos(a), EC[1] + r * math.sin(a); d.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill=(255, 220, 60))
        if t >= T["add"]:
            u = ease(min(1, (t - T["add"]) / 0.4)); f = font("Bold", int(64 * (0.6 + 0.4 * u)))
            tw = d.textlength("+1 m", font=f); d.rounded_rectangle([830 - tw / 2 - 20, 520, 830 + tw / 2 + 20, 520 + f.size + 22], radius=20, fill=(255, 220, 60))
            d.text((830 - tw / 2, 526), "+1 m", font=f, fill=INK)
        if t >= T["gap"] and t < T["ans"]:
            d.rounded_rectangle([60, 540, 250, 610], radius=18, fill=WHITE); ctext(d, 548, "gap = ?", fO, INK, x=155)
    else:  # twist: football, Earth, Sun with the same +16 cm
        items = [("football", 120, (250, 250, 250), T["twist"]), ("Earth", 190, (40, 120, 230), T["twist"] + 0.4), ("Sun", 260, (255, 190, 40), T["sun"] - 0.6)]
        xs = [180, 430, 790]
        for (lab, rr, col, t0), x in zip(items, xs):
            if t < t0: continue
            u = ease(min(1, (t - t0) / 0.5)); rr2 = rr * (0.72 if lab == "Sun" else 0.6) * u; cy = 780
            if lab == "Sun":
                for k in range(30, 0, -3): d.ellipse([x - rr2 - k, cy - rr2 - k, x + rr2 + k, cy + rr2 + k], fill=(255, 210, 90))
            if lab == "Earth" and rr2 > 4:
                g = GLOBE.resize((int(GLOBE.width * rr2 / ER), int(GLOBE.height * rr2 / ER))); im.paste(g, (int(x - g.width / 2), int(cy - g.height / 2)), g)
            else:
                d.ellipse([x - rr2, cy - rr2, x + rr2, cy + rr2], fill=col, outline=INK if lab == "football" else None, width=4)
            if lab == "football":
                for k in range(5):
                    aa = k * 2 * math.pi / 5 - math.pi / 2; px, py = x + rr2 * 0.55 * math.cos(aa), cy + rr2 * 0.55 * math.sin(aa)
                    d.regular_polygon((px, py, rr2 * 0.2), 5, fill=INK)
                d.regular_polygon((x, cy, rr2 * 0.25), 5, fill=INK)
            d.ellipse([x - rr2 - 14, cy - rr2 - 14, x + rr2 + 14, cy + rr2 + 14], outline=RED, width=7)
            ctext(d, cy + rr2 + 30, lab, fO, INK, x=x); ctext(d, 495, "+16 cm", font("Bold", 44), GREEN, x=x)
    # --- lower panel: options / answer zoom / formula ---
    if T["A"] <= t < T["ans"]:
        opts = [("A", "thinner than a hair", T["A"]), ("B", "a cat crawls under", T["B"]), ("C", "you walk under it", T["C"])]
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
    elif T["ans"] <= t < T["formula"]:
        y0 = 1030; d.rounded_rectangle([90, y0, W - 90, y0 + 280], radius=30, fill=WHITE)
        d.text((120, y0 + 14), "ZOOM: the ground", font=font("Bold", 36), fill=(120, 120, 150))
        gy = y0 + 250; d.rectangle([110, gy, W - 110, gy + 14], fill=(60, 190, 90))
        u = ease(min(1, (t - T["ans"]) / 0.8)); ry = gy - 130 * u
        d.line([(110, ry), (W - 110, ry)], fill=RED, width=12)
        d.line([(W - 180, ry + 8), (W - 180, gy)], fill=INK, width=4); d.text((W - 330, (ry + gy) / 2 - 22), "16 cm", font=font("Bold", 40), fill=INK)
        cx = 150 + ((t - T["ans"]) * 160) % 650; cat(d, cx, gy, 1.05)
    elif T["formula"] <= t < T["twist"]:
        y0 = 1030; d.rounded_rectangle([90, y0, W - 90, y0 + 280], radius=30, fill=WHITE)
        ctext(d, y0 + 20, "rope = 2π × radius", fB, INK)
        if t >= T["lifts"]: ctext(d, y0 + 105, "+1 m  →  radius + 1/(2π) m", fO, RED)
        if t >= T["lifts"] + 1.2: ctext(d, y0 + 185, "= 0.159 m ≈ 16 cm", fB, GREEN)
    elif t >= T["end"]:
        y0 = 1080; d.rounded_rectangle([90, y0, W - 90, y0 + 200], radius=30, fill=WHITE)
        ctext(d, y0 + 25, "Did you guess B?", fB, INK); ctext(d, y0 + 110, "Send this to a friend 🎯".replace("🎯", ""), fO, RED)
    caption(d, t)
    ctext(d, 1495, "@campusatlaseurope", fS, (70, 60, 110))
    return im

if __name__ == "__main__":
    out = f"{wd}/trapquiz_rope.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/voice_fast.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    pings = [(T[k], f, 0.25) for k, f in (("add", 660), ("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("ans", 784), ("twist", 660))]
    music = synth(DUR, pings, base=130.81, pad_level=0.035, path=f"{wd}/music.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice_fast.wav", "-i", music, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.8, T["lift"] + 1.5, T["C"] + 0.5, T["c2"] + 0.3, T["ans"] + 1.5, T["lifts"] + 2, T["sun"] + 0.6, T["end"] + 0.5):
        frame(s).save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, {k: round(v, 2) for k, v in T.items()})
