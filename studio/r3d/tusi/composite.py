"""Composite the Tusi-couple Reel: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
audio = voice segments + motion-synced SFX from motion.py, NO music, loudnorm -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from geom import *
from motion import *
D = os.environ.get("TC", "/home/claude/tc"); W_, H_ = 1080, 1920
CY, VI, EM, WH, GR = (0, 229, 255), (190, 130, 255), (0, 245, 160), (242, 244, 248), (172, 176, 184)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
A_, B_, C_, D_, E_, F_ = CUTS
LABELS = [(0, A_, "REAL GEAR GEOMETRY · R = 2r"), (A_, B_, "MACRO VIEW · SLOW MOTION"), (B_, C_, "8 RIM POINTS · PATHS TRACED"), (C_, D_, "FRONT VIEW · SLOW MOTION"),
          (D_, E_, "CUTAWAY · PISTON FITTED"), (E_, F_, "ORBIT VIEW · CUTAWAY CYLINDER")]
def fade(t, a, b, q=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, stroke=True, cx=540):
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
@functools.lru_cache(None)
def formula():
    im = Image.new("RGBA", (W_, 130), (0, 0, 0, 0)); gk.tex_row(im, [(r"$h = 2\,r\,\cos\theta$", EM), (r"$\quad x = 0$", WH)], 62, size=58); return im
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 150)); d.text((78, 259), lab, font=f, fill=CY)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA: d.text((W_ - 60 - d.textlength(s, font=f), 260), s, font=f, fill=(150, 154, 162))
    a_ = math.radians(theta(t)); sx = r * math.sin(a_); h = 2 * r * math.cos(a_)
    if t < A_: a = fade(t, 0, A_); ctext(d, 304, [("ONLY CIRCLES.", WH)], fB(66), a); ctext(d, 372, [("STRAIGHT LINE?", EM)], fB(94), a)
    elif t < B_: a = fade(t, A_ + .3, B_); ctext(d, 318, [("40", VI), (" teeth inside ", WH), ("80", CY)], fB(86), a)
    elif t < C_: a = fade(t, B_ + .1, C_); ctext(d, 318, [("ALL ", WH), ("8", CY), (" RUN STRAIGHT", WH)], fB(80), a)
    elif t < 10.35:
        a = fade(t, C_ + .1, 10.35)
        for cx, n, v, c in ((215, "arm", sx, CY), (540, "wheel", -sx, VI), (865, "sideways", 0.0, EM)):
            ctext(d, 304, [(n, GR)], fI(38), a, cx=cx); ctext(d, 346, [(f"{v:+.1f} cm" if n != "sideways" else "0.0 cm", c)], fB(62), a, cx=cx)
        ctext(d, 342, [("+", GR)], fB(56), a, cx=378); ctext(d, 342, [("=", GR)], fB(56), a, cx=703)
    elif t < D_:
        a = fade(t, 10.4, D_); im = np.array(formula()); im[..., 3] = (im[..., 3] * a).astype(np.uint8); o.alpha_composite(Image.fromarray(im), (0, 296))
        ctext(d, 420, [(f"height h = {h:+.1f} cm", WH), ("   r = 5 cm", GR)], fI(36), a)
    elif t < F_:
        a = fade(t, T_SNAP, E_); 
        if a > 0:
            ctext(d, 700, [("STROKE", GR)], fB(30), a, cx=205); ctext(d, 738, [("4r = 20 cm", EM)], fB(48), a, cx=205)
        a = fade(t, E_ + .25, F_)
        if a > 0:
            ctext(d, 690, [("c. 1805", CY)], fB(62), a, cx=195); ctext(d, 764, [("Murray's engine", WH)], fI(34), a, cx=195); ctext(d, 806, [("Leeds, England", GR)], fI(30), a, cx=195)
    if t >= CTA:
        a = fade(t, CTA, 21.9, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Follow", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    top = D_ <= t < F_                                              # engine shots: captions sit above the cylinder
    if A_ <= t < F_ and not top:
        d.rounded_rectangle([170, 1502, 910, 1540], radius=18, fill=(0, 0, 0, 170)); ctext(d, 1506, [("ideal rigid gears, no slip · speed varied for clarity", GR)], fI(24), 0.95, False)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12 and not (t >= D_ > ch[0]["start"]):
            txt = " ".join(w["text"] for w in ch); f = fB(60 if top else 56); tw = d.textlength(txt, font=f); x = (W_ - tw) / 2; y = 322 if top else 1412
            d.rounded_rectangle([x - 26, y - 10, x + tw + 26, y + 78], radius=24, fill=(6, 6, 8, 205))
            for w in ch: d.text((x, y), w["text"], font=f, fill=EM if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def audio():
    ev = []; prev = None; pk = None
    for n in range(int(DUR * 1200)):                                  # one tick per ring tooth that meshes; softer when they blend into a whirr
        t = n / 1200; th = theta(t); k = math.floor(th * Z2 / 360); w = abs(theta(min(t + .002, DUR - 1e-6)) - th) / .002
        if prev is not None and k != prev and not any(abs(t - c) < 0.003 for c in CUTS): ev.append((t, "gear_tick", {"size": 0.5 + 0.12 * (k % 2)}, 0.13 if w < 110 else 0.045))
        prev = k
        q = math.floor(th / 180)                                      # pin turns round at theta = 0, 180, ...
        if pk is not None and q != pk and not any(abs(t - c) < 0.003 for c in CUTS):
            if D_ < t < F_:
                if t > T_SNAP: ev += [(t, "thud", {"mass": 0.9}, 0.34), (t, "metal_hit", {"size": 0.55, "hardness": 0.4}, 0.10)]
            else: ev.append((t, "metal_hit", {"size": 0.22, "hardness": 0.5}, 0.16))
        pk = q
    ev += [(c - 0.12, "whoosh", {"dur": 0.45}, 0.17) for c in (A_, B_, C_, E_, F_)] + [(D_ + 0.05, "whoosh", {"dur": 1.0}, 0.34)]
    ev += [(T_SNAP, "metal_hit", {"size": 0.8}, 0.75), (T_SNAP, "thud", {"mass": 1.0}, 0.5), (T_SNAP + .07, "metal_hit", {"size": 0.35}, 0.25)]
    for k in range(8): ev.append((B_ + 0.12 + 0.06 * k, "glass_ping", {"size": 0.12 + 0.03 * k}, 0.055))
    beds = [(0, D_, "roll", {"speed": 0.22}, 0.035), (D_, DUR, "roll", {"speed": 0.28}, 0.045)]
    for i in range(int((F_ - T_SNAP) / 0.05)):                         # air pushed through the cylinder follows the piston speed
        t = T_SNAP + 0.05 * i; v = abs(math.sin(math.radians(theta(t)))) ; beds.append((t, t + 0.09, "roll", {"speed": 1.0}, 0.05 * v))
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds=beds)
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.34[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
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
            if not os.path.exists(p): p = f"{D}/st3/s_{float(s):05.2f}.jpg"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
