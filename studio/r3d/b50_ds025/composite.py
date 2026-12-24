"""Composite the washing-machine balance-ring Reel (CAE-B50-DS025): 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps,
overlays (formulas one at a time, labels, karaoke captions), audio = Edge voice + motion-synced procedural SFX, NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
import wmodel as WM
D = os.environ.get("TC", "/home/claude/wm"); W_, H_ = 1080, 1920
TL, RO, WH, GR, INK, SK = (110, 205, 192), (226, 150, 170), (246, 247, 248), (192, 197, 202), (16, 19, 23), (150, 188, 230)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json")) if os.path.exists(f"{D}/labels.json") else None
B = shot_bounds
def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(200 * a),)) if out else None, width=3)
def tag(d, i, key, txt, col, dx, dy, a, ymin=640):
    if not LB: return
    x, y, z = LB[str(min(NF - 1, i))][key]
    if z <= 0 or not (-200 < x < 1280 and -200 < y < 2120) or (ymin > 640 and y < ymin): return
    f = fB(34); tw = d.textlength(txt, font=f); bx = max(76, min(904 - tw, x + dx - tw / 2)); by = max(ymin, min(1290, y + dy)); al = int(240 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (48 if by < y else -6)), fill=INK + (al,), width=4)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (al,), outline=WH + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=INK + (int(218 * a),), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def line(d, y, parts, f, a):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([480 - tw / 2 - 22, y - 8, 480 + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(210 * a),)); ctext(d, y, parts, f, a)
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
NOTES = [(0.0, B[1], "model · slow motion ×20 · wobble drawn ×5"),
         (B[1], B[4], "model run 1: balance ring EMPTY · slow motion ×20 · wobble drawn ×5"),
         (B[4], B[5], "cutaway · liquid tinted for visibility · model, not measurement"),
         (B[5], B[7], "model run 2: 0.6 L salt water · water shown true size · wobble drawn ×5"),
         (B[7], CTA, "model: 15 kg drum + laundry · suspension 2.5 Hz, ζ = 0.2 · not a measurement")]
def counter(d, t, y=590):
    n = rpm(t); line(d, y, [("speed  ", GR), (f"{n:3.0f} RPM", WH)], fB(44), 1.0)
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TL)
    if t < B[1]:                                                                                # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1]); panel(d, (60, 316, 900, 540), a)
        ctext(d, 330, [("WHY NO", WH)], fB(84), a); ctext(d, 430, [("SHAKE?", TL)], fB(90), a)
        a = fade(t, 0.8, B[1])
        if a > 0: tag(d, i, "towel", "one wet towel", RO, -120, 210, a)
    elif t < B[2]:
        a = fade(t, B[1] + 0.1, B[2]); panel(d, (60, 316, 900, 520), a); ctext(d, 330, [("UNBALANCED LOAD", WH)], fB(60), a)
        ctext(d, 414, [("m = 0.5 kg  ·  r = 0.20 m", RO)], fB(56), fade(t, 4.6, B[2]))
        a = fade(t, 3.4, B[2])
        if a > 0: tag(d, i, "towel", "wet towel (model 0.5 kg)", RO, 40, 200, a)
        a = fade(t, 5.6, B[2])
        if a > 0: tag(d, i, "hub", "drum centre", WH, -60, -230, a)
    elif t < B[3]:
        a = fade(t, B[2] + 0.1, B[3]); panel(d, (60, 316, 900, 560), a, SK); ctext(d, 330, [("ω = 2π·n / 60", WH)], fB(76), a)
        ctext(d, 430, [("= 2π·600 / 60 = ", GR), ("62.8 rad/s", TL)], fB(48), fade(t, 8.0, B[3]))
        ctext(d, 494, [("= 10 turns per second", WH)], fB(44), fade(t, 9.3, B[3]))
        counter(d, t)
    elif t < B[4]:
        a = fade(t, B[3] + 0.1, B[4]); panel(d, (60, 316, 900, 620), a, RO); ctext(d, 330, [("F = m r ω²", WH)], fB(84), a)
        ctext(d, 436, [("= 0.5 kg · 0.20 m · (62.8 rad/s)²", GR)], fB(40), fade(t, 12.2, B[4]))
        ctext(d, 484, [("≈ 395 N", RO)], fB(64), fade(t, 13.0, B[4]))
        ctext(d, 562, [("≈ the weight of 40 kg", WH)], fB(36), fade(t, 14.8, B[4]))
        line(d, 650, [("ring empty → wobble ", GR), ("6.8 mm", WH), (" (model)", GR)], fB(38), fade(t, 13.6, B[4]))
        a = arrows(t)
        if a > 0.3: tag(d, i, "arT1", "towel's pull, turns with the drum", RO, -60, 170, a, ymin=740)
    elif t < B[5]:
        a = fade(t, B[4] + 0.1, B[5]); panel(d, (60, 316, 900, 520), a, TL); ctext(d, 330, [("BALANCE RING", WH)], fB(70), a)
        ctext(d, 424, [("sealed · on the basket rim", GR)], fB(44), fade(t, 17.6, B[5]))
        a = fade(t, 17.4, B[5])
        if a > 0: tag(d, i, "cut", "sealed ring (cut open)", WH, -200, -200, a)
        a = fade(t, 19.0, B[5])
        if a > 0: tag(d, i, "cutwater", "salt water, at rest", TL, -160, 200, a)
    elif t < B[6]:
        a = fade(t, B[5] + 0.1, B[6]); n = rpm(t)
        res = n < 155 and n > 1
        panel(d, (60, 316, 900, 540), a, TL)
        if n < 1 or res:
            ctext(d, 330, [("SPIN-UP", WH)], fB(70), a)
            if res: ctext(d, 424, [("below resonance (150 RPM): water not yet opposite", GR)], fB(34), 1.0)
        else:
            ctext(d, 330, [("ABOVE RESONANCE", WH)], fB(64), a); ctext(d, 420, [("spins about the combined", GR)], fB(40), a); ctext(d, 470, [("centre of mass", TL)], fB(44), a)
        counter(d, t)
        a = fade(t, 22.6, B[6])
        if a > 0: tag(d, i, "axis", "spin axis", SK, 220, -200, a)
        a = fade(t, 24.8, B[6])
        if a > 0: tag(d, i, "hub", "drum centre: shifted away from the towel", WH, 60, 230, a, ymin=700)
    elif t < B[7]:
        a = fade(t, B[6] + 0.1, B[7]); panel(d, (60, 316, 900, 560), a, TL)
        ctext(d, 330, [("water collects", WH)], fB(64), a); ctext(d, 414, [("opposite the towel", TL)], fB(64), a)
        ctext(d, 500, [("layer ≈ 11 mm here · ≈ 4 mm at the towel", GR)], fB(34), fade(t, 27.8, B[7]))
        a = arrows2(t)
        if a > 0.3: tag(d, i, "arT2", "towel: m·r = 0.100 kg·m", RO, 80, -180, a, ymin=700); tag(d, i, "arW2", "water: 0.044 kg·m, opposite", TL, 60, 190, a, ymin=700)
        elif fade(t, 27.6, 28.4) > 0: tag(d, i, "far", "thick water layer", TL, 80, -220, fade(t, 27.6, 28.4))
    elif t < CTA:
        a = fade(t, B[7] + 0.1, CTA); panel(d, (60, 316, 900, 580), a, TL)
        ctext(d, 330, [("WOBBLE (this model)", WH)], fB(52), a)
        ctext(d, 404, [("6.8 mm → ", GR), ("3.6 mm", TL)], fB(76), fade(t, 31.8, CTA))
        ctext(d, 500, [("≈ half", WH)], fB(52), fade(t, 33.3, CTA))
        line(d, 1240, [("low speed: water can add to the wobble", GR)], fB(36), fade(t, 34.4, CTA))
        a = fade(t, 36.3, CTA)
        if a > 0: tag(d, i, "spring", "suspension springs + dampers", SK, 160, -470, a)
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((90, 300, 900, 600), 40, fill=INK + (int(228 * a),), outline=TL + (int(220 * a),), width=3)
        ctext(d, 320, [("Add a second towel.", WH)], fB(58), a); ctext(d, 396, [("Where would the", WH)], fB(58), a); ctext(d, 470, [("water go?", TL)], fB(64), a)
        a2 = fade(t, 40.7, DUR + 1, 0.3); pulse = 1 + 0.08 * math.sin((t - 40.7) * 6)
        if a2 > 0:
            d.rounded_rectangle((80, 640, 880, 860), 40, fill=INK + (int(225 * a2),), outline=RO + (int(200 * a2),), width=3)
            ctext(d, 656, [("Thank you!", WH)], fB(66), a2); heart(d, 790, 700, 28 * pulse, (196, 92, 120, int(255 * a2)))
            ctext(d, 740, [("Follow for more · ", WH), ("@campusatlaseurope", TL)], fB(34), a2); ctext(d, 800, [("answer in the comments ↓", GR)], fB(30), a2)
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([480 - tw / 2 - 18, 1502, 480 + tw / 2 + 18, 1540], radius=18, fill=INK + (180,)); ctext(d, 1506, [(note, GR)], fI(24), 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f); x = 480 - tw / 2; y = 1404
            d.rounded_rectangle([x - 26, y - 10, x + tw + 26, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=TL if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def bandnoise(n, lo, hi, seed):
    rng = np.random.default_rng(seed); x = rng.normal(0, 1, n); F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sfx.SR); F[(fr < lo) | (fr > hi)] = 0
    s = np.fft.irfft(F, n); return s / (np.max(np.abs(s)) + 1e-9)
def audio():
    SR = sfx.SR; N = int(DUR * SR); tt = np.arange(N) / SR; buf = np.zeros(N)
    n_ = np.array([rpm(x) for x in tt[::48]]); n_ = np.repeat(n_, 48)[:N]
    liq = np.repeat(np.array([1.0 if liquid(x) else 0.0 for x in tt[::48]]), 48)[:N]
    # motor + drum hum: fundamental at the real spin frequency x 6 (belt/motor harmonics), level follows speed (procedural, ours)
    f0 = n_ / 60.0; ph1 = 2 * np.pi * np.cumsum(f0 * 6) / SR; ph2 = 2 * np.pi * np.cumsum(f0 * 15) / SR
    lvl = np.clip(n_ / 600.0, 0, 1) ** 0.7
    buf += (0.55 * np.sin(ph1) + 0.25 * np.sin(2 * ph1) + 0.12 * np.sin(ph2)) * lvl * 0.10
    buf += bandnoise(N, 80, 900, 3) * lvl * 0.05                                                    # air + drum rumble
    # wobble thump at the on-screen whirl rate (slow motion x20): a soft low pulse once per drawn revolution, stronger when the wobble is large
    st = json.load(open(f"{D}/state.json")) if os.path.exists(f"{D}/state.json") else None
    if st:
        amp = np.repeat(np.array([st[str(min(NF - 1, int(x * FPS)))][1] for x in tt[::48]]), 48)[:N]
        whirl = 2 * np.pi * np.cumsum(n_ / 60.0 / SLOW) / SR
        buf += np.sin(2 * np.pi * 55 * tt) * (0.5 + 0.5 * np.cos(whirl)) ** 6 * np.clip(amp / 8.0, 0, 1.5) * 0.07
    # salt water in the ring: slosh while the speed changes (run 2), gentle trickle while at rest after the cut
    dn = np.abs(np.gradient(n_)) * SR
    wsl = bandnoise(N, 300, 4500, 9) * np.clip(dn / 150.0, 0, 1) * liq * 0.16
    wsl += bandnoise(N, 500, 3000, 11) * liq * ((tt > 16.6) & (tt < 21.0)) * 0.03
    buf += wsl
    ev = [(c - 0.12, "whoosh", {"dur": 0.4}, 0.05) for c in CUTS]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    from scipy.io import wavfile
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf[:len(base)] += base.astype(np.float64) / 32767 * 0.25
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", SR, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.jpg"
            if not os.path.exists(p): p = f"{D}/st/s_{float(s):05.2f}.jpg"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
