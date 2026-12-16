"""Christmas TRAP/LIVE LAB: how many metres of lights for a 2 m cone tree, 1.2 m base, 10 turns? 37.7 m guess vs 19.1 m.
Workdir: voice.mp3 + w.json."""
import json, math, random, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
SPEED, LEAD = 1.15, 0.3
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words: w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD
def at(tok, nth=1):
    k = 0
    for w in words:
        if w["text"].lower().strip(".,:;!?") == tok.lower():
            k += 1
            if k == nth: return w["start"]
    raise KeyError(tok)
T = dict(q=at("a"), bottom=at("the", 2), ten=at("ten"), but=at("but", 2), half=at("half"), n19=at("19", 2), save=at("save"))
DUR = words[-1]["end"] + 1.6
Hm, R, NT = 2.0, 0.6, 10
S, BASEY, CX, ELEV = 330, 1230, 540, math.radians(14)
# helix
th = np.linspace(0, 2 * math.pi * NT, 1600); u = th / (2 * math.pi * NT)
HX = np.stack([R * (1 - u) * np.cos(th), R * (1 - u) * np.sin(th), Hm * u], -1)
seg = np.sqrt((np.diff(HX, axis=0) ** 2).sum(1)); CUM = np.concatenate([[0], np.cumsum(seg)]); LTOT = CUM[-1]
rnd = random.Random(3)
NEED = []
for _ in range(2600):
    z = Hm * (1 - math.sqrt(rnd.random())) * 0.97; a = rnd.uniform(0, 2 * math.pi); r = R * (1 - z / Hm) * rnd.uniform(0.75, 1.02)
    NEED.append((r * math.cos(a), r * math.sin(a), z, rnd.choice([(20, 110, 40), (30, 140, 50), (15, 90, 35), (40, 160, 70)])))
NEED = np.array([(x, y, z) for x, y, z, _ in NEED]), [c for *_, c in NEED]
BUL = [(255, 60, 60), (255, 210, 50), (80, 190, 255), (255, 120, 220), (150, 255, 120)]
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 4), rnd.uniform(30, 90)) for _ in range(150)]

def bgimg():
    y = np.linspace(0, 1, H)[:, None]; top, bot = np.array([10, 18, 50]), np.array([60, 30, 90])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)
    return cv2.cvtColor(g, cv2.COLOR_RGB2BGR)
BG = bgimg()

def proj(P, phi):
    c, s = math.cos(phi), math.sin(phi)
    x = P[..., 0] * c - P[..., 1] * s; y = P[..., 0] * s + P[..., 1] * c; z = P[..., 2]
    sx = CX + x * S; sy = BASEY - (z * math.cos(ELEV) - y * math.sin(ELEV)) * S
    return sx, sy, y   # y>0 = towards viewer

def glow(img):
    s = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(s, (0, 0), 5)
    return cv2.add(img, cv2.resize(b, (W, H)))

def wrap_progress(t):
    if t < T["q"]: return 1.0
    if t < T["but"]: return 0.0
    return min(1.0, (t - T["but"]) / (T["n19"] - T["but"]))

