"""TRAP QUIZ (Instagram): 1 big lift vs 2 lifts together vs 2 lifts spread apart.
Model: passengers arrive at random, everyone fits, each lift returns every 60 s. Average wait = half the gap between cars:
A (1 car / 60 s) = 30 s, B (2 cars together = 1 car / 60 s) = 30 s, C (2 cars spread, 1 car / 30 s) = 15 s.
Animation runs 20x faster than real time (60 s -> 3 s). Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe words)."""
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
def at(tok, after=0.0):
    for w in words:
        if w["start"] >= after and w["text"].lower().rstrip(".,;:?!") == tok: return w["start"]
    raise KeyError(tok)
T = dict(which=at("which"), A=at("a"), B=at("b"), C=at("c"), each=at("each"), c3=at("three"))
T.update(c2=at("two", T["c3"]), c1=at("one", T["c3"]), tie=at("tie"), n30=at("30"), spread=at("spread", 25), n15=at("15"),
         half=at("half"), buses=at("buses"), send=at("send"))
DUR = words[-1]["end"] + 1.6

INK, RED, GREEN, WHITE = (25, 30, 60), (230, 40, 60), (25, 160, 90), (255, 255, 255)
COLS = [(240, 90, 40), (40, 120, 240), (235, 60, 140), (30, 170, 120), (250, 190, 30), (140, 80, 220)]
fT, fB, fO, fC, fS = font("Bold", 92), font("Bold", 54), font("Bold", 46), font("Bold", 58), font("Medium", 32)
GROUPS = [dict(L="A", name="1 big", x0=90, cars=[(0.0, 230)], col=(240, 110, 30)),
          dict(L="B", name="2 together", x0=410, cars=[(0.0, 110), (0.0, 110)], col=(40, 120, 240)),
          dict(L="C", name="2 spread", x0=730, cars=[(0.0, 110), (0.5, 110)], col=(30, 165, 100))]
WAIT = ["30 s", "30 s", "15 s"]
P = 3.0  # one lift round trip in video seconds (= 60 s real)
TOPS, LOBBY = 560, 1080  # shaft top / lobby floor y

