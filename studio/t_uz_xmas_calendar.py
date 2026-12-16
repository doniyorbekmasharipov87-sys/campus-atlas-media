"""Uzbek TikTok festive: Finland Christmas/New Year holiday calendar tiles that light up with the narration.
Workdir: voice.mp3 + w.json (Uzbek STT word times)."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
LEAD = 0.3
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words: w["start"] += LEAD; w["end"] += LEAD
def at(prefix):
    for w in words:
        if w["text"].startswith(prefix): return w["start"]
    raise KeyError(prefix)
T = dict(d24=at("24-"), d25=at("25-"), d26=at("26-"), j1=at("1-yanvar"), j6=at("6-yanvar"), check=at("Bayram"), ask=at("Sizda"))
DUR = words[-1]["end"] + 1.5
rnd = random.Random(9)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 5), rnd.uniform(25, 80)) for _ in range(140)]

def bg():
    y = np.linspace(0, 1, H)[:, None]; top, bot = np.array([10, 60, 70]), np.array([20, 110, 90])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)
    im = Image.fromarray(g); d = ImageDraw.Draw(im)
    # small glowing trees at the bottom corners
    for cx, s in ((120, 1.0), (960, 0.8)):
        for i in range(3):
            y0 = 1560 - i * 70 * s; w = (150 - i * 35) * s
            d.polygon([(cx, y0 - 110 * s), (cx - w, y0), (cx + w, y0)], fill=(30, 140, 70))
    return im.filter(ImageFilter.GaussianBlur(1))
BG = bg()

TILES = [  # key, day, month label, weekday, title, note, colour
    ("d24", "24", "DEKABR", "payshanba", "Rojdestvo arafasi", "rasmiy emas · ko‘p TES’da bayram", (255, 190, 60)),
    ("d25", "25", "DEKABR", "juma", "Rojdestvo kuni", "rasmiy bayram", (230, 60, 70)),
    ("d26", "26", "DEKABR", "shanba", "2-Rojdestvo kuni", "rasmiy bayram", (230, 60, 70)),
    ("j1", "1", "YANVAR", "juma", "Yangi yil", "rasmiy bayram", (80, 170, 255)),
    ("j6", "6", "YANVAR", "chorshanba", "Loppiainen", "rasmiy bayram", (80, 170, 255)),
]

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, sp in SNOW:
        yy = (y + sp * t) % H; xx = x + 10 * math.sin(t + y); d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 220))
    def ct(y, s, f, col):
        tw = d.textlength(s, font=f); d.text(((W - tw) / 2 + 3, y + 3), s, font=f, fill=(0, 0, 0, 160)); d.text(((W - tw) / 2, y), s, font=f, fill=col)
    ct(250, "Finlyandiyada Rojdestvo:", font("Bold", 66), (255, 255, 255))
    ct(330, "qaysi kunlar DAM? 🎄".replace(" 🎄", ""), font("Bold", 84), (255, 215, 60))
    for i, (key, day, mon, wd_, title, note, col) in enumerate(TILES):
        y = 450 + i * 178; on = t >= T[key] or t < 3.0   # all lit in the hook frame
        k = 1.0 if t < 3.0 else (ease((t - T[key]) / 0.4) if t >= T[key] else 0.0)
        active = (t >= T[key]) and (i == len(TILES) - 1 or t < T[TILES[i + 1][0]]) and t < T["check"]
        box = (255, 255, 255, 235 if on else 70)
        d.rounded_rectangle([70, y, W - 70, y + 158], radius=28, fill=box, outline=(255, 215, 60) if active else None, width=6)
        cc = tuple(int(c * k + 120 * (1 - k)) for c in col)
        d.rounded_rectangle([90, y + 14, 250, y + 144], radius=20, fill=cc)
        tw = d.textlength(day, font=font("Bold", 74)); d.text((170 - tw / 2, y + 14), day, font=font("Bold", 74), fill=(255, 255, 255))
        tw = d.textlength(mon, font=font("Bold", 24)); d.text((170 - tw / 2, y + 104), mon, font=font("Bold", 24), fill=(255, 255, 255))
        ink = (25, 35, 40) if on else (230, 240, 240)
        d.text((280, y + 18), title, font=font("Bold", 50), fill=ink)
        d.text((280, y + 84), f"{wd_} · {note}", font=font("Bold", 29), fill=(tuple(int(c * 0.72) for c in cc) if on else ink))
    if t >= T["check"]:
        u = ease((t - T["check"]) / 0.5)
        d.rounded_rectangle([70, 1350, W - 70, 1470], radius=26, fill=(255, 215, 60, int(240 * u)))
        ct(1372, "Bayramda ishlasangiz: TES’ingizni tekshiring", font("Bold", 40), (30, 30, 30))
        if t >= T["ask"]:
            ct(1420, "Sizda Rojdestvoda ish bormi? 👇".replace(" 👇", ""), font("Bold", 34), (30, 30, 30))
    ct(1500, "@evropa_hayoti_2026", font("Bold", 30), (230, 255, 240))
    return im

if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    bells = [(T[k], f, 0.2) for k, f in (("d24", 784), ("d25", 880), ("d26", 988), ("j1", 1047), ("j6", 1175), ("check", 659))]
    m = synth(DUR, bells, base=146.83, pad_level=0.03, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice.mp3", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/uz_xmas.mp4"], check=True)
    for s in (0.0, T["d24"] + 2, T["d26"] + 1, T["check"] + 2, DUR - 1):
        frame(s).save(f"{wd}/st_{int(s*10):03d}.png")
    print(DUR, T)
