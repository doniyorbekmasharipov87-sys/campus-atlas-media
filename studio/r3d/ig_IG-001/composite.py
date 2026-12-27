"""Composite IG-001 'Cold plate, fast melt?': 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays
(question, material tags, live model numbers, formulas one at a time synced to the voice, temperature legend, karaoke captions),
audio = Edge voice + event-synced SFX (ice clinks on landing, probe taps, melt-water drips in the time-lapse, soft whooshes on cuts), NO music,
loudnorm about -14 LUFS.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
C1, C2, LI, WH, GR, INK = (140, 196, 208), (190, 180, 232), (176, 204, 132), (246, 247, 248), (200, 202, 204), (22, 25, 30)
ICEC = (150, 200, 236)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{VD}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json")) if os.path.exists(f"{D}/labels.json") else None
_MJ = json.load(open(os.path.join(HERE, "melt.json")))
def avgT(n, tm):
    rec = _MJ[n]; return float(np.interp(tm, [r[0] for r in rec], [r[5] for r in rec]))
B = shot_bounds
def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(215 * a),), outline=(out + (int(200 * a),)) if out else None, width=3)
def P(i, key): return LB[str(min(NF - 1, i))][key] if LB else None
def tag(d, i, key, txt, col, dx, dy, a, size=34, dot=True):
    p = P(i, key)
    if not p or p[2] <= 0 or a <= 0.004: return
    x, y, _ = p; f = fB(size); tw = d.textlength(txt, font=f); bx = max(60, min(910 - tw, x + dx - tw / 2)); by = max(330, min(1330, y + dy)); al = int(240 * a)
    if dot:
        ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (size + 14 if by < y else -6)), fill=INK + (al,), width=4)
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + size + 14), 14, fill=INK + (int(215 * a),), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def line(d, y, parts, f, a):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([480 - tw / 2 - 22, y - 8, 480 + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(205 * a),)); ctext(d, y, parts, f, a)
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
RAMP = [(0.0, (19, 44, 112)), (0.30, (31, 87, 168)), (0.62, (95, 168, 208)), (0.85, (184, 220, 232)), (1.0, (236, 234, 228))]
def ramp(u):
    for (a, ca), (b, cb) in zip(RAMP, RAMP[1:]):
        if u <= b: k = (u - a) / (b - a); return tuple(int(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
    return RAMP[-1][1]
def legend(d, y, a):
    if a <= 0.004: return
    x0, x1 = 200, 760; d.rounded_rectangle((x0 - 30, y - 16, x1 + 30, y + 96), 20, fill=INK + (int(210 * a),))
    for x in range(x0, x1): d.line((x, y + 4, x, y + 34), fill=ramp((x - x0) / (x1 - x0)) + (int(255 * a),))
    f = fB(28)
    for v in (0, 5, 10, 15, 20):
        x = x0 + (x1 - x0) * v / 20; s = f"{v} °C"; d.text((x - d.textlength(s, font=f) / 2, y + 44), s, font=f, fill=WH + (int(255 * a),))
def mmss(s): s = int(round(s)); return f"{s // 60}:{s % 60:02d}"
NOTES = [(0.0, B[1], "two discs Ø100 mm × 15 mm on felt mats · room and plates 20 °C · 25 mm ice cubes"),
         (B[1], B[2], "separate take before the ice · probe thermometer reads the surface"),
         (B[2], B[3], "time-lapse ×30 of our heat-conduction model (not a measurement)"),
         (B[3], B[4], "model: axisymmetric conduction, air h = 10 W/m²K, water-film contact 6000 W/m²K"),
         (B[4], CTA, "model agrees with demos: Al cube > half melted after ≈ 1 min (UCSB lecture demo)")]
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS)); k = shot(t); tm = tmodel(t)
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (200,)); d.text((78, 259), lab, font=f, fill=C1)
    if t < B[5] and k != 3:                                                        # material tags under the plates
        ta = 1.0 if t < 0.02 else fade(t, 0.0, B[5])
        tag(d, i, "al_front", ("A · " if t < B[1] else "") + "ALUMINIUM", C1, 0, 70, ta, 34, dot=False)
        tag(d, i, "pl_front", ("B · " if t < B[1] else "") + "PLASTIC (acrylic)", C2, 0, 70, ta, 34, dot=False)
    if t < B[1]:                                                                   # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1]); panel(d, (60, 330, 900, 560), a)
        ctext(d, 344, [("SAME ", WH), ("20 °C", LI)], fB(96), a); ctext(d, 466, [("which melts the ice first?", GR)], fB(48), 1.0 if t < 0.02 else fade(t, 0.0, B[1]))
    elif t < B[2]:                                                                 # thermometer (before the ice)
        on_a = fade(t, 5.25, 6.6, 0.12); on_b = fade(t, 7.85, 9.6, 0.12)
        if on_a > 0: tag(d, i, "probe", "20.0 °C", LI, 150, -40, on_a, 44)
        if on_b > 0: tag(d, i, "probe", "20.0 °C", LI, -190, 40, on_b, 44)
        a = fade(t, 6.1, B[2]); panel(d, (60, 330, 900, 450), a); ctext(d, 350, [("touch: ", GR), ("aluminium feels colder", WH)], fB(46), fade(t, 6.2, 8.25, 0.15))
        ctext(d, 346, [("thermometer: ", GR), ("both 20.0 °C", LI)], fB(50), fade(t, 8.3, B[2], 0.15))
    elif t < B[3]:                                                                 # time-lapse
        a = fade(t, B[2] + 0.1, B[3]); panel(d, (60, 330, 900, 450), a); ctext(d, 344, [("model time  ", GR), (mmss(tm), WH)], fB(60), a)
        for n, key in (("aluminium", "al"), ("acrylic", "pl")):
            fr_ = frac(n, tm); tag(d, i, key + "_ice", f"ice left {fr_ * 100:.0f} %" if fr_ > 0.002 else "ice gone", ICEC, 0, -150, fade(t, B[2] + 0.4, B[3]), 34)
        tag(d, i, "al_rim", "puddle", C1, 60, 110, fade(t, 14.6, B[3]), 30)
    elif t < B[4]:                                                                 # cutaway with model temperatures
        a = fade(t, B[3] + 0.1, B[4]); panel(d, (60, 330, 900, 560), a)
        ctext(d, 344, [("heat flow  ", GR), ("q = k · A · ΔT / L", WH)], fB(52), a)
        ctext(d, 434, [("k: Al ", GR), ("237", C1), ("  ·  plastic ", GR), ("0.20", C2), (" W/m·K", GR)], fB(42), fade(t, 19.4, B[4]))
        ctext(d, 494, [("≈ 1200× better", LI)], fB(44), fade(t, 20.6, B[4]))
        for n, key, col in (("aluminium", "al", C1), ("acrylic", "pl", C2)):
            tag(d, i, key + "_ice", ("Al" if key == "al" else "plastic") + f" avg {avgT(n, tm):.1f} °C", col, 0, -115, fade(t, 22.3, B[4]), 32)
        line(d, 600, [("aluminium plate cools to ≈ ", WH), ("6 °C", C1)], fB(40), fade(t, 25.3, 26.9))
        tag(d, i, "pl_spot", "cold spot only", C2, 40, 150, fade(t, 27.3, B[4]), 32)
        legend(d, 1236, fade(t, B[3] + 0.3, B[4]))
    elif t < CTA:                                                                  # result + why it feels cold
        a = fade(t, B[4] + 0.1, CTA); panel(d, (60, 330, 900, 560), a)
        ctext(d, 344, [("after 1 min (model):", GR)], fB(44), a)
        ctext(d, 410, [("Al ", C1), ("49 % melted", WH), ("  ·  plastic ", C2), ("2 %", WH)], fB(50), fade(t, 31.0, CTA))
        ctext(d, 484, [("model clock ", GR), (mmss(tm), WH)], fB(36), fade(t, 31.0, CTA))
        line(d, 600, [("finger (33 °C) touching it meets:", GR)], fB(36), fade(t, 35.3, CTA))
        line(d, 668, [("Al ≈ 20.5 °C", C1), ("   plastic ≈ 28 °C", C2)], fB(44), fade(t, 35.7, CTA))
        line(d, 746, [("T = (e₁T₁ + e₂T₂)/(e₁ + e₂),  e = √(kρc)", GR)], fB(32), fade(t, 36.4, CTA))
    if t >= CTA:
        a = fade(t, CTA, DUR - .05, 0.3)
        d.rounded_rectangle((90, 330, 870, 860), 40, fill=INK + (int(225 * a),), outline=LI + (int(220 * a),), width=3)
        ctext(d, 356, [("Why does a metal bench", WH)], fB(52), a, 480); ctext(d, 424, [("feel ", WH), ("HOTTER", LI), (" in summer?", WH)], fB(52), fade(t, CTA + 0.4, DUR - .05, 0.3), 480)
        ctext(d, 510, [("tell us below", GR)], fB(40), fade(t, CTA + 2.6, DUR - .05, 0.3), 480)
        ctext(d, 600, [("Thank you for watching!", WH)], fB(50), fade(t, CTA + 3.6, DUR - .05, 0.3), 480); ah = fade(t, CTA + 3.6, DUR - .05, 0.3)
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
def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(11)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.03) for c in CUTS]
    ev += [(T_LAND, "glass_ping", {"size": 0.22}, 0.16), (T_LAND + 0.025, "glass_ping", {"size": 0.28}, 0.14), (T_LAND, "thud", {"mass": 0.08}, 0.10)]
    ev += [(5.2, "gear_tick", {"size": 0.3}, 0.12), (7.8, "gear_tick", {"size": 0.35}, 0.12)]
    # melt-water drips: rate follows the model melt rate on aluminium (time-lapse shots), a few on plastic
    for a0, a1 in ((B[2], B[3]), (B[3], B[4]), (B[4], CTA)):
        tt = a0 + 0.3
        while tt < a1 - 0.2:
            r = -(frac("aluminium", tmodel(tt) + 1) - frac("aluminium", tmodel(tt))) * 1000   # permille per model second
            if r > 0.15: ev.append((tt, "water", {"dur": 0.12}, 0.035 * min(1.0, r / 4)))
            tt += rng.uniform(0.35, 0.7)
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5
    n = len(buf); x = rng.normal(0, 1, n); F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sr); F[(fr < 80) | (fr > 900)] = 0; bed = np.fft.irfft(F, n); bed /= np.max(np.abs(bed))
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
