"""Overlays, bloom, karaoke captions and audio for the coin-rotation Short. python3 composite.py audio | still t1,.. | video out.mp4
Upscales the 540x960 Cycles frames to 1080x1920. Audio: Edge voice + event-synced gear ticks (one per tooth pair), no music, -14 LUFS."""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]
import glowkit as gk, sfx
from scipy.io import wavfile
from timeline import *
D = "/home/claude/w"; W, H, FPS = 1080, 1920, 60; NF = int(T_END * FPS)
EM, VI, WH, GR, CY = (0, 245, 160), (190, 140, 255), (242, 244, 248), (160, 164, 172), (0, 229, 255)
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)
SEG = [("a", 0.05), ("b", 4.62), ("c", 10.0), ("d", 15.6), ("e", 19.0), ("f", 21.45), ("g", 26.45)]
NCUT = [(0.05, 0.74), (0.74, 1.42), (1.42, 2.18), (2.18, 2.75)]          # One / Two / Three / Four in v/n
NUM = [(k, T_COUNT + (k + 1) * LAP / 4) for k in range(4)] + [(k, R0 + k + 1.0) for k in range(3)]
WORDS = []
for k, t0 in SEG: WORDS.append([dict(w, start=w["start"] + t0, end=w["end"] + t0) for w in json.load(open(f"{D}/v/{k}/w.json"))["words"]])
CHUNKS = []
for ws in WORDS:
    cur = []
    for w in ws:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
def at(tok, seg): return next(w["start"] for w in WORDS["abcdefg".index(seg)] if w["text"].lower().strip(".,!?:") == tok)
LABELS = [(0, 4.4, "ORBIT VIEW"), (4.4, T_B, "TOP VIEW · CAMERA DIRECTION FIXED"), (T_B, R0, "RIM UNROLLED"), (R0, B0, "TRACKING VIEW"), (B0, T_E, "RIM BENT BACK"),
          (T_E, T_C, "ORBIT · EXPLODED VIEW"), (T_C, T_G, "ILLUSTRATIVE MODEL · 3 DAYS PER LAP")]


@functools.lru_cache(maxsize=None)
def tex(i):
    P = [[(r"$2\pi R = 3\times 2\pi r$", WH)], [(r"$N = \frac{R}{r} + 1 = 3 + 1 = $", WH), (r"$4$", EM)], [(r"$365.24 + 1 = $", WH), (r"$366.24$", EM)]][i]
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); gk.tex_row(im, P, 64, size=52); return im


def ctext(d, y, parts, f, a=1.0):
    x = (W - sum(d.textlength(s, font=f) for s, _ in parts)) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18), stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
