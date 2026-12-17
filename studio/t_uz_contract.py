"""Uzbek TikTok: 'Imzodan oldin 3 joy' — an employment contract whose three key sections light up with the narration,
karaoke captions, sources at the end. Workdir: voice.mp3 + w.json (Scribe word times). Output: uz_contract.mp4"""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
LEAD = 0.3
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words: w["start"] += LEAD; w["end"] += LEAD
def at(prefix, after=0.0):
    for w in words:
        if w["start"] >= after and w["text"].lower().startswith(prefix.lower()): return w["start"]
    raise KeyError(prefix)
T = dict(s1=at("Birinchi"), s2=at("Ikkinchi"), s3=at("Uchinchi"))
T["ask"] = at("Tushunmagan"); T["copy"] = at("Shartnoma", T["ask"]); T["permit"] = at("Yana", T["copy"]); T["share"] = at("qidirayotgan")
DUR = words[-1]["end"] + 1.6

# caption phrases: split on sentence punctuation, max ~5 words per chunk
chunks, cur = [], []
for w in words:
    cur.append(w)
    if w["text"][-1:] in ".?!,:" or len(cur) >= 5: chunks.append(cur); cur = []
if cur: chunks.append(cur)

rnd = random.Random(4)
DOTS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 5), rnd.uniform(15, 45)) for _ in range(90)]
SEC = [  # key, number, title, sub, colour
    ("s1", "1", "Ish joyi va vazifa", "qayerda · qachondan · muddat · nima ish", (20, 170, 150)),
    ("s2", "2", "Ish soati", "haftasiga necha soat? kafolatlangani?", (255, 150, 40)),
    ("s3", "3", "Maosh va TES", "qancha · qachon to‘lanadi · qaysi TES", (235, 70, 110)),
]

def bg():
    y = np.linspace(0, 1, H)[:, None]; top, bot = np.array([16, 120, 110]), np.array([120, 200, 120])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)
    return Image.fromarray(g)
BG = bg()

