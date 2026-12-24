"""Composite the noise-cancelling headphones Short (CAE-B50-DS004): 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps,
overlays (formulas one at a time, labels, live pressure graphs, karaoke captions), audio = Edge voice + motion-synced procedural SFX
(hum that drops when ANC is on, by the delay model), NO music, loudnorm -14 LUFS.  python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/nc"); W_, H_ = 1080, 1920
TE, PU, WH, GR, INK, SUM = (112, 196, 192), (184, 170, 222), (246, 247, 248), (190, 194, 200), (16, 19, 23), (236, 232, 214)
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
def p1(t): return math.cos(phase(t, X_EAR))                       # pressure of the noise at the ear (normalised), same phase as the beads
def p2(t): return -(1 - RESID) * anc(t) * p1(t)                   # anti-noise
def scope(d, box, t, a, win=4.0):
    """live oscilloscope: last `win` seconds of p1 (teal), p2 (purple), sum (ivory). Time axis = slowed time."""
    if a <= 0.004: return
    x0, y0, x1, y1 = box; panel(d, box, a); al = int(255 * a); mid = (y0 + y1) / 2 + 14; amp = (y1 - y0) / 2 - 46
    d.line((x0 + 30, mid, x1 - 30, mid), fill=GR + (int(110 * a),), width=2)
    for fn, col, wd in ((p1, TE, 5), (p2, PU, 5), (lambda u: p1(u) + p2(u), SUM, 7)):
        pts = [(x0 + 30 + (x1 - x0 - 60) * k / 120, mid - amp * fn(t - win + win * k / 120)) for k in range(121)]
        d.line(pts, fill=col + (al,), width=wd, joint="curve")
    f = fB(28); x = x0 + 30
    for s, c in (("noise p₁", TE), ("   anti-noise p₂", PU), ("   sum p₁+p₂", SUM)): d.text((x, y0 + 12), s, font=f, fill=c + (al,)); x += d.textlength(s, font=f)
def delay_plot(d, box, a, f_hz, k_anim, title):
    """two periods of a tone and its inverted copy delayed by tau = 50 us; the sum is what is left (model)."""
    if a <= 0.004: return
    x0, y0, x1, y1 = box; panel(d, box, a, PU); al = int(255 * a); mid = (y0 + y1) / 2 + 24; amp = (y1 - y0) / 2 - 60
    ph = 2 * math.pi * f_hz * 50e-6
    d.text((x0 + 28, y0 + 12), title, font=fB(34), fill=WH + (al,)); d.line((x0 + 30, mid, x1 - 30, mid), fill=GR + (int(110 * a),), width=2)
    for fn, col, wd in ((lambda u: math.sin(u), TE, 4), (lambda u: -math.sin(u - ph), PU, 4), (lambda u: math.sin(u) - math.sin(u - ph), SUM, 7)):
        pts = [(x0 + 30 + (x1 - x0 - 60) * k / 160, mid - amp * fn(4 * math.pi * k / 160 + k_anim)) for k in range(161)]
        d.line(pts, fill=col + (al,), width=wd, joint="curve")
NOTES = [(0.0, B[1], "illustrative 3D model · air motion slowed ×400, exaggerated ×7800"),
         (B[1], B[4], "model, not measurement · cutaway: front half of the cup removed"),
         (B[4], B[5], "model · cutaway · c = 343 m/s (20 °C) · zone of quiet: Elliott et al. 1988"),
         (B[5], B[7], "model, not measurement · τ = 50 µs is an example delay"),
         (B[7], CTA, "real headphones also block high sounds with their cushions")]
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (200,)); d.text((78, 259), lab, font=f, fill=TE)
    if t < B[1]:                                                                   # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1]); panel(d, (60, 316, 900, 540), a)
        ctext(d, 330, [("SOUND AGAINST", WH)], fB(76), a); ctext(d, 428, [("SOUND?", TE)], fB(84), a)
        tag(d, i, "outair", "noise: air pushed back and forth", TE, -120, 260, fade(t, 1.2, B[1]))
    elif t < B[2]:
        a = fade(t, B[1] + 0.1, B[2]); panel(d, (60, 316, 900, 520), a); ctext(d, 330, [("p₁ = A sin(2πft)", TE)], fB(70), a)
        ctext(d, 424, [("pressure  ·  A in Pa  ·  f in Hz", GR)], fB(36), fade(t, 5.6, B[2]))
        tag(d, i, "outmic", "outside mic", TE, 40, -200, fade(t, 3.8, B[2]))
        tag(d, i, "chip", "electronics", WH, -160, -150, fade(t, 4.6, B[2]))
        tag(d, i, "cone", "speaker", PU, 160, 200, fade(t, 5.2, B[2]))
        tag(d, i, "inmic", "inside mic", WH, -60, 220, fade(t, 6.0, B[2]))
    elif t < B[3]:
        a = fade(t, B[2] + 0.1, B[3]); panel(d, (60, 316, 900, 424), fade(t, 8.0, B[3])); ctext(d, 322, [("p₂ = −p₁", PU)], fB(76), fade(t, 8.1, B[3]))
        scope(d, (60, 440, 900, 760), t, fade(t, 7.6, B[3]))
        tag(d, i, "cone", "cone moves (motion exaggerated)", PU, 120, 260, fade(t, 9.6, B[3]))
        tag(d, i, "coil", "coil + magnet drive it", WH, 60, 360, fade(t, 8.4, 9.5))
    elif t < B[4]:
        a = fade(t, B[3] + 0.1, B[4]); panel(d, (60, 316, 900, 424), a); ctext(d, 322, [("p = p₁ + p₂ ≈ 0", SUM)], fB(72), fade(t, 14.42, B[4]))
        ctext(d, 322, [("noise leaks in", GR)], fB(66), fade(t, 11.3, 14.4))
        scope(d, (60, 440, 900, 760), t, a)
        tag(d, i, "air", "air at the ear", TE if anc(t) < 0.5 else SUM, -40, 330, fade(t, 11.6, B[4]))
        line(d, 1250, [("ANC ON", PU)] if anc(t) > 0.5 else [("ANC OFF", GR)], fB(44), a)
    elif t < B[5]:
        a = fade(t, B[4] + 0.1, B[5]); panel(d, (60, 316, 900, 560), a, TE)
        ctext(d, 330, [("λ = c / f", WH)], fB(72), a); ctext(d, 420, [("343 m/s ÷ 200 Hz = ", GR), ("1.7 m", TE)], fB(48), fade(t, 18.0, B[5]))
        ctext(d, 486, [("zone of quiet ≈ λ/10 ≈ ", GR), ("17 cm", PU)], fB(44), fade(t, 20.1, B[5]))
        if LB:
            c, tp = P(i, "zc"), P(i, "zt"); al = fade(t, 20.1, B[5])
            if c and tp and c[2] > 0 and al > 0:
                r = math.hypot(tp[0] - c[0], tp[1] - c[1])
                for k in range(48):
                    if k % 2 == 0: u0, u1 = 2 * math.pi * k / 48, 2 * math.pi * (k + 1) / 48; d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), math.degrees(u0), math.degrees(u1), fill=INK + (int(230 * al),), width=12); d.arc((c[0] - r + 3, c[1] - r + 3, c[0] + r - 3, c[1] + r - 3), math.degrees(u0) + 0.6, math.degrees(u1) - 0.6, fill=PU + (int(255 * al),), width=6)
            l0, l1 = P(i, "l0"), P(i, "l1"); al = fade(t, 18.0, B[5])
            if l0 and l1 and al > 0:
                y = 1180; xa = max(70, l0[0]); d.line((xa, y, 1010, y), fill=TE + (int(240 * al),), width=6); d.line((xa, y - 18, xa, y + 18), fill=TE + (int(240 * al),), width=6)
                d.polygon([(1010, y - 16), (1040, y), (1010, y + 16)], fill=TE + (int(240 * al),))
                lab2 = "one wavelength: 1.7 m → far off screen"; f = fB(32); tw = d.textlength(lab2, font=f); d.rounded_rectangle((xa, y - 70, xa + tw + 30, y - 22), 14, fill=INK + (int(215 * al),)); d.text((xa + 15, y - 66), lab2, font=f, fill=WH + (int(255 * al),))
    elif t < B[6]:
        a = fade(t, B[5] + 0.1, B[6]); panel(d, (60, 316, 900, 540), a, PU)
        ctext(d, 330, [("τ = 50 µs delay", WH)], fB(66), a); ctext(d, 424, [("Δφ = 2π f τ", PU)], fB(70), fade(t, 25.4, B[6]))
        tag(d, i, "chip", "electronics: measure → flip → play", WH, -60, -230, fade(t, 22.8, B[6]))
    elif t < B[7]:
        a = fade(t, B[6] + 0.1, B[7]); panel(d, (60, 300, 900, 384), a); ctext(d, 310, [("left over = 2 sin(π f τ)", WH)], fB(52), a)
        k = (t - B[6]) * 2.0
        delay_plot(d, (60, 400, 900, 640), fade(t, 26.7, B[7]), 200, k, "200 Hz hum: Δφ = 3.6° → 6 % left (−24 dB)")
        delay_plot(d, (60, 660, 900, 900), fade(t, 28.4, B[7]), 2000, k, "2 kHz tone: Δφ = 36° → 62 % left (−4 dB)")
    elif t < CTA:
        a = fade(t, B[7] + 0.1, CTA); panel(d, (60, 316, 900, 540), a)
        ctext(d, 330, [("steady low hum → ", WH), ("cancelled", TE)], fB(50), a); ctext(d, 420, [("sudden, higher shout → ", WH), ("hard", PU)], fB(50), fade(t, 33.9, CTA))
    if t >= CTA:
        a = fade(t, CTA, DUR - .05, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((90, 300, 900, 700), 40, fill=INK + (int(225 * a),), outline=TE + (int(220 * a),), width=3)
        ctext(d, 320, [("Could this trick", WH)], fB(58), a, 495); ctext(d, 392, [("quiet a whole room?", PU)], fB(58), fade(t, CTA + 0.3, DUR - .05, 0.3), 495)
        ctext(d, 486, [("Thank you!", WH)], fB(66), fade(t, CTA + 1.9, DUR - .05, 0.3), 470); heart(d, 760, 528, 30 * pulse, (196, 92, 120, int(255 * fade(t, CTA + 1.9, DUR - .05, 0.3))))
        ctext(d, 574, [("Like + ", WH), ("Subscribe", TE)], fB(58), fade(t, CTA + 2.9, DUR - .05, 0.3), 495); ctext(d, 650, [("CAMPUS ATLAS EUROPE", GR)], fB(30), a, 495)
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([480 - tw / 2 - 18, 1490, 480 + tw / 2 + 18, 1528], radius=18, fill=INK + (175,)); ctext(d, 1494, [(note, GR)], fI(24), 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f); x = 480 - tw / 2; y = 1392
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (215,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=TE if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def hum(dur):
    """engine-like hum at the ear: 200 Hz + harmonics + low rumble; each component scaled by its own ANC residual 2 sin(pi f tau) when ANC is on (model)."""
    sr = sfx.SR; n = int(sr * dur); t = np.arange(n) / sr; a = np.array([anc(x) for x in t[::480]]); a = np.repeat(a, 480)[:n]
    out = np.zeros(n); rng = np.random.default_rng(5)
    for f, g in ((100, 0.5), (200, 1.0), (400, 0.45), (600, 0.25), (800, 0.12)):
        r = 2 * math.sin(math.pi * f * 50e-6); out += g * np.sin(2 * math.pi * f * t + rng.uniform(0, 6)) * (1 - (1 - r) * a)
    x = rng.normal(0, 1, n); F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sr); F[(fr < 40) | (fr > 400)] = 0; rum = np.fft.irfft(F, n); rum /= np.max(np.abs(rum))
    out += 0.35 * rum * (1 - 0.85 * a)
    env = np.minimum(1, np.minimum(t / 0.6, (dur - t) / 0.8)); return out * env / np.max(np.abs(out))
def audio():
    ev = [(c - 0.12, "whoosh", {"dur": 0.4}, 0.05) for c in CUTS]
    ev += [(0.0 + 1.45, "thud", {"mass": 0.3}, 0.10), (9.4, "gear_tick", {"size": 0.3}, 0.10), (11.3, "gear_tick", {"size": 0.3}, 0.08), (13.0, "gear_tick", {"size": 0.3}, 0.10)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    from scipy.io import wavfile
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.30
    buf += hum(DUR) * 0.22 * np.repeat([1.0 if x < CTA else max(0.0, 1 - (x - CTA) / 1.5) for x in np.arange(len(buf) // 480 + 1) / 100.0], 480)[:len(buf)]
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-13.6:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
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
