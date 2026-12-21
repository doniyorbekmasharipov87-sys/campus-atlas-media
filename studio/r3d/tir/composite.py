"""Composite the total-internal-reflection Reel: 540x960 Cycles frames -> 1080x1920 60 fps + overlays + audio (voice, thank-you,
event-synced SFX from the ray trace, NO music, loudnorm -14 LUFS).  python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/campus-atlas-media/studio"); sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d/tir")
import glowkit as gk, sfx
import tir_trace as TT
from scipy.io import wavfile

D = "/home/claude/tir"; W, H, FPS = 1080, 1920, 60; NF = 2004; DUR = NF / FPS; CTA_T = 28.0
TA0, TA1, TB0, TB1 = 0.25, 7.2, 16.25, 19.0
SA, HA = TT.trace(5.0); SB, HB = TT.trace(2.0)
def hit_times(segs, hits, t0, t1):
    s, ends = 0.0, []
    for p0, p1, I, k in segs: s += math.dist(p0, p1); ends.append((p1, s))
    tot = s; out = []
    for h in hits:
        sh = next(e for p, e in ends if math.dist(p, h["p"]) < 1e-6); out.append((t0 + (t1 - t0) * sh / tot, h))
    return out
HTA, HTB = hit_times(SA, HA, TA0, TA1), hit_times(SB, HB, TB0, TB1)
CY, VI, EM, WH, GR = (0, 229, 255), (190, 130, 255), (0, 245, 160), (242, 244, 248), (150, 154, 162)
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)
wv = json.load(open(f"{D}/w.json"))["words"]; wc = json.load(open(f"{D}/cta/w.json"))["words"]
WORDS = [dict(w, start=w["start"] + 0.2, end=w["end"] + 0.2) for w in wv] + [dict(w, start=w["start"] + CTA_T, end=w["end"] + CTA_T) for w in wc]
def at(tok, n=1):
    k = 0
    for w in WORDS:
        if w["text"].lower().strip(".,!?:") == tok.lower():
            k += 1
            if k == n: return w["start"]
    raise KeyError(tok)
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
THA = HA[8]["inc"]; LEAK = next(h for h in HB if h["kind"] == "leak"); MINA = min(h["inc"] for h in HA if h["kind"] == "tir")
LABELS = [(0, 4.0, "WIDE VIEW"), (4.0, 7.4, "TRACKING CAMERA · LIGHT SLOWED"), (7.4, 14.0, "MACRO VIEW · ONE REFLECTION"), (14.0, 16.0, "ORBIT VIEW"),
          (16.0, 20.0, "TIGHT BEND · R = 2 cm"), (20.0, 27.8, "CUTAWAY · OPTICAL FIBRE (MAGNIFIED)")]
tE, t42, tTot, tBend, tLeak, tFib, tAft = at("escape"), at("forty-two"), at("total"), at("bend", 2), at("leaks"), at("fibre-optic"), at("after")
F = [(tE, 14.0, [(r"$n_1 \sin\theta_1 = n_2 \sin\theta_2$", WH)], "Snell's law · glass n₁ = 1.50 → air n₂ = 1.00"),
     (t42, 16.0, [(r"$\sin\theta_c = 1/1.50 \Rightarrow $", WH), (r"$\theta_c = 41.8^\circ$", CY)], "hit the wall at more than θc from the normal → 100 % reflected"),
     (tTot, 16.0, [(r"$\theta_{min} = %.1f^\circ > 41.8^\circ$" % MINA, EM)], "smallest angle in this rod (bend radius 5 cm): light is trapped"),
     (tBend + 1.2, 20.0, [(r"$\theta = %.1f^\circ < 41.8^\circ$" % LEAK["inc"], VI)], "bend radius 2 cm: Fresnel → %.0f %% escapes at the bend" % (100 * (1 - TT.fresnel_R(LEAK['inc'], 1.5, 1.0)))),
     (tAft, 27.8, [(r"$18\ \mathrm{dB} \Rightarrow 10^{-1.8} = $", WH), (r"$1.6\,\%$", EM)], "0.18 dB/km × 100 km (Corning SMF-28 Ultra, 1550 nm)")]
@functools.lru_cache(maxsize=None)
def formula_img(i):
    t0, t1, pieces, note = F[i]
    im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); gk.tex_row(im, pieces, 58, size=44)
    d = ImageDraw.Draw(im); f = fI(26); tw = d.textlength(note, font=f); d.text(((W - tw) / 2, 112), note, font=f, fill=GR)
    return im
def ctext(d, y, parts, f, a=1.0, stroke=True):
    tw = sum(d.textlength(s, font=f) for s, _ in parts); x = (W - tw) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a))); x += d.textlength(s, font=f)
def fade(t, a, b, r=0.2): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / r if a > 0 else 1.0, (b - t) / r))
def heart(d, cx, cy, s, col):
    pts = [(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)]
    d.polygon(pts, fill=col)
def overlay(t):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); end = t >= CTA_T
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab and not end:
        f = fB(26); tw = d.textlength(lab, font=f)
        d.rounded_rectangle([60, 256, 60 + tw + 36, 302], radius=23, outline=CY + (210,), width=2, fill=(0, 0, 0, 130)); d.text((78, 265), lab, font=f, fill=CY)
    if t < 3.6:
        ctext(d, 330, [("LIGHT ONLY GOES STRAIGHT", WH)], fB(56)); ctext(d, 405, [("HOW DOES IT ", WH), ("TURN?", CY)], fB(92))
    elif t < 7.6:
        n = sum(1 for th, h in HTA if th <= t and h["kind"] == "tir")
        ctext(d, 335, [("reflections: ", WH), (f"{n}", CY)], fB(78), fade(t, 3.6, 7.6)); ctext(d, 430, [("none of the light escapes", GR)], fI(36), fade(t, 4.6, 7.6))
    elif 8.4 <= t < 14.0:
        a_ = fade(t, 8.4, 14.0); d.rounded_rectangle([150, 318, 930, 420], radius=30, fill=(0, 0, 0, int(190 * a_)))
        ctext(d, 335, [(f"{THA:.1f}°", EM), (" from the normal", WH)], fB(64), a_)
    elif 14.0 <= t < 16.0:
        ctext(d, 330, [("TOTAL INTERNAL", CY)], fB(80), fade(t, 14.0, 16.0)); ctext(d, 420, [("REFLECTION", CY)], fB(80), fade(t, 14.0, 16.0))
    elif 16.2 <= t < 20.0:
        ctext(d, 335, [("too tight → ", WH), ("it leaks", VI)], fB(70), fade(t, 16.2, 20.0))
    elif 20.2 <= t < 27.8:
        ctext(d, 330, [("core ~8 µm · cladding 125 µm", WH)], fB(46), fade(t, 20.2, 27.8)); ctext(d, 395, [("coating ~250 µm · drawn magnified", GR)], fI(34), fade(t, 20.2, 27.8))
    vis = [i for i, f in enumerate(F) if f[0] <= t < f[1]][-2:]
    if vis and not end:
        top = 1035; d.rounded_rectangle([60, top - 10, W - 60, top + 150 * len(vis) + 2], radius=28, fill=(0, 0, 0, 165), outline=CY + (60,), width=2)
        for j, i in enumerate(vis):
            fi = formula_img(i); k = min(1.0, (t - F[i][0]) / 0.25)
            if k < 1: a = np.array(fi); a[..., 3] = (a[..., 3] * k).astype(np.uint8); fi = Image.fromarray(a)
            o.alpha_composite(fi, (0, top + 150 * j))
    if 3.6 <= t < 27.8:
        s = "exact ray trace (Snell + Fresnel) · n = 1.50 · light drawn billions of times slower" if t < 20 else "real fibres trap light at a slightly lower-index cladding, not at air"
        ctext(d, 1452, [(s, GR)], fI(22), 0.95, stroke=False)
    if end:
        a = min(1.0, (t - CTA_T) / 0.4); pulse = 1 + 0.08 * math.sin((t - CTA_T) * 6)
        d.rounded_rectangle((150, 300, 930, 600), 40, fill=(8, 8, 10, int(210 * a)), outline=CY + (int(220 * a),), width=3)
        ctext(d, 330, [("Thank you!", WH)], fB(80), a); heart(d, 845, 372, 34 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 440, [("Like + ", WH), ("Follow", EM)], fB(70), a); ctext(d, 530, [("CAMPUS ATLAS EUROPE", CY)], fB(34), a)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            if tw > 940: f = fB(int(54 * 940 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 1362
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + f.size + 20], radius=24, fill=(6, 6, 8, 200))
            for w in ch:
                d.text((x, y), w["text"], font=f, fill=EM if w["start"] <= t <= w["end"] + 0.1 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    f = fI(24); s = "@campusatlaseurope"; d.text(((W - d.textlength(s, font=f)) / 2, 1488), s, font=f, fill=(110, 114, 122))
    return o
def frame(i):
    t = i / FPS; im = Image.open(f"{D}/fr/f_{i:04d}.jpg").resize((W, H), Image.LANCZOS).convert("RGBA")
    if t >= CTA_T:
        k = min(1.0, (t - CTA_T) / 0.5); im = Image.blend(im, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 0.35 * k)
    im.alpha_composite(overlay(t)); return im.convert("RGB")
def audio():
    ev = [(0.05, "gear_tick", {"size": 0.2}, 0.35), (0.06, "metal_hit", {"size": 0.08, "hardness": 0.6}, 0.2)]
    for th, h in HTA + HTB:
        if h["kind"] == "tir": ev.append((th, "glass_ping", {"size": 0.12}, 0.10))
        elif h["kind"] == "leak": ev += [(th, "glass_ping", {"size": 0.3}, 0.35), (th, "whoosh", {"dur": 0.5}, 0.2)]
    ev.append((TB0, "gear_tick", {"size": 0.2}, 0.3))
    for tb in (4.0, 7.4, 14.0, 16.0, 20.0, 27.8): ev.append((tb, "whoosh", {"dur": 0.8}, 0.18))
    ev += [(20.6, "metal_hit", {"size": 0.2}, 0.25), (21.8, "glass_ping", {"size": 0.2}, 0.2)]
    sfx.track(DUR, ev, f"{D}/sfx.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/voice.mp3", "-i", f"{D}/cta/voice.mp3", "-i", f"{D}/sfx.wav", "-filter_complex",
                    f"[0:a]adelay=200|200,aresample=48000[v0];[1:a]adelay={int(CTA_T*1000)}|{int(CTA_T*1000)},aresample=48000[c];"
                    f"[v0][c]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={DUR}[v];[2:a]aresample=48000,volume=0.28[s];"
                    f"[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True)
    print("mix.wav")
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{D}/mix.wav",
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "60",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    elif c == "still":
        os.makedirs(f"{D}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            i = min(NF - 1, int(float(s) * FPS))
            if os.path.exists(f"{D}/fr/f_{i:04d}.jpg"): frame(i).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
            else:
                bg = Image.new("RGBA", (W, H), (20, 20, 24, 255)); bg.alpha_composite(overlay(float(s))); bg.convert("RGB").save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
