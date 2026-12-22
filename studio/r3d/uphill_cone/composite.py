"""Composite the uphill-cone Reel: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays and live numbers
from the same simulation (motion.state), audio = voice + motion-synced SFX, NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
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
CTA = 18.85; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{HERE}/voice/w{i}.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
Z0 = zc(Y0); RISE = (Y1 - Y0) * math.tan(TH); THIN = (Y1 - Y0) * math.tan(PH) * math.tan(PSI); DROP = zc(Y1) - Z0
def fade(t, a, b, q=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, stroke=True, cx=540):
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
@functools.lru_cache(None)
def tex(k):
    im = Image.new("RGBA", (W_, 110), (0, 0, 0, 0))
    rows = {0: [(r"rails: ", CY), (r"$+L\,\tan\theta = +1.82\,\mathrm{cm}$", WH)],
            1: [(r"cone: ", VI), (r"$-L\,\tan\varphi\,\tan\psi = -2.90\,\mathrm{cm}$", WH)],
            2: [(r"$\Delta h = -1.09\,\mathrm{cm}$", EM)], 3: [(r"$\tan\theta < \tan\varphi\,\tan\psi$", WH), (r"$\;\;0.070 < 0.112$", EM)]}[k]
    gk.tex_row(im, rows, 55, size=54 if k == 2 else 42); return im
def paste(o, im, y, a):
    bb = im.getbbox()
    if bb: ImageDraw.Draw(o).rounded_rectangle([bb[0] - 22, y + bb[1] - 10, bb[2] + 22, y + bb[3] + 10], radius=20, fill=(5, 5, 8, int(200 * a)))
    im = np.array(im); im[..., 3] = (im[..., 3] * a).astype(np.uint8); o.alpha_composite(Image.fromarray(im), (0, y))
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = shot(t); y, z, rot, s = state(t)
    _, (cx, cq, cz), rr = contact(y)
    lab = RATE_LABEL[i]
    if t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 150)); d.text((78, 259), lab, font=f, fill=CY)
        f = fI(24); h = "@campusatlaseurope"; d.text((W_ - 60 - d.textlength(h, font=f), 260), h, font=f, fill=(150, 154, 162))
    if i == 0: a = fade(t, 0, CUTS[0]); ctext(d, 318, [("IT ROLLS", WH)], fB(78), a); ctext(d, 404, [("UPHILL?", EM)], fB(118), a)
    elif i == 1:
        a = fade(t, CUTS[0] + .2, CUTS[1]); rail = (y - Y0) * math.tan(TH)
        ctext(d, 330, [("rail height change under the cone", GR)], fI(38), a); ctext(d, 380, [(f"{max(0.0, rail):+.2f} cm", CY)], fB(76), a)
    elif i == 2:
        a = fade(t, CUTS[1] + .2, CUTS[2])
        for xx, n, v, c in ((280, "rail gap", 2 * cx, CY), (800, "cone radius at rail", rr, VI)):
            ctext(d, 318, [(n, GR)], fI(36), a, cx=xx); ctext(d, 362, [(f"{v:.1f} cm", c)], fB(72), a, cx=xx)
    elif i in (3, 4):
        for k, t0 in ((0, 12.15), (1, 14.15), (2, 15.6)):
            a = fade(t, t0, CUTS[4]); 
            if a > 0: paste(o, tex(k), 312 + 104 * k, a)
        if t > 16.2: paste(o, tex(3), 640, fade(t, 16.2, CUTS[4]))
        a = fade(t, 12.15, CUTS[4]); d.rounded_rectangle([170, 1228, 910, 1278], radius=20, fill=(5, 5, 8, int(190 * a))); ctext(d, 1234, [("L = 26 cm run · θ = 4° · φ = 15° · ψ = 22.6°", GR)], fI(32), a)
    else:
        a = fade(t, CUTS[4] + .1, CTA - .05); ctext(d, 330, [("centre height change", GR)], fI(40), a); ctext(d, 380, [(f"{z - Z0:+.2f} cm", EM)], fB(76), a)
    if i == 4 or i == 1:                                         # live centre readout next to the white start-height line
        a = fade(t, CUTS[3] + .3, CUTS[4]) if i == 4 else 0
        if a > 0: d.rounded_rectangle([250, 1292, 830, 1348], radius=22, fill=(5, 5, 8, int(190 * a))); ctext(d, 1296, [("axis vs start line: ", GR), (f"{z - Z0:+.2f} cm", EM)], fB(40), a)
    if t >= CTA:
        a = fade(t, CTA, 21.95, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Follow", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    if 0 < t < CTA:
        d.rounded_rectangle([150, 1530, 930, 1568], radius=18, fill=(0, 0, 0, 170)); ctext(d, 1534, [("model: ideal rolling, no slip · rails rise 4°, each 15° outwards", GR)], fI(24), 0.95, False)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f); x = (W_ - tw) / 2; yy = 1412
            d.rounded_rectangle([x - 26, yy - 10, x + tw + 26, yy + 78], radius=24, fill=(6, 6, 8, 205))
            for w in ch: d.text((x, yy), w["text"], font=f, fill=EM if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def audio():
    ev, beds = [], []; prev = None
    for n in range(int(DUR * 200)):
        t = n / 200; y, z, rot, s = state(t); i = shot(t)
        if prev is not None and prev[1] == i:
            if prev[0] <= 0 < s: ev.append((t, "metal_hit", {"size": 0.25, "hardness": 0.5}, 0.12))          # release
            if prev[0] <= TS < s: ev += [(t, "thud", {"mass": 0.35}, 0.45), (t, "metal_hit", {"size": 0.4, "hardness": 0.3}, 0.16)]   # rubber stop
        if 0 < s < TS:                                           # steel-on-steel rolling bed follows the cone's real speed and the playback rate
            v = float(np.interp(s, SO.t, SO.y[1])); beds.append((t, t + 0.007, "roll", {"speed": 0.35 + 0.02 * v * SHOTS[i][2]}, 0.012 + 0.0045 * v))
        prev = (s, i)
    ev += [(c - 0.12, "whoosh", {"dur": 0.45}, 0.15) for c in CUTS]
    ev += [(t0, "glass_ping", {"size": 0.15}, 0.05) for t0 in (12.15, 14.15, 15.6, 16.2)]
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds=beds)
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{HERE}/voice/v{i}.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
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
        for s_ in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s_) * FPS)); p = f"{D}/fr/f_{i:04d}.jpg"
            for alt in ("st", "st2"):
                if not os.path.exists(p) and os.path.exists(f"{D}/{alt}/s_{float(s_):05.2f}.jpg"): p = f"{D}/{alt}/s_{float(s_):05.2f}.jpg"
            frame(i, p).save(f"{D}/ov/o_{float(s_):05.2f}.jpg", quality=88)