def gradient():
    y = np.linspace(0, 1, H)[:, None]
    top, mid, bot = np.array([90, 200, 255]), np.array([200, 240, 255]), np.array([255, 225, 90])
    g = np.where(y < 0.5, top * (1 - 2 * y) + mid * 2 * y, mid * (2 - 2 * y) + bot * (2 * y - 1))
    im = Image.fromarray(g[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(3)
    for _ in range(50):
        x, y0, r = rnd.randint(0, W), rnd.randint(440, 1450), rnd.randint(6, 20)
        d.ellipse([x - r, y0 - r, x + r, y0 + r], fill=(255, 255, 255, 60))
    return im.filter(ImageFilter.GaussianBlur(3))
BGI = gradient()

# same random arrival stream for all three lobbies (fair comparison)
rnd = random.Random(11); ARR = []; tt = 0.0
while tt < 200: tt += rnd.expovariate(1.6); ARR.append((tt, rnd.choice(COLS)))

def car_y(t, phase):
    """lift position 0 (lobby) .. 1 (top); dwells at lobby for 12% of the trip."""
    u = ((t / P) + phase) % 1.0
    if u < 0.12: return 0.0
    v = (u - 0.12) / 0.88
    return math.sin(math.pi * v) ** 1.4
def last_pickup(t, phase):
    """time of the most recent lobby departure (start of dwell) <= t"""
    k = math.floor(t / P + phase); return (k - phase) * P

def person(d, x, y, col, s=1.0):
    d.ellipse([x - 11 * s, y - 52 * s, x + 11 * s, y - 30 * s], fill=(250, 205, 170))
    d.rounded_rectangle([x - 14 * s, y - 30 * s, x + 14 * s, y], radius=int(8 * s), fill=col)

def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)
def badge(d, y, s, f, bg, fg=WHITE, border=None):
    tw = d.textlength(s, font=f); box = [(W - tw) / 2 - 34, y - 12, (W + tw) / 2 + 34, y + f.size + 24]
    if border: d.rounded_rectangle([box[0] - 8, box[1] - 8, box[2] + 8, box[3] + 8], radius=34, fill=border)
    d.rounded_rectangle(box, radius=28, fill=bg); ctext(d, y, s, f, fg)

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

def hook_scene(d, im, t):
    # one big glossy lift door in the centre, people rushing in
    x0, x1, y0, y1 = 290, 790, 520, 1150
    d.rounded_rectangle([x0 - 30, y0 - 30, x1 + 30, y1], radius=30, fill=(245, 120, 40))
    d.rounded_rectangle([x0 - 12, y0 - 12, x1 + 12, y1], radius=20, fill=(255, 170, 70))
    gap = 18 + 60 * (0.5 + 0.5 * math.sin(t * 2.2))
    for side in (0, 1):
        a, b = (x0, (x0 + x1) / 2 - gap / 2) if side == 0 else ((x0 + x1) / 2 + gap / 2, x1)
        for k in range(14):
            c = int(200 + 40 * math.sin(k / 13 * math.pi + side))
            d.rectangle([a + (b - a) * k / 14, y0, a + (b - a) * (k + 1) / 14 + 1, y1], fill=(c - 20, c - 5, c + 10))
    d.rectangle([(x0 + x1) / 2 - gap / 2, y0, (x0 + x1) / 2 + gap / 2, y1], fill=(255, 245, 200))
    d.rounded_rectangle([470, 430, 610, 500], radius=16, fill=INK); ctext(d, 436, "▼ 1", font("Bold", 50), (255, 80, 80))
    for i in range(10):  # people running towards the door
        side = -1 if i % 2 else 1; sp = 260 + 40 * (i % 3)
        x = (W / 2 + side * (620 - ((t * sp + i * 90) % 460))); y = 1240 + (i % 3) * 18
        person(d, x, y + 4 * math.sin(t * 14 + i), COLS[i % len(COLS)], 1.4)

def lift_scene(d, t, show_ans):
    for gi, g in enumerate(GROUPS):
        x0 = g["x0"]; w = 260
        active = t >= T[g["L"]]
        d.rounded_rectangle([x0, 455, x0 + w, 535], radius=22, fill=g["col"] if active else (255, 255, 255, 150))
        ctext(d, 466, f"{g['L']}: {g['name']}", font("Bold", 40), WHITE if active else INK, x=x0 + w / 2)
        # building block
        d.rounded_rectangle([x0, TOPS, x0 + w, LOBBY + 10], radius=12, fill=(255, 255, 255, 170))
        for f in range(1, 5):
            yy = LOBBY - f * (LOBBY - TOPS) / 4.4; d.line([(x0 + 8, yy), (x0 + w - 8, yy)], fill=(200, 210, 230), width=3)
        n = len(g["cars"]); xs = [x0 + w / 2] if n == 1 else [x0 + w * 0.3, x0 + w * 0.7]
        picks = []
        for (ph, cw), cx in zip(g["cars"], xs):
            cw2 = cw if n == 1 else 100
            yb = LOBBY - car_y(t, ph) * (LOBBY - TOPS - 170)
            d.line([(cx, TOPS), (cx, yb - 150)], fill=(90, 100, 130), width=3)
            d.rounded_rectangle([cx - cw2 / 2, yb - 150, cx + cw2 / 2, yb], radius=14, fill=g["col"])
            d.rounded_rectangle([cx - cw2 / 2 + 10, yb - 138, cx + cw2 / 2 - 10, yb - 12], radius=10, fill=(255, 255, 255, 90))
            picks.append(last_pickup(t, ph))
        # queue: people who arrived after the latest departure wait
        lp = max(picks); q = [c for (ta, c) in ARR if lp < ta <= t]
        for k, c in enumerate(q[:9]):
            person(d, x0 + 22 + k * 27, LOBBY + 62, c, 0.85)
        d.rectangle([x0, LOBBY + 10, x0 + w, LOBBY + 16], fill=INK)
        if show_ans and t >= T["n30"] - 0.2 + (0.0 if gi < 2 else T["n15"] - T["n30"]):
            ok = gi == 2; y = 1160
            d.rounded_rectangle([x0 + 10, y, x0 + w - 10, y + 120], radius=24, fill=GREEN if ok else RED)
            ctext(d, y + 8, "avg wait", font("Bold", 34), WHITE, x=x0 + w / 2)
            ctext(d, y + 48, WAIT[gi], font("Bold", 58), WHITE, x=x0 + w / 2)
        elif not show_ans:
            ctext(d, LOBBY + 110, f"waiting: {len(q)}", font("Bold", 36), INK, x=x0 + w / 2)

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    if t < T["which"]:
        badge(d, 268, "2 LIFTS = SLOWER?", fT, WHITE, fg=RED, border=RED)
        hook_scene(d, im, t)
    else:
        if t < T["tie"]:
            ctext(d, 250, "Which lobby waits longest?", fB, INK); badge(d, 330, "Comment A, B or C!", font("Bold", 64), RED)
        elif t < T["half"]:
            ctext(d, 250, "A and B tie!", fB, INK); badge(d, 330, "2 together = 1 big", font("Bold", 64), GREEN)
        else:
            ctext(d, 250, "The rule:", fB, INK); badge(d, 330, "avg wait = gap ÷ 2", font("Bold", 64), GREEN)
        lift_scene(d, t, t >= T["tie"])
        ctext(d, 1298, "1 lift trip = 60 s · shown 20× faster", font("Medium", 30), (60, 70, 100))
        for n, t0 in ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])):
            if t0 <= t < t0 + 1.0:
                u = (t - t0) / 1.0; cx, cy = W / 2, 800
                d.ellipse([cx - 95, cy - 95, cx + 95, cy + 95], fill=WHITE)
                d.arc([cx - 95, cy - 95, cx + 95, cy + 95], -90, -90 + 360 * (1 - u), fill=RED, width=16)
                ctext(d, cy - 66, str(n), font("Bold", 120), INK, x=cx)
        if t >= T["buses"] - 0.2 and t < T["send"]:
            d.rounded_rectangle([140, 720, W - 140, 900], radius=30, fill=WHITE)
            ctext(d, 745, "Buses in pairs?", fB, INK); ctext(d, 815, "same trap: double wait", fO, RED)
    caption(d, t)
    ctext(d, 1495, "@campusatlaseurope", fS, (40, 70, 110))
    return im

if __name__ == "__main__":
    out = f"{wd}/trapquiz_lifts.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/voice_fast.wav"], check=True)
    if "--stills" not in sys.argv:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
        for k in range(int(DUR * FPS)):
            p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
        pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("tie", 784), ("n15", 660))]
        music = synth(DUR, pings, base=146.83, pad_level=0.035, path=f"{wd}/music.wav")
        L = int(LEAD * 1000)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice_fast.wav", "-i", music, "-filter_complex",
                        f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.8, T["C"] + 0.5, T["c2"] + 0.3, T["n30"] + 0.5, T["n15"] + 0.5, T["half"] + 0.5, T["buses"] + 0.5):
        frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, {k: round(v, 2) for k, v in T.items()})
