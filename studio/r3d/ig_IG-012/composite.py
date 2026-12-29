"""Composite IG-012 'Can you drink through a 20-metre straw?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps, overlays
(question + A/B, air-pressure labels in the cutaway, live column height + needed push rho*g*h, the 10.3 m air limit projected through the
same camera onto the gold ring, boiling at 20 C -> 10.1 m, the empty upper straw, answer, tree follow-up, thank-you, karaoke captions),
audio = Edge voice + motion-synced SFX (suction gurgle that follows the column speed, ring click at the stop, vapour fizz while it boils,
vacuum-pump hum at the top, cut whooshes, a falling whoosh for the dive, room tone), NO music, two-pass loudnorm -14 LUFS / TP -1.5 dBTP.
python3 composite.py audio | still t,t [stills_dir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic12"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED, BLUE = (86, 190, 174), (216, 163, 74), (214, 104, 94), (150, 178, 206)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{VD}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)


def wt(sec, word, nth=0):
    k = 0
    for w in json.load(open(f"{VD}/v{sec}/w.json"))["words"]:
        if w["text"].lower().startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    raise KeyError(word)


T_A, T_B0 = wt(0, "A:"), wt(0, "B:")
T_PULL, T_SUCK, T_PUSH = wt(1, "pull"), wt(1, "Sucking"), wt(1, "pushes")
T_EACH, T_TENM = wt(2, "Each"), wt(2, "Ten")
T_101, T_PERF = wt(3, "hundred"), wt(3, "perfect")
T_ROOM, T_BOILW, T_101B = wt(4, "room"), wt(4, "boils"), wt(4, "ten")
T_ANS, T_LUNGS = wt(5, "answer"), wt(5, "lungs")
T_TREES, T_TELL, T_THANK, T_FOLLOW = wt(6, "trees"), wt(6, "Tell"), wt(6, "Thank"), wt(6, "follow")
B = shot_bounds


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens = cam(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * H_
    return (W_ / 2 + f * (d @ xc) / z, H_ / 2 - f * (d @ yc) / z)


def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(210 * a),)) if out else None, width=3)


def pill(d, x, y, parts, col, a, size=34, center=True):
    if a <= 0.004: return
    f = fB(size); tw = sum(d.textlength(s, font=f) for s, _ in parts); al = int(245 * a)
    bx = x - tw / 2 if center else x; bx = max(60, min(900 - tw, bx)); y = max(250, min(1330, y))
    d.rounded_rectangle((bx - 14, y - 6, bx + tw + 14, y + size + 12), 14, fill=INK + (int(220 * a),), outline=col + (al,), width=3)
    for s, c in parts: d.text((bx, y), s, font=f, fill=c + (al,)); bx += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def dashed(d, x0, x1, y, col, a, w=4, dash=18, gap=10):
    if a <= 0.004: return
    x = x0
    while x < x1: d.line((x, y, min(x1, x + dash), y), fill=col + (int(240 * a),), width=w); x += dash + gap


def gauge(d, t, a, y=1300):
    """live column height and the push it needs (rho g h, rho = 1000 kg/m3)"""
    h = column_h(t); need = 1000 * G * h / 1000
    pill(d, 60, y, [("water ", GR), (f"{h:5.2f} m", WH), ("  needs ", GR), (f"{need:5.1f} kPa", TEAL if need < 101.4 else RED)], BLUE, a, 30, center=False)


NOTES = [(0.0, B[1], "3D model · blue-dyed water · sea-level air 101.3 kPa"),
         (B[1], B[2], "cutaway model · air presses on the open water surface"),
         (B[2], B[4], "model · rising speed illustrative · ideal straw, ρ = 1000 kg/m³"),
         (B[4], B[5], "20 °C: water vapour pressure 2.34 kPa → 10.11 m"),
         (B[5], CTA, "simulation · please don't climb or build this")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    if k == 0:
        a = 1.0 if t < 0.02 else fade(t, 0, B[1] - 0.05)
        panel(d, (60, 300, 900, 520), a)
        ctext(d, 318, [("20 m ", GOLD), ("STRAW", WH)], fB(66), a)
        ctext(d, 412, [("could you drink through it", GR), ("?", GR)], fB(46), a)
        pill(d, 300, 560, [("A · ", GR), ("yes, suck harder", WH)], GOLD, fade(t, min(1.0, T_A - 0.1), B[1] - 0.05), 34)
        pill(d, 690, 560, [("B · ", GR), ("no, never", WH)], BLUE, fade(t, min(1.5, T_B0 - 0.1), B[1] - 0.05), 34)
        gauge(d, t, fade(t, 0.6, B[1] - 0.05))
    elif k == 1:
        pill(d, 60, 250, [("CUTAWAY", WH)], BLUE, fade(t, B[1], B[2]), 28, center=False)
        a = fade(t, B[1] + 0.05, B[2]); panel(d, (60, 320, 900, 480), a)
        if t < T_SUCK - 0.2:
            ctext(d, 336, [("you never ", GR), ("PULL", RED), (" a drink", GR)], fB(54), fade(t, B[1], T_SUCK - 0.2))
        else:
            ctext(d, 336, [("the ", GR), ("AIR", TEAL), (" pushes it up", GR)], fB(54), fade(t, T_PUSH - 0.6, B[2]) if t > T_PUSH - 0.6 else 0)
            ctext(d, 336, [("sucking = ", GR), ("lower pressure", BLUE)], fB(50), fade(t, T_SUCK - 0.2, T_PUSH - 0.6)) if t < T_PUSH - 0.6 else None
        ctext(d, 410, [("air outside: ", GR), ("101.3 kPa", TEAL)], fB(36), fade(t, T_PUSH - 0.4, B[2]))
        q = project(t, (0.030, 0.0, ZW + 0.03))
        if q: pill(d, q[0] + 30, q[1] - 40, [("air pushes", TEAL)], TEAL, fade(t, T_PUSH - 0.2, B[2]), 30, center=False)
        q2 = project(t, (0.0, 0.0, ZW + 0.075))
        if q2: pill(d, q2[0] - 330, 540, [("less air inside", BLUE)], BLUE, fade(t, T_SUCK + 0.2, B[2]), 30, center=False)
        gauge(d, t, fade(t, B[1] + 0.3, B[2]))
    elif k in (2, 3):
        a = fade(t, B[2] + 0.05, B[4]); panel(d, (60, 320, 900, 480), a)
        if t < T_TENM - 0.3:
            ctext(d, 336, [("every metre needs ", GR), ("9.8 kPa", TEAL)], fB(50), fade(t, B[2], T_TENM - 0.3))
            ctext(d, 410, [("of push from the air", GR)], fB(36), fade(t, T_EACH + 0.5, T_TENM - 0.3))
        elif t < T_101 - 0.4:
            ctext(d, 336, [("10 m", WH), (" needs ", GR), ("98.1 kPa", TEAL)], fB(54), fade(t, T_TENM - 0.3, T_101 - 0.4))
        else:
            ctext(d, 336, [("air gives only ", GR), ("101.3 kPa", GOLD)], fB(52), fade(t, T_101 - 0.4, B[4]))
            ctext(d, 410, [("even a perfect vacuum: max ", GR), ("10.3 m", GOLD)], fB(34), fade(t, T_PERF - 0.2, B[4]))
        if t > T_STOP - 0.15:
            q = project(t, (R_SO + 0.004, 0.0, ZW + H_MAX))
            if q and 520 < q[1] < 1300: pill(d, q[0] + 50, q[1] - 26, [("10.33 m · air limit", GOLD)], GOLD, fade(t, T_STOP - 0.15, B[4]), 30, center=False)
            q2 = project(t, (R_SO, 0.0, ZW + H_MAX + 0.30))
            if q2 and k == 3 and 520 < q2[1] < 1300: pill(d, q2[0] + 50, q2[1] - 20, [("vacuum above: ", GR), ("empty", WH)], BLUE, fade(t, T_STOP + 0.5, B[4]), 30, center=False)
        gauge(d, t, fade(t, B[2] + 0.2, B[4]))
    elif k == 4:
        pill(d, 60, 250, [("MACRO", WH)], BLUE, fade(t, B[4], B[5]), 28, center=False)
        a = fade(t, B[4] + 0.05, B[5]); panel(d, (60, 320, 900, 480), a)
        ctext(d, 336, [("20 °C: it ", GR), ("BOILS", RED), (" in the vacuum", GR)], fB(50), fade(t, T_ROOM - 0.2, B[5]))
        ctext(d, 410, [("vapour pushes back → ", GR), ("≈ 10.1 m", GOLD)], fB(36), fade(t, T_101B - 0.3, B[5]))
        q = project(t, (R_SO + 0.002, 0.0, ZW + H_MAX))
        if q and 330 < q[1] < 1300: pill(d, q[0] + 40, q[1] - 60, [("10.33 m", GOLD)], GOLD, fade(t, B[4] + 0.3, B[5]), 28, center=False)
        gauge(d, t, fade(t, B[4] + 0.2, B[5]))
    elif k == 5:
        a = fade(t, B[5] + 0.05, B[6]); panel(d, (60, 320, 900, 480), a)
        ctext(d, 336, [("B ✓ ", TEAL), ("no, never", WH)], fB(56), fade(t, T_ANS - 0.1, B[6]) if t > T_ANS - 0.1 else 0.0)
        ctext(d, 336, [("pump at ", GR), ("20 m", GOLD)], fB(56), fade(t, B[5], T_ANS - 0.1)) if t < T_ANS - 0.1 else None
        ctext(d, 410, [("20 m needs ", GR), ("196 kPa", RED), (" · air: ", GR), ("101", TEAL)], fB(36), fade(t, B[5] + 0.3, B[6]))
        (loc, tgt), _ = cam(t); hz = tgt[2] - ZW
        if hz > H_20C + 0.3: pill(d, 60, 1300, [("straw ", GR), (f"{hz:5.1f} m", WH), (": EMPTY", BLUE)], BLUE, fade(t, B[5] + 0.3, B[6]), 30, center=False)
        else: gauge(d, t, fade(t, B[5] + 0.3, B[6]))
    if k == 6:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 300, 890, 760), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 320, [("B ✓ ", TEAL), ("air stops it at ≈ 10 m", WH)], fB(44), a)
        ctext(d, 400, [("How do the tallest ", WH), ("TREES", TEAL)], fB(48), fade(t, T_TREES - 0.6, DUR + 1, 0.3))
        ctext(d, 460, [("lift water over ", WH), ("100 m", GOLD), ("?", WH)], fB(48), fade(t, T_TREES - 0.2, DUR + 1, 0.3))
        ctext(d, 540, [("tell us below", GR)], fB(34), fade(t, T_TELL - 0.05, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 610, [("Thank you for watching!", WH)], fB(44), ah, 455)
        if ah > 0.01: heart(d, 790, 635, 24 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 684, [("Like & follow for a new puzzle", GR)], fB(32), fade(t, T_FOLLOW - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1492, 480 + tw / 2 + 18, 1530], radius=18, fill=INK + (180,)); ctext(d, 1496, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1398
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 78], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def env_of(fn, sr, n):
    tt = np.arange(n) / sr; ts = tt[:: sr // 100]; v = np.array([fn(x) for x in ts]); return np.interp(tt, ts, v)


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(12)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.03) for c in CUTS if c != B[5]]
    ev += [(T_STOP - 0.05, "gear_tick", {"size": 0.25}, 0.06)]                         # gold marker ring clicks on at the stop
    ev += [(B[5] + 0.65, "whoosh", {"dur": B[6] - B[5] - 0.9}, 0.05)]                   # dive down the empty straw
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf); tt = np.arange(n) / sr
    # suction gurgle: bubbly water noise whose level follows the column speed, only in shots that show the straw near the column
    sp = env_of(lambda x: max(0.0, column_h(x + 0.02) - column_h(x - 0.02)) / 0.04, sr, n); sp = np.clip(sp / 1.2, 0, 1)
    vis = env_of(lambda x: 1.0 if shot(x) in (0, 1, 2, 3) else 0.0, sr, n)
    gur = sfx.water(DUR)[:n]; gur = np.pad(gur, (0, max(0, n - len(gur)))) * (0.35 + 0.65 * np.sin(2 * np.pi * 3.1 * tt) ** 2)
    buf += gur * sp * vis * 0.16
    # vapour fizz while it boils (macro)
    bo = env_of(lambda x: 1.0 if boiling(x) and shot(x) == 4 else 0.0, sr, n)
    clicks = np.zeros(n); idx = np.nonzero(rng.random(n) < bo * 60 / sr)[0]
    for i in idx:
        L = int(sr * 0.008); s_ = rng.normal(0, 1, L) * np.exp(-np.arange(L) / (sr * 0.0015)); clicks[i:i + L] += s_[: max(0, min(L, n - i))] * rng.uniform(0.3, 1.0)
    clicks = band(clicks, sr, 1200, 9000); clicks /= max(1e-9, np.max(np.abs(clicks))); buf += clicks * 0.20
    # vacuum pump hum at the top (start of the dive shot)
    hm = env_of(lambda x: fade(x, B[5], B[5] + 1.6, 0.3), sr, n)
    hum = sum(np.sin(2 * np.pi * f0 * tt) / (j + 1) for j, f0 in enumerate((100, 200, 300, 450))) + band(rng.normal(0, 1, n), sr, 150, 1200) * 0.5
    buf += hum / np.max(np.abs(hum)) * hm * 0.10
    bed = band(rng.normal(0, 1, n), sr, 80, 900); bed /= np.max(np.abs(bed)); buf += bed * 0.012
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le", f"{D}/premix.wav"], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{D}/premix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/premix.wav", "-af", af, "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok", js["input_i"])


def frame(i):
    im = Image.open(f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    assert im.size == (W_, H_), im.size                       # native frames only, never scaled
    im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")


def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else None
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{sd}/s_{float(s):05.2f}.png"
            im = Image.open(p).convert("RGBA"); assert im.size == (W_, H_); im.alpha_composite(overlay(i / FPS)); im.convert("RGB").save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
