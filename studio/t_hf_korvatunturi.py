"""v2 17 Dec 08:30 (ChatGPT QA): no height / postcode claims; letters -> Posti's Santa Claus' Main Post Office (my.posti.fi).
HiddenFinland (prepared, delivered via Drive; NOT scheduled by Claude): Korvatunturi, 'Ear Fell', Santa's legendary home.
New template 17 Dec 2026: animated aurora (numpy curtains), illustrated three-peak fell, border line, permit badge, flying letter.
Facts (fi/en Wikipedia 'Korvatunturi', checked 17 Dec 2026): 486 m; three peaks, Finland-Russia border through the middle peak;
restricted border zone, written permission from the Finnish Border Guard; legend spread by Markus Rautio on Yle radio 1927;
postcode 99999 Korvatunturi, mail delivered to Rovaniemi. All visuals are drawn in code (no photos / no AI imagery).
Workdir: voice.mp3 (ElevenLabs v3) + w.json (Scribe). Run: python3 t_hf_korvatunturi.py <workdir>"""
import json, math, random, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
SPEED, LEAD = 1.1, 0.15
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words: w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD
def at(tok, nth=1):
    k = 0
    for w in words:
        if w["text"].lower().strip(".,:;!?") == tok.lower():
            k += 1
            if k == nth: return w["start"]
    raise KeyError(tok)
T = dict(fin=at("finnish"), korva=at("korvatunturi"), m486=at("lapland"), border=at("border"), three=at("three"),
         radio=at("radio"), but=at("but"), border2=at("border", 2), perm=at("permission"), letters=at("letters"),
         n99=at("posti"), roi=at("rovaniemi"), would=at("would"))
DUR = words[-1]["end"] + 1.5

rnd = random.Random(11)
# ---------- static sky ----------
y = np.linspace(0, 1, H)[:, None, None]
top, mid, bot = np.array([10, 14, 48]), np.array([20, 60, 110]), np.array([60, 120, 160])
SKY = np.repeat(np.where(y < 0.55, top * (1 - y / 0.55) + mid * (y / 0.55), mid * (1 - (y - 0.55) / 0.45) + bot * ((y - 0.55) / 0.45)), W, 1).astype(np.float32)
STARS = [(rnd.uniform(0, W), rnd.uniform(0, 1100), rnd.uniform(1, 2.6), rnd.uniform(0, 6.3)) for _ in range(260)]
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 4), rnd.uniform(20, 60)) for _ in range(120)]

# ---------- aurora at quarter resolution ----------
aw, ah = W // 4, H // 4
AX = np.arange(aw)[None, :] * 4.0; AY = np.arange(ah)[:, None] * 4.0
def aurora(t):
    out = np.zeros((ah, aw, 3), np.float32)
    for base, amp, k1, k2, sp, col_lo, col_hi, gain in (
            (560, 70, 0.006, 0.017, 0.5, (60, 255, 150), (120, 90, 255), 1.0),
            (430, 50, 0.009, 0.013, -0.35, (255, 90, 200), (90, 160, 255), 0.6)):
        yc = base + amp * np.sin(AX * k1 + t * sp) + 0.45 * amp * np.sin(AX * k2 - t * sp * 1.7)
        d = AY - yc
        up = np.exp(np.minimum(0, d) / 230.0) * (d <= 0)
        dn = np.exp(-(np.maximum(0, d) / 22.0) ** 2) * (d > 0)
        inten = (up + dn) * (0.65 + 0.35 * np.sin(AX * 0.05 + t * 2.0 + np.sin(AX * 0.011) * 3)) * gain
        mixf = np.clip(-d / 260.0, 0, 1)[..., None]
        col = np.array(col_lo) * (1 - mixf) + np.array(col_hi) * mixf
        out += inten[..., None] * col
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_LINEAR)

# ---------- fell ----------
GROUND = 1330
def ridge(x):
    """height profile: three rounded peaks (west 411, middle 486, east 464 m) on a broad base."""
    pk = [(360, 230, 150), (560, 300, 150), (770, 270, 150)]  # x, height px, width
    h = 120 + 40 * np.sin(x * 0.004)
    for cx, hh, ww in pk: h = np.maximum(h, hh * np.exp(-((x - cx) / ww) ** 2) + 60)
    return GROUND - h
