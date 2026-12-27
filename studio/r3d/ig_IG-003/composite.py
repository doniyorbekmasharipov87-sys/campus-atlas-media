"""Composite IG-003 'Which point of a rolling bike wheel is standing still?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps,
overlays (question + A/B/C tags on top / hub / bottom, live speed labels on the 3D arrows, '0 km/h' at the contact point, spot tags,
photo flash, train question, karaoke captions), audio = Edge voice + motion-synced SFX (tyre hum and road texture following the real
speed, a soft tyre 'kiss' when the spot touches down, shutter click, cut whooshes, steel wheel on rail), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic3"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)                          # #262C32
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED, BLUE = (86, 190, 174), (216, 163, 74), (214, 104, 94), (150, 178, 206)   # light variants of #328F83 / #D8A34A / #B94B42 / #34495E for text on dark pills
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


T_ONE, T_TOP, T_HUB, T_BOT = wt(0, "One"), wt(0, "top"), wt(0, "hub"), wt(0, "bottom")
T_18, T_HUB1, T_18B = wt(1, "eighteen"), wt(1, "hub"), wt(1, "eighteen", 1)
T_SPINS, T_ONTOP, T_36, T_TWICE = wt(2, "spins"), wt(2, "On"), wt(2, "thirty"), wt(2, "Twice")
T_BACK, T_CANC, T_ZERO, T_STILL = wt(3, "backwards"), wt(3, "cancels"), wt(3, "Zero"), wt(3, "standing")
T_FOLLOW, T_LANDS, T_STOPS, T_LIFTS, T_NOSL = wt(4, "Follow"), wt(4, "lands"), wt(4, "stops"), wt(4, "lifts"), wt(4, "No")
T_PH, T_TOPB, T_BOTS = wt(5, "photos"), wt(5, "top"), wt(5, "bottom")
T_TRAIN, T_THANK = wt(6, "train"), wt(6, "Thank")
B = shot_bounds


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    """pixel position of world point p through the render camera at time t (same camera functions as scene.py)"""
    (loc, tgt), lens, _ = cam_train(t) if shot(t) == len(B) - 2 else cam_bike(t)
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


def tag(d, t, p, parts, col, dx, dy, a, size=36, dot=True):
    """pill label at a projected 3D point (+ leader line and dot); kept inside the safe zone"""
    if a <= 0.004: return
    q = project(t, p)
    if q is None: return
    x, y = q; f = fB(size); tw = sum(d.textlength(s, font=f) for s, _ in parts); al = int(245 * a)
    bx = max(60, min(900 - tw, x + dx - tw / 2)); by = max(590, min(1320, y + dy))
    if dot:
        ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (size + 14 if by < y else -6)), fill=INK + (al,), width=4)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + size + 14), 14, fill=INK + (int(220 * a),), outline=col + (al,), width=3)
    for s, c in parts: d.text((bx, by), s, font=f, fill=c + (al,)); bx += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


NOTES = [(0.0, B[1], "road wheel 700×25C (outer Ø 672 mm), 18 km/h = 5 m/s · 3D model, real speed"),
         (B[1], B[2], "rolling without slipping: v(point) = v(hub) + v(spin) · arrows to scale"),
         (B[2], B[3], "the spot's path is a cycloid · slowed ×10 → ×50 near touchdown"),
         (B[3], B[4], "rendered as a photo: shutter 1/250 s, camera standing still"),
         (B[4], CTA, "steel train wheel (Ø 920 mm) on a rail · slowed")]
Y = -0.10                                     # plane of the arrows / tags in front of the wheel


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t); X = hub_x_t(t)
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if k == 0:                                                                     # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1]); panel(d, (60, 320, 900, 540), a)
        ctext(d, 338, [("ONE POINT ", WH), ("STANDS STILL", GOLD)], fB(60), a); ctext(d, 430, [("which one?", GR)], fB(56), a)
        for key, p, txt, tt, dx, dy in (("A", (X, 0.0, 2 * R), "A · TOP", T_TOP, 190, -40), ("B", (X, -0.06, R), "B · HUB", T_HUB, 200, -30), ("C", (X, 0.0, 0.0), "C · BOTTOM", T_BOT, 210, -90)):
            ta = fade(t, T_ONE + 0.15 * "ABC".index(key), B[1]); hi = t >= tt - 0.05
            tag(d, t, p, [(txt, GOLD if hi else WH)], GOLD if hi else GR, dx, dy, ta, 40)
    elif k == 1:                                                                   # speeds
        a = fade(t, B[1] + 0.05, B[2]); panel(d, (60, 320, 900, 470), a)
        if t < T_SPINS:
            ctext(d, 334, [("ride at ", GR), ("18 km/h", TEAL)], fB(58), fade(t, T_18 - 0.1, B[2])); ctext(d, 410, [("= 5 m/s", GR)], fB(34), fade(t, T_18 + 0.4, B[2]))
        elif t < T_BACK - 0.3:
            ctext(d, 334, [("speed = ", GR), ("ride", TEAL), (" + ", GR), ("spin", BLUE)], fB(58), fade(t, T_SPINS, B[2])); ctext(d, 410, [("spin at the rim = 18 km/h too", GR)], fB(34), fade(t, T_SPINS + 0.4, B[2]))
        else:
            ctext(d, 334, [("bottom: ", GR), ("18", TEAL), (" − ", GR), ("18", BLUE), (" = ", GR), ("0", RED)], fB(58), fade(t, T_BACK - 0.3, B[2]))
            ctext(d, 410, [("C · BOTTOM is the answer ✓", GOLD)], fB(34), fade(t, T_ZERO + 0.2, B[2]))
        ah = fade(t, T_HUB1, B[2]); tag(d, t, (X + AL * 0.5, Y, R), [("18 km/h", TEAL)], TEAL, 40, 40, ah, 38, dot=False)
        if t < T_36 - 0.1:
            tag(d, t, (X + AL * 0.5, Y, 2 * R + 0.02), [("18", TEAL), (" + ", WH), ("18", BLUE)], BLUE, 120, -95, fade(t, T_SPINS + 0.3, T_36 - 0.1), 40, dot=False)
        else:
            tag(d, t, (X + AL, Y, 2 * R + 0.02), [("36 km/h", GOLD)], GOLD, 60, -100, fade(t, T_36 - 0.1, B[2]), 44, dot=False)
            line(d, 500, [("top = ", GR), ("2 × the bike's speed", GOLD)], fB(36), fade(t, T_TWICE, T_BACK - 0.4))
        if t < T_ZERO:
            tag(d, t, (X, Y, 0.02), [("+18", TEAL), ("  −18", BLUE)], BLUE, -250, -120, fade(t, T_SPINS + 0.3, T_ZERO), 36, dot=False)
        else:
            tag(d, t, (X, Y, 0.017), [("0 km/h", RED)], RED, 230, -60, fade(t, T_ZERO, B[2]), 46)
    elif k == 2:                                                                   # follow one spot
        a = fade(t, B[2] + 0.05, B[3]); panel(d, (60, 320, 900, 470), a)
        ctext(d, 334, [("follow ", GR), ("one spot", GOLD)], fB(60), a); ctext(d, 410, [("on the tyre", GR)], fB(34), a)
        sp = spot_pos(X); sp[1] = -0.03
        q = project(t, sp)
        if q is not None and q[1] > 600: tag(d, t, sp, [("spot", GOLD)], GOLD, -170, -110, fade(t, T_FOLLOW + 0.5, T_LANDS) * min(1.0, (q[1] - 600) / 60), 38)
        tag(d, t, (3 * TURN, -0.03, 0.0), [("v = 0", RED), (" for an instant", WH)], RED, 0, -330, fade(t, T_STOPS - 0.1, 29.2), 40)
        line(d, 500, [("lifts ", GR), ("straight up", GOLD), (" · no sliding", GR)], fB(38), fade(t, T_LIFTS, B[3]))
        tag(d, t, spot_pos(5 * TURN / 2)[0:1].tolist() + [-0.03, 2 * R], [("path: cycloid", GOLD)], GOLD, -60, -100, fade(t, 29.9, B[3]), 34, dot=False)
    elif k == 3:                                                                   # photo
        a = fade(t, B[3] + 0.05, B[4]); panel(d, (60, 320, 900, 470), a)
        ctext(d, 334, [("in a ", GR), ("photo", WH), (" of a bike…", GR)], fB(56), a); ctext(d, 410, [("shutter 1/250 s", GR)], fB(34), fade(t, T_CLICK, B[4]))
        tag(d, t, (1.00 - 0.12, Y, 2 * R - 0.02), [("top: ", WH), ("blurred", GOLD), (" · 36 km/h", GR)], GOLD, 60, 90, fade(t, T_TOPB, B[4]), 36)
        tag(d, t, (1.00, Y, 0.01), [("bottom: ", WH), ("sharp", RED), (" · 0 km/h", GR)], RED, 40, -330, fade(t, T_BOTS, B[4]), 36)
        if T_CLICK <= t < T_CLICK + 0.25:                                           # camera flash
            fl = 1 - (t - T_CLICK) / 0.25; d.rectangle((0, 0, W_, H_), fill=(255, 255, 255, int(150 * fl)))
    if t >= CTA:                                                                   # train question + thank-you
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 690), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 340, [("Which part of a moving ", WH), ("TRAIN", GOLD)], fB(46), a)
        ctext(d, 400, [("goes ", WH), ("BACKWARDS?", RED)], fB(60), fade(t, T_TRAIN + 0.3, DUR + 1, 0.3))
        ctext(d, 478, [("tell us below", GR)], fB(34), fade(t, wt(6, "Tell") - 0.05, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 548, [("Thank you for watching!", WH)], fB(44), ah, 455)
        if ah > 0.01: heart(d, 790, 573, 24 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 622, [("Like & follow for a new puzzle", GR)], fB(32), fade(t, wt(6, "follow") - 0.05, DUR + 1, 0.3))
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


def rolling_sounds(sr, n, rng):
    """tyre-on-road hiss + hub hum whose level and pitch follow the real speed on screen (d tau / d t), soft 'kiss' at touchdown,
    steel wheel on rail (low rumble + rail-joint clicks at the sleeper pitch) in the train shot"""
    tt = np.arange(n) / sr; out = np.zeros(n)
    sp = np.array([rate(x) if shot(x) != len(B) - 2 else 0.0 for x in tt[::sr // 100]]); sp = np.interp(tt, tt[::sr // 100], sp)
    sp[(tt >= T_CLICK) & (tt < B[4])] = 0.0
    hiss = band(rng.normal(0, 1, n), sr, 1500, 7000); hum = band(rng.normal(0, 1, n), sr, 90, 400)
    lvl = np.clip(sp, 0, 1) ** 0.6
    out += hiss * lvl * 0.35 + hum * lvl * 0.6
    # spoke 'whirr' at the real wheel turn rate x 24 spokes (only audible at real speed)
    ph = np.cumsum(sp * V_ / TURN * 24 / sr) * 2 * np.pi; out += np.sin(ph) * np.clip(sp - 0.3, 0, 1) * 0.08
    # touchdown of the spot (shot 2) and the hub when everything slows
    for tk in (T_CUSP,):
        i0 = int(tk * sr); m = int(0.25 * sr); env = np.exp(-np.arange(m) / (0.05 * sr))
        out[i0:i0 + m] += band(rng.normal(0, 1, m), sr, 150, 1200) * env * 0.9 + np.sin(2 * np.pi * 70 * np.arange(m) / sr) * env * 0.5
    # train: steel rumble + click per sleeper passed (0.6 m pitch at 0.25 m/s on screen -> every 2.4 s), scaled for the slowed roll
    i0 = int(B[4] * sr); L = n - i0
    out[i0:] += band(rng.normal(0, 1, L), sr, 60, 500) * 0.35 + band(rng.normal(0, 1, L), sr, 2500, 6000) * 0.06
    return out / max(1e-9, np.max(np.abs(out)))


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(3)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.035) for c in CUTS]
    ev += [(T_CLICK - 0.005, "metal_hit", {"size": 0.08, "hardness": 1.4}, 0.06), (T_CLICK + 0.035, "metal_hit", {"size": 0.06, "hardness": 1.6}, 0.045)]
    ev += [(T_36 + 0.05, "glass_ping", {"size": 0.35}, 0.04), (T_ZERO + 0.05, "glass_ping", {"size": 0.5}, 0.045)]
    x0 = train_x(B[4]); k0 = math.ceil(x0 / 0.6)
    for kk in range(k0, k0 + 10):
        tj = 37.6 + kk * 0.6 / 0.25
        if B[4] < tj < DUR - 0.1: ev.append((tj, "metal_hit", {"size": 0.7, "hardness": 0.6}, 0.03))
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf)
    buf += rolling_sounds(sr, n, rng) * 0.45
    bed = band(rng.normal(0, 1, n), sr, 80, 900); bed /= np.max(np.abs(bed)); buf += bed * 0.012
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le", f"{D}/premix.wav"], check=True)
    # two-pass loudnorm (measured, linear) -> -14 LUFS, true peak <= -1.5 dBTP
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{D}/premix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/premix.wav", "-af", af, "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok", js["input_i"])


def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    assert im.size == (W_, H_), im.size                                       # native frames only, never scaled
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
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
