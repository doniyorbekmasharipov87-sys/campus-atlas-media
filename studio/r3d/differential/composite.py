"""Composite the differential Short: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
audio = voice segments + motion-synced SFX from motion.py, NO music, loudnorm -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
import geom as G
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
LB = json.load(open(f"{D}/labels.json"))
LABELS = [(0, A_, "ROLLING CHASSIS · SLOW MOTION ×0.5"), (A_, B_, "TOP VIEW · REAL TIME"), (B_, C_, "HOUSING OPENED · SLOW MOTION ×0.2"), (C_, D_, "STRAIGHT ROAD · SLOW MOTION ×0.2"),
          (D_, E_, "IN A TURN · CAMERA RIDES WITH THE CAGE"), (E_, F_, "TEST BENCH · SLOW MOTION ×0.2")]
def fade(t, a, b, q=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, stroke=True, cx=540):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
def cols(d, t, a, names=("inner wheel", "cage", "outer wheel"), y=304):
    d.rounded_rectangle((60, y - 4, 1020, y + 172), 26, fill=(4, 4, 6, int(195 * a)))
    for cx, n, v, c in zip((215, 540, 865), names, rpm(t), (CY, WH, EM)):
        ctext(d, y, [(n, GR)], fI(34), a, cx=cx); ctext(d, y + 38, [(f"{v:.0f}", c)], fB(84), a, cx=cx); ctext(d, y + 130, [("rpm", GR)], fI(28), a, cx=cx)
def tag(d, i, key, txt, col, dx, dy, a):
    x, y = LB[str(min(NF - 1, i))][key]; x = max(40, min(1040, x)); f = fB(34); tw = d.textlength(txt, font=f); bx = max(76, min(1004 - tw, x + dx - tw / 2)); by = y + dy; al = int(235 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (46 if dy < 0 else -6)), fill=col + (al,), width=3); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (al,))
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=(6, 6, 8, int(205 * a)), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 150)); d.text((78, 259), lab, font=f, fill=CY)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA: d.text((W_ - 60 - d.textlength(s, font=f), 260), s, font=f, fill=(150, 154, 162))
    i = int(round(t * FPS))
    if t < A_:
        a = fade(t, 0, A_); ctext(d, 306, [("ONE ENGINE.", WH)], fB(66), a); ctext(d, 376, [("TWO SPEEDS?", EM)], fB(100), a); a = fade(t, 2.3, A_)
        if a > 0: tag(d, i, "aL", "90 rpm", CY, 0, -110, a); tag(d, i, "aR", "110 rpm", EM, 0, -110, a)
    elif t < B_:
        a = fade(t, A_ + .1, B_); g = math.radians(road(t) - road(A_))
        for y, n, v, c in ((850, "outer wheel", g * (G.RTURN + G.TRACK / 2), EM), (1000, "inner wheel", g * (G.RTURN - G.TRACK / 2), CY)): ctext(d, y, [(n, GR)], fI(36), a, cx=205); ctext(d, y + 38, [(f"{v:.1f} m", c)], fB(78), a, cx=205)
        a = fade(t, 4.8, B_); ctext(d, 1160, [("+22 %", EM)], fB(66), a, cx=205); ctext(d, 1240, [("8.25 m vs 6.75 m", GR)], fI(28), a, cx=205); ctext(d, 1274, [("turn radius", GR)], fI(28), a, cx=205)
    elif t < C_:
        a = fade(t, 7.85, C_ + .01); ctext(d, 318, [("DIFFERENTIAL", CY)], fB(104), a)
    elif t < D_:
        a = fade(t, C_ + .1, D_); cols(d, t, a, ("left wheel", "cage", "right wheel")); a = fade(t, C_ + .35, D_)
        if a > 0: tag(d, i, "ring", "ring gear", VI, 120, -100, a); tag(d, i, "pinion", "drive pinion", CY, -60, -110, a)
    elif t < E_:
        cols(d, t, fade(t, D_, E_)); a = fade(t, D_ + .75, 13.3)
        if a > 0: tag(d, i, "spider2", "small gears", VI, -60, 90, a)
        a = fade(t, 13.4, E_); d.rounded_rectangle((225, 1240, 855, 1392), 26, fill=(4, 4, 6, int(200 * a))) if a > 0 else None; ctext(d, 1252, [("90", CY), (" + ", WH), ("110", EM), (" = 2 × 100", WH)], fB(70), a); ctext(d, 1338, [("n(left) + n(right) = 2 · n(cage)", GR)], fI(34), a)
    elif t < F_:
        cols(d, t, fade(t, E_, F_), ("held wheel" if t > T_STOP else "left wheel", "cage", "free wheel" if t > T_STOP else "right wheel")); a = fade(t, 17.05, F_); d.rounded_rectangle((225, 1240, 855, 1342), 26, fill=(4, 4, 6, int(200 * a))) if a > 0 else None; ctext(d, 1252, [("0", CY), (" + ", WH), ("200", EM), (" = 2 × 100", WH)], fB(70), a)
    if t >= CTA:
        a = fade(t, CTA, 22.45, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Subscribe", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    note = "model: no tyre slip, equal tyres · 13 km/h, 7.5 m radius" if t < B_ else "model: cage speed held constant" if E_ <= t < F_ else "model bevel gears, ideal · drawn enlarged"
    if t < F_: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([540 - tw / 2 - 18, 1502, 540 + tw / 2 + 18, 1540], radius=18, fill=(0, 0, 0, 170)); ctext(d, 1506, [(note, GR)], fI(24), 0.95, False)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f); x = (W_ - tw) / 2; y = 1412
            d.rounded_rectangle([x - 26, y - 10, x + tw + 26, y + 78], radius=24, fill=(6, 6, 8, 205))
            for w in ch: d.text((x, y), w["text"], font=f, fill=EM if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def audio():
    ev = []; pv = {}
    def tick(key, val, t, gain, size):                                # one click per tooth that comes into mesh
        k = math.floor(val)
        if key in pv and k != pv[key] and not any(abs(t - c) < 0.003 for c in CUTS): ev.append((t, "gear_tick", {"size": size + 0.1 * (k % 2)}, gain))
        pv[key] = k
    for n in range(int(DUR * 1200)):
        t = n / 1200; l, c, q = ang(t)
        if B_ <= t < D_ or E_ <= t < F_: tick("ring", c * G.ZR / 360, t, 0.10 if B_ <= t < D_ else 0.06, 0.5)
        if D_ <= t < F_: tick("side", (q - c) * G.ZS / 360, t, 0.20 if t < E_ else 0.07, 0.3)
        if t < A_ or t >= F_: tick("drive", c * G.ZR / 360, t, 0.035, 0.6)
    ev += [(c - 0.12, "whoosh", {"dur": 0.45}, 0.16) for c in CUTS] + [(6.45, "metal_hit", {"size": 0.7}, 0.34), (6.70, "metal_hit", {"size": 0.9}, 0.26), (6.6, "whoosh", {"dur": 1.0}, 0.26), (E_ + .1, "whoosh", {"dur": 0.6}, 0.16)]
    ev += [(T_STOP, "metal_hit", {"size": 0.85}, 0.6), (T_STOP, "thud", {"mass": 1.4}, 0.8), (T_STOP + .09, "metal_hit", {"size": 0.4}, 0.18)]
    beds = [(0, A_, "roll", {"speed": 0.3}, 0.10), (A_, B_, "roll", {"speed": 0.5}, 0.08), (B_, D_, "roll", {"speed": 0.2}, 0.035), (D_, E_, "roll", {"speed": 0.15}, 0.03), (E_, T_STOP, "roll", {"speed": 0.3}, 0.05), (T_STOP, F_, "roll", {"speed": 0.8}, 0.07), (F_, DUR, "roll", {"speed": 0.3}, 0.10)]
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds=beds)
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.34[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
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
