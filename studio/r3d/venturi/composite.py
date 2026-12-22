"""Composite the Venturi Reel: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
audio = voice segments + motion-synced SFX from motion.py, NO music, loudnorm -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/vt"); W_, H_ = 1080, 1920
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
LABELS = [(0, A_, "MACRO · REAL TIME"), (A_, B_, "WIDE · REAL TIME"), (B_, C_, "MACRO · SLOW MOTION ×1/10"), (C_, D_, "LOW ORBIT · REAL TIME"), (D_, E_, "WIDE · REAL TIME")]
def fade(t, a, b, q=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, stroke=True, cx=540):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
def ltext(d, x, y, parts, f, a=1.0): ctext(d, y, parts, f, a, cx=x + sum(d.textlength(s, font=f) for s, _ in parts) / 2)
def panel(d, box, a): d.rounded_rectangle(box, 26, fill=(4, 4, 6, int(200 * a))) if a > 0 else None
def tag(d, i, key, txt, col, dx, dy, a):
    x, y = LB[str(min(NF - 1, i))][key]; x = max(40, min(1040, x)); f = fB(34); tw = d.textlength(txt, font=f); bx = max(76, min(1004 - tw, x + dx - tw / 2)); by = y + dy; al = int(235 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (46 if dy < 0 else -6)), fill=col + (al,), width=3); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (al,))
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=(6, 6, 8, int(205 * a)), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def pill(d, i, key, parts, col, a, dy=-130):                # rpm badge above a rig base
    x, y = LB[str(min(NF - 1, i))][key]; f = fB(38); tw = sum(d.textlength(s, font=f) for s, _ in parts); bx = max(30, min(1050 - tw - 40, x - tw / 2 - 20)); by = y + dy; al = int(235 * a)
    d.rounded_rectangle((bx, by, bx + tw + 40, by + 62), 20, fill=(5, 5, 7, int(215 * a)), outline=col + (al,), width=3); ctext(d, by + 8, parts, f, a, cx=bx + 20 + tw / 2)
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def lvl(i, k): return LB[str(min(NF - 1, max(0, i)))][k]
def dash(d, x0, y, x1, col, a, w=3, on=16, off=10):
    x = x0
    while x < x1: d.line((x, y, min(x1, x + on), y), fill=col + (int(235 * a),), width=w); x += on + off
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS)); tt = tau(t)
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 150)); d.text((78, 259), lab, font=f, fill=CY)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA: d.text((W_ - 60 - d.textlength(s, font=f), 260), s, font=f, fill=(150, 154, 162))
    v1_, v2_ = v1(tt), speed(0, tt); dh = head(TAPS[0], tt) - head(TAPS[1], tt)
    if t < A_:
        a = fade(t, 0, A_); a0 = 1.0 if t < 0.01 else a
        ltext(d, 60, 312, [("SQUEEZE THE PIPE.", WH)], fB(58), a0); ltext(d, 60, 384, [("MORE PRESSURE", EM)], fB(88), a0); ltext(d, 60, 478, [("OR LESS?", VI)], fB(88), a0)
        a = fade(t, 1.0, A_)
        if a > 0: tag(d, i, "cone", "narrow part", VI, 60, 170, a)
    elif t < B_ or D_ <= t < E_:                               # wide: live column heights + the drop bracket
        a = fade(t, A_, B_) if t < B_ else fade(t, D_, E_)
        (x0, y0), (x1, y1), (x2, y2) = lvl(i, "lv0"), lvl(i, "lv1"), lvl(i, "lv2")
        dash(d, x0 + 30, y0, x2 - 30, EM, a * 0.9)
        if y1 - y0 > 30:
            xm = x1 + 44; d.line((xm, y0 + 4, xm, y1 - 4), fill=VI + (int(240 * a),), width=5); d.polygon([(xm - 14, y1 - 22), (xm + 14, y1 - 22), (xm, y1 - 2)], fill=VI + (int(240 * a),))
            ltext(d, xm + 16, (y0 + y1) / 2 - 30, [(f"−{dh:.0f} mm", VI)], fB(46), a)
        for (x, y), hh, c in (((x0, y0), head(TAPS[0], tt), WH), ((x1, y1), head(TAPS[1], tt), VI), ((x2, y2), head(TAPS[2], tt), WH)):
            if c == WH: ctext(d, y - 64, [(f"{hh:.0f} mm", c)], fB(34), a, cx=max(90, min(990, x)))
            else: ltext(d, x - 30 - d.textlength(f"{hh:.0f} mm", font=fB(34)), y - 20, [(f"{hh:.0f} mm", c)], fB(34), a)
        if t < B_:
            a2 = fade(t, 5.4, B_); panel(d, (60, 312, 1020, 420), a2); ctext(d, 322, [("NARROW = ", WH), ("LOWER", VI), (" PRESSURE", WH)], fB(64), a2)
        else:
            panel(d, (60, 312, 1020, 560), a); ctext(d, 318, [("Δp = ½ρ(v₂² − v₁²)", WH)], fB(64), a)
            ctext(d, 400, [("½·1000·(2.0² − 0.5²) = ", WH), ("1875 Pa", VI)], fB(46), fade(t, D_ + .3, E_))
            ctext(d, 466, [("= ", WH), ("19.1 cm", VI), (" of water", WH)], fB(50), fade(t, D_ + 1.1, E_))
            a3 = fade(t, 16.6, E_)
            if a3 > 0: tag(d, i, "lv2", "pressure comes back (ideal)", EM, -190, 90, a3)
    elif t < C_:
        a = fade(t, B_, C_); panel(d, (60, 304, 1020, 560), a); ctext(d, 312, [("A₁", WH), ("v₁", CY), (" = A₂", WH), ("v₂", EM)], fB(84), a)
        ctext(d, 418, [("area ", GR), ("÷ 4", WH), ("  →  speed ", GR), ("× 4", EM)], fB(52), fade(t, 9.0, C_))
        ctext(d, 486, [("Ø40 mm: ", GR), (f"{v1_:.2f} m/s", CY), ("    Ø20 mm: ", GR), (f"{v2_:.2f} m/s", EM)], fB(38), fade(t, B_ + .5, C_))
        a2 = fade(t, B_ + .4, C_ - .1)
        if a2 > 0: tag(d, i, "throat", "4× faster", EM, -60, 150, a2)
    elif t < D_:
        a = fade(t, C_, D_); panel(d, (60, 304, 1020, 560), a); ctext(d, 312, [("p + ½ρ", WH), ("v", EM), ("² = const", WH)], fB(84), a)
        ctext(d, 420, [("faster ", EM), ("→", WH), (" lower pressure", VI)], fB(56), fade(t, 12.2, D_))
        ctext(d, 490, [("along one streamline, same height", GR)], fI(34), fade(t, 12.2, D_))
    if t >= CTA:
        a = fade(t, CTA, DUR - .1, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Follow", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    note = ("ideal model: water, no losses · pipe Ø40 mm, throat Ø20 mm" if t < B_ or t >= D_ else "1D flow: same speed across each section · ×1/10 on screen" if t < C_ else "inlet column held at 300 mm · flow 0.63 L/s at full speed")
    if t < CTA: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([540 - tw / 2 - 18, 1502, 540 + tw / 2 + 18, 1540], radius=18, fill=(0, 0, 0, 170)); ctext(d, 1506, [(note, GR)], fI(24), 0.95, False)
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
    ev = [(c - 0.12, "whoosh", {"dur": 0.45}, 0.16) for c in CUTS]
    p = None                                                                  # soft glass tick each time the throat level passes a 50 mm scale mark
    for n in range(0, int(DUR * 600)):
        t = n / 600; k = math.floor(head(TAPS[1], tau(t)) / 50)
        if p is not None and k != p: ev.append((t, "glass_ping", {"size": 0.08}, 0.10))
        p = k
    ev += [(B_ + .1, "glass_ping", {"size": 0.25}, 0.07), (D_ + 1.1, "glass_ping", {"size": 0.18}, 0.09)]
    beds = []                                                                 # running water, louder with the real flow speed, darker in slow motion
    for k in range(int(DUR / 0.5)):
        t0 = k * 0.5; tm = t0 + 0.25; g = 0.10 + 0.22 * (v1(tau(tm)) / V1MAX) * (0.45 if slow(tm) < 0.5 else 1.0) * (0.4 if tm > CTA else 1.0)
        beds.append((t0, t0 + 0.55, "water", {}, g))
    beds += [(0, DUR, "roll", {"speed": 0.15}, 0.05)]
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
