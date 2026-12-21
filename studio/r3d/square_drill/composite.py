"""Composite the square-drill Reel: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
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
    ws, cur = [], []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        w = dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0)
        if w["text"] in ("point", "eight", "percent.") and ws and ws[-1]["text"].startswith(("ninety", "98")): ws[-1].update(text="98.8 %.", end=w["end"])
        else: ws.append(w)
    for w in ws:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json"))
LABELS = [(0, A_, "SLOW MOTION ×0.2"), (A_, B_, "THE SHAPE"), (B_, C_, "WIDTH TEST"), (C_, D_, "VIEW FROM ABOVE"), (D_, E_, "CUTAWAY · SLOW MOTION ×0.2"), (E_, F_, "THE FINISHED HOLE")]
def panel(d, box_, a): d.rounded_rectangle(box_, 26, fill=(4, 4, 6, int(195 * a)))
def fade(t, a, b, q=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, stroke=True, cx=540):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
def tag(d, i, key, txt, col, dx, dy, a):
    x, y = LB[str(min(NF - 1, i))][key]; x = max(40, min(1040, x)); f = fB(34); tw = d.textlength(txt, font=f); bx = max(76, min(1004 - tw, x + dx - tw / 2)); by = y + dy; al = int(235 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (46 if dy < 0 else -6)), fill=col + (al,), width=3); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (al,))
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=(6, 6, 8, int(205 * a)), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab: f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 150)); d.text((78, 259), lab, font=f, fill=CY)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA: d.text((W_ - 60 - d.textlength(s, font=f), 260), s, font=f, fill=(150, 154, 162))
    if t < A_: a = fade(t, 0, A_); ctext(d, 306, [("A DRILL CUTS A", WH)], fB(66), a); ctext(d, 378, [("SQUARE HOLE?", EM)], fB(116), a)
    elif t < B_: a = fade(t, A_ + .08, A_ + 1.75); ctext(d, 318, [("3 equal circles", WH)], fB(84), a); a = fade(t, A_ + 1.85, B_); ctext(d, 306, [("REULEAUX", EM)], fB(110), a); ctext(d, 424, [("TRIANGLE", WH)], fB(76), a)
    elif t < C_:
        a = fade(t, B_ + .08, C_); lo, hi = tri_width(phi(t)); panel(d, (370, 300, 710, 436), a); panel(d, (370, 832, 710, 968), a); ctext(d, 306, [("ordinary triangle", GR)], fI(34), a); ctext(d, 340, [(f"{(hi - lo) * MM:.1f} mm", CY)], fB(84), a)
        ctext(d, 838, [("Reuleaux triangle", GR)], fI(34), a); ctext(d, 872, [(f"{S * MM:.1f} mm", EM)], fB(84), a)
    elif t < D_:
        a = fade(t, C_ + .08, D_); n = (phi(C_) - phi(t)) / 360; panel(d, (60, 300, 1020, 476), a)
        for cx, n_, v, c in ((300, "drill turns", n, EM), (780, "centre loops, other way", 3 * n, VI)): ctext(d, 306, [(n_, GR)], fI(34), a, cx=cx); ctext(d, 346, [(f"{v:.1f}", c)], fB(96), a, cx=cx)
        a = fade(t, C_ + .55, C_ + 2.2)
        if a > 0: panel(d, (270, 1262, 810, 1356), a); ctext(d, 1270, [("touches ", WH), ("4 of 4", CY), (" sides", WH)], fB(54), a)
        a = fade(t, C_ + 2.5, D_)
        if a > 0: tag(d, i, "ctr", "centre: about 1.6 mm off", VI, 40, 380, a)
    elif t < E_:
        a = fade(t, D_ + .15, D_ + 1.95)
        if a > 0: tag(d, i, "joint", "floating joint", VI, 150, 90, a)
        a = fade(t, D_ + 1.95, E_)
        if a > 0: tag(d, i, "guide", "square guide", CY, 60, -150, a)
    elif t < F_:
        a = fade(t, E_ + .45, F_); panel(d, (200, 300, 880, 510), a); ctext(d, 296, [("98.8 %", EM)], fB(136), a); ctext(d, 456, [("of the square is cut", WH)], fI(38), a)
        a = fade(t, E_ + 1.95, F_)
        if a > 0: tag(d, i, "corner", "1.2 mm² left per corner", VI, 40, -190, a)
        a = fade(t, E_ + .9, F_); panel(d, (190, 1262, 890, 1392), a); ctext(d, 1268, [("2√3 + π/6 − 3 = 0.9877", WH)], fB(56), a); ctext(d, 1342, [("hole area ÷ square area", GR)], fI(32), a)
    if t >= CTA:
        a = fade(t, CTA, 22.55, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Follow", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    note = "model: 20 mm hole, 300 rpm · feed and chips exaggerated" if t < A_ or D_ <= t < E_ else "both triangles: 20 mm sides" if B_ <= t < C_ else "ideal geometry, 20 mm square"
    if t < F_: tw = d.textlength(note, font=fI(26)); d.rounded_rectangle([540 - tw / 2 - 18, 1500, 540 + tw / 2 + 18, 1540], radius=18, fill=(0, 0, 0, 170)); ctext(d, 1504, [(note, GR)], fI(26), 0.95, False)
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
    ev = [(c - 0.12, "whoosh", {"dur": 0.45}, 0.16) for c in CUTS]; q0 = None
    for n in range(int(DUR * 1200)):                                 # one light scrape each time a tip passes a corner (every 30 degrees of turn)
        t = n / 1200; q = math.floor(phi(t) / 30)
        if q0 is not None and q != q0 and not any(abs(t - c) < 0.003 for c in CUTS):
            if cutting(t): ev.append((t, "gear_tick", {"size": 0.9 + 0.15 * (q % 3)}, 0.20))
            elif C_ <= t < D_: ev.append((t, "gear_tick", {"size": 0.5}, 0.22))
        q0 = q
    ev += [(0.95, "whoosh", {"dur": 0.9}, 0.30), (F_ + .1, "whoosh", {"dur": 1.0}, 0.22), (F_ + 1.25, "metal_hit", {"size": 0.8}, 0.22)]
    ev += [(A_ + .60 + .32 * k, "glass_ping", {"size": 0.25 + .1 * k}, 0.10) for k in range(3)] + [(A_ + 2.40, "metal_hit", {"size": 0.5}, 0.22), (D_ + 1.45, "metal_hit", {"size": 0.7}, 0.40)]
    pw = None                                                        # caliper jaw of the ordinary triangle: click at each end of its travel
    for n in range(int(B_ * 600), int(C_ * 600)):
        w = tri_width(phi(n / 600)); w = w[1] - w[0]
        if pw and (w - pw[1]) * (pw[1] - pw[0]) < 0: ev.append((n / 600, "metal_hit", {"size": 0.15}, 0.10))
        pw = (pw[1] if pw else w, w)
    beds = [(0, 0.95, "roll", {"speed": 0.75}, 0.20), (D_, E_, "roll", {"speed": 0.6}, 0.13), (C_, D_, "roll", {"speed": 0.35}, 0.06), (F_ + 1.25, DUR, "roll", {"speed": 0.75}, 0.20)]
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
