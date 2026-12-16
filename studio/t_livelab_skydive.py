"""LIVE LAB: first 10 s of a skydive, with air drag vs without. Real-time 10 s simulation, live numbers and graphs.
Model: a = g - k v^2, k = g / vt^2, vt = 55 m/s (belly-to-earth, ~200 km/h), m = 80 kg, constant air density."""
import math, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
VT, G, M = 55.0, 9.81, 80.0
INTRO = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0   # seconds of real-footage opening
T0, TS = INTRO + 0.2, 10.0
A0 = T0 + TS + 0.3           # answer voice start
QSPEED, ASPEED = 1.15, 1.1
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
DUR = A0 + dur(f"{wd}/a.mp3") / ASPEED + 1.2

v = lambda t: VT * math.tanh(G * t / VT)
d = lambda t: (VT * VT / G) * math.log(math.cosh(G * t / VT))
a = lambda t: G - G * (v(t) / VT) ** 2
v0 = lambda t: G * t
d0 = lambda t: 0.5 * G * t * t

PAPER, INK, ORG, RED, GRN, GRID = (247, 242, 230), (25, 40, 80), (230, 110, 30), (205, 50, 60), (30, 140, 90), (220, 212, 195)
f = lambda w, s: font(w, s)

import numpy as np
from PIL import ImageFilter
def _bg():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([18, 70, 160]), np.array([140, 210, 245])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)
    im = Image.fromarray(g)
    cl = Image.new("L", (W, H), 0); cd = ImageDraw.Draw(cl)
    import random as _r; r = _r.Random(7)
    for _ in range(26):
        x, yy, w = r.randint(-100, W), r.randint(600, 1100), r.randint(120, 300)
        cd.ellipse([x, yy, x + w, yy + w * 0.45], fill=r.randint(120, 220))
    cl = cl.filter(ImageFilter.GaussianBlur(18))
    im.paste((255, 255, 255), (0, 0), cl)
    return im
BG = _bg()

def diver(dr, x, y, s, col, dashed=False):
    # belly-to-earth, arms and legs spread (seen from the side, slightly above)
    if dashed:
        dr.ellipse([x - 14 * s, y - 8 * s, x + 14 * s, y + 8 * s], outline=col, width=3)
        return
    dr.ellipse([x + 18 * s, y - 6 * s, x + 30 * s, y + 6 * s], fill=col)                 # head
    dr.rounded_rectangle([x - 16 * s, y - 6 * s, x + 18 * s, y + 6 * s], radius=int(5 * s), fill=col)  # body
    dr.line([x + 12 * s, y, x + 26 * s, y - 16 * s], fill=col, width=int(4 * s))       # arm
    dr.line([x + 12 * s, y, x + 30 * s, y + 12 * s], fill=col, width=int(4 * s))
    dr.line([x - 14 * s, y, x - 32 * s, y - 14 * s], fill=col, width=int(4 * s))       # legs
    dr.line([x - 14 * s, y, x - 30 * s, y + 14 * s], fill=col, width=int(4 * s))

