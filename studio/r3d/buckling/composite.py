"""Composite the buckling Short: 720x1280 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
audio = voice segments + motion-synced SFX from motion.py, NO music, loudnorm -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
import geom as G
from motion import *
D = os.environ.get("TC", "/home/claude/bk"); W_, H_ = 1080, 1920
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
LABELS = [(0, A_, "SPRING-STEEL ROD · 1 m × 10 mm"), (A_, B_, "SAME STEEL · SAME THICKNESS"), (B_, C_, "WHY IT FOLDS · STRESS COLOURS"), (C_, D_, "THE TRICK: HOLD THE MIDDLE"), (D_, E_, "TOWER CRANE · GENERIC MODEL")]
LBL = LB; kg = lambda N: f"{N / G.g:.0f}"
def fade(t, a, b, q=0.15): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, stroke=True, cx=540):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
def card(d, cx, y, w, top, val, unit, col, a):
    if a <= 0: return
    d.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + 190), 26, fill=(4, 4, 6, int(205 * a)), outline=col + (int(150 * a),), width=2)
    ctext(d, y + 10, [(top, GR)], fI(34), a, cx=cx); ctext(d, y + 50, [(val, col), (unit, WH)], fB(84), a, cx=cx)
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
    S_ = state(t); P = S_["PLn"]
    if t < A_:
        a = fade(t, 0, A_); d.rounded_rectangle((110, 1150, 970, 1350), 30, fill=(4, 4, 6, int(185 * a))); ctext(d, 1156, [("13-TONNE STEEL.", WH)], fB(84), a); ctext(d, 1246, [("FOLDS AT 104 KG?", EM)], fB(84), a)
        a = fade(t, 1.0, A_); card(d, 250, 640, 340, "load now", kg(P), " kg", CY, a)
    elif t < B_:
        a = fade(t, A_ + .08, B_); card(d, 290, 306, 400, "1 metre", kg(P), " kg", CY, a); card(d, 790, 306, 400, "half a metre", kg(S_["PH"]), " kg", EM, a)
        a = fade(t, 8.35, B_); d.rounded_rectangle((610, 520, 970, 690), 30, fill=(4, 4, 6, int(205 * a))) if a > 0 else None; ctext(d, 520, [("× 4", EM)], fB(130), a, cx=790)
    elif t < C_:
        a = fade(t, B_ + .05, B_ + 1.32)
        if a > 0:                                                          # squeeze stress P/A against the yield limit, bar to scale
            q = P / G.AREA / 1e6; d.rounded_rectangle((110, 560, 970, 800), 30, fill=(4, 4, 6, int(205 * a))); ctext(d, 572, [(f"squeezed to {q:.0f} MPa", CY)], fB(66), a); ctext(d, 656, [("steel limit: 1650 MPa", WH)], fB(46), a)
            d.rounded_rectangle((160, 734, 920, 764), 15, outline=GR + (int(230 * a),), width=3); d.rectangle((166, 740, 166 + 748 * q / 1650, 758), fill=CY + (int(255 * a),))
        a = fade(t, B_ + 1.4, C_); y = S_["aL"]; d.rounded_rectangle((110, 306, 970, 500), 30, fill=(4, 4, 6, int(200 * a))) if a > 0 else None
        ctext(d, 312, [("bending = ", WH), ("load", CY), (" × ", WH), ("lever", VI)], fB(66), a); ctext(d, 400, [(f"{P:.0f} N", CY), (" × ", WH), (f"{y:.3f} m", VI), (f" = {P * y:.0f} N·m", WH)], fB(56), a)
        a = fade(t, B_ + 1.4, C_)
        if a > 0: tag(d, i, "arrow", f"lever {y * 1e3:.0f} mm", VI, -20, 60, a)
        a = fade(t, 11.6, C_)
        if a > 0: d.rounded_rectangle((70, 1210, 400, 1340), 22, fill=(4, 4, 6, int(195 * a))); d.text((92, 1222), "● stretched", font=fB(36), fill=(60, 170, 255, int(255 * a))); d.text((92, 1278), "● squeezed", font=fB(36), fill=(176, 90, 255, int(255 * a)))
    elif t < D_:
        a = fade(t, C_ + .1, TR + .5); d.rounded_rectangle((190, 306, 890, 500), 30, fill=(4, 4, 6, int(200 * a))) if a > 0 else None
        ctext(d, 312, [("P = π² E I / ", WH), ("L²", EM)], fB(84), a); ctext(d, 424, [("half the length L = 4 times the load P", GR)], fI(36), a)
        a = fade(t, TR + .6, D_); card(d, 540, 306, 460, "1 metre + ring", kg(P), " kg", EM, a)
        a = fade(t, 17.55, D_); d.rounded_rectangle((90, 1180, 390, 1340), 30, fill=(4, 4, 6, int(205 * a))) if a > 0 else None; ctext(d, 1180, [("× 4", EM)], fB(120), a, cx=240)
    elif t < E_:
        a = fade(t, D_ + .1, E_); d.rounded_rectangle((110, 1160, 970, 1370), 30, fill=(4, 4, 6, int(205 * a))) if a > 0 else None; ctext(d, 1168, [("piece 10× shorter", WH)], fB(66), a); ctext(d, 1250, [("= 100× the load", EM)], fB(84), a)
    if t >= CTA:
        a = fade(t, CTA, DUR - .12, 0.25); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Subscribe", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    note = "13.2 t = 1650 MPa yield × 78.5 mm² · ideal Euler model, pinned ends, E = 210 GPa" if t < A_ else "ideal Euler model: straight rod, pinned ends, E = 210 GPa · slow press, no fatigue" if t < D_ else "same thickness and steel · ideal hinged pieces"
    if t < E_: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([540 - tw / 2 - 18, 1502, 540 + tw / 2 + 18, 1540], radius=18, fill=(0, 0, 0, 170)); ctext(d, 1506, [(note, GR)], fI(24), 0.95, False)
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
    ev = [(c - 0.12, "whoosh", {"dur": 0.45}, 0.16) for c in CUTS]; pv = None; pb = None      # ratchet tick every 20 kg of rising load; soft creak every 15 mm of bend
    for n in range(int(DUR * 400)):
        t = n / 400; q = state(t); k = math.floor((q["PH"] if A_ <= t < B_ else q["PLn"]) / G.g / 20); b = math.floor(max(q["aL"], q["aH"] * 2, q["S"] * 2) / 0.015); near = any(abs(t - c) < .01 for c in CUTS)
        if pv is not None and k > pv and not near and t < D_: ev.append((t, "gear_tick", {"size": 0.5 + .02 * k}, 0.15))
        if pb is not None and b != pb and not near and not (D_ <= t < E_): ev.append((t, "metal_hit", {"size": 1.6 + .12 * b}, 0.05))
        pv, pb = k, b
    ev += [(T1 + .02, "metal_hit", {"size": 1.5}, 0.30), (T2 + .02, "metal_hit", {"size": 0.9}, 0.30), (TR - .5, "whoosh", {"dur": 0.5}, 0.2), (TR, "metal_hit", {"size": 0.6}, 0.55), (TR, "thud", {"mass": 0.8}, 0.4), (17.5, "metal_hit", {"size": 1.1}, 0.28)]
    ev += [(D_ + (k - 1) / 11 + .02, "metal_hit", {"size": 0.7 - .03 * k}, 0.10) for k in range(1, 15)]
    beds = [(0, 3.7, "roll", {"speed": 0.25}, 0.08), (A_, B_, "roll", {"speed": 0.35}, 0.06), (B_, 13.9, "roll", {"speed": 0.2}, 0.05), (C_, D_, "roll", {"speed": 0.3}, 0.05), (E_, DUR, "roll", {"speed": 0.25}, 0.07)]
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
