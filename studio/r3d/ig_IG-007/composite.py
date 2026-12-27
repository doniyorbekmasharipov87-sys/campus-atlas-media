"""Composite IG-007 'Two mirrors, one mug — how many copies?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps,
overlays (question + A/B/C, live opening angle, numbered copy tags projected from the analytic image positions through the same camera,
flipped / reads-normally tags, the rule 360 / angle - 1, parallel tunnel, answer, lift question, karaoke captions),
audio = Edge voice + motion-synced SFX (hinge friction following the real angular speed, soft hinge click at every stop, a glass tick per
counted copy, cut whooshes, room tone), NO music, two-pass loudnorm -14 LUFS / TP -1.5 dBTP.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic7"); W_, H_ = 1080, 1920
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


T_CLOSE, T_SIXTY0 = wt(0, "Close"), wt(0, "sixty")
T_NINETY, T_ONE, T_TWO, T_THREE, T_EACH, T_CORNER = wt(1, "ninety"), wt(1, "one,"), wt(1, "two"), wt(1, "three"), wt(1, "each"), wt(1, "corner")
T_WORDS, T_FLIP, T_CCOPY, T_TWICE, T_READS = wt(2, "words"), wt(2, "flipped"), wt(2, "corner"), wt(2, "twice"), wt(2, "reads")
T_FIVE, T_RULE, T_360, T_DIV, T_MINUS = wt(3, "five"), wt(3, "rule"), wt(3, "three"), wt(3, "divided"), wt(3, "minus")
T_SEVEN, T_ELEVEN = wt(4, "seven"), wt(4, "eleven")
T_DIM, T_PAR, T_NEVER = wt(5, "dimmer"), wt(5, "parallel"), wt(5, "never")
T_FIVE2, T_LIFT, T_TELL, T_THANK = wt(6, "five"), wt(6, "lift"), wt(6, "Tell"), wt(6, "Thank")
B = shot_bounds
COUNT_T = {90: [T_ONE, T_TWO, T_THREE], 60: [T_FIVE - 0.55 + 0.11 * k for k in range(5)], 45: [T_SEVEN - 0.70 + 0.10 * k for k in range(7)],
           30: [T_ELEVEN - 0.88 + 0.08 * k for k in range(11)]}
STOPS = [(90, 3.2, 18.85), (60, 20.15, 25.62), (45, 26.85, 27.55), (30, 28.85, 33.3)]


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens, _ = cam(t)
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


def line(d, y, parts, f, a, cx=480):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([cx - tw / 2 - 22, y - 8, cx + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(210 * a),)); ctext(d, y, parts, f, a, cx)


def pill(d, x, y, parts, col, a, size=34, center=True):
    if a <= 0.004: return
    f = fB(size); tw = sum(d.textlength(s, font=f) for s, _ in parts); al = int(245 * a)
    bx = x - tw / 2 if center else x; bx = max(60, min(900 - tw, bx)); y = max(560, min(1330, y))
    d.rounded_rectangle((bx - 14, y - 6, bx + tw + 14, y + size + 12), 14, fill=INK + (int(220 * a),), outline=col + (al,), width=3)
    for s, c in parts: d.text((bx, y), s, font=f, fill=c + (al,)); bx += d.textlength(s, font=f)


def badge(d, x, y, n, a, col=GOLD):
    if a <= 0.004: return
    s = 1.0 + 0.35 * max(0.0, 1 - a * 3) if a < 1 else 1.0; r = 30 * s; al = int(245 * min(1, a))
    d.ellipse((x - r, y - r, x + r, y + r), fill=INK + (int(225 * min(1, a)),), outline=col + (al,), width=4)
    f = fB(int(34 * s)); tw = d.textlength(str(n), font=f); d.text((x - tw / 2, y - 21 * s), str(n), font=f, fill=WH + (al,))


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def copies_screen(t, th):
    """screen positions (above each copy's rim) of the analytic copies, ordered left -> right"""
    out = []
    for p, dpt in images(th, (0.0, -R0, MUG_H + 0.045)):
        q = project(t, p)
        if q is not None and 40 < q[0] < 1040: out.append((q[0], q[1], dpt))
    return sorted(out)


NOTES = [(0.0, B[1], "3D model · every copy is a real ray-traced reflection (Blender Cycles)"),
         (B[1], B[2], "copy in one mirror = 1 bounce (flipped) · corner copy = 2 bounces"),
         (B[2], B[3], "copies = 360° ÷ angle − 1 (for 90°, 60°, 45°, 30° … with the mug on the middle line)"),
         (B[3], B[4], "model mirror: 90 % of the light per bounce, so deeper copies get darker"),
         (B[4], CTA, "two parallel mirrors 34 cm apart · in theory endless, in practice fading")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t); th = theta(t)
    if t < CTA:                                                                    # live angle pill
        lab = "MIRRORS PARALLEL" if k == 4 else f"ANGLE {th:.0f}°"
        f = fB(30); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 300], radius=25, fill=INK + (205,)); d.text((78, 258), lab, font=f, fill=TEAL)
    if k == 0:
        a = 1.0 if t < 0.02 else fade(t, 0, T_NINETY - 0.2)
        panel(d, (60, 320, 900, 540), a)
        ctext(d, 338, [("TWO MIRRORS, ", WH), ("ONE MUG", GOLD)], fB(58), a)
        ctext(d, 428, [("how many copies at ", GR), ("60°", GOLD), ("?", GR)], fB(50), fade(t, 0.0 if t < 0.5 else 0, T_NINETY - 0.2) if t > 0.02 else 1.0)
        for j, (lt, num) in enumerate((("A", "4"), ("B", "5"), ("C", "6"))):
            aa = fade(t, T_SIXTY0 + 0.3 + 0.25 * j, T_NINETY - 0.2)
            x = 220 + 260 * j; pill(d, x, 580, [(lt + " · ", GR), (num, WH)], GOLD, aa, 44)
        if t >= T_NINETY - 0.25:
            line(d, 340, [("90°", GOLD), (" → how many?", GR)], fB(50), fade(t, T_NINETY - 0.25, B[1]))
            for n, (x, y, dpt) in enumerate(copies_screen(t, 90)):
                badge(d, x, y, n + 1, min(1.0, max(0.0, (t - COUNT_T[90][n]) / 0.15)) if t < B[1] else 0)
            if t >= T_THREE: line(d, 440, [("3 copies", GOLD)], fB(44), fade(t, T_THREE, B[1]))
    elif k == 1:                                                                   # flipped vs reads normally
        a = fade(t, B[1] + 0.05, B[2]); panel(d, (60, 320, 900, 470), a)
        ctext(d, 334, [("look at the ", GR), ("words", GOLD)], fB(58), a)
        ctext(d, 410, [("1 bounce: ", GR), ("flipped", RED), ("  ·  2 bounces: ", GR), ("normal", TEAL)], fB(32), fade(t, T_FLIP, B[2]))
        for p, dpt in images(90, (0.0, -R0, MUG_H + 0.05)):
            q = project(t, p)
            if q is None or not (60 < q[0] < 1000): continue
            if dpt == 1: pill(d, q[0], q[1] - 70, [("1 bounce · ", WH), ("FLIPPED", RED)], RED, fade(t, T_FLIP - 0.1, B[2]), 32)
            else: pill(d, q[0], q[1] - 70, [("2 bounces · ", WH), ("READS NORMALLY ✓", TEAL)], TEAL, fade(t, T_TWICE - 0.1, B[2]), 32)
    elif k in (2, 3):
        stop = next((s for s in STOPS if s[1] - 0.05 <= t <= s[2] + 0.05), None)
        if stop and stop[0] != 90:
            n_ = stop[0]
            for n, (x, y, dpt) in enumerate(copies_screen(t, n_)):
                if n < len(COUNT_T[n_]): badge(d, x, y, n + 1, min(1.0, max(0.0, (t - COUNT_T[n_][n]) / 0.15)) * fade(t, stop[1], stop[2] + 0.05, 0.1), GOLD if n_ == 60 else TEAL)
        if k == 2:
            a = fade(t, B[2] + 0.05, B[3]); panel(d, (60, 320, 900, 470), a)
            if t < T_RULE - 0.2:
                ctext(d, 334, [("60°", GOLD), (" → ", GR), ("5 copies", GOLD)], fB(60), fade(t, T_FIVE - 0.1, B[3]) if t > T_FIVE - 0.1 else 0)
                ctext(d, 334, [("closing to ", GR), ("60°", GOLD), (" …", GR)], fB(56), fade(t, B[2], T_FIVE - 0.1)) if t < T_FIVE - 0.1 else None
            elif t < T_SEVEN - 0.6:
                ctext(d, 334, [("copies = ", WH), ("360°", GOLD), (" ÷ ", WH), ("angle", TEAL), (" − 1", WH)], fB(54), fade(t, T_RULE - 0.2, B[3]))
                ctext(d, 408, [("360 ÷ 60 − 1 = ", GR), ("5", GOLD)], fB(40), fade(t, T_MINUS, B[3]))
            elif t < T_ELEVEN - 0.95:
                ctext(d, 334, [("360 ÷ ", WH), ("45", TEAL), (" − 1 = ", WH), ("7", GOLD)], fB(60), fade(t, T_SEVEN - 0.6, B[3]))
            else:
                ctext(d, 334, [("360 ÷ ", WH), ("30", TEAL), (" − 1 = ", WH), ("11", GOLD)], fB(60), fade(t, T_ELEVEN - 0.95, B[3]))
        else:
            a = fade(t, B[3], B[4]); panel(d, (60, 320, 900, 470), a)
            ctext(d, 334, [("30°", TEAL), (" → ", GR), ("11 copies", GOLD)], fB(58), a)
            ctext(d, 410, [("each bounce loses a little light", GR)], fB(34), fade(t, T_DIM - 0.4, B[4]))
    elif k == 4:                                                                   # parallel
        a = fade(t, B[4] + 0.05, B[5]); panel(d, (60, 320, 900, 470), a)
        ctext(d, 334, [("parallel → ", GR), ("∞", GOLD), (" copies", GR)], fB(60), a)
        ctext(d, 410, [("each one dimmer than the last", GR)], fB(34), fade(t, T_NEVER - 0.2, B[5]))
    if k == 5:                                                                     # answer, follow-up, thank-you
        for n, (x, y, dpt) in enumerate(copies_screen(t, 60)):
            badge(d, x, y + 120, n + 1, min(1.0, max(0.0, (t - (T_FIVE2 - 0.5 + 0.1 * n)) / 0.15)))
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 760), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 340, [("60°", GOLD), (" → ", WH), ("5 copies", GOLD), (" · B ✓", TEAL)], fB(52), a)
        ctext(d, 420, [("Why does a lift's mirror", WH)], fB(44), fade(t, T_LIFT - 0.9, DUR + 1, 0.3))
        ctext(d, 476, [("tunnel ", WH), ("CURVE", RED), (" away?", WH)], fB(56), fade(t, T_LIFT - 0.4, DUR + 1, 0.3))
        ctext(d, 556, [("tell us below", GR)], fB(34), fade(t, T_TELL - 0.05, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 616, [("Thank you for watching!", WH)], fB(44), ah, 455)
        if ah > 0.01: heart(d, 790, 641, 24 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 690, [("Like & follow for a new puzzle", GR)], fB(32), fade(t, wt(6, "follow") - 0.05, DUR + 1, 0.3))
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


def hinge_sound(sr, n, rng):
    """soft hinge friction whose level follows the real angular speed |d theta / dt| of the mirrors on screen"""
    tt = np.arange(n) / sr; ts = tt[::sr // 200]
    w = np.array([abs(theta(x + 0.004) - theta(x - 0.004)) / 0.008 if shot(x) in (0, 2) else 0.0 for x in ts]); w = np.interp(tt, ts, w)
    lvl = np.clip(w / 40.0, 0, 1) ** 0.7
    fr = band(rng.normal(0, 1, n), sr, 250, 2200) * (1 + 0.5 * np.sin(2 * np.pi * 13 * tt))
    out = fr * lvl
    return out / max(1e-9, np.max(np.abs(out)))


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(5)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.035) for c in CUTS]
    for th, a, b in [(90, 0, 3.2), (60, 18.85, 20.15), (45, 25.62, 26.85), (30, 27.55, 28.85)]:
        ev.append((b - 0.01, "metal_hit", {"size": 0.05, "hardness": 0.5}, 0.05))          # hinge stop
    for n_, ts in COUNT_T.items():
        for j, tk in enumerate(ts): ev.append((tk, "glass_ping", {"size": 0.45 - 0.015 * j}, 0.028))
    for j in range(5): ev.append((T_FIVE2 - 0.5 + 0.1 * j, "glass_ping", {"size": 0.45 - 0.015 * j}, 0.024))
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf)
    buf += hinge_sound(sr, n, rng) * 0.30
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


def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    if src is None: assert im.size == (W_, H_), im.size                       # native frames only, never scaled
    else: im = im.resize((W_, H_))                                              # preview stills only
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
        os.makedirs(f"{D}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = sorted(__import__("glob").glob(f"{D}/st*/s_{float(s):05.2f}.jpg"))[-1]
            frame(i, p if not p.endswith(".png") else None).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
