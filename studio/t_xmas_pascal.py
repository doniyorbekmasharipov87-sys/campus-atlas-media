"""Christmas special: colour the odd numbers of Pascal's triangle -> a glowing fractal Christmas tree (Sierpinski).
Workdir must contain voice.mp3 (ElevenLabs v3) and w.json (word timestamps at original speed)."""
import json, math, random, subprocess, sys
import numpy as np, cv2
from math import comb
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
T = dict(pascal=at("this"), light=at("now"), keep=at("keep"), rows64=at("rows"), look=at("look"), same=at("same"),
         again=at("again"), inside=at("inside"), bonus=at("bonus"), r1=at("1"), r3=at("3"), r7=at("7"), r15=at("15"),
         r31=at("31"), across=at("all"), merry=at("merry"))
DUR = words[-1]["end"] + 1.8
N, SP = 64, 14.0
TOPY = 540
ORN = [(255, 60, 60), (255, 200, 40), (80, 200, 255), (255, 110, 200), (140, 255, 120), (255, 150, 40)]

def bgr(c): return (c[2], c[1], c[0])
def bg():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([8, 14, 40]), np.array([30, 20, 70])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    return cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_RGB2BGR)
BG = bg()
rnd = random.Random(5)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 4), rnd.uniform(30, 90)) for _ in range(160)]

def pos(n, k, sp=SP, top=TOPY):
    return (540 + (k - n / 2) * sp, top + n * sp * 0.9)

def glow(img):
    s = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(s, (0, 0), 5)
    return cv2.add(img, cv2.resize(b, (W, H)))

