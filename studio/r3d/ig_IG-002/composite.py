"""Composite IG-002 'Fold a sheet 20 times': 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays
(question + A/B, live fold counter, formula synced to the voice, scale tags, reveal, strip length, end question, karaoke captions),
audio = Edge voice + event-synced SFX (paper swish on every fold, crease press, strained crinkle on the jammed 8th fold, rising whooshes
when the model doubles, soft cut whooshes, room tone), NO music, loudnorm about -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic2"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
C1, C2, LI, WH, GR, INK = (140, 196, 208), (190, 180, 232), (176, 204, 132), (246, 247, 248), (200, 202, 204), (22, 25, 30)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{VD}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
def wt(sec, word):                       # global start time of a word in voice section sec
    for w in json.load(open(f"{VD}/v{sec}/w.json"))["words"]:
        if w["text"].lower().startswith(word.lower()): return VOICE[sec] + w["start"]
    raise KeyError(word)
LB = json.load(open(f"{D}/labels.json")) if os.path.exists(f"{D}/labels.json") else None
B = shot_bounds
T_TEN, T_HUND = wt(0, "Ten"), wt(0, "hundred"); T_EACH = wt(1, "Each"); T_REAL = wt(2, "Real"); T_IDEAL = wt(2, "ideal")
T_MUG, T_YOU, T_HOUSE = wt(3, "centi"), wt(3, "taller"), wt(3, "four-"); T_MILL, T_105, T_TOWER = wt(4, "million"), wt(4, "hundred"), wt(4, "thirty")
T_STRIP = wt(5, "fifty")
def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(215 * a),), outline=(out + (int(200 * a),)) if out else None, width=3)
def P(i, key):
    if not LB: return None
    return LB[str(min(NF - 1, i))].get(key)
def tag(d, i, key, txt, col, dx, dy, a, size=34, dot=True, slot=None):
    p = P(i, key)
    if not p or p[2] <= 0 or a <= 0.004: return
    x, y, _ = p; f = fB(size); tw = d.textlength(txt, font=f); al = int(240 * a)
    if y < 600 or y > 1340:                        # anchor hidden under the top panel / captions: fixed slot, no leader
        if slot is None: return
        bx = 84 if slot == "L" else 876 - tw; by = 600; dot = False
    else:
        bx = max(60, min(910 - tw, x + dx - tw / 2)); by = max(600, min(1330, y + dy))
    if dot:
        ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (size + 14 if by < y else -6)), fill=INK + (al,), width=4)
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + size + 14), 14, fill=INK + (int(215 * a),), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def line(d, y, parts, f, a):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([480 - tw / 2 - 22, y - 8, 480 + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(205 * a),)); ctext(d, y, parts, f, a)
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def fmt_h(h):
    if h < 0.01: return f"{h * 1000:.1f} mm"
    if h < 1.0: return f"{h * 100:.1f} cm"
    return f"{h:.2f} m" if h < 10 else f"{h:.1f} m"
NOTES = [(0.0, B[1], "graph-paper sheet 210 × 297 mm, 0.1 mm thick (80 g/m² copy paper) · 3D animation"),
         (B[1], B[2], "each extra fold needs about 4× more paper length (Guinness World Records)"),
         (B[2], B[3], "ideal model h = 0.1 mm × 2ⁿ: no crease bulge, no air · stack drawn as 2ⁿ A4 sheets · true scale"),
         (B[3], CTA, "Gallivan's strip-length formula (one fold direction), t = 0.1 mm · record: Guinness World Records")]
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS)); k = shot(t)
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (200,)); d.text((78, 259), lab, font=f, fill=C1)
    if t < 6.2:                                                                     # hook: question + A/B
        a = 1.0 if t < 0.02 else fade(t, 0, 6.2); panel(d, (60, 330, 900, 560), a)
        ctext(d, 344, [("FOLD IT ", WH), ("20×", LI)], fB(100), a); ctext(d, 474, [("how tall is the stack?", GR)], fB(50), a)
        aa, ab = fade(t, T_TEN - 0.05, 6.2), fade(t, T_HUND - 0.05, 6.2)
        if aa > 0: d.rounded_rectangle((90, 600, 450, 700), 26, fill=INK + (int(220 * aa),), outline=C1 + (int(230 * aa),), width=3); ctext(d, 614, [("A · ", C1), ("10 cm", WH)], fB(56), aa, 270)
        if ab > 0: d.rounded_rectangle((510, 600, 870, 700), 26, fill=INK + (int(220 * ab),), outline=C2 + (int(230 * ab),), width=3); ctext(d, 614, [("B · ", C2), ("100 m", WH)], fB(56), ab, 690)
    elif t < B[2]:                                                                  # live fold counter (desk)
        kk, th = fold_state(t); n = kk + (1 if th > 2.6 and kk < 7 else 0)
        a = fade(t, 6.2, B[2]); panel(d, (60, 330, 900, 560), a)
        ctext(d, 344, [("FOLDS  ", GR), (f"{n}", WH)], fB(92), a)
        ctext(d, 466, [(f"{2 ** n:,} layers", C1), ("  ·  ", GR), (fmt_h(T_SHEET * 2 ** n), LI)], fB(50), a)
        line(d, 604, [("each fold doubles:  ", GR), ("h = 0.1 mm × 2ⁿ", WH)], fB(42), fade(t, T_EACH, B[2]))
        line(d, 690, [("real paper jams at ≈ 7 folds", C2)], fB(42), fade(t, T_REAL, B[2]))
    elif t < B[3]:                                                                  # ideal model growth
        n = nfold(t); ni = int(math.floor(n + 1e-6)); h = height(n)
        a = fade(t, B[2] + 0.05, B[3]); panel(d, (60, 330, 900, 560), a)
        ctext(d, 344, [("FOLDS  ", GR), (f"{ni}", WH)], fB(92), a)
        ctext(d, 466, [(f"{2 ** ni:,} layers", C1), ("  ·  ", GR), (fmt_h(h), LI)], fB(50), a)
        sl = "L" if 22.1 < t < 24.75 or t < 20.15 else "R"; sr = "R" if sl == "L" else "L"
        tag(d, i, "top", "stack " + fmt_h(h), LI, 150, -60, fade(t, B[2] + 0.2, B[3]), 32, slot=sl)
        tag(d, i, "mug", "mug ≈ 10 cm", C1, 150, 70, fade(t, T_MUG - 0.1, 20.2), 32, slot=sr)
        tag(d, i, "man", "person 1.75 m", C1, -120, -90, fade(t, T_YOU - 0.1, 22.2), 32, slot=sr)
        tag(d, i, "house", "4 storeys ≈ 13 m", C1, 60, -80, fade(t, T_HOUSE - 0.2, 24.7), 32, slot=sr)
        tag(d, i, "tower", "tower 30 × 3.5 m = 105 m", C1, 60, -90, fade(t, T_TOWER - 0.6, B[3]), 32, slot=sr)
        line(d, 690, [("B · ", C2), ("104.9 m", WH), ("  ✓", LI)], fB(60), fade(t, T_105, B[3]))
        line(d, 800, [("A · 10 cm needs only ", GR), ("10 folds", C1)], fB(40), fade(t, 27.6, B[3]))
    elif t < CTA:                                                                   # strip length + record
        a = fade(t, B[3] + 0.05, CTA); panel(d, (60, 330, 900, 600), a)
        ctext(d, 344, [("strip needed for 20 folds", GR)], fB(44), a)
        ctext(d, 404, [("≈ 57 600 km", WH)], fB(96), fade(t, T_STRIP - 0.1, CTA))
        ctext(d, 520, [("≈ 1.4 × around the Earth", LI)], fB(44), fade(t, T_STRIP + 0.6, CTA))
        line(d, 644, [("L = πt (2ⁿ + 4)(2ⁿ − 1) / 6", WH)], fB(40), fade(t, B[3] + 0.6, CTA))
        line(d, 730, [("record: 12 real folds, 1.2 km of tissue", C2)], fB(38), fade(t, 33.3, CTA))
    if t >= CTA:
        a = fade(t, CTA, DUR - .05, 0.3)
        d.rounded_rectangle((90, 330, 870, 860), 40, fill=INK + (int(225 * a),), outline=LI + (int(220 * a),), width=3)
        ctext(d, 356, [("How many folds", WH)], fB(56), a, 480); ctext(d, 428, [("to reach the ", WH), ("MOON?", LI)], fB(56), fade(t, CTA + 0.4, DUR - .05, 0.3), 480)
        ctext(d, 516, [("tell us below", GR)], fB(40), fade(t, CTA + 2.0, DUR - .05, 0.3), 480)
        ctext(d, 600, [("Thank you for watching!", WH)], fB(50), fade(t, CTA + 3.0, DUR - .05, 0.3), 480); ah = fade(t, CTA + 3.0, DUR - .05, 0.3)
        if ah > 0.01: heart(d, 480, 720, 34 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 790, [("CAMPUS ATLAS EUROPE", GR)], fB(30), a, 480)
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1490, 480 + tw / 2 + 18, 1528], radius=18, fill=INK + (175,)); ctext(d, 1494, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1392
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 78], radius=24, fill=INK + (215,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=LI if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def paper_sounds(sr, n, rng):
    """swish (band-limited noise following the fold speed) + crease press at the end of each fold + strained crinkle on the jam"""
    out = np.zeros(n); tt = np.arange(n) / sr
    def band(x, lo, hi):
        F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))
    for j, (a, b) in enumerate(FOLDS):
        a0 = max(0.0, a); i0, i1 = int(a0 * sr), min(n, int((b + 0.25) * sr)); L = i1 - i0
        if L <= 0: continue
        u = np.clip((tt[i0:i1] - a) / (b - a), 0, 1); env = np.sin(np.pi * u) ** 1.5 * (1 - 0.1 * j)
        brightness = 7000 - 600 * j                                                # thicker stack -> duller sound
        out[i0:i1] += band(rng.normal(0, 1, L), 900, brightness) * env * 0.5
        ip = int(b * sr); m = int(0.12 * sr)
        if ip + m < n:                                                             # crease press: crinkle clicks + soft low thump
            cr = band(rng.normal(0, 1, m), 2000, 9000) * np.exp(-np.arange(m) / (0.02 * sr)) * (rng.random(m) < 0.25)
            th = np.sin(2 * np.pi * 110 * np.arange(m) / sr) * np.exp(-np.arange(m) / (0.03 * sr))
            out[ip:ip + m] += cr * 0.9 + th * (0.25 + 0.06 * j)
    a, b = JAM; i0, i1 = int(a * sr), int(b * sr); L = i1 - i0
    env = np.interp(tt[i0:i1], [a, a + 0.8, a + 1.25, b], [0, 1, 0.3, 0]); cr = band(rng.normal(0, 1, L), 1500, 6000) * (rng.random(L) < 0.08)
    out[i0:i1] += cr * env * 1.4
    return out / max(1e-9, np.max(np.abs(out)))
def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(12)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.03) for c in CUTS]
    ev += [(r[0] - 0.05, "whoosh", {"dur": 0.6 + 0.15 * q}, 0.06 + 0.02 * q) for q, r in enumerate(RAMPS)]
    ev += [(T_105 + 0.05, "glass_ping", {"size": 0.35}, 0.05), (T_STRIP + 0.1, "glass_ping", {"size": 0.45}, 0.035)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf)
    buf += paper_sounds(sr, n, rng) * 0.55
    x = rng.normal(0, 1, n); F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sr); F[(fr < 80) | (fr > 900)] = 0; bed = np.fft.irfft(F, n); bed /= np.max(np.abs(bed))
    buf += bed * 0.012                                                            # quiet room tone
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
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
            if not os.path.exists(p): p = sorted(__import__("glob").glob(f"{D}/st*/s_{float(s):05.2f}.jpg"))[-1]
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
