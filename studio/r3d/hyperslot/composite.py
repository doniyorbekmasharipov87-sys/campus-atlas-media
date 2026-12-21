"""Composite the hyperbolic-slot Reel: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE, said so in the ledger), native 60 fps, overlays,
audio = voice segments + motion-synced SFX from motion.py, NO music, loudnorm -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from geom import *
from motion import *
D = os.environ.get("HS", "/home/claude/hs"); W_, H_ = 1080, 1920
CY, VI, EM, WH, GR = (0, 229, 255), (190, 130, 255), (0, 245, 160), (242, 244, 248), (168, 172, 180)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[8]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LABELS = [(0, 3.45, "ONE TURNTABLE · ONE ROD"), (3.45, 5.9, "CURVED SLOT"), (5.9, 7.95, "SAME ROD · STRAIGHT SLOT"), (7.95, 10.65, "MACRO VIEW · SLOW MOTION"),
          (10.65, 15.05, "FRONT VIEW · PATH TRACED"), (15.05, 18.4, "ORBIT VIEW · 48 STRAIGHT RODS")]
def fade(t, a, b, r=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / r if a > 0 else 1.0, (b - t) / r))
def ctext(d, y, parts, f, a=1.0, stroke=True):
    tw = sum(d.textlength(s, font=f) for s, _ in parts); x = (W_ - tw) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
@functools.lru_cache(None)
def formula():
    im = Image.new("RGBA", (W_, 130), (0, 0, 0, 0)); gk.tex_row(im, [(r"$r^2 = 5^2 + z^2$", WH), (r"$\;\Rightarrow\;$", GR), (r"$\mathrm{hyperbola}$", EM)], 62, size=50); return im
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 150)); d.text((78, 259), lab, font=f, fill=CY)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA: d.text((W_ - 60 - d.textlength(s, font=f), 260), s, font=f, fill=(150, 154, 162))
    if t < 3.5:
        a = fade(t, 0, 3.5); ctext(d, 306, [("STRAIGHT ROD.", WH)], fB(66), a); ctext(d, 374, [("CURVED SLOT?", CY)], fB(94), a)
    elif t < 5.9: ctext(d, 335, [("IT FITS", EM)], fB(120), fade(t, 3.95, 5.9))
    elif t < T_HIT: ctext(d, 340, [("STRAIGHT SLOT?", WH)], fB(100), fade(t, 5.95, T_HIT))
    elif t < 7.95:
        k = 1 + 0.25 * max(0, 1 - (t - T_HIT) / 0.12); ctext(d, 335, [("BLOCKED", VI)], fB(int(124 * k)), 1.0)
    elif t < 10.65: ctext(d, 335, [("ONE POINT", EM), (" AT A TIME", WH)], fB(80), fade(t, 8.2, 10.65))
    elif t < 13.3:
        a = fade(t, 10.65, 13.3); z = cross_z(phi(t))
        if PZ0 <= z <= ZT and phi(t) < 90:
            f = fB(66); xs = (110, 575)
            for x, (n, v, c) in zip(xs, (("height ", f"{z:+.1f} cm", WH), ("radius ", f"{r_of(z):.1f} cm", EM))):
                d.text((x, 352), n, font=fI(38), fill=GR + (int(255 * a),)); d.text((x + 130, 330), v, font=f, fill=c + (int(255 * a),), stroke_width=3, stroke_fill=(0, 0, 0, 230))
            ctext(d, 420, [("height above the waist · radius from the axis", GR)], fI(28), a, False)
    elif t < 15.05:
        a = fade(t, 13.3, 15.05); im = np.array(formula()); im[..., 3] = (im[..., 3] * a).astype(np.uint8); o.alpha_composite(Image.fromarray(im), (0, 312))
        ctext(d, 442, [("rod leans 45° · nearest point 5 cm from the axis", GR)], fI(30), a, False)
    elif t < 18.4:
        a = fade(t, 15.2, 18.4); ctext(d, 325, [("STRAIGHT RODS", WH)], fB(72), a); ctext(d, 400, [("CURVED TOWER", CY)], fB(72), a)
        
        a = fade(t, 16.2, 18.4); s = "first hyperboloid tower: Vladimir Shukhov, 1896"; tw = d.textlength(s, font=fI(30)); d.rounded_rectangle([540 - tw / 2 - 20, 488, 540 + tw / 2 + 20, 534], radius=20, fill=(0, 0, 0, int(190 * a)))
        ctext(d, 492, [(s, WH)], fI(30), a, False)
    if t >= CTA:
        a = fade(t, CTA, 21.9, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Follow", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    if 3.5 <= t < 18.3:
        d.rounded_rectangle([110, 1492, 970, 1532], radius=18, fill=(0, 0, 0, 170))
        ctext(d, 1497, [("rigid-body geometry · slot = rod + 0.2 cm clearance · speed varied for clarity", GR)], fI(23), 0.95, False)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.25:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f); x = (W_ - tw) / 2; y = 1400
            d.rounded_rectangle([x - 26, y - 10, x + tw + 26, y + 76], radius=24, fill=(6, 6, 8, 205))
            for w in ch: d.text((x, y), w["text"], font=f, fill=EM if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def audio():
    ev = []; prev = None
    for n in range(int(DUR * 600)):                                   # one soft tick for every table tooth that meshes with the pinion
        t = n / 600; k = math.floor(phi(t) * 96 / 360)
        if prev is not None and k != prev and not any(abs(t - c) < 0.004 for c in CUTS) and not (T_HIT < t < CUTS[1]): ev.append((t, "gear_tick", {"size": 0.55}, 0.09))
        prev = k
    ev += [(T_IN - 0.15, "whoosh", {"dur": 0.6}, 0.30), (T_IN, "glass_ping", {"size": 0.25}, 0.10), (5.1, "whoosh", {"dur": 0.7}, 0.26)]
    ev += [(T_HIT, "metal_hit", {"size": 0.9}, 1.0), (T_HIT, "thud", {"mass": 0.8}, 0.55)] + [(T_HIT + k / 6.4, "metal_hit", {"size": 0.7, "hardness": 0.6}, 0.35 * math.exp(-6 * k / 6.4)) for k in (1, 2, 3)]
    ev += [(c, "whoosh", {"dur": 0.45}, 0.16) for c in (5.75, 7.8, 10.5, 14.9)]
    ev += [((15.35 if fam == 0 else 16.75) + 0.045 * k + 0.40, "metal_hit", {"size": 0.12 + 0.012 * (k % 7), "hardness": 0.5}, 0.13) for fam in (0, 1) for k in range(fam == 0, NR)]
    ev += [(21.2, "whoosh", {"dur": 0.75}, 0.25)]
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds=[(0, T_HIT, "roll", {"speed": 0.25}, 0.035), (CUTS[1], DUR, "roll", {"speed": 0.25}, 0.035)])
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.34[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "18M", "-bufsize", "36M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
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
            if not os.path.exists(p): p = f"{D}/lo/f_{i // 8 * 8:04d}.jpg"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