def star(img, cx, cy, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    cv2.fillPoly(img, [np.array(pts, np.int32)], bgr(col), cv2.LINE_AA)

def scene(t):
    img = BG.copy()
    for x, y, r, sp in SNOW:
        yy = (y + sp * t) % H; xx = x + 12 * math.sin(t + y)
        cv2.circle(img, (int(xx), int(yy)), int(r), (235, 235, 255), -1, cv2.LINE_AA)
    zoom = T["pascal"] <= t < T["keep"]
    if zoom:   # big top rows with numbers
        rows = 6; sp = 120; top = 560
        nshow = min(rows, 1 + int((t - T["pascal"]) / 0.45))
        lit_until = -1 if t < T["light"] else int((t - T["light"]) / 0.25)
        for n in range(nshow):
            for k in range(n + 1):
                x, y = pos(n, k, sp, top); odd = comb(n, k) % 2 == 1
                col = ORN[(n * 3 + k) % len(ORN)] if (odd and n <= lit_until) else (30, 110, 60)
                cv2.circle(img, (int(x), int(y)), 46, bgr(col), -1, cv2.LINE_AA)
        return glow(img), ("zoom", nshow, sp, top)
    # full tree view
    if t < T["pascal"]: nrows = N
    else: nrows = int(6 + (N - 6) * min(1.0, ease((t - T["keep"]) / max(0.5, T["rows64"] - T["keep"] + 0.8))))
    a, b, c = pos(0, 0), pos(N - 1, 0), pos(N - 1, N - 1)
    cv2.fillPoly(img, [np.array([(a[0], a[1] - 18), (b[0] - 14, b[1] + 10), (c[0] + 14, c[1] + 10)], np.int32)], (40, 70, 20), cv2.LINE_AA)
    cv2.rectangle(img, (500, int(b[1] + 14)), (580, int(b[1] + 52)), (40, 70, 120), -1)
    flash = {}
    for key, row in (("r1", 1), ("r3", 3), ("r7", 7), ("r15", 15), ("r31", 31), ("across", 63)):
        if t >= T[key]: flash[row] = max(0.0, 1 - (t - T[key]) / 2.5) * 0.6 + 0.4
    for n in range(nrows):
        for k in range(n + 1):
            x, y = pos(n, k)
            if comb(n, k) % 2:
                tw = 0.65 + 0.35 * math.sin(t * 3 + n * 0.7 + k * 1.3)
                col = ORN[(n * 3 + k) % len(ORN)]
                if n in flash: col = (255, 255, 200); tw = flash[n] + 0.3
                cv2.circle(img, (int(x), int(y)), 5, bgr(tuple(int(ch * min(1, tw)) for ch in col)), -1, cv2.LINE_AA)
            else:
                cv2.circle(img, (int(x), int(y)), 2, (60, 140, 50), -1, cv2.LINE_AA)
    # fractal outlines
    for key, size in (("same", 32), ("again", 16), ("inside", 8)):
        if T[key] <= t < T["bonus"]:
            u = min(1.0, (t - T[key]) / 0.6)
            for n0 in range(0, N, size):
                for k0 in range(0, n0 + 1, size):
                    if comb(n0 // size, k0 // size) % 2 == 0: continue
                    p0, p1, p2 = pos(n0, k0), pos(n0 + size - 1, k0), pos(n0 + size - 1, k0 + size - 1)
                    cv2.polylines(img, [np.array([p0, p1, p2], np.int32)], True, (90, 230, 255), 2, cv2.LINE_AA)
    s = 34 + 4 * math.sin(t * 4) + (12 if t >= T["merry"] else 0)
    star(img, 540, TOPY - 30, s, (255, 215, 60))
    return glow(img), ("tree", nrows)

def chunks():
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,:;!?": out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks()

def overlay(bgrimg, t, info):
    im = Image.fromarray(cv2.cvtColor(bgrimg, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    def ct(y, s, f, col):
        tw = d.textlength(s, font=f); d.text(((W - tw) / 2 + 3, y + 3), s, font=f, fill=(0, 0, 0)); d.text(((W - tw) / 2, y), s, font=f, fill=col)
    if t < T["pascal"]:
        ct(240, "Colour only the ODD numbers…", font("Bold", 66), (255, 255, 255)); ct(325, "…a TREE appears!", font("Bold", 92), (255, 215, 60))
    elif t < T["keep"]:
        ct(270, "Pascal's triangle", font("Bold", 76), (255, 255, 255)); ct(360, "each number = sum of the two above", font("Medium", 40), (200, 230, 255))
    elif t < T["merry"]:
        ct(270, f"{info[1]} rows · odd numbers lit", font("Bold", 64), (255, 255, 255))
        if T["bonus"] <= t: ct(355, "rows 1, 3, 7, 15, 31, 63: ALL odd", font("Bold", 46), (255, 215, 60))
        elif T["same"] <= t: ct(355, "the same triangle, again and again", font("Bold", 46), (90, 230, 255))
    else:
        ct(270, "Merry Christmas!", font("Bold", 96), (255, 80, 80)); ct(385, "from Campus Atlas", font("Bold", 52), (255, 215, 60))
    if info[0] == "zoom":
        _, nshow, sp, top = info
        f = font("Bold", 40)
        for n in range(nshow):
            for k in range(n + 1):
                x, y = pos(n, k, sp, top); s = str(comb(n, k)); tw = d.textlength(s, font=f)
                lit = t >= T["light"] and n <= int((t - T["light"]) / 0.25) and comb(n, k) % 2 == 1
                d.text((x - tw / 2, y - 24), s, font=f, fill=(25, 20, 50) if lit else (255, 255, 255))
    for ch in CH:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            fC = font("Bold", 54); txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            if tw > 960: fC = font("Bold", int(54 * 960 / tw)); tw = d.textlength(txt, font=fC)
            x = (W - tw) / 2; y = 1390
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + fC.size + 20], radius=24, fill=(0, 0, 0))
            for w in ch:
                d.text((x, y), w["text"], font=fC, fill=(255, 215, 60) if w["start"] <= t <= w["end"] + 0.1 else (255, 255, 255))
                x += d.textlength(w["text"] + " ", font=fC)
            break
    tw = d.textlength("@campusatlaseurope", font=font("Medium", 30)); d.text(((W - tw) / 2, 1490), "@campusatlaseurope", font=font("Medium", 30), fill=(200, 200, 240))
    return np.array(im)

def frame(t):
    img, info = scene(t); return overlay(img, t, info)

if __name__ == "__main__":
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/vf.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    bells = [(T[k], f, 0.22) for k, f in (("light", 784), ("keep", 880), ("same", 988), ("again", 1047), ("inside", 1175),
                                           ("r1", 784), ("r3", 880), ("r7", 988), ("r15", 1047), ("r31", 1175), ("across", 1319))]
    m = synth(DUR, bells, chord_at=T["merry"], base=130.81, pad_level=0.035, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/vf.wav", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.35[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/xmas_pascal.mp4"], check=True)
    for s in (0.0, T["pascal"] + 3, T["light"] + 2, T["same"] + 1, T["inside"] + 1, T["r31"] + 0.3, DUR - 1):
        cv2.imwrite(f"{wd}/st_{int(s*10):03d}.png", cv2.cvtColor(frame(s), cv2.COLOR_RGB2BGR))
    print(DUR, T)
