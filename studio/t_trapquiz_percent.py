"""TRAP QUIZ: $100 gift, -20 % then +20 %: back to $100? (new template 17 Dec 2026: 10x10 coin grid + price tag + A/B/C + countdown)
Maths: 100 x 0.8 = 80; 80 x 1.2 = 96; to return to 100 you need 100/80 - 1 = 25 %.
Workdir: voice.mp3 (ElevenLabs v3) + w.json (Scribe word timestamps). Run: python3 t_trapquiz_percent.py <workdir>"""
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
T = dict(up=at("up"), isq=at("is"), A=at("a", 2), B=at("b"), C=at("c"), three=at("three"), one=at("one"),
         cut=at("cut"), n80=at("80"), raise_=at("raise"), n16=at("16"), n96=at("96"), n25=at("25%"), did=at("did"))
DUR = words[-1]["end"] + 1.4

rnd = random.Random(7)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 5), rnd.uniform(25, 70)) for _ in range(90)]
def gradient():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([30, 190, 200]), np.array([255, 205, 80])
    return np.repeat(top * (1 - y) + bot * y, W, 1).astype(np.uint8)
BG = gradient()

GX, GY, CS = 540 - 5 * 50, 830, 50   # grid origin, cell size
def coin_state(i, t):
    """returns (colour, alpha, dy) for coin i (0..99, row-major, top-left first)."""
    gold, red, green = (255, 200, 40), (240, 70, 70), (60, 210, 110)
    if t < T["cut"]: return gold, 1, 0
    if i >= 80:  # removed by the cut
        u = (t - T["cut"]) / 1.2
        if u < 1: return red, 1 - u, -int(u * 220)
        # later: green refill 80..95, empty 96..99
        if t >= T["n16"] and i < 96:
            v = ease((t - T["n16"] - (i - 80) * 0.05) / 0.3)
            return green, v, int((1 - v) * -40)
        return None, 0, 0
    return gold, 1, 0

def ct(d, y, s, f, col, x=None, sh=(20, 30, 50)):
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

def price(t):
    if t < T["cut"] + 0.6: return 100
    if t < T["n16"]: return 80
    if t < T["n16"] + 0.8: return int(80 + 16 * ease((t - T["n16"]) / 0.8))
    return 96

