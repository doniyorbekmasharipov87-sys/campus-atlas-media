"""Composite IG-004 'The wheel spins forwards - why does the video show it going backwards?': NATIVE 1080x1920 Cycles PNG frames (no scaling),
60 fps, overlays (hook question, A/B choice, live speed readout, photo counter, angle arcs projected through the render camera: +67 deg true
step, ghost spokes of the previous photo, -5 deg 'seen' step, freeze formula, 6-spoke question, thank-you), karaoke captions.
Audio = Edge voice + motion-synced SFX (tyre/road roar following the real car speed - it keeps roaring while the wheel looks frozen -,
shutter clicks on every shown photo, soft cut whooshes, a ping on 'Frozen'), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic4"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)                          # #262C32
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED, BLUE = (86, 190, 174), (216, 163, 74), (214, 104, 94), (150, 178, 206)   # light variants of #328F83 / #D8A34A / #B94B42 / #34495E on dark pills
TEAL_D, GOLD_D, RED_D = (50, 143, 131), (216, 163, 74), (185, 75, 66)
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


T_BACK0 = wt(0, "backwards"); T_SPEEDS, T_FASTER, T_STOP = wt(1, "speeds"), wt(1, "faster"), wt(1, "stop")
T_SIXTY, T_PHOTOS = wt(2, "sixty"), wt(2, "photos")
T_SWINGS, T_SIXTY7, T_ALMOST = wt(3, "swings"), wt(3, "sixty-seven"), wt(3, "almost")
T_CLOSEST, T_FIVE, T_SEEMS = wt(4, "closest"), wt(4, "five"), wt(4, "seems")
T_86, T_EXACT, T_EVERY, T_FROZEN = wt(5, "eighty-six"), wt(5, "exactly"), wt(5, "Every"), wt(5, "Frozen")
T_FASTST, T_CREEPS, T_NEVER, T_FOOLED = wt(6, "Faster"), wt(6, "creeps"), wt(6, "never"), wt(6, "fooled")
T_SIX, T_THANK, T_LIKE = wt(7, "six"), wt(7, "Thank"), wt(7, "Like")
B = shot_bounds


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * H_
    return (W_ / 2 + f * (d @ xc) / z, H_ / 2 - f * (d @ yc) / z)


YF_ = -0.100
def wpt(a_deg, r):
    a = math.radians(a_deg); return (r * math.sin(a), YF_, RT - 0.004 + r * math.cos(a))


def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(210 * a),)) if out else None, width=3)


def line(d, y, parts, f, a, cx=480):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([cx - tw / 2 - 22, y - 8, cx + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(210 * a),)); ctext(d, y, parts, f, a, cx)


def pill(d, x, y, parts, f, a, out=None):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts)
    d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + f.size + 16], radius=18, fill=INK + (int(220 * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def arc(d, t, a0, a1, r, col, a, width=10, head=True):
    """arc on the wheel face from angle a0 to a1 (deg, clockwise on screen = +), projected; arrow head at a1"""
    if a <= 0.004 or abs(a1 - a0) < 0.2: return
    n = max(8, int(abs(a1 - a0) / 1.5)); pts = [project(t, wpt(a0 + (a1 - a0) * i / n, r)) for i in range(n + 1)]
    pts = [p for p in pts if p]; c = col + (int(255 * a),)
    d.line(pts, fill=INK + (int(200 * a),), width=width + 6, joint="curve"); d.line(pts, fill=c, width=width, joint="curve")
    if head and len(pts) > 2:
        (x1, y1), (x0, y0) = pts[-1], pts[-2]; L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L; s = width * 2.6
        d.polygon([(x1 + ux * s, y1 + uy * s), (x1 - uy * s * 0.8, y1 + ux * s * 0.8), (x1 + uy * s * 0.8, y1 - ux * s * 0.8)], fill=c, outline=INK + (int(200 * a),))


def ghost(d, t, ang0, a):
    """dashed outlines of the spokes where they were in the previous photo"""
    if a <= 0.004: return
    for k in range(5):
        aa = ang0 + 72 * k; p0 = project(t, wpt(aa, 0.085)); p1 = project(t, wpt(aa, 0.195))
        if not p0 or not p1: continue
        for i in range(10):
            if i % 2: continue
            u0, u1 = i / 10, (i + 1) / 10
            d.line([(p0[0] + (p1[0] - p0[0]) * u0, p0[1] + (p1[1] - p0[1]) * u0), (p0[0] + (p1[0] - p0[0]) * u1, p0[1] + (p1[1] - p0[1]) * u1)], fill=(250, 250, 245, int(235 * a)), width=7)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def label(t):
    k = shot(t)
    if k in (0, 1): return "FILMED AT 60 FPS · 80 km/h"
    if k == 2:
        n = photo_no(t); return "SLOWED ×174 · BETWEEN PHOTO 1 AND 2" if n is None else f"PHOTO {n} · (one every 1/60 s)"
    if k == 3: return "TRUE MOTION · SLOWED ×100" if t > SLOW3 else "FILMED AT 60 FPS · SPEEDING UP"
    return ""


NOTES = [(0.0, B[2], "tyre 205/55 R16 (Ø 632 mm, circumference 1.985 m) · 3D model rendered at 60 fps, shutter 1/1000 s"),
         (B[2], B[3], "model: 80 km/h = 11.2 turns/s → 67.2° per 1/60 s; spokes 72° apart"),
         (B[3], SLOW3, "86 km/h = 12 turns/s · freezes at 30 fps too (2 spokes per photo) · no slip"),
         (SLOW3, B[4], "same wheel, real motion between the photos, slowed ×100")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    lab = label(t)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    X, kmh, _, _, _ = state(t)
    if k == 0:
        a = 1.0 if t < 0.02 else fade(t, 0, B[1])
        if t < T_SPEEDS - 0.1:
            panel(d, (60, 320, 900, 540), a)
            ctext(d, 338, [("CAR → ", WH), ("FORWARDS", TEAL)], fB(60), a); ctext(d, 430, [("WHEEL ← ", WH), ("BACKWARDS?", RED)], fB(60), a)
            # curved arrow on the tyre: the direction the wheel SEEMS to turn (anticlockwise on screen)
            arc(d, t, 40, -40, 0.345, RED_D, fade(t, 0.6, T_SPEEDS - 0.1), 12)
        else:
            panel(d, (60, 320, 900, 560), a)
            ctext(d, 338, [("it speeds up a little…", WH)], fB(52), fade(t, T_SPEEDS - 0.1, B[1]))
            pill(d, 110, 430, [("A · ", GOLD), ("spins back faster", WH)], fB(40), fade(t, T_FASTER - 0.25, B[1]))
            pill(d, 110, 500, [("B · ", GOLD), ("STOPS", WH)], fB(40), fade(t, T_STOP - 0.15, B[1]))
        pill(d, 80, 1290, [(f"{kmh:.0f}", GOLD), (" km/h", WH)], fB(48), fade(t, 0.8, B[1]))
    elif k == 1:
        a = fade(t, B[1] + 0.05, B[2]); panel(d, (60, 320, 900, 540), a)
        ctext(d, 338, [("a camera takes", WH)], fB(52), a)
        ctext(d, 420, [("60 PHOTOS", GOLD), (" every second", WH)], fB(56), fade(t, T_SIXTY - 0.1, B[2]))
        n = int(round(t * FPS)) % 60 + 1
        pill(d, 80, 1290, [("photo ", WH), (f"{n:02d}", GOLD), (" / 60", GR)], fB(46), fade(t, T_PHOTOS - 0.1, B[2]))
    elif k == 2:
        a = fade(t, B[2] + 0.05, B[3]); panel(d, (60, 320, 900, 540), a)
        g0 = 300.0; gnow = wheel_angle(t) % 360
        if t < T_ALMOST - 0.1:
            ctext(d, 338, [("between two photos", WH)], fB(52), a)
            ctext(d, 420, [("each spoke turns ", WH), ("+67°", GOLD)], fB(56), fade(t, T_SIXTY7 - 0.1, B[3]))
        elif t < T_CLOSEST - 0.1:
            ctext(d, 338, [("almost to where the", WH)], fB(52), a)
            ctext(d, 420, [("NEXT spoke", GOLD), (" was", WH)], fB(56), a)
        elif t < SLIDE0 + 0.3:
            ctext(d, 338, [("your brain picks the", WH)], fB(52), a)
            ctext(d, 420, [("CLOSEST", RED), (" spoke: ", WH), ("−5°", RED)], fB(56), fade(t, T_CLOSEST - 0.1, B[3]))
        else:
            ctext(d, 338, [("every photo: ", WH), ("−5°", RED)], fB(56), a)
            ctext(d, 420, [("→ looks like ", WH), ("BACKWARDS", RED)], fB(56), a)
        # gold arc: the true step of the gold spoke (grows while it moves)
        ga = fade(t, P1_END - 0.1, SLIDE0)
        if t >= P1_END and t < SLIDE0:
            prog = (gnow - g0) % 360 if t < P2_AT else 67.16
            arc(d, t, g0, g0 + prog, 0.245, GOLD_D, ga, 11)
            if t > T_SIXTY7 - 0.1:
                q = project(t, wpt(g0 + 34, 0.300)); pill(d, q[0] + 40, max(585, q[1] - 70), [("+67°", GOLD)], fB(44), fade(t, T_SIXTY7 - 0.1, SLIDE0))
        if t >= T_ALMOST - 0.1 and t < SLIDE0:
            ghost(d, t, g0, fade(t, T_ALMOST - 0.1, SLIDE0))
            q = project(t, wpt(g0 + 72, 0.30)); pill(d, min(q[0] - 40, 560), max(585, q[1] - 66), [("next spoke was here", WH)], fB(30), fade(t, T_ALMOST + 0.2, T_CLOSEST - 0.1))
        if t >= T_CLOSEST - 0.1:
            red_now = (wheel_angle(t) + 288) % 360
            if t < SLIDE0:
                arc(d, t, g0, g0 - 4.84, 0.215, RED_D, fade(t, T_FIVE - 0.1, SLIDE0), 12)
                q = project(t, wpt(g0 - 25, 0.235)); pill(d, q[0] - 150, q[1] - 20, [("−5°", RED)], fB(44), fade(t, T_FIVE - 0.1, SLIDE0))
            else:   # slide-show: the red spoke falls back 5 deg per photo, shown by a short arc from where it was
                arc(d, t, red_now + 4.84 * 3, red_now, 0.215, RED_D, fade(t, SLIDE0, B[3]), 12)
    elif k == 3:
        a = fade(t, B[3] + 0.05, B[4])
        if t < SLOW3:
            panel(d, (60, 320, 900, 560), a)
            sp = speed3(t)
            if t < T_EXACT - 0.1:
                ctext(d, 338, [(f"{sp:.0f} km/h", GOLD if sp > 85.5 else WH)], fB(70), a)
                ctext(d, 440, [("the wheel ", WH), ("FREEZES", TEAL)], fB(52), fade(t, R1 - 0.2, B[4]))
            elif t < T_FASTST - 0.1:
                ctext(d, 338, [("12 turns/s", GOLD), (" × ", WH), ("5 spokes", GOLD)], fB(54), a)
                ctext(d, 420, [("= 60 per second", WH)], fB(52), fade(t, T_EXACT + 0.5, B[4]))
                line(d, 600, [("= 1 spoke per photo", TEAL)], fB(40), fade(t, wt(5, "spoke") - 0.1, T_FASTST - 0.1))
                if t > T_FROZEN - 0.1: line(d, 690, [("FROZEN at 86 km/h", GOLD)], fB(46), fade(t, T_FROZEN - 0.1, T_FASTST - 0.1))
            else:
                ctext(d, 338, [(f"{sp:.0f} km/h", WH)], fB(70), a)
                ctext(d, 440, [("creeps ", WH), ("FORWARDS", TEAL)], fB(52), fade(t, T_CREEPS - 0.1, B[4]))
            pill(d, 80, 1290, [(f"{sp:.1f}", GOLD), (" km/h", WH)], fB(46), a)
        else:
            panel(d, (60, 320, 900, 540), a)
            ctext(d, 338, [("the wheel ", WH), ("never", TEAL), (" reversed", WH)], fB(54), a)
            ctext(d, 420, [("the camera ", WH), ("fooled you", GOLD)], fB(54), fade(t, T_FOOLED - 0.15, B[4]))
            g = wheel_angle(t) % 360
            arc(d, t, g - 40, g - 2, 0.30, TEAL_D, fade(t, SLOW3 + 0.2, B[4]), 12)
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((90, 320, 870, 900), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 344, [("Your turn:", GR)], fB(44), a)
        ctext(d, 408, [("6 SPOKES", GOLD), (" freeze at", WH)], fB(56), fade(t, T_SIX - 0.1, DUR + 1, 0.3))
        ctext(d, 482, [("? km/h", RED)], fB(64), fade(t, T_SIX + 0.4, DUR + 1, 0.3))
        ctext(d, 580, [("answer in the comments", GR)], fB(36), fade(t, T_SIX + 0.8, DUR + 1, 0.3))
        ctext(d, 660, [("Thank you for watching!", WH)], fB(46), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 772, 30 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 826, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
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


def road_sounds(sr, n, rng):
    """tyre/road roar + wind, level follows the REAL car speed on screen (x playback rate): loud at 80-92 km/h real time (also while the
    wheel looks frozen), muffled low hum in the slowed shots; a faint 'whirr' at the true wheel turn rate x 5 spokes in real-time shots"""
    tt = np.arange(n) / sr; step = sr // 100; ts = tt[::step]
    sp = np.array([state(x)[1] / 92.0 * rate(x) for x in ts]); sp = np.interp(tt, ts, sp)
    sp = np.convolve(sp, np.ones(int(0.04 * sr)) / int(0.04 * sr), mode="same")
    roar = band(rng.normal(0, 1, n), sr, 120, 1400); hiss = band(rng.normal(0, 1, n), sr, 1800, 7000); wind = band(rng.normal(0, 1, n), sr, 40, 300)
    for x in (roar, hiss, wind): x /= np.max(np.abs(x))
    lvl = np.clip(sp, 0, 1.2)
    out = roar * lvl * 0.55 + hiss * lvl * 0.20 + wind * lvl * 0.35
    slow = np.array([1.0 if (shot(x) == 2 and P1_END <= x < P2_AT) or (shot(x) == 3 and x > SLOW3) else 0.0 for x in ts]); slow = np.interp(tt, ts, slow)
    out += band(rng.normal(0, 1, n), sr, 50, 220) / 1.0 * slow * 0.05
    return out / max(1e-9, np.max(np.abs(out)))


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(4)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.03) for c in CUTS]
    clicks = [B[2] + 0.02, P2_AT] + [SLIDE0 + SLIDE_DT * j for j in range(6)]
    for c in clicks: ev += [(c - 0.004, "metal_hit", {"size": 0.08, "hardness": 1.5}, 0.05), (c + 0.03, "metal_hit", {"size": 0.06, "hardness": 1.7}, 0.035)]
    ev += [(T_FROZEN + 0.02, "glass_ping", {"size": 0.45}, 0.045), (T_SIXTY7 + 0.05, "glass_ping", {"size": 0.3}, 0.03), (T_FIVE + 0.05, "glass_ping", {"size": 0.55}, 0.03)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf)
    rs = road_sounds(sr, n, rng); cta = int(CTA * sr); rs[cta:] *= np.linspace(1, 0.35, n - cta)
    buf += rs * 0.40
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.28[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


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
        os.makedirs(f"{D}/ov", exist_ok=True); src = sys.argv[3] if len(sys.argv) > 3 else None
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D}/{src}/s_{float(s):05.2f}.jpg" if src else p
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
