"""Composite the interleaved-books Short (CAE-B50-DS007): 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps,
overlays (formulas one at a time, labels, karaoke captions), audio = Edge voice + motion-synced procedural SFX, NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/bk"); W_, H_ = 1080, 1920
BL, GN, WH, GR, INK = (132, 172, 222), (138, 204, 160), (246, 247, 248), (190, 194, 200), (16, 19, 23)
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
def ctext(d, y, parts, f, a=1.0, cx=540):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(215 * a),), outline=(out + (int(200 * a),)) if out else None, width=3)
def tag(d, i, key, txt, col, dx, dy, a):
    if not LB: return
    x, y, z = LB[str(min(NF - 1, i))][key]
    if z <= 0: return
    x = max(40, min(1040, x)); f = fB(34); tw = d.textlength(txt, font=f); bx = max(76, min(904 - tw, x + dx - tw / 2)); by = max(640, min(1290, y + dy)); al = int(240 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (48 if by < y else -6)), fill=INK + (al,), width=4); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=INK + (int(215 * a),), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def line(d, y, parts, f, a):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([540 - tw / 2 - 22, y - 8, 540 + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(205 * a),)); ctext(d, y, parts, f, a)
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
NOTES = [(0.0, B[2], "illustrative 3D model · 60 sheets per book · real time"),
         (B[2], B[4], "model, not measurement · sheets drawn ×3 thicker, angles exaggerated ×3"),
         (B[4], B[5], "tension map = model T(z) = T*·e^(α(1−z²)), not a measurement"),
         (B[5], B[6], "model numbers: μ = 0.7 · ε = 0.1 mm · d = 30 mm · T* = 0.01 N"),
         (B[6], CTA, "exploded view: book B moved out to show the layers, not a real pull")]
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (200,)); d.text((78, 259), lab, font=f, fill=GN)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA and d.textlength(lab or "", font=fB(26)) < 560: tw = d.textlength(s, font=f); d.rounded_rectangle([W_ - 210 - tw, 252, W_ - 178, 294], radius=20, fill=INK + (150,)); d.text((W_ - 194 - tw, 259), s, font=f, fill=GR)
    if t < B[1]:                                                        # hook
        if t < 2.3:
            a = 1.0 if t < 0.02 else fade(t, 0, 2.3); panel(d, (60, 316, 900, 540), a); ctext(d, 330, [("TWO BOOKS.", WH)], fB(78), a, 480); ctext(d, 430, [("JUST PAPER?", BL)], fB(84), a, 480)
        else:
            a = fade(t, 2.3, B[1]); panel(d, (60, 316, 900, 520), a); ctext(d, 330, [("pull harder →", WH)], fB(66), a, 480); ctext(d, 424, [("nothing moves", GN)], fB(70), a, 480)
        a = fade(t, 0.9, B[1])
        if a > 0: tag(d, i, "springB", "spring gauge stretches", BL, -260, 150, a)
    elif t < B[2]:
        a = fade(t, B[1] + 0.1, B[2]); panel(d, (60, 316, 900, 540), a); ctext(d, 330, [("ONE PAIR OF PAGES", WH)], fB(62), a, 480)
        ctext(d, 420, [("f ≤ μN", BL)], fB(84), fade(t, 5.4, B[2]), 480)
        line(d, 1240, [("N = just the paper's weight → ", GR), ("tiny", WH)], fB(40), fade(t, 6.0, B[2]))
        a = fade(t, 4.8, B[2])
        if a > 0: tag(d, i, "pageA", "page of book A", BL, -60, 160, a)
        if a > 0: tag(d, i, "pageB", "page of book B", GN, 40, -170, a)
    elif t < B[3]:
        a = fade(t, B[2] + 0.1, B[3]); panel(d, (60, 316, 900, 540), a); ctext(d, 330, [("each page bends", WH)], fB(62), a, 480)
        ctext(d, 420, [("sin θ", BL), ("ₙ", BL), (" ≈ nε / d", WH)], fB(80), fade(t, 9.6, B[3]), 480)
        a = fade(t, 8.4, B[3])
        if a > 0: tag(d, i, "spine", "clamped at the spine", BL, 120, 170, a)
        a = fade(t, 9.0, B[3])
        if a > 0: tag(d, i, "fan", "fan-out length d", WH, 120, -190, a)
        a = fade(t, 10.0, B[3])
        if a > 0: tag(d, i, "alt", "pages alternate A·B", GN, -40, 200, a)
    elif t < B[4]:
        a = fade(t, B[3] + 0.1, B[4]); panel(d, (60, 316, 900, 560), a, BL)
        ctext(d, 330, [("pull T along the page", WH)], fB(52), a, 480)
        ctext(d, 410, [("N", GN), ("ₙ", GN), (" ≈ T", WH), ("ₙ", WH), (" sin θ", WH), ("ₙ", WH)], fB(84), fade(t, 14.2, B[4]), 480)
        line(d, 1240, [("ε = 0.1 mm · d = 30 mm  →  outer page θ ≈ 5.7°", GR)], fB(36), fade(t, 12.6, B[4]))
        a = fade(t, 12.6, B[4])
        if a > 0: tag(d, i, "Ttip", "T: pull toward the spine", BL, -60, -250, a)
        a = fade(t, 14.6, B[4])
        if a > 0: tag(d, i, "Nbase", "N: presses on the pages below", GN, 60, -230, a)
    elif t < B[5]:
        a = fade(t, B[4] + 0.1, B[5]); panel(d, (60, 316, 900, 560), a, GN)
        ctext(d, 330, [("friction loads the next page", WH)], fB(46), a, 480)
        ctext(d, 404, [("T", BL), ("ₙ", BL), (" − T", BL), ("ₙ₊₁", BL), (" = 4μ(nε/d)·T", WH), ("ₙ", WH)], fB(58), fade(t, 18.0, B[5]), 480)
        ctext(d, 478, [("the pull feeds itself", GN)], fB(46), fade(t, 20.4, B[5]), 480)
        a = fade(t, 19.4, B[5])
        if a > 0: tag(d, i, "middle", "middle pages: most tension", BL, 140, 200, a)
        a = fade(t, 18.4, B[5])
        if a > 0: tag(d, i, "outer", "outer pages: tiny pull T*", WH, 120, -200, a)
    elif t < B[6]:
        a = fade(t, B[5] + 0.1, B[6]); panel(d, (60, 316, 900, 620), a, BL)
        ctext(d, 330, [("α = 2μεM² / d", WH)], fB(74), a, 480)
        ctext(d, 424, [("30 sheets/book:  α = 1.05 → ", GR), ("0.63 N", WH)], fB(40), fade(t, 23.4, B[6]), 480)
        ctext(d, 480, [("60 sheets/book:  α = 4.2 → ", GR), ("17 N", WH)], fB(40), fade(t, 24.4, B[6]), 480)
        ctext(d, 540, [("double the pages → grip ", WH), ("×27", GN)], fB(48), fade(t, 25.6, B[6]), 480)
    elif t < CTA:
        a = fade(t, B[6] + 0.1, CTA); panel(d, (60, 316, 900, 560), a)
        ctext(d, 330, [("LAB TEST  ", WH), ("Alarcón et al., PRL 2016", GR)], fB(40), a, 480)
        ctext(d, 392, [("≈10× sheets → ", WH), ("≈10 000× force", BL)], fB(54), fade(t, 28.9, CTA), 480)
        ctext(d, 468, [("No glue. ", WH), ("Just friction.", GN)], fB(56), fade(t, 32.6, CTA), 480)
        a = fade(t, 29.2, CTA)
        if a > 0: tag(d, i, "bookB", "book B (exploded)", GN, -40, -180, a)
    if t >= CTA:
        a = fade(t, CTA, DUR - .05, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 300, 930, 560), 40, fill=INK + (int(225 * a),), outline=GN + (int(220 * a),), width=3)
        ctext(d, 318, [("Thank you!", WH)], fB(76), a); heart(d, 852, 366, 32 * pulse, (196, 92, 120, int(255 * a)))
        ctext(d, 412, [("Like + ", WH), ("Subscribe", GN)], fB(68), a); ctext(d, 502, [("CAMPUS ATLAS EUROPE", BL)], fB(32), a)
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([540 - tw / 2 - 18, 1502, 540 + tw / 2 + 18, 1540], radius=18, fill=INK + (175,)); ctext(d, 1506, [(note, GR)], fI(24), 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f); x = (W_ - tw) / 2; y = 1404
            d.rounded_rectangle([x - 26, y - 10, x + tw + 26, y + 78], radius=24, fill=INK + (215,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GN if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def rustle(dur, seed=3):
    """paper sliding on paper: band-passed noise with a grainy, irregular envelope (procedural, ours)."""
    rng = np.random.default_rng(seed); n = int(sfx.SR * dur); x = rng.normal(0, 1, n); F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sfx.SR)
    F[(fr < 900) | (fr > 7500)] = 0; s = np.fft.irfft(F, n); g = np.repeat(rng.uniform(0.35, 1.0, n // 480 + 1), 480)[:n]
    env = np.minimum(1, np.minimum(np.arange(n) / (0.04 * sfx.SR), (n - np.arange(n)) / (0.08 * sfx.SR))); s = s * g * env
    return s / (np.max(np.abs(s)) + 1e-9)
def audio():
    ev = [(c - 0.12, "whoosh", {"dur": 0.4}, 0.06) for c in CUTS]
    ev += [(0.25, "metal_hit", {"size": 0.2, "hardness": 0.3}, 0.06), (4.95, "gear_tick", {"size": 0.5}, 0.10), (7.45, "gear_tick", {"size": 0.5}, 0.08),
           (23.05, "metal_hit", {"size": 0.25, "hardness": 0.3}, 0.05), (33.2, "thud", {"mass": 0.4}, 0.10)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    from scipy.io import wavfile
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.22     # event track comes normalised to 0.8 peak: bring it under the rustle beds
    def add(t0, t1, g, seed, speedf=None):
        s = rustle(t1 - t0, seed); k = int(t0 * sr)
        if speedf: s = s * np.array([speedf(t0 + q / sr) for q in range(len(s))])
        e = min(len(buf), k + len(s)); buf[k:e] += s[:e - k] * g
    vmax = 40.0 / (7.4 - 4.9) * 1.5
    add(4.9, 7.45, 0.30, 5, lambda t: min(1.0, abs(pair_u(t + 0.01) - pair_u(t - 0.01)) / 0.02 / vmax * 1.6))    # single pair sliding, loudness ~ speed
    vs = 130.0 / (33.2 - 28.8) * 1.5
    add(28.8, 33.25, 0.26, 9, lambda t: min(1.0, abs(sep_x(t + 0.01) - sep_x(t - 0.01)) / 0.02 / vs * 1.6))        # 60 pages sliding out
    add(0.2, 2.6, 0.05, 11, lambda t: min(1.0, abs(pull_e(t + 0.01) - pull_e(t - 0.01)) / 0.02 / 11.0))           # spring + cord taking the load
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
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