def ct(d, y, s, f, col, sh=True):
    tw = d.textlength(s, font=f)
    if sh: d.text(((W - tw) / 2 + 3, y + 3), s, font=f, fill=(0, 40, 35, 150))
    d.text(((W - tw) / 2, y), s, font=f, fill=col)

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, sp in DOTS:
        yy = (y + sp * t) % H; xx = x + 8 * math.sin(0.7 * t + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 120))
    hook = t < 2.6
    ct(d, 252, "IMZODAN OLDIN", font("Black", 92), (255, 255, 255))
    ct(d, 352, "3 JOYNI TEKSHIRING", font("Black", 72), (255, 225, 80))
    # paper with slight tilt-in
    px0, py0, px1, py1 = 90, 460, W - 90, 1195
    d.rounded_rectangle([px0 + 12, py0 + 16, px1 + 12, py1 + 16], radius=26, fill=(0, 50, 40, 90))
    d.rounded_rectangle([px0, py0, px1, py1], radius=26, fill=(255, 253, 246))
    d.text((px0 + 40, py0 + 30), "TYÖSOPIMUS · ISH SHARTNOMASI", font=font("Bold", 30), fill=(60, 70, 80))
    d.line([px0 + 40, py0 + 78, px1 - 40, py0 + 78], fill=(200, 200, 200), width=3)
    for i, (key, num, title, sub, col) in enumerate(SEC):
        y = py0 + 100 + i * 190
        on = hook or t >= T[key]
        k = 1.0 if hook else (ease((t - T[key]) / 0.45) if t >= T[key] else 0.0)
        nxt = T[SEC[i + 1][0]] if i + 1 < len(SEC) else T["ask"]
        active = (not hook) and T[key] <= t < nxt
        if on:  # highlighter swipe
            x_end = px0 + 30 + (px1 - px0 - 60) * k
            d.rounded_rectangle([px0 + 30, y, x_end, y + 172], radius=18, fill=col + (60,))
        if active:
            d.rounded_rectangle([px0 + 24, y - 6, px1 - 24, y + 178], radius=22, outline=col + (255,), width=7)
        cc = col if on else (190, 190, 190)
        d.ellipse([px0 + 50, y + 36, px0 + 150, y + 136], fill=cc)
        tw = d.textlength(num, font=font("Black", 64)); d.text((px0 + 100 - tw / 2, y + 44), num, font=font("Black", 64), fill=(255, 255, 255))
        d.text((px0 + 180, y + 38), title, font=font("Bold", 52), fill=(30, 35, 40) if on else (150, 150, 150))
        if on: d.text((px0 + 180, y + 108), sub, font=font("Bold", 30), fill=tuple(int(c * 0.7) for c in col))
        else:
            for j in range(2): d.rounded_rectangle([px0 + 180, y + 112 + j * 34, px1 - 80 - j * 120, y + 128 + j * 34], radius=8, fill=(225, 225, 225))
    # signature line
    sy = py1 - 55
    d.line([px0 + 40, sy, px0 + 420, sy], fill=(120, 120, 120), width=3)
    d.text((px0 + 40, sy + 12), "imzo", font=font("Bold", 26), fill=(130, 130, 130))
    if t >= T["ask"]:
        u = ease((t - T["ask"]) / 0.4)
        d.rounded_rectangle([px0 + 470, sy - 22, px1 - 40, sy + 48], radius=20, fill=(30, 140, 230, int(235 * u)))
        d.text((px0 + 495, sy - 17), "? avval so‘rang", font=font("Bold", 40), fill=(255, 255, 255, int(255 * u)))
    if t >= T["copy"]:
        u = ease((t - T["copy"]) / 0.4)
        for j in range(2):
            ox = px1 - 150 + j * 26; oy = py0 + 14 + j * 12
            d.rounded_rectangle([ox, oy, ox + 70, oy + 48], radius=6, fill=(255, 255, 255, int(255 * u)), outline=(20, 170, 150, int(255 * u)), width=4)
        d.text((px1 - 330, py0 + 22), "2 nusxa", font=font("Black", 40), fill=(20, 130, 115, int(255 * u)))
    if t >= T["permit"]:
        src = t >= T["share"] - 0.2
        u = ease((t - (T["share"] - 0.2 if src else T["permit"])) / 0.45)
        fillc = (20, 60, 55, int(235 * u)) if src else (255, 215, 60, int(245 * u))
        d.rounded_rectangle([70, 1215, W - 70, 1345], radius=28, fill=fillc)
        if src:
            ct(d, 1230, "Manba:", font("Bold", 34), (200, 255, 240, int(255 * u)), sh=False)
            ct(d, 1275, "infofinland.fi · migri.fi", font("Black", 46), (255, 255, 255, int(255 * u)), sh=False)
        else:
            ct(d, 1228, "Ish taklifi ≠ ishlash ruxsati", font("Black", 54), (40, 30, 10, int(255 * u)), sh=False)
            ct(d, 1296, "ruxsat shartlarini migri.fi da tekshiring", font("Bold", 30), (60, 45, 15, int(255 * u)), sh=False)
    # karaoke caption (y 1350–1490)
    ch = None
    for c in chunks:
        if c[0]["start"] - 0.05 <= t <= c[-1]["end"] + 0.25: ch = c
    if ch:
        f = font("Black", 50); parts = [w["text"] for w in ch]; total = d.textlength(" ".join(parts), font=f)
        if total > W - 140: f = font("Black", 42); total = d.textlength(" ".join(parts), font=f)
        d.rounded_rectangle([(W - total) / 2 - 30, 1365, (W + total) / 2 + 30, 1460], radius=24, fill=(0, 0, 0, 150))
        x = (W - total) / 2
        for w, s in zip(ch, parts):
            col = (255, 225, 80) if w["start"] <= t <= w["end"] + 0.05 else (255, 255, 255)
            d.text((x, 1385), s, font=f, fill=col); x += d.textlength(s + " ", font=f)
    return im

if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    pings = [(T[k], f, 0.18) for k, f in (("s1", 659), ("s2", 784), ("s3", 880), ("ask", 587), ("permit", 523), ("share", 988))]
    m = synth(DUR, pings, base=130.81, pad_level=0.03, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice.mp3", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.25[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/uz_contract.mp4"], check=True)
    for s in (0.0, 1.0, T["s1"] + 2, T["s3"] + 3, T["permit"] + 1.5, DUR - 0.5):
        frame(s).save(f"{wd}/st_{int(s*10):03d}.png")
    print(DUR, T)
