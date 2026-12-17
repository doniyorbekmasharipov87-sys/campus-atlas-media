"""YouTube Short: 'Which one wins?' — rolling race of four Christmas objects down identical ramps (ideal rolling, no slip).
bauble = thin spherical shell (I=2/3 mr²), marble = solid sphere (2/5), log = solid cylinder (1/2), ring = thin hoop (1).
a = g·sinθ/(1+k); t = sqrt(2L(1+k)/(g sinθ)); L = 2 m, θ = 20°. Spin share of kinetic energy = k/(1+k).
Workdir: voice.mp3 + w.json (Scribe word times on the *original* voice); SPEED = atempo applied to the voice."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
SPEED, LEAD = 1.15, 0.2
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words: w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD
def at(prefix, after=0.0):
    for w in words:
        if w["start"] >= after and w["text"].lower().startswith(prefix.lower()): return w["start"]
    raise KeyError(prefix)
T = dict(lock=at("Lock"), go=at("Go"), win=at("wins", at("Go")), why=at("Rolling"), ringrim=at("ring", at("Rolling")),
         marb=at("marble", at("half")), end=at("Did"))
DUR = words[-1]["end"] + 1.4

g, L, th = 9.81, 2.0, math.radians(20)
OBJ = [  # name, k, colour
    ("glass bauble", 2 / 3, (235, 50, 80)),
    ("solid marble", 2 / 5, (40, 175, 255)),
    ("wooden log", 1 / 2, (190, 120, 60)),
    ("ring", 1.0, (255, 196, 40)),
]
TF = [math.sqrt(2 * L * (1 + k) / (g * math.sin(th))) for _, k, _ in OBJ]
SLOW = (T["win"] - T["go"]) / min(TF)
RANK = {i: r for r, i in enumerate(sorted(range(4), key=lambda i: TF[i]))}

chunks, cur = [], []
for w in words:
    cur.append(w)
    if w["text"][-1:] in ".?!,:" or len(cur) >= 4: chunks.append(cur); cur = []
if cur: chunks.append(cur)

def bg():
    y = np.linspace(0, 1, H)[:, None]; top, mid, bot = np.array([70, 30, 120]), np.array([200, 60, 120]), np.array([255, 150, 70])
    c = np.where(y < 0.55, top + (mid - top) * (y / 0.55), mid + (bot - mid) * ((y - 0.55) / 0.45))
    im = Image.fromarray(c[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8))
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    rnd = random.Random(3)
    for _ in range(40):  # bokeh lights
        x, yy, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(14, 60)
        col = rnd.choice([(255, 220, 120), (255, 120, 160), (120, 220, 255), (180, 255, 160)])
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=col + (45,))
    lay = lay.filter(ImageFilter.GaussianBlur(6))
    im.paste(lay, (0, 0), lay); return im
BG = bg()
rnd = random.Random(9)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 5), rnd.uniform(20, 55)) for _ in range(80)]

X0, X1, ANG = 120, 960, math.radians(6)
LANE_Y = [585 + i * 235 for i in range(4)]
R = 40
DIRV = (math.cos(ANG), math.sin(ANG)); NRM = (math.sin(ANG), -math.cos(ANG))
LPX = (X1 - X0) / math.cos(ANG) - 2.6 * R

def ramp(d, i):
    y0 = LANE_Y[i]; y1 = y0 + (X1 - X0) * math.tan(ANG)
    d.polygon([(X0, y0 + 10), (X1, y1 + 10), (X1, y1 + 40), (X0, y0 + 40)], fill=(0, 0, 0, 70))
    d.polygon([(X0, y0), (X1, y1), (X1, y1 + 26), (X0, y0 + 26)], fill=(255, 250, 240))
    d.line([(X0, y0), (X1, y1)], fill=OBJ[i][2], width=6)
    fx = X1 - 1.0 * R; fy = y0 + (fx - X0) * math.tan(ANG)
    for k in range(6):  # chequered finish post
        d.rectangle([fx - 6, fy - 100 + k * 17, fx + 6, fy - 83 + k * 17], fill=(20, 20, 20) if k % 2 else (255, 255, 255))

def draw_obj(d, i, cx, cy, ang):
    name, k, col = OBJ[i]
    d.ellipse([cx - R + 6, cy - R + 10, cx + R + 6, cy + R + 10], fill=(0, 0, 0, 60))
    if i == 0:  # bauble: glossy shell + cap + rotating stripe
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=col)
        for j in range(2):
            a = ang + j * math.pi
            d.line([cx + R * 0.95 * math.cos(a), cy + R * 0.95 * math.sin(a), cx - R * 0.2 * math.cos(a + 0.4), cy - R * 0.2 * math.sin(a + 0.4)], fill=(255, 220, 120), width=7)
        ca = ang - math.pi / 2; capx, capy = cx + R * math.cos(ca), cy + R * math.sin(ca)
        d.ellipse([capx - 12, capy - 12, capx + 12, capy + 12], fill=(230, 200, 90))
        d.ellipse([cx - R * 0.55, cy - R * 0.65, cx - R * 0.15, cy - R * 0.3], fill=(255, 255, 255, 170))
    elif i == 1:  # marble: solid sphere with swirl
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=col)
        pts = [(cx + R * 0.8 * (u / 20) * math.cos(ang + u * 0.35), cy + R * 0.8 * (u / 20) * math.sin(ang + u * 0.35)) for u in range(21)]
        d.line(pts, fill=(255, 255, 255), width=8)
        d.ellipse([cx - R * 0.6, cy - R * 0.7, cx - R * 0.2, cy - R * 0.35], fill=(255, 255, 255, 190))
    elif i == 2:  # log end: rings + crack
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(120, 72, 36))
        d.ellipse([cx - R * 0.86, cy - R * 0.86, cx + R * 0.86, cy + R * 0.86], fill=(232, 190, 130))
        for rr in (0.62, 0.4, 0.18):
            d.ellipse([cx - R * rr, cy - R * rr, cx + R * rr, cy + R * rr], outline=(180, 120, 70), width=3)
        d.line([cx, cy, cx + R * 0.85 * math.cos(ang), cy + R * 0.85 * math.sin(ang)], fill=(110, 60, 30), width=6)
    else:  # ring: gold hoop + gem
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=col, width=14)
        d.ellipse([cx - R + 3, cy - R + 3, cx + R - 3, cy + R - 3], outline=(255, 240, 170), width=3)
        gx, gy = cx + (R - 7) * math.cos(ang), cy + (R - 7) * math.sin(ang)
        d.ellipse([gx - 12, gy - 12, gx + 12, gy + 12], fill=(80, 230, 200), outline=(255, 255, 255), width=3)

def pos(i, t):
    if t < T["go"]: u = 0.0
    else: u = min(1.0, ((t - T["go"]) / SLOW / TF[i]) ** 2)
    s = u * LPX
    sx = X0 + 1.3 * R * DIRV[0] + s * DIRV[0]; sy = LANE_Y[i] + 1.3 * R * DIRV[1] + s * DIRV[1]
    return sx + R * NRM[0], sy + R * NRM[1], s / R, u

def ct(d, y, s, f, col, a=255):
    tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2 + 4, y + 4), s, font=f, fill=(40, 0, 40, int(a * 0.55)))
    d.text(((W - tw) / 2, y), s, font=f, fill=col + (a,))

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, sp in SNOW:
        yy = (y + sp * t) % H; xx = x + 8 * math.sin(0.7 * t + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 130))
    if t < T["why"]:
        ct(d, 255, "WHICH ONE WINS?", font("Black", 100), (255, 255, 255))
        sub = "LOCK IN YOUR GUESS" if T["lock"] <= t < T["go"] else "same ramp · same start"
        pul = 1 + (0.06 * math.sin(10 * t) if T["lock"] <= t < T["go"] else 0)
        ct(d, 375, sub, font("Black", int(52 * pul)), (255, 230, 90))
    else:
        ct(d, 255, "SPIN STEALS ENERGY", font("Black", 92), (255, 255, 255))
        ct(d, 368, "speed  vs  spin", font("Black", 52), (255, 230, 90))
    for i in range(4):
        hl = (T["ringrim"] <= t < T["marb"] and i == 3) or (T["marb"] <= t < T["end"] and i == 1)
        y0 = LANE_Y[i]
        d.rounded_rectangle([60, y0 - 145, W - 60, y0 + 100], radius=30, fill=(255, 255, 255, 95 if hl else 38),
                            outline=(255, 255, 255, 255) if hl else OBJ[i][2] + (160,), width=7 if hl else 3)
        ramp(d, i)
        name, k, col = OBJ[i]
        d.rounded_rectangle([X0 - 10, LANE_Y[i] - 135, X0 + 30 + d.textlength(name, font=font("Black", 40)), LANE_Y[i] - 82], radius=16, fill=col + (235,))
        d.text((X0 + 10, LANE_Y[i] - 131), name, font=font("Black", 40), fill=(255, 255, 255) if i != 3 else (60, 40, 0))
        cx, cy, ang, u = pos(i, t)
        draw_obj(d, i, cx, cy, ang)
        if u >= 1.0 and t < T["why"]:  # finishing badge
            rk = RANK[i]; a = ease((t - (T["go"] + SLOW * TF[i])) / 0.3)
            lab = ["1st", "2nd", "3rd", "4th"][rk] + f"  {TF[i]:.2f} s"
            bx = 560; by = LANE_Y[i] - 137
            d.rounded_rectangle([bx, by, bx + 330, by + 58], radius=18, fill=((255, 215, 0) if rk == 0 else (255, 255, 255)) + (int(240 * a),))
            d.text((bx + 18, by + 6), lab, font=font("Black", 40), fill=(40, 20, 50, int(255 * a)))
        if t >= T["why"]:  # energy split bar
            a = ease((t - T["why"] - 0.15 * i) / 0.6); spin = k / (1 + k)
            bx, by, bw = 560, LANE_Y[i] - 137, 340
            d.rounded_rectangle([bx, by, bx + bw, by + 60], radius=18, fill=(255, 255, 255, int(230 * a)))
            ws = bw * (1 - spin) * a
            d.rounded_rectangle([bx, by, bx + ws, by + 60], radius=18, fill=(255, 200, 40, int(255 * a)))
            d.rounded_rectangle([bx + ws, by, bx + ws + bw * spin * a, by + 60], radius=18, fill=(240, 70, 150, int(255 * a)))
            d.text((bx + 14, by + 10), f"{round(100 * (1 - spin))}%", font=font("Black", 36), fill=(60, 30, 0, int(255 * a)))
            s = f"spin {round(100 * spin)}%"; tw = d.textlength(s, font=font("Black", 32))
            d.text((bx + bw - tw - 12, by + 13), s, font=font("Black", 32), fill=(255, 255, 255, int(255 * a)))
    if t >= T["end"]:
        a = ease((t - T["end"]) / 0.4)
        d.rounded_rectangle([140, 1400, W - 140, 1495], radius=30, fill=(255, 215, 0, int(245 * a)))
        s = "Did you pick the marble?"; tw = d.textlength(s, font=font("Black", 52))
        d.text(((W - tw) / 2, 1418), s, font=font("Black", 52), fill=(60, 20, 60, int(255 * a)))
    ch = None
    for c in chunks:
        if c[0]["start"] - 0.05 <= t <= c[-1]["end"] + 0.25: ch = c
    if ch and t < T["end"]:
        f = font("Black", 52); parts = [w["text"] for w in ch]; total = d.textlength(" ".join(parts), font=f)
        if total > W - 160: f = font("Black", 42); total = d.textlength(" ".join(parts), font=f)
        d.rounded_rectangle([(W - total) / 2 - 30, 1408, (W + total) / 2 + 30, 1498], radius=24, fill=(30, 0, 40, 170))
        x = (W - total) / 2
        for w, s in zip(ch, parts):
            col = (255, 225, 80) if w["start"] <= t <= w["end"] + 0.05 else (255, 255, 255)
            d.text((x, 1424), s, font=f, fill=col); x += d.textlength(s + " ", font=f)
    return im

if __name__ == "__main__":
    print("times", [round(x, 3) for x in TF], "slow", round(SLOW, 2), T, "dur", round(DUR, 2))
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        for s in (0.0, 1.0, T["lock"] + 0.3, T["go"] + 2.5, T["go"] + SLOW * max(TF) + 0.5, T["why"] + 1.5, T["ringrim"] + 1, T["end"] + 0.8):
            frame(s).save(f"{wd}/st_{int(s*10):03d}.png")
        sys.exit()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/voice_fast.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    pings = [(T["go"], 523, 0.25)] + [(T["go"] + SLOW * TF[i], [988, 880, 784, 659][RANK[i]], 0.2) for i in range(4)] + [(T["why"], 659, 0.15), (T["end"], 1047, 0.2)]
    m = synth(DUR, pings, base=174.61, pad_level=0.03, path=f"{wd}/m.wav")
    Lm = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice_fast.wav", "-i", m, "-filter_complex",
                    f"[1:a]adelay={Lm}|{Lm}[v];[2:a]volume=0.25[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/roll_race.mp4"], check=True)