def frame(t):
    ts = min(max(t - T0, 0.0), TS)
    im = BG.copy(); dr = ImageDraw.Draw(im, "RGBA")
    dr.rounded_rectangle([40, 225, W - 40, 485], radius=30, fill=(255, 255, 255, 225))
    dr.rounded_rectangle([535, 490, W - 40, 1085], radius=30, fill=(255, 255, 255, 215))
    dr.rounded_rectangle([40, 1100, W - 40, 1430], radius=30, fill=(255, 255, 255, 225))
    # title + assumptions
    def ct(y, s, fo, col):
        tw = dr.textlength(s, font=fo); dr.text(((W - tw) / 2, y), s, font=fo, fill=col)
    ct(250, "First 10 seconds of a skydive:", f("Bold", 62), INK)
    ct(325, "490 metres, or about 345?", f("Bold", 74), RED)
    ct(415, "model: 80 kg, belly-to-earth, top speed 55 m/s (≈200 km/h)", f("Medium", 26), INK)
    ct(447, "same air density all the way · shown in real time", f("Medium", 26), INK)
    # ---- altitude ruler (left) ----
    X0, Y0, Y1 = 90, 500, 1060           # 4000 m at Y0 → 3450 m at Y1
    sc = (Y1 - Y0) / 550.0
    dr.line([X0, Y0, X0, Y1], fill=(255, 255, 255), width=4)
    for m_ in range(0, 551, 50):
        y = Y0 + m_ * sc; dr.line([X0, y, X0 + (22 if m_ % 100 == 0 else 12), y], fill=(255, 255, 255), width=3)
        if m_ % 100 == 0: dr.text((X0 + 28, y - 14), f"{4000 - m_} m", font=f("Bold", 24), fill=(255, 255, 255))
    ya, yb = Y0 + d(ts) * sc, Y0 + d0(ts) * sc
    dr.line([X0 + 150, Y0, X0 + 150, ya], fill=(255, 200, 60), width=4)
    dr.line([X0 + 300, Y0, X0 + 300, min(yb, Y1)], fill=RED, width=2)
    diver(dr, X0 + 150, ya, 1.8, (255, 120, 40))
    if yb <= Y1: diver(dr, X0 + 300, yb, 1.6, RED, dashed=True)
    dr.text((X0 + 105, Y1 + 10), "with air", font=f("Bold", 28), fill=(255, 255, 255))
    dr.text((X0 + 255, Y1 + 10), "no air", font=f("Bold", 28), fill=(255, 220, 220))
    # ---- live numbers (right) ----
    xr = 560
    rows = [("time", f"{ts:4.1f} s", INK), ("speed", f"{v(ts) * 3.6:5.0f} km/h", INK),
            ("acceleration", f"{a(ts) / G:4.2f} g", ORG), ("fallen, with air", f"{d(ts):5.0f} m", GRN),
            ("fallen, no air", f"{math.floor(d0(ts)):5d} m", RED)]
    for i, (lab, val, col) in enumerate(rows):
        y = 500 + i * 88
        dr.text((xr, y), lab, font=f("Medium", 28), fill=INK)
        dr.text((xr, y + 30), val, font=f("Bold", 56), fill=col)
    # drag vs weight bar
    yb_ = 990; Wt = M * G; Dg = M * (G - a(ts))
    dr.text((xr, yb_ - 40), "air drag vs weight", font=f("Medium", 28), fill=INK)
    dr.rectangle([xr, yb_, xr + 440, yb_ + 26], outline=INK, width=2)
    dr.rectangle([xr, yb_, xr + 440 * Dg / Wt, yb_ + 26], fill=ORG)
    dr.text((xr, yb_ + 34), f"{Dg:4.0f} N of {Wt:3.0f} N", font=f("Bold", 30), fill=INK)
    # ---- graphs (bottom) ----
    def graph(x0, y0, w, h, fn_real, fn_vac, ymax, label, unit):
        dr.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=2)
        dr.text((x0 + 8, y0 + 6), label, font=f("Bold", 26), fill=INK)
        dr.text((x0 + w - 60, y0 + h + 6), "10 s", font=f("Medium", 22), fill=INK)
        dr.text((x0 + 8, y0 + 36), unit, font=f("Medium", 22), fill=INK)
        for fn, col, dash in ((fn_vac, RED, True), (fn_real, GRN, False)):
            pts = [(x0 + w * (k / 100), y0 + h - h * min(fn(TS * k / 100), ymax) / ymax) for k in range(0, 101)]
            n = int(100 * ts / TS) + 1
            for k in range(1, n):
                if dash and k % 4 >= 2: continue
                dr.line([pts[k - 1], pts[k]], fill=col, width=4)
        cx = x0 + w * ts / TS; dr.line([cx, y0, cx, y0 + h], fill=ORG, width=2)
    graph(70, 1110, 450, 300, lambda t: v(t) * 3.6, lambda t: v0(t) * 3.6, 360, "speed", "km/h")
    graph(560, 1110, 450, 300, d, d0, 500, "distance fallen", "m")
    # result stamp
    if t >= T0 + TS:
        u = ease((t - T0 - TS) / 0.4)
        dr.rounded_rectangle([140, 1040 - 10, W - 140, 1100], radius=20, fill=GRN)
        ct(1040, f"≈ {d(TS):.0f} m · air took ≈ {math.floor(d0(TS)) - round(d(TS))} m away", f("Bold", 40), (255, 255, 255))
    ct(1450, "@campusatlaseurope · shown in real time", f("Bold", 28), (255, 255, 255))
    return im

CLIP = None
def intro_frame(t):
    global CLIP
    if CLIP is None:
        CLIP = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", f"{wd}/clip.mp4", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    raw = CLIP.stdout.read(W * H * 3)
    im = Image.frombytes("RGB", (W, H), raw); dr = ImageDraw.Draw(im, "RGBA")
    dr.rounded_rectangle([40, 225, W - 40, 420], radius=30, fill=(0, 0, 0, 140))
    def ct(y, s, fo, col):
        tw = dr.textlength(s, font=fo); dr.text(((W - tw) / 2, y), s, font=fo, fill=col)
    ct(250, "First 10 seconds of a skydive:", f("Bold", 62), (255, 255, 255))
    ct(325, "490 metres, or about 345?", f("Bold", 74), (255, 210, 60))
    return im

if __name__ == "__main__":
    _frame = frame
    frame = lambda t: intro_frame(t) if t < INTRO else _frame(t)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    ticks = [(T0 + s, 330 + 22 * s, 0.10) for s in range(0, 11)]
    music = synth(DUR, ticks, chord_at=T0 + TS, base=98, pad_level=0.03, path=f"{wd}/m.wav")
    q, an = int(0.4 * 1000), int(A0 * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/q.mp3", "-i", f"{wd}/a.mp3", "-i", music, "-filter_complex",
                    f"[1:a]atempo={QSPEED},adelay={q}|{q}[q];[2:a]atempo={ASPEED},adelay={an}|{an}[an];[3:a]volume=0.4[m];"
                    f"[q][an][m]amix=inputs=3:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/livelab_skydive.mp4"], check=True)
    for s in (T0 + 3.0, T0 + 8.0, DUR - 2):
        _frame(s).save(f"{wd}/st_{int(s*10):03d}.png")
    print(DUR, d(TS), d0(TS))
