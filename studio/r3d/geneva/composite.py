"""Composite the Geneva-drive Short: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
audio = voice segments + motion-synced SFX from motion.py, NO music, loudnorm -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
import geom as G
from motion import *
D = os.environ.get("TC", "/home/claude/gv"); W_, H_ = 1080, 1920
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
LABELS = [(0, A_, "FILM PROJECTOR · SLOW MOTION ×1/30"), (A_, B_, "EXPLODED VIEW · SLOW MOTION"), (B_, C_, "SLOW MOTION ×1/240"), (C_, D_, "SLOW MOTION ×1/60"),
          (D_, E_, "FILM GATE · SLOW MOTION ×1/30"), (E_, F_, "SIMULATION · REAL TIME, 24 PICTURES/s")]
def fade(t, a, b, q=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, stroke=True, cx=540):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
def ltext(d, x, y, parts, f, a=1.0):
    ctext(d, y, parts, f, a, cx=x + sum(d.textlength(s, font=f) for s, _ in parts) / 2)
def panel(d, box, a): d.rounded_rectangle(box, 26, fill=(4, 4, 6, int(200 * a))) if a > 0 else None
def rel(t): return (theta(t) + 180) % 360 - 180           # drive angle from the line of centres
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
        a = fade(t, 0, A_); ltext(d, 60, 312, [("MOTOR NEVER STOPS", WH)], fB(50), a); ltext(d, 60, 372, [("FILM STOPS", EM)], fB(94), a); a2 = 1.0 if t < 0.01 else a; ltext(d, 60, 474, [("24× A SECOND?", EM)], fB(64), a2)
    elif t < B_:
        a = fade(t, A_ + .1, B_); ctext(d, 312, [("GENEVA DRIVE", CY)], fB(104), a); a = fade(t, 4.95, 6.25)
        if a > 0: tag(d, i, "pin", "1 pin", EM, 190, 110, a)
        a = fade(t, 5.7, 7.0)
        if a > 0: tag(d, i, "wheel", "wheel with 4 slots", CY, 250, -190, a)
    elif t < C_:
        a = fade(t, B_, C_); panel(d, (150, 304, 930, 478), a); x = max(0.0, min(90.0, rel(t) + 45)); w = min(90.0, max(0.0, G.rel(max(-45, min(45, rel(t))))))
        for cx, n, v, c in ((345, "drive turns", x, WH), (735, "wheel turns", w, CY)): ctext(d, 308, [(n, GR)], fI(34), a, cx=cx); ctext(d, 344, [(f"{v:.0f}°", c)], fB(104), a, cx=cx)
        a = fade(t, B_ + .2, 9.4)
        if a > 0: tag(d, i, "pin", "pin", EM, 150, 60, a)
        a = fade(t, 10.5, C_)
        if a > 0: tag(d, i, "pin", "pin is out", EM, 10, 110, a)
    elif t < D_:
        a = fade(t, C_, D_); panel(d, (150, 304, 930, 478), a); ctext(d, 308, [("wheel turns", GR)], fI(34), a); ctext(d, 344, [("0° · LOCKED", VI)], fB(104), a)
        tag(d, i, "lockc", "round lock sits in the hollow", VI, 0, 190, fade(t, C_ + .05, D_))
    elif t < E_:
        a = fade(t, D_, E_); panel(d, (60, 304, 1020, 494), a); T = 1000 / 24; u = ((rel(t) + 45) % 360) / 360; mv = u < 0.25; x0, x1 = 100, 980; xm = x0 + (x1 - x0) * 0.25
        ltext(d, x0, 312, [("moves 10.4 ms", EM if mv else GR)], fB(32), a); ltext(d, xm + 90, 312, [("stands still 31.3 ms", CY if not mv else GR)], fB(40 if not mv else 32), a)
        d.rounded_rectangle((x0, 366, xm - 4, 396), 10, fill=EM + (int((255 if mv else 90) * a),)); d.rounded_rectangle((xm + 4, 366, x1, 396), 10, fill=CY + (int((230 if not mv else 80) * a),)); xp = x0 + (x1 - x0) * u; d.rounded_rectangle((xp - 5, 356, xp + 5, 406), 5, fill=WH + (int(255 * a),))
        a = fade(t, D_ + .35, E_); ctext(d, 416, [("t = ", GR), ("270°/360°", CY), (" × 1/24 s = ", WH), ("31.25 ms", CY)], fB(48), a)
    elif t < F_:
        a = fade(t, E_, F_)
        for k, s_, c in (("s1", "WITH STOPS", EM), ("s2", "FILM NEVER STOPS", VI)):
            y = LB[str(i)][k][1] + 34; f = fB(44); tw = d.textlength(s_, font=f); d.rounded_rectangle((540 - tw / 2 - 22, y - 8, 540 + tw / 2 + 22, y + 58), 18, fill=(4, 4, 6, int(215 * a))); ctext(d, y, [(s_, c)], f, a)
    if t >= CTA:
        a = fade(t, CTA, 21.75, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Subscribe", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    note = "model: 24 pictures/s, 4 slots, ideal parts" if t < D_ else "35 mm film: 4 holes = 1 picture = 19 mm" if t < E_ else "model: shutter ignored, equal brightness"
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
    ev = []; p = None
    for n in range(int(DUR * 1200)):                                  # events taken from the drive angle
        t = n / 1200; a = rel(t); same = p is not None and not any(abs(t - c) < 0.003 for c in CUTS); near = B_ <= t < D_; g = 0 if E_ <= t < F_ else 1.0 if near or D_ <= t < E_ else 0.75
        if same and g:
            if p < -45 <= a: ev += [(t, "metal_hit", {"size": 0.28}, 0.42 * g), (t, "gear_tick", {"size": 0.5}, 0.5 * g)]            # pin enters the slot
            if p < 45 <= a: ev += [(t, "metal_hit", {"size": 0.55}, 0.55 * g), (t, "thud", {"mass": 0.5}, 0.42 * g), (t + .012, "gear_tick", {"size": 0.7}, 0.4 * g)]   # pin leaves, wheel stops dead
            if -45 <= a <= 45:                                         # film perforations: 4 per move
                k0, k1 = math.floor(G.rel(p) / 22.5), math.floor(G.rel(a) / 22.5)
                if k1 > k0 and k1 < 4: ev.append((t, "gear_tick", {"size": 0.9}, 0.16 * g))
        p = a
    ev += [(c - 0.12, "whoosh", {"dur": 0.45}, 0.15) for c in CUTS] + [(A_ + .05, "whoosh", {"dur": 0.5}, 0.22), (6.1, "whoosh", {"dur": 0.8}, 0.24), (6.93, "metal_hit", {"size": 0.8}, 0.5), (6.93, "thud", {"mass": 0.8}, 0.4)]
    beds = [(0, A_, "roll", {"speed": 0.35}, 0.10), (A_, B_, "roll", {"speed": 0.2}, 0.05), (B_, C_, "roll", {"speed": 0.05}, 0.05), (C_, D_, "roll", {"speed": 0.2}, 0.07), (D_, E_, "roll", {"speed": 0.35}, 0.09), (E_, F_, "roll", {"speed": 0.6}, 0.05), (F_, DUR, "roll", {"speed": 0.35}, 0.10)]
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
