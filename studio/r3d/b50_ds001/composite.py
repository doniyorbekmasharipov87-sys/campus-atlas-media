"""Composite the chain-fountain Short (CAE-B50-DS001): 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps,
overlays (formulas one at a time synced to the voice, labels, dimension brackets, karaoke captions), audio = Edge voice + motion-synced
procedural SFX (bead clicks at the pickup rate, floor patter, link tick, whooshes on cuts), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/cf"); W_, H_ = 1080, 1920
C1, C2, LI, WH, GR, INK = (140, 196, 208), (190, 180, 232), (176, 204, 132), (246, 247, 248), (196, 198, 200), (22, 25, 30)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json")) if os.path.exists(f"{D}/labels.json") else None
B = shot_bounds
def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(215 * a),), outline=(out + (int(200 * a),)) if out else None, width=3)
def P(i, key): return LB[str(min(NF - 1, i))][key] if LB else None
def tag(d, i, key, txt, col, dx, dy, a):
    p = P(i, key)
    if not p or p[2] <= 0 or a <= 0: return
    x, y, _ = p; x = max(40, min(1040, x)); f = fB(34); tw = d.textlength(txt, font=f); bx = max(70, min(900 - tw, x + dx - tw / 2)); by = max(330, min(1300, y + dy)); al = int(240 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (48 if by < y else -6)), fill=INK + (al,), width=4); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=INK + (int(215 * a),), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def line(d, y, parts, f, a):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([480 - tw / 2 - 22, y - 8, 480 + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(205 * a),)); ctext(d, y, parts, f, a)
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)

def dim(d, i, ka, kb, txt, col, a, side=1):
    """vertical dimension bracket between two projected anchors"""
    pa, pb = P(i, ka), P(i, kb)
    if not pa or not pb or a <= 0.004: return
    x = min(880, max(80, (pa[0] + pb[0]) / 2)); ya, yb = max(570, min(1320, pa[1])), max(570, min(1320, pb[1])); c = col + (int(255 * a),); k = INK + (int(200 * a),)
    for (w_, cc) in ((9, k), (4, c)):
        d.line((x, ya, x, yb), fill=cc, width=w_); d.line((x - 16, ya, x + 16, ya), fill=cc, width=w_); d.line((x - 16, yb, x + 16, yb), fill=cc, width=w_)
    f = fB(38); tw = d.textlength(txt, font=f); bx = x + 24 if side > 0 else x - 24 - tw; bx = max(70, min(900 - tw, bx)); by = (ya + yb) / 2 - 26
    d.rounded_rectangle((bx - 14, by - 6, bx + tw + 14, by + 52), 14, fill=INK + (int(215 * a),), outline=c, width=2); d.text((bx, by), txt, font=f, fill=WH + (int(255 * a),))
NOTES = [(0.0, B[1], "illustrative 3D model · slowed ×4 · steady-state chain fountain"),
         (B[1], B[2], "model (Biggins & Warner): α = 0.12, β = 0.11 measured for a 4.5 mm ball chain"),
         (B[2], B[3], "model, not measurement · slowed ×40 · coiled pile simplified"),
         (B[3], B[4], "model: stiff 3-bead link · slowed · arrow lengths R = T/5"),
         (B[4], B[5], "model · slowed ×24 · arrows schematic, not to scale"),
         (B[5], CTA, "model · slowed ×24 · leg leans 5.5° → 14 cm (vertical legs: 16 cm)")]
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (200,)); d.text((78, 259), lab, font=f, fill=C1)
    if t < B[1]:                                                                   # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1]); panel(d, (60, 1030, 900, 1254), a)
        ctext(d, 1044, [("FALLING", WH), (" UP?", LI)], fB(96), a); ctext(d, 1166, [("it rises before it falls", GR)], fB(44), fade(t, 1.4, B[1]))
        tag(d, i, "apex", "above the rim!", LI, 230, 240, fade(t, 2.3, B[1]))
    elif t < B[2]:
        a = fade(t, B[1] + 0.1, B[2]); panel(d, (60, 316, 900, 540), a)
        ctext(d, 330, [("v = √( g·h₁ / (1 − α − β) )", WH)], fB(52), fade(t, B[1] + 0.1, B[2]))
        ctext(d, 420, [("= √(9.81 × 1 / 0.77) ≈ ", WH), ("3.6 m/s", LI)], fB(48), fade(t, 6.95, B[2]))
        dim(d, i, "h1top", "h1bot", "h₁ = 1 m", C1, fade(t, 5.3, B[2]), -1)
    elif t < B[3]:
        a = fade(t, B[2] + 0.1, B[3]); panel(d, (60, 316, 900, 440), a); ctext(d, 334, [("WHERE IT LIFTS OFF", WH)], fB(56), a)
        line(d, 470, [("ball + tiny rod = a stiff link", C2)], fB(42), fade(t, 11.6, B[3]))
        tag(d, i, "hl", "one link", C2, 190, 300, fade(t, 11.0, B[3]))
    elif t < B[4]:
        a = fade(t, B[3] + 0.1, B[4]); panel(d, (60, 316, 900, 440), a); ctext(d, 334, [("PULL ONE END UP", WH)], fB(56), a)
        line(d, 470, [("free link: the far end dips", GR)], fB(40), fade(t, 15.9, 17.3))
        line(d, 470, [("on the pile it can't dip", C1)], fB(40), fade(t, 17.3, 19.0))
        line(d, 470, [("the pile pushes back: ", WH), ("R", C2)], fB(42), fade(t, 19.0, B[4]))
        tag(d, i, "freefar", "dips", GR, -120, 140, fade(t, 16.1, 17.3))
        tag(d, i, "pilefar", "R: pile pushes up", C2, 150, 170, fade(t, 18.3, B[4]))
        line(d, 1290, [("rod model: R = ⅙·m·a  →  α = 1/6", WH)], fB(36), fade(t, 19.6, B[4]))
    elif t < B[5]:
        a = fade(t, B[4] + 0.1, B[5]); panel(d, (60, 450, 900, 674), a)
        ctext(d, 464, [("R = α · λ · v²", C2)], fB(70), a)
        ctext(d, 564, [("measured: α ≈ ", WH), ("0.12", LI)], fB(48), fade(t, 21.85, B[5]))
        line(d, 700, [("λ = mass per metre (kg/m) · v in m/s · R in N", GR)], fB(30), fade(t, 22.4, B[5]))
        tag(d, i, "takeoff", "pile push R", C2, -120, 230, fade(t, 21.7, 23.9))
        tag(d, i, "apex", "extra push lifts the arch", LI, 140, -40, fade(t, 23.9, B[5]))
    elif t < CTA:
        a = fade(t, B[5] + 0.1, CTA); panel(d, (60, 316, 900, 540), a)
        ctext(d, 330, [("h₂ = α·h₁(1 − sin θ) / (1 − α − β)", WH)], fB(46), a)
        ctext(d, 420, [("= 0.12 × 1 m × 0.90 / 0.77 ≈ ", WH), ("0.14 m", LI)], fB(44), fade(t, 28.6, CTA))
        dim(d, i, "h2top", "h2bot", "h₂ ≈ 14 cm", LI, fade(t, 27.0, 29.0), 1)
        line(d, 572, [("gravity on the falling side pays for it", C1)], fB(36), fade(t, 30.3, CTA))
    if t >= CTA:
        a = fade(t, CTA, DUR - .05, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((90, 300, 900, 790), 40, fill=INK + (int(225 * a),), outline=LI + (int(220 * a),), width=3)
        ctext(d, 320, [("Would a soft rope", WH)], fB(58), a, 495); ctext(d, 392, [("do the same?", LI)], fB(58), fade(t, CTA + 0.3, DUR - .05, 0.3), 495)
        ctext(d, 480, [("tell us below", GR)], fB(40), fade(t, CTA + 0.6, DUR - .05, 0.3), 495)
        ctext(d, 552, [("Thank you!", WH)], fB(62), fade(t, CTA + 1.8, DUR - .05, 0.3), 470); ah = fade(t, CTA + 1.8, DUR - .05, 0.3)
        if ah > 0.01: heart(d, 755, 590, 28 * pulse, (196, 92, 120, int(255 * ah)))
        ctext(d, 636, [("Like + ", WH), ("Subscribe", LI)], fB(58), fade(t, CTA + 3.0, DUR - .05, 0.3), 495); ctext(d, 730, [("CAMPUS ATLAS EUROPE", GR)], fB(30), a, 495)
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1490, 480 + tw / 2 + 18, 1528], radius=18, fill=INK + (175,)); ctext(d, 1494, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1392
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (215,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=LI if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def audio():
    """SFX from the same model: in the close shots a soft bead click each time a bead leaves the pile (rate v/p/slow, thinned),
    floor patter while the wide shots show the landing, one metal tick when the highlighted link lifts, whooshes on cuts. No music."""
    from scipy.io import wavfile
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.035) for c in CUTS]
    rng = np.random.default_rng(7)
    for k in range(len(SHOTS)):
        a0, a1 = shot_bounds[k], shot_bounds[k + 1]; s = SLOW[k]
        if s is None:                                                              # model shot: link ticks
            ev += [(15.0, "gear_tick", {"size": 0.25}, 0.10), (17.4, "gear_tick", {"size": 0.25}, 0.10), (18.2, "metal_hit", {"size": 0.10, "hardness": 0.6}, 0.08)]; continue
        import chain as _ch; rate = _ch.V / _ch.P / s                                                          # beads per second leaving the pile on screen
        step = max(1.0 / rate, 0.045)                                              # thin out to <= 22 clicks/s (real speed becomes a rattle bed)
        tt = a0 + 0.02
        while tt < min(a1, DUR - 0.3):
            g = 0.05 if s >= 24 else 0.035
            ev.append((tt + rng.uniform(-0.01, 0.01), "gear_tick", {"size": float(rng.uniform(0.10, 0.22))}, g * (0.6 if t_ge(tt) else 1.0))); tt += step * rng.uniform(0.8, 1.25)
    ev.append((11.6, "metal_hit", {"size": 0.08, "hardness": 0.7}, 0.12))
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.40
    n = len(buf); tt = np.arange(n) / sr                                           # rattle bed (filtered noise) for the fast shots: real chain hiss
    x = rng.normal(0, 1, n); F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sr); F[(fr < 1500) | (fr > 9000)] = 0; bed = np.fft.irfft(F, n); bed /= np.max(np.abs(bed))
    env = np.interp(tt, [0, B[1] - 0.05, B[1], B[2] - 0.05, B[2]], [0.35, 0.35, 1.0, 1.0, 0.0])
    buf += bed * env * 0.10
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-13.6:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
def t_ge(x): return x >= CTA
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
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
            if not os.path.exists(p): p = sorted(__import__("glob").glob(f"{D}/st*/s_{float(s):05.2f}.jpg"))[0]
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