def scene(t):
    img = BG.copy()
    for x, y, r, sp in SNOW:
        yy = (y + sp * t) % H; cv2.circle(img, (int(x + 10 * math.sin(t + y)), int(yy)), int(r), (240, 235, 235), -1, cv2.LINE_AA)
    phi = 0.5 * t
    p = wrap_progress(t); n = int(p * (len(HX) - 1))
    sx, sy, dep = proj(NEED[0], phi); hx, hy, hd = proj(HX, phi)
    items = [(dep[i], 0, i) for i in range(len(dep))] + [(hd[i], 1, i) for i in range(0, n + 1, 2)]
    items.sort(key=lambda r: r[0])
    for d_, kind, i in items:
        if kind == 0:
            c = NEED[1][i]; k = 0.6 + 0.4 * (d_ + R) / (2 * R)
            cv2.circle(img, (int(sx[i]), int(sy[i])), 5, (int(c[2] * k), int(c[1] * k), int(c[0] * k)), -1, cv2.LINE_AA)
        else:
            if i > 0: cv2.line(img, (int(hx[i - 2]), int(hy[i - 2])), (int(hx[i]), int(hy[i])), (60, 200, 230), 2, cv2.LINE_AA)
            if i % 16 == 0:
                col = BUL[(i // 16) % len(BUL)]; tw = 0.6 + 0.4 * math.sin(t * 4 + i)
                k = (0.55 if d_ < 0 else 1.0) * tw
                cv2.circle(img, (int(hx[i]), int(hy[i])), 9, (int(col[2] * k), int(col[1] * k), int(col[0] * k)), -1, cv2.LINE_AA)
    # trunk + star
    cv2.rectangle(img, (CX - 40, BASEY + 10), (CX + 40, BASEY + 70), (30, 60, 110), -1)
    ax, ay = CX, BASEY - Hm * math.cos(ELEV) * S
    rr = 38 + 4 * math.sin(4 * t); pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; q = rr if k % 2 == 0 else rr * 0.45
        pts.append((ax + q * math.cos(a), ay - 25 + q * math.sin(a)))
    cv2.fillPoly(img, [np.array(pts, np.int32)], (60, 215, 255), cv2.LINE_AA)
    # bottom ring highlight
    if T["bottom"] <= t < T["but"]:
        ang = np.linspace(0, 2 * math.pi, 120); ring = np.stack([R * np.cos(ang), R * np.sin(ang), np.zeros_like(ang)], -1)
        rx, ry, _ = proj(ring, phi); cv2.polylines(img, [np.stack([rx, ry], -1).astype(np.int32)], True, (60, 220, 255), 5, cv2.LINE_AA)
    return glow(img), p

def chunks():
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,:;!?": out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks()

def overlay(img, t, p):
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, "RGBA")
    def ct(y, s, f, col, x=None):
        tw = d.textlength(s, font=f); xx = (W - tw) / 2 if x is None else x - tw / 2
        d.text((xx + 3, y + 3), s, font=f, fill=(0, 0, 0)); d.text((xx, y), s, font=f, fill=col)
    if t < T["q"]:
        ct(240, "Most people buy 38 m of lights…", font("Bold", 62), (255, 255, 255)); ct(320, "…you need only 19!", font("Bold", 88), (255, 215, 60))
    else:
        ct(240, "2 m tree · 1.2 m wide · 10 turns", font("Bold", 58), (255, 255, 255)); ct(315, "38 m or 19 m of lights?", font("Bold", 80), (255, 215, 60))
    if T["q"] <= t < T["but"]:
        x0 = CX + R * S + 60
        d.line([x0, BASEY, x0, BASEY - Hm * math.cos(ELEV) * S], fill=(255, 255, 255), width=4); ct(BASEY - Hm * S / 2 - 30, "2 m", font("Bold", 50), (255, 255, 255), x=x0 + 60)
        d.line([CX - R * S, BASEY + 95, CX + R * S, BASEY + 95], fill=(255, 255, 255), width=4); ct(BASEY + 100, "1.2 m", font("Bold", 44), (255, 255, 255))
    if T["bottom"] <= t < T["ten"]:
        ct(430, "bottom turn ≈ 3.8 m", font("Bold", 50), (120, 220, 255))
    if t >= T["ten"]:
        y = 425
        d.rounded_rectangle([70, y, W - 70, y + 120], radius=24, fill=(0, 0, 0, 150))
        full = W - 220
        d.rectangle([110, y + 20, 110 + full, y + 50], outline=(255, 90, 90), width=3)
        d.text((112, y + 56), "10 × 3.8 m = 37.7 m (guess)", font=font("Bold", 34), fill=(255, 120, 120))
        if t >= T["but"]:
            used = CUM[int(p * (len(CUM) - 1))]
            d.rectangle([110, y + 20, 110 + full * used / 37.7, y + 50], fill=(255, 215, 60))
            d.text((W - 430, y + 56), f"used: {used:4.1f} m", font=font("Bold", 34), fill=(255, 215, 60))
    if t >= T["n19"]:
        d.rounded_rectangle([150, 1060, W - 150, 1170], radius=28, fill=(30, 160, 90, 235))
        ct(1078, f"≈ {LTOT:.0f} m is enough!", font("Bold", 64), (255, 255, 255))
    for ch in CH:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            fC = font("Bold", 54); txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            if tw > 960: fC = font("Bold", int(54 * 960 / tw)); tw = d.textlength(txt, font=fC)
            x = (W - tw) / 2; y = 1390
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + fC.size + 20], radius=24, fill=(0, 0, 0, 230))
            for w in ch:
                d.text((x, y), w["text"], font=fC, fill=(255, 215, 60) if w["start"] <= t <= w["end"] + 0.1 else (255, 255, 255))
                x += d.textlength(w["text"] + " ", font=fC)
            break
    ct(1490, "@campusatlaseurope", font("Medium", 30), (210, 210, 240))
    return np.array(im)

def frame(t):
    img, p = scene(t); return overlay(img, t, p)

if __name__ == "__main__":
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/vf.wav"], check=True)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): pr.stdin.write(frame(k / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    bells = [(T[k], f, 0.22) for k, f in (("q", 660), ("bottom", 784), ("ten", 523), ("but", 880), ("half", 988), ("n19", 1175))]
    m = synth(DUR, bells, chord_at=T["n19"], base=130.81, pad_level=0.035, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/vf.wav", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.35[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/xmas_lights.mp4"], check=True)
    for s in (0.0, T["q"] + 2, T["ten"] + 1, T["half"], T["n19"] + 1):
        cv2.imwrite(f"{wd}/st_{int(s*10):03d}.png", cv2.cvtColor(frame(s), cv2.COLOR_RGB2BGR))
    print(DUR, LTOT, T)
