"""Composite the ball-bearing Short: 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
audio = voice segments + motion-synced SFX from motion.py, NO music, loudnorm -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/bb"); W_, H_ = 1080, 1920
CY, VI, EM, WH, GR = (0, 229, 255), (190, 130, 255), (0, 245, 160), (242, 244, 248), (172, 176, 184)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json")); TL = T_STOP[MU_SLIDE]
LABELS = [(0, A_, "REAL TIME · CUTAWAY HOUSINGS"), (A_, B_, "EXPLODED VIEW · SLOW MOTION ×1/10"), (B_, C_, "CUTAWAY · SLOW MOTION ×1/10"), (C_, D_, "CUTAWAY · REAL TIME"), (D_, E_, "REAL TIME")]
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
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 150)); d.text((78, 259), lab, font=f, fill=CY)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA: d.text((W_ - 60 - d.textlength(s, font=f), 260), s, font=f, fill=(150, 154, 162))
    if t < A_ or D_ <= t < CTA:                              # the race: live rpm of both wheels
        a = fade(t, 0, A_) if t < A_ else fade(t, D_, CTA)
        rl, rr = rpm(MU_SLIDE, t), rpm(MU_ROLL, t)
        pill(d, i, "baseL", [("STOPPED · 3.3 s", VI)] if t >= TL else [("sleeve ", GR), (f"{rl:3.0f} rpm", VI)], VI, a)
        pill(d, i, "baseR", [("bearing ", GR), (f"{rr:3.0f} rpm", CY)], CY, a)
    if t < A_:
        a = fade(t, 0, A_); a0 = 1.0 if t < 0.01 else a
        ltext(d, 60, 312, [("SAME PUSH. SAME WHEEL.", WH)], fB(50), a0); ltext(d, 60, 374, [("WHICH SPINS", EM)], fB(94), a0); ltext(d, 60, 474, [("LONGER?", EM)], fB(94), a0)
    elif t < B_:
        a = fade(t, A_ + .05, B_); ctext(d, 312, [("INSIDE: ", WH), ("BALL BEARING", CY)], fB(76), a)
        for k, txt, col, dx, dy, t0 in (("outer", "outer ring (fixed)", WH, 120, -170, 4.35), ("ball", "8 steel balls", EM, 120, 120, 4.75), ("cage", "cage", VI, 170, 110, 5.1), ("inner", "inner ring + shaft", CY, 80, 150, 5.45)):
            a = fade(t, t0, B_ - .05)
            if a > 0: tag(d, i, k, txt, col, dx, dy, a)
    elif t < C_:
        a = fade(t, B_, C_); panel(d, (150, 304, 930, 478), a); ps = math.degrees(hero_psi(t)); cg = ps * K_CAGE
        for cx, n, v, c in ((345, "shaft turns", ps, WH), (735, "cage turns", cg, VI)): ctext(d, 308, [(n, GR)], fI(34), a, cx=cx); ctext(d, 344, [(f"{v:.0f}°", c)], fB(104), a, cx=cx)
        a = fade(t, 7.3, C_); panel(d, (60, 500, 1020, 582), a); ctext(d, 510, [("ω", WH), ("cage", GR), (" = ½ω(1 − D/d", WH), ("m", GR), (") = ", WH), ("0.38 ω", VI)], fB(46), a)
        a = fade(t, 6.75, 9.3)
        if a > 0: tag(d, i, "topball", "rolls, not rubs", EM, 150, -200, a)
    elif t < D_:
        a = fade(t, C_, D_); panel(d, (60, 304, 1020, 560), a); ctext(d, 312, [("M = ", WH), ("μ", EM), (" · P · d / 2", WH)], fB(80), a)
        if t < 13.15: ctext(d, 420, [("sliding steel ", GR), ("μ ≈ 0.42", VI)], fB(52), a); ctext(d, 486, [("M = 0.42·69.7 N·0.01 m = ", WH), ("0.29 N·m", VI)], fB(38), a)
        else: ctext(d, 420, [("ball bearing ", GR), ("μ ≈ 0.0015", CY)], fB(52), a); ctext(d, 486, [("M = 0.0015·69.7 N·0.01 m = ", WH), ("0.0010 N·m", CY)], fB(38), a)
        a = fade(t, C_ + .2, 12.8)
        if a > 0: tag(d, i, "slide", "sliding contact", VI, 140, 200, a)
        a = fade(t, 13.6, D_)
        if a > 0: tag(d, i, "roll", "rolling balls", CY, -140, 230, a)
    elif t < E_:
        a = fade(t, D_, E_); panel(d, (60, 304, 1020, 560), a); ctext(d, 312, [("0.42 / 0.0015 = ", WH), ("280×", EM)], fB(84), a); ctext(d, 414, [("less friction", EM)], fB(56), a)
        ctext(d, 488, [("stops after ", GR), ("3.3 s", VI), (" vs ", GR), ("≈ 15 min", CY)], fB(40), fade(t, 16.9, E_))
    if t >= CTA:
        a = fade(t, CTA, DUR - .1, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 250, 930, 500), 40, fill=(8, 8, 10, int(215 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 268, [("Thank you!", WH)], fB(76), a); heart(d, 850, 316, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 362, [("Like + ", WH), ("Subscribe", EM)], fB(68), a); ctext(d, 450, [("CAMPUS ATLAS EUROPE", CY)], fB(32), a)
    note = ("model: steel disc Ø240 mm, 7.1 kg · 180 rpm · constant μ, no air drag" if t < A_ or t >= D_ else "6204 bearing: 8 balls Ø7.94 mm, d_m ≈ 33.5 mm" if t < C_ else "μ: dry steel 0.42 (Eng. Toolbox) · ball bearing 0.0015 (NTN)")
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
    ev = [(c - 0.12, "whoosh", {"dur": 0.45}, 0.16) for c in CUTS] + [(12.75, "whoosh", {"dur": 0.8}, 0.14)]
    ev += [(TL, "metal_hit", {"size": 0.9}, 0.30), (TL, "thud", {"mass": 1.2}, 0.45)]                          # sleeve wheel stops dead
    ev += [(A_ + .6, "metal_hit", {"size": 0.35}, 0.32), (A_ + 1.05, "gear_tick", {"size": 0.5}, 0.35), (6.2, "metal_hit", {"size": 0.35}, 0.4), (6.35, "gear_tick", {"size": 0.4}, 0.45)]   # parts slide apart / click home
    p = None
    for n in range(int(A_ * 1200), int(C_ * 1200)):                                                             # one soft tick each time a ball passes the top (cage angle)
        t = n / 1200; k = math.floor(math.degrees(hero_psi(t) * K_CAGE) / 45)
        if p is not None and k != p and t > A_ + .2: ev.append((t, "gear_tick", {"size": 0.8}, 0.22))
        p = k
    sl = [(TL * k / 8, TL * (k + 1) / 8, "roll", {"speed": 0.95}, 0.17 * wheel(MU_SLIDE, TL * (k + .5) / 8)[1] / W0) for k in range(8)]   # sleeve scrape fades with its speed
    beds = sl + [(0, A_, "roll", {"speed": 0.30}, 0.07), (A_, C_, "roll", {"speed": 0.08}, 0.05), (C_, CTA, "roll", {"speed": 0.30}, 0.06), (CTA, DUR, "roll", {"speed": 0.2}, 0.03)]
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
