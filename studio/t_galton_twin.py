"""GALTON TWIN (new template 17 Dec 2026): 8-row vs 12-row ideal Galton boards side by side, tree-shaped peg triangles,
ornament balls, live share histograms. Question: which board puts a bigger SHARE in the exact middle bin?
Theory: C(8,4)/2^8 = 70/256 = 27.3 %, C(12,6)/2^12 = 924/4096 = 22.6 %, (20 rows: 184756/1048576 = 17.6 %).
Ball bins follow a low-discrepancy sample of the exact binomial distribution (ideal fair board, printed on screen).
Workdir: voice.mp3 (ElevenLabs v3) + w.json (Scribe word timestamps). Run: python3 t_galton_twin.py <workdir>"""
import json, math, random, subprocess, sys
import numpy as np, cv2
from math import comb
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth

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
T = dict(most=at("most"), same=at("same"), r8=at("27%"), r12=at("23"), more=at("more", 2), guess=at("guess"))
DUR = words[-1]["end"] + 1.4

# ---------- boards ----------
FALL = 1.35          # seconds from apex to bin
Y0, BH = 615, 490    # top peg y, peg triangle height
BASE = 1300          # histogram baseline
SCALE = 880          # px per share unit (0.273 -> 240 px)
class Board:
    def __init__(s, n, cx, col, seed, rate):
        s.n, s.cx, s.col = n, cx, col
        s.dx = 450 / (n + 1); s.dy = BH / n
        s.p = np.array([comb(n, k) for k in range(n + 1)], float) / 2 ** n
        cdf = np.cumsum(s.p); rnd = random.Random(seed)
        s.balls = []   # (t_start, rights path list, colour)
        t, i = -6.0, 1
        while t < DUR + 1:
            # van der Corput low-discrepancy quantile -> bin, then a random path with that many rights
            v, f, q = 0.0, 0.5, i
            while q: v += f * (q & 1); q >>= 1; f /= 2
            k = int(np.searchsorted(cdf, v)); path = [1] * k + [0] * (n - k); rnd.shuffle(path)
            s.balls.append((t, path, k, rnd.choice(ORN)))
            t += 1 / rate; i += 1
    def peg(s, r, j): return s.cx + (j - r / 2) * s.dx, Y0 + r * s.dy
    def bin_x(s, k): return s.cx + (k - s.n / 2) * s.dx
    def counts(s, t):
        c = np.zeros(s.n + 1)
        for t0, _, k, _ in s.balls:
            if t0 + FALL <= t: c[k] += 1
        return c
    def ball_pos(s, t0, path, t):
        u = (t - t0) / FALL
        if u < 0 or u >= 1: return None
        x = u * s.n; r = int(x); fr = x - r
        rights = sum(path[:r]); x0 = s.cx + (rights - r / 2) * s.dx
        if r < s.n:
            x1 = x0 + (0.5 if path[r] else -0.5) * s.dx
            xx = x0 + (x1 - x0) * fr; yy = Y0 - 14 + (r + fr) * s.dy - math.sin(math.pi * fr) * s.dy * 0.35
        else:
            xx, yy = x0, Y0 + BH
        return xx, yy

ORN = [(255, 70, 80), (255, 205, 40), (80, 170, 255), (255, 120, 210), (120, 235, 120), (255, 150, 60)]
B8 = Board(8, 282, (40, 200, 120), 8, 26)
B12 = Board(12, 798, (60, 140, 255), 12, 26)

rnd = random.Random(5)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 5), rnd.uniform(25, 70)) for _ in range(110)]
GIFTS = [(90, 120, 100, (230, 60, 70), (255, 215, 60)), (240, 90, 140, (60, 140, 255), (255, 255, 255)), (720, 110, 90, (60, 190, 110), (255, 80, 90)), (860, 130, 120, (255, 170, 40), (120, 60, 200))]
def gradient():
    y = np.linspace(0, 1, H)[:, None, None]
    top, mid, bot = np.array([90, 175, 255]), np.array([150, 130, 255]), np.array([255, 130, 190])
    g = np.where(y < 0.5, top * (1 - y * 2) + mid * (y * 2), mid * (2 - y * 2) + bot * (y * 2 - 1))
    return np.repeat(g, W, 1).astype(np.uint8)
BG = gradient()

def chunks():
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,:;!?": out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks()