def fade(t, a, b, r=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / r if a > 0 else 1.0, (b - t) / r))
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def overlay(t):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    def form(i, y, a):
        im = tex(i)
        if a < 1: q = np.array(im); q[..., 3] = (q[..., 3] * a).astype(np.uint8); im = Image.fromarray(q)
        o.alpha_composite(im, (0, y))
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 252, 96 + tw, 298], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 130)); d.text((78, 261), lab, font=f, fill=CY)
    if t < 4.4:
        a = fade(t, 0, 4.4); ctext(d, 318, [("1 LAP = HOW MANY TURNS?", WH)], fB(62), a); ctext(d, 390, [("3", VI), ("  or  ", WH), ("4", EM), (" ?", WH)], fB(120), a)
        if t > 0.9: d.rounded_rectangle([190, 1292, 890, 1346], 24, fill=(0, 0, 0, int(170 * fade(t, 0.9, 4.4)))); ctext(d, 1298, [("big gear locked · 3× the radius (36 : 12 teeth)", GR)], fI(32), fade(t, 0.9, 4.4))
    elif t < 9.5: ctext(d, 330, [("arrow ", WH), ("up again", EM), (" = 1 turn", WH)], fB(60), fade(t, 4.55, 9.5, 0.12))
    elif t < T_B: ctext(d, 315, [("4 TURNS!", EM)], fB(int(120 + 16 * math.exp(-8 * (t - 9.5)))))
    elif t < R0:
        d.rounded_rectangle([170, 304, 910, 512], 34, fill=(4, 4, 7, int(225 * fade(t, at("rim", "c") + 0.1, R0 + 1))))
        ctext(d, 318, [("rim = ", WH), ("3 small circles", EM)], fB(62), fade(t, at("rim", "c") + 0.1, R0)); form(0, 385, fade(t, at("only", "c"), R0))
    elif t < T_E:
        d.rounded_rectangle([170, 304, 910, 522], 34, fill=(4, 4, 7, 238), outline=CY + (60,), width=2)
        n = turns(t); c = EM if n > 3.995 else WH; ctext(d, 308, [("turns: ", GR), (f"{n:4.2f}", c)], fB(84), fade(t, R0, T_E))
        if t < B0 + 0.1: ctext(d, 415, [("straight track → exactly ", WH), ("3", VI)], fB(48), fade(t, R0 + 0.3, B0 + 0.1))
        elif t < at("adds", "d"): ctext(d, 415, [("the track turns ", WH), ("360°", EM)], fB(48), fade(t, B0 + 0.1, at("adds", "d")))
        else: form(1, 395, fade(t, at("adds", "d"), T_E))
    elif t < T_C:
        a = fade(t, T_E, T_C); ctext(d, 318, [("1982 SAT", VI)], fB(84), a); ctext(d, 420, [("choices:  3/2   3   6   9/2   9", WH)], fB(46), a)
        if t > at("wrong", "e") - 0.2: ctext(d, 484, [("4 was missing!", EM)], fB(46), fade(t, at("wrong", "e") - 0.2, T_C))
    elif t < T_G:
        ctext(d, 318, [("365 days", WH), ("  →  ", GR), ("366 spins", EM)], fB(66), fade(t, at("three", "f"), T_G)); form(2, 392, fade(t, at("but", "f"), T_G))
        if t > at("but", "f"): ctext(d, 508, [("spins per year (sidereal days)", GR)], fI(32), fade(t, at("but", "f"), T_G))
    if T_COUNT <= t < T_C: ctext(d, 1466, [("no slip · one turn = arrow points the same way as the start · involute teeth", GR)], fI(24), 0.95)
    elif T_C <= t < T_G: ctext(d, 1466, [("sizes, distances and day count not to scale · same rolling rule: +1 per lap", GR)], fI(24), 0.95)
    if t >= T_G:
        a = min(1.0, (t - T_G) / 0.35); d.rounded_rectangle((150, 300, 930, 600), 40, fill=(8, 8, 10, int(210 * a)), outline=EM + (int(220 * a),), width=3)
        ctext(d, 326, [("Thank you!", WH)], fB(80), a); heart(d, 845, 372, 34 * (1 + 0.08 * math.sin((t - T_G) * 6)), (157, 78, 221, int(255 * a)))
        ctext(d, 440, [("Like + ", WH), ("Subscribe", EM)], fB(70), a); ctext(d, 532, [("CAMPUS ATLAS EUROPE", CY)], fB(34), a)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f); x = (W - tw) / 2; y = 1380
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + 74], radius=24, fill=(6, 6, 8, 215))
            for j, w in enumerate(ch): d.text((x, y), w["text"], font=f, fill=EM if w["start"] <= t < (ch[j + 1]["start"] if j + 1 < len(ch) else w["end"] + 0.1) else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    for k, t0 in NUM:                                                    # counted numbers as captions
        if t0 <= t <= t0 + 0.62:
            s = ("One", "Two", "Three", "Four!")[k]; f = fB(64); tw = d.textlength(s, font=f); d.rounded_rectangle([(W - tw) / 2 - 30, 1372, (W + tw) / 2 + 30, 1456], radius=26, fill=(6, 6, 8, 215)); d.text(((W - tw) / 2, 1374), s, font=f, fill=EM)
    f = fI(24); s = "@campusatlaseurope"; d.text(((W - d.textlength(s, font=f)) / 2, 1498), s, font=f, fill=(120, 124, 132)); return o


def frame(i):
    t = i / FPS; im = Image.open(f"{D}/fr/f_{i:04d}.jpg").convert("RGB")
    sm = np.asarray(im.resize((270, 480), Image.BILINEAR), np.float32); hot = Image.fromarray(np.clip((sm - 110) * 0.9, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32); b = np.asarray(hot, np.float32) * 0.42; im = Image.fromarray((255 - (255 - a) * (255 - b) / 255).astype(np.uint8)).convert("RGBA")
    im.alpha_composite(overlay(t)); return im.convert("RGB")


def audio():
    ev = []; rng = np.random.default_rng(3)
    tick = lambda t, g=0.22: ev.append((t, "gear_tick", {"size": float(rng.uniform(0.45, 0.65))}, g * float(rng.uniform(0.8, 1.15))))
    per = LAP / 36                                                       # one tooth pair every LAP/36 s: a planet tooth is centred at phi = k*10 deg
    for k in range(-40, 37):
        t = T_COUNT + k * per
        if 0 <= t < T_B: tick(t)
    for k in range(37): tick(R0 + (R1 - R0) * k / 36, 0.24)
    for k in range(1000):
        t = T_E + k * per
        if t >= T_END: break
        if t < T_C - 0.05 and explode(t) < 0.05 or t >= T_G: tick(t, 0.2)
    for k, t in NUM: ev.append((t, "metal_hit", {"size": 0.22 + 0.06 * k}, 0.30 if k < 3 else 0.42))
    ev += [(U0, "whoosh", {"dur": U1 - U0}, 0.34), (U0, "metal_hit", {"size": 0.5}, 0.25), (B0, "whoosh", {"dur": B1 - B0}, 0.38), (B1, "metal_hit", {"size": 0.4, "hardness": 1.3}, 0.5), (B1 + 0.02, "gear_tick", {"size": 0.3}, 0.4),
           (T_E + 0.1, "whoosh", {"dur": 0.8}, 0.3), (T_E + 0.12, "metal_hit", {"size": 0.15}, 0.3), (T_C - 0.12, "metal_hit", {"size": 0.3, "hardness": 1.2}, 0.42), (T_C, "whoosh", {"dur": 1.2}, 0.25), (T_G - 0.1, "whoosh", {"dur": 0.8}, 0.25)]
    s = wavfile.read(sfx.track(T_END, ev, f"{D}/sfx.wav"))[1]
    n = wavfile.read(sfx.track(1, [(0, "gear_tick", {})], f"{D}/x.wav"))[0]
    inp, fl, lab = [], [], []
    def add(path, t0, trim=None):
        k = len(inp) // 2; inp.extend(["-i", path]); tr = f"atrim={trim[0]}:{trim[1]},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={trim[1]-trim[0]-0.05:.3f}:d=0.05," if trim else ""
        fl.append(f"[{k}:a]{tr}aresample=48000,adelay={int(t0*1000)}|{int(t0*1000)}[v{k}]"); lab.append(f"[v{k}]")
    for k, t0 in SEG: add(f"{D}/v/{k}/voice.mp3", t0)
    for k, t0 in NUM: add(f"{D}/v/n/voice.mp3", t0 - 0.18, NCUT[k])
    k = len(inp) // 2; inp.extend(["-i", f"{D}/sfx.wav"])
    fc = ";".join(fl) + f";{''.join(lab)}amix=inputs={len(lab)}:duration=longest:normalize=0,apad=whole_dur={T_END}[v];[{k}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{T_END}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", fc, "-ar", "48000", "-ac", "2", f"{D}/raw.wav"], check=True)
    m = json.loads("{" + subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{D}/raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("{", 1)[1].split("}")[0] + "}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/raw.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}", "-ar", "48000", f"{D}/mix.wav"], check=True); print(m["input_i"])


def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS))
            if os.path.exists(f"{D}/fr/f_{i:04d}.jpg"): im = frame(i)
            else: im = Image.new("RGBA", (W, H), (20, 20, 24, 255)); im.alpha_composite(overlay(float(s))); im = im.convert("RGB")
            im.save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