def frame(t):
    img = BG.copy()
    for x, y, r, sp in SNOW:
        cv2.circle(img, (int(x + 12 * math.sin(t * 0.8 + y)), int((y + sp * t) % H)), int(r), (255, 255, 255), -1, cv2.LINE_AA)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([-300, 1570, W + 300, 2400], fill=(250, 250, 255))
    for k, (x0, c1) in enumerate(((120, (60, 140, 255)), (300, (240, 70, 80)), (760, (40, 180, 90)), (900, (150, 80, 220)))):
        hh = 90 + 25 * (k % 2); d.rectangle([x0, 1650 - hh, x0 + 110, 1650], fill=c1)
        d.rectangle([x0 + 46, 1650 - hh, x0 + 64, 1650], fill=(255, 220, 70)); d.rectangle([x0, 1650 - hh * 0.55 - 9, x0 + 110, 1650 - hh * 0.55 + 9], fill=(255, 220, 70))
    # title
    if t < T["cut"]:
        ct(d, 245, "−20%, then +20%", font("Black", 80), (255, 255, 255))
        ct(d, 345, "BACK TO $100?", font("Black", 96), (255, 235, 80))
    elif t < T["n25"]:
        ct(d, 250, "20% of WHAT?", font("Black", 96), (255, 235, 80))
        ct(d, 360, "the raise uses the new price", font("Bold", 50), (255, 255, 255))
    else:
        ct(d, 250, "Need +25% to get back", font("Black", 78), (255, 235, 80))
        ct(d, 350, "$20 is 25% of $80", font("Bold", 56), (255, 255, 255))
    # gift box with swinging price tag (left), stickers (right)
    bob = 6 * math.sin(t * 3)
    gx, gy = 140, 535 + bob
    d.rounded_rectangle([gx, gy + 40, gx + 230, gy + 230], radius=14, fill=(230, 50, 70))
    d.rounded_rectangle([gx - 12, gy, gx + 242, gy + 60], radius=12, fill=(245, 70, 90))
    d.rectangle([gx + 100, gy, gx + 130, gy + 230], fill=(255, 220, 70)); d.rectangle([gx - 12, gy + 120, gx + 242, gy + 148], fill=(255, 220, 70))
    d.ellipse([gx + 60, gy - 50, gx + 118, gy + 6], outline=(255, 220, 70), width=12); d.ellipse([gx + 112, gy - 50, gx + 170, gy + 6], outline=(255, 220, 70), width=12)
    # tag
    tx, ty = 470, 540 + bob * 0.5
    d.line([gx + 230, gy + 80, tx, ty + 70], fill=(255, 255, 255), width=4)
    d.polygon([(tx, ty + 70), (tx + 40, ty), (tx + 330, ty), (tx + 330, ty + 140), (tx + 40, ty + 140)], fill=(255, 255, 255))
    d.ellipse([tx + 28, ty + 60, tx + 48, ty + 80], fill=(30, 190, 200))
    p = price(t); col = (30, 30, 50) if p == 100 else (220, 50, 60)
    ct(d, ty + 22, f"${p}", font("Black", 92), col, x=tx + 190, sh=(255, 255, 255))
    # stickers
    if True:
        d.rounded_rectangle([690, 700, 840, 770], radius=20, fill=(240, 60, 70)); ct(d, 706, "−20%", font("Black", 48), (255, 255, 255), x=765, sh=(160, 20, 30))
    if True:
        d.rounded_rectangle([860, 700, 1010, 770], radius=20, fill=(40, 180, 90)); ct(d, 706, "+20%", font("Black", 48), (255, 255, 255), x=935, sh=(20, 100, 50))
    # coin grid panel
    d.rounded_rectangle([GX - 30, GY - 30, GX + 10 * CS + 30, GY + 10 * CS + 30], radius=30, fill=(20, 30, 60, 170))
    for i in range(100):
        r, c = divmod(i, 10); x, y = GX + c * CS + CS / 2, GY + r * CS + CS / 2
        colr, a, dy = coin_state(i, t)
        d.ellipse([x - 22, y - 22, x + 22, y + 22], outline=(255, 255, 255, 60), width=2)
        if colr and a > 0:
            dd = tuple(int(v * 0.75) for v in colr)
            d.ellipse([x - 22, y - 22 + dy, x + 22, y + 22 + dy], fill=dd + (int(255 * a),))
            d.ellipse([x - 18, y - 20 + dy, x + 18, y + 16 + dy], fill=colr + (int(255 * a),))
        if t >= T["n96"] and i >= 96:
            pulse = int(120 + 100 * (0.5 + 0.5 * math.sin(t * 8)))
            d.ellipse([x - 22, y - 22, x + 22, y + 22], outline=(255, 70, 70, pulse), width=5)
    if T["raise_"] <= t < T["n16"] + 1.5:
        d.rounded_rectangle([GX - 14, GY - 14, GX + 10 * CS + 14, GY + 8 * CS + 14], radius=20, outline=(255, 235, 80), width=6)
        ct(d, GY + 300, "20% of 80", font("Bold", 36), (255, 235, 80), x=928); ct(d, GY + 360, "= 16", font("Black", 64), (255, 235, 80), x=935)
    if t >= T["n96"]:
        ct(d, GY + 9 * CS - 20, "−$4", font("Black", 64), (255, 90, 90), x=940, sh=(60, 10, 10)); ct(d, GY + 9 * CS + 50, "missing", font("Bold", 36), (255, 255, 255), x=940)
    # options + countdown during the quiz part
    if T["A"] - 0.2 <= t < T["cut"]:
        opts = [("A", "Yes, $100", "A"), ("B", "More", "B"), ("C", "Less", "C")]
        for k, (L, txt, key) in enumerate(opts):
            if t < T[key]: continue
            y = 850 + k * 150; s = ease((t - T[key]) / 0.25)
            d.rounded_rectangle([110, y, 800, y + 120], radius=30, fill=(255, 255, 255, int(240 * s)))
            d.ellipse([130, y + 14, 222, y + 106], fill=[(240, 70, 80), (60, 140, 255), (40, 180, 90)][k])
            ct(d, y + 22, L, font("Black", 60), (255, 255, 255), x=176, sh=(0, 0, 0))
            d.text((250, y + 28), txt, font=font("Bold", 58), fill=(30, 30, 50))
        if T["three"] <= t < T["cut"]:
            n = 3 - min(2, int((t - T["three"]) / max(0.5, (T["one"] - T["three"]) / 2)))
            fr = ((t - T["three"]) % 1.0)
            d.ellipse([810, 950, 1000, 1140], fill=(255, 235, 80))
            ct(d, 995, str(n), font("Black", 100), (220, 50, 60), x=905, sh=(255, 255, 255))
            d.arc([810, 950, 1000, 1140], -90, -90 + 360 * (1 - fr), fill=(220, 50, 60), width=14)
    # answer stamp
    if T["n96"] <= t:
        d.rounded_rectangle([680, 695, 1020, 775], radius=26, fill=(40, 180, 90))
        ct(d, 703, "Answer: C", font("Black", 54), (255, 255, 255), x=850, sh=(20, 100, 50))
    # karaoke caption (hidden while the countdown ring sits there)
    show_cap = True
    for ch in CH:
        if show_cap and ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            fC = font("Bold", 54); txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            if tw > 940: fC = font("Bold", int(54 * 940 / tw)); tw = d.textlength(txt, font=fC)
            x = (W - tw) / 2; y = 1375
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + fC.size + 20], radius=24, fill=(15, 20, 45, 225))
            for w in ch:
                d.text((x, y), w["text"], font=fC, fill=(255, 225, 60) if w["start"] <= t <= w["end"] + 0.1 else (255, 255, 255))
                x += d.textlength(w["text"] + " ", font=fC)
            break
    ct(d, 1462, "@campusatlaseurope", font("Medium", 28), (255, 255, 255))
    return np.array(im)

if __name__ == "__main__":
    out = f"{wd}/trapquiz_percent.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/vf.wav"], check=True)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): pr.stdin.write(frame(k / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    tick = [(T["three"] + i * (T["one"] - T["three"]) / 2, 880, 0.2) for i in range(3)]
    pings = tick + [(T[k], f, 0.22) for k, f in (("A", 523), ("B", 587), ("C", 659), ("cut", 440), ("n16", 784), ("n96", 1047), ("n25", 1175))]
    m = synth(DUR, pings, chord_at=T["n96"], base=130.81, pad_level=0.035, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/vf.wav", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.5, 2.0, T["B"] + 0.5, T["three"] + 0.5, T["cut"] + 0.5, T["n16"] + 1, T["n96"] + 0.5, T["n25"] + 0.5):
        Image.fromarray(frame(s)).save(f"{wd}/st_{int(s*10):03d}.png")
    print(DUR, T)