def draw_board(d, b, t, hl):
    # panel
    d.rounded_rectangle([b.cx - 250, 525, b.cx + 250, BASE + 20], radius=36, fill=(20, 24, 60, 120))
    # star on apex
    ax, ay = b.cx, Y0 - 45; rr = 26 + 3 * math.sin(5 * t)
    pts = [(ax + (rr if k % 2 == 0 else rr * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5),
            ay + (rr if k % 2 == 0 else rr * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(255, 225, 70))
    # tree pegs
    for r in range(b.n):
        for j in range(r + 1):
            x, y = b.peg(r, j)
            g = tuple(int(c * (0.8 + 0.2 * ((r + j) % 2))) for c in b.col)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=g, outline=(255, 255, 255, 160))
    # bin dividers + histogram (share of landed balls)
    c = b.counts(t); tot = max(1, c.sum()); bw = b.dx * 0.78
    for k in range(b.n + 1):
        x = b.bin_x(k); hgt = c[k] / tot * SCALE if tot > 20 else c[k] * SCALE / 60
        mid = k == b.n // 2
        col = (255, 215, 50) if mid else ORN[k % len(ORN)]
        if mid and hl: d.rounded_rectangle([x - bw / 2 - 6, BASE - hgt - 6, x + bw / 2 + 6, BASE + 6], radius=8, outline=(255, 255, 255), width=4)
        d.rounded_rectangle([x - bw / 2, BASE - hgt, x + bw / 2, BASE], radius=6, fill=col)
    d.line([b.cx - 235, BASE + 2, b.cx + 235, BASE + 2], fill=(255, 255, 255), width=3)
    # falling balls
    for t0, path, k, col in b.balls:
        p = b.ball_pos(t0, path, t)
        if p: x, y = p; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col, outline=(255, 255, 255))
    return c, tot

def ct(d, y, s, f, col, x=None, sh=(20, 20, 60)):
    tw = d.textlength(s, font=f); xx = (W - tw) / 2 if x is None else x - tw / 2
    d.text((xx, y), s, font=f, fill=col, stroke_width=max(3, f.size // 14), stroke_fill=sh)

def frame(t):
    img = BG.copy()
    for x, y, r, sp in SNOW:
        cv2.circle(img, (int(x + 12 * math.sin(t * 0.8 + y)), int((y + sp * t) % H)), int(r), (255, 255, 255), -1, cv2.LINE_AA)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([-300, 1560, W + 300, 2400], fill=(250, 250, 255))
    for gx, gw, gh, gc, rc in GIFTS:
        d.rectangle([gx, 1640 - gh, gx + gw, 1640], fill=gc); d.rectangle([gx + gw / 2 - 9, 1640 - gh, gx + gw / 2 + 9, 1640], fill=rc)
        d.rectangle([gx, 1640 - gh * 0.55 - 9, gx + gw, 1640 - gh * 0.55 + 9], fill=rc)
    hl = t >= T["same"]
    c8, n8 = draw_board(d, B8, t, hl); c12, n12 = draw_board(d, B12, t, hl)
    # labels / badges
    for b, lab, val, key in ((B8, "8 rows", "27%", "r8"), (B12, "12 rows", "23%", "r12")):
        if t >= T[key]:
            d.rounded_rectangle([b.cx - 150, 430, b.cx + 150, 505], radius=30, fill=(255, 215, 50, 245))
            ct(d, 437, f"{lab}: {val}", font("Bold", 50), (25, 25, 60), x=b.cx, sh=(255, 215, 50))
        else:
            ct(d, 440, lab, font("Bold", 54), (255, 255, 255), x=b.cx)
    # title
    if t < T["more"]:
        ct(d, 250, "8 ROWS or 12 ROWS?", font("Black", 92), (255, 230, 70))
        ct(d, 355, "Which fills the MIDDLE more?", font("Bold", 56), (255, 255, 255))
    elif t < T["guess"]:
        ct(d, 255, "70 of 256 paths  vs  924 of 4096", font("Bold", 56), (255, 255, 255))
        ct(d, 335, "more ways, smaller share", font("Bold", 54), (255, 230, 70))
    else:
        ct(d, 250, "20 ROWS = ?", font("Black", 96), (255, 230, 70))
        ct(d, 358, "Comment your guess", font("Bold", 54), (255, 255, 255))
    ct(d, BASE + 28, "ideal fair board, simulated", font("Medium", 26), (240, 240, 255))
    # karaoke caption
    for ch in CH:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            fC = font("Bold", 54); txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            if tw > 940: fC = font("Bold", int(54 * 940 / tw)); tw = d.textlength(txt, font=fC)
            x = (W - tw) / 2; y = 1375
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + fC.size + 20], radius=24, fill=(15, 15, 45, 225))
            for w in ch:
                d.text((x, y), w["text"], font=fC, fill=(255, 215, 50) if w["start"] <= t <= w["end"] + 0.1 else (255, 255, 255))
                x += d.textlength(w["text"] + " ", font=fC)
            break
    ct(d, 1462, "@campusatlaseurope", font("Medium", 28), (255, 255, 255))
    return np.array(im)

if __name__ == "__main__":
    out = f"{wd}/galton_twin.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/vf.wav"], check=True)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): pr.stdin.write(frame(k / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    pings = [(T[k], f, 0.22) for k, f in (("most", 523), ("same", 659), ("r8", 784), ("r12", 988), ("more", 880), ("guess", 1175))]
    m = synth(DUR, pings, chord_at=T["guess"], base=146.83, pad_level=0.035, path=f"{wd}/m.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/vf.wav", "-i", m, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.5, 2.0, T["r8"] + 0.5, T["r12"] + 0.8, T["more"] + 1, T["guess"] + 0.5):
        Image.fromarray(frame(s)).save(f"{wd}/st_{int(s*10):03d}.png")
    print(DUR, T, "theory", B8.p[4], B12.p[6])