RX = np.arange(0, W + 1, 4); RY = ridge(RX)
TREES = [(rnd.uniform(0, W), rnd.uniform(GROUND - 40, GROUND + 140), rnd.uniform(22, 48)) for _ in range(70)]
TREES.sort(key=lambda r: r[1])

def ct(d, y, s, f, col, x=None, sh=(5, 10, 35)):
    tw = d.textlength(s, font=f); xx = (W - tw) / 2 if x is None else x - tw / 2
    d.text((xx, y), s, font=f, fill=col, stroke_width=max(3, f.size // 14), stroke_fill=sh)

def chunks():
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,:;!?": out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks()

def frame(t):
    img = SKY.copy() + aurora(t)
    img = np.clip(img, 0, 255).astype(np.uint8)
    for x, yy, r, ph in STARS:
        b = int(160 + 95 * math.sin(t * 2 + ph)); cv2.circle(img, (int(x), int(yy)), int(r), (b, b, b), -1, cv2.LINE_AA)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    # fell: snow body + shaded east sides
    poly = [(0, H)] + [(float(x), float(yv)) for x, yv in zip(RX, RY)] + [(W, H)]
    d.polygon(poly, fill=(225, 235, 250))
    d.line([(float(x), float(yv)) for x, yv in zip(RX, RY)], fill=(255, 255, 255), width=4)
    # three-peak glow
    if T["three"] <= t < T["radio"]:
        pulse = 0.5 + 0.5 * math.sin((t - T["three"]) * 6)
        for i, cx in enumerate((360, 560, 770)):
            if t >= T["three"] + i * 0.35:
                yy = ridge(np.array([cx]))[0]; d.ellipse([cx - 34, yy - 34, cx + 34, yy + 34], outline=(255, 220, 80, int(150 + 100 * pulse)), width=6)
        ct(d, 640, "3 peaks = 3 \"ears\"", font("Black", 66), (255, 220, 80))
    # trees + snow ground
    for x, yy, s in TREES:
        if yy < ridge(np.array([x]))[0] + 10: continue
        d.polygon([(x, yy - s * 1.8), (x - s * 0.6, yy), (x + s * 0.6, yy)], fill=(20, 70, 60))
        d.polygon([(x, yy - s * 1.8), (x - s * 0.25, yy - s * 1.1), (x + s * 0.25, yy - s * 1.1)], fill=(245, 250, 255))
    for x, yy, r, sp in SNOW:
        d.ellipse([x - r, (yy + sp * t) % H - r, x + r, (yy + sp * t) % H + r], fill=(255, 255, 255, 200))
    # border line through middle peak
    if t >= T["border"]:
        a = ease((t - T["border"]) / 0.6); top_y = ridge(np.array([560]))[0] - 120
        yy = top_y
        while yy < top_y + (GROUND + 120 - top_y) * a:
            d.line([560, yy, 560, yy + 22], fill=(255, 70, 80), width=6); yy += 36
        ct(d, 1120, "FINLAND", font("Black", 46), (40, 90, 200), x=250, sh=(255, 255, 255))
        ct(d, 1120, "RUSSIA", font("Black", 46), (200, 50, 60), x=850, sh=(255, 255, 255))
    # height marker
    if T["m486"] <= t < T["three"]:
        pk = ridge(np.array([560]))[0]
        d.line([140, pk, 520, pk], fill=(255, 255, 255, 200), width=3)
        ct(d, pk - 70, "LAPLAND", font("Black", 60), (120, 255, 190), x=250)
    # titles
    if t < T["korva"]:
        ct(d, 255, "WHERE DOES SANTA", font("Black", 86), (255, 255, 255))
        ct(d, 355, "REALLY LIVE?", font("Black", 104), (255, 220, 80))
    elif t < T["radio"]:
        ct(d, 260, "KORVATUNTURI", font("Black", 100), (255, 220, 80))
        ct(d, 375, "\"Ear Fell\", Lapland", font("Bold", 58), (255, 255, 255))
    elif t < T["but"]:
        ct(d, 260, "Santa's home", font("Black", 92), (255, 220, 80))
        ct(d, 370, "a tale made famous on radio", font("Bold", 52), (255, 255, 255))
        # radio card
        s = ease((t - T["radio"]) / 0.4)
        d.rounded_rectangle([340, 560, 740, 800], radius=30, fill=(150, 75, 40, int(240 * s)))
        d.ellipse([380, 600, 540, 760], fill=(60, 30, 20, int(255 * s)))
        for k in range(5): d.line([570, 610 + k * 30, 710, 610 + k * 30], fill=(255, 210, 140, int(255 * s)), width=6)
        ct(d, 812, "1927", font("Black", 72), (255, 220, 80))
    elif t < T["letters"]:
        ct(d, 260, "You can't just walk up", font("Black", 78), (255, 220, 80))
        if t >= T["perm"] - 0.6:
            s = ease((t - T["perm"] + 0.6) / 0.4)
            d.rounded_rectangle([110, 540, 970, 760], radius=34, fill=(255, 255, 255, int(235 * s)))
            d.rounded_rectangle([150, 600, 250, 700], radius=14, fill=(255, 70, 80)); d.arc([168, 555, 232, 625], 180, 360, fill=(255, 70, 80), width=14)
            d.text((285, 580), "Border zone:", font=font("Black", 56), fill=(20, 30, 70))
            d.text((285, 655), "permission from the", font=font("Bold", 40), fill=(20, 30, 70))
            d.text((285, 700), "Finnish Border Guard", font=font("Bold", 40), fill=(20, 30, 70))
    else:
        ct(d, 260, "Letters to Santa?", font("Black", 86), (255, 220, 80))
        # envelope flying from fell to Rovaniemi sign
        u = ease((t - T["n99"]) / 3.0) if t >= T["n99"] else 0
        ex, ey = 560 - 280 * u, 860 - 300 * math.sin(math.pi * u) - 40 * u
        d.rectangle([ex - 120, ey - 75, ex + 120, ey + 75], fill=(255, 250, 240)); d.line([ex - 120, ey - 75, ex, ey + 5, ex + 120, ey - 75], fill=(200, 60, 60), width=5)
        d.text((ex - 100, ey + 15), "SANTA", font=font("Black", 46), fill=(200, 50, 60))
        if t >= T["roi"] - 0.3:
            d.rounded_rectangle([90, 1000, 520, 1090], radius=18, fill=(40, 160, 90)); ct(d, 1012, "→ Rovaniemi", font("Black", 56), (255, 255, 255), x=305, sh=(10, 60, 30))
    if t >= T["would"]:
        d.rounded_rectangle([140, 450, 940, 545], radius=30, fill=(255, 220, 80, 245)); ct(d, 462, "Would you make the trip?", font("Black", 56), (20, 30, 70), sh=(255, 220, 80))
    # karaoke caption
    for ch in CH:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            fC = font("Bold", 54); txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            if tw > 940: fC = font("Bold", int(54 * 940 / tw)); tw = d.textlength(txt, font=fC)
            x = (W - tw) / 2; yy = 1385
            d.rounded_rectangle([x - 26, yy - 12, x + tw + 26, yy + fC.size + 20], radius=24, fill=(8, 14, 40, 225))
            for w in ch:
                d.text((x, yy), w["text"], font=fC, fill=(120, 255, 190) if w["start"] <= t <= w["end"] + 0.1 else (255, 255, 255))
                x += d.textlength(w["text"] + " ", font=fC)
            break
    ct(d, 1470, "Hidden Finland", font("Bold", 30), (230, 240, 255))
    return np.array(im)

if __name__ == "__main__":
    out = f"{wd}/hf_korvatunturi.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/vf.wav"], check=True)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): pr.stdin.write(frame(k / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    pings = [(T[k], f, 0.18) for k, f in (("korva", 523), ("m486", 659), ("border", 440), ("three", 784), ("radio", 587), ("perm", 392), ("n99", 880), ("would", 1047))]
    m = synth(DUR, pings, chord_at=T["would"], base=110.0, pad_level=0.04, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/vf.wav", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", out], check=True)
    for s in (0.0, T["korva"] + 1, T["m486"] + 1, T["three"] + 1, T["radio"] + 1, T["perm"] + 0.5, T["n99"] + 2, T["would"] + 0.5):
        Image.fromarray(frame(s)).save(f"{wd}/st_{int(s*10):03d}.png")
    print(DUR, T)
