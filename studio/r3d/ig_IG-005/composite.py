"""Composite IG-005 'Leave the fridge door open - does the kitchen get colder or warmer?': NATIVE 1080x1920 Cycles PNG frames (no scaling),
60 fps, overlays (hook question, A/B choice, labels projected through the render camera on the cold-air spill, the heat drawn in at the front,
the compressor and the hot coils at the back, the 100 / 200 / 300 W energy budget, the net +100 W, the lamp comparison, the end question,
thank-you), karaoke captions from the real Edge word timings.
Audio = Edge voice + motion-synced SFX (door seal release + swing, airy spill of cold air, compressor hum + refrigerant hiss while the loop
runs, cutaway panel slide, warm-air rush at the back, lamp switch click, soft cut whooshes), NO music, loudnorm -14 LUFS / TP -1.5.
python3 composite.py audio | still t,t [srcdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic5"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)                          # #262C32
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED, COLD = (86, 190, 174), (216, 163, 74), (214, 104, 94), (140, 190, 222)   # light variants of #328F83 / #D8A34A / #B94B42 on dark pills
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


T_COLDER, T_WARMER = wt(0, "colder"), wt(0, "warmer")
T_SPILLS, T_A, T_LOOK = wt(1, "spills"), wt(1, "A,"), wt(1, "look")
T_MAKE, T_PUMPS, T_FRONT, T_COILS = wt(2, "doesn"), wt(2, "pumps"), wt(2, "in"), wt(2, "coils")
T_COMP, T_100, T_200, T_300 = wt(3, "compressor"), wt(3, "one"), wt(3, "two"), wt(3, "three")
T_MINUS, T_PLUS, T_GAINS, T_B, T_LIGHT = wt(4, "Minus"), wt(4, "plus"), wt(4, "gains"), wt(4, "B,"), wt(4, "light")
T_AC, T_THANK, T_LIKE = wt(5, "air"), wt(5, "Thank"), wt(5, "Like")
B = shot_bounds


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens = cam_at(t)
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


def pill(d, x, y, parts, f, a, out=None):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts)
    x = max(40, min(x, 900 - tw))                                     # keep clear of the right 15 % (Instagram buttons)
    d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + f.size + 16], radius=18, fill=INK + (int(222 * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)
    return (x - tw - 18, y - 8, x + 18, y + f.size + 16)


def tag(d, t, p3, dx, dy, parts, f, a, col):
    """label pill offset from a 3D point, with a leader line and a dot on the point"""
    if a <= 0.004: return
    q = project(t, p3)
    if q is None or not (30 < q[0] < 1050 and 300 < q[1] < 1380): return      # anchor must be on screen, else no tag
    x, y = q[0] + dx, max(560, min(1320, q[1] + dy))
    tw = sum(d.textlength(s, font=f) for s, _ in parts); xl = max(40, min(x, 900 - tw))
    cy = y + f.size / 2 + 4; ex = xl - 18 if q[0] < xl else min(xl + tw + 18, q[0])
    d.line([(q[0], q[1]), (ex, cy)], fill=INK + (int(200 * a),), width=7); d.line([(q[0], q[1]), (ex, cy)], fill=col + (int(255 * a),), width=3)
    d.ellipse([q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9], fill=col + (int(255 * a),), outline=INK + (int(220 * a),), width=3)
    pill(d, xl, y, parts, f, a, col)


def arrow(d, p0, p1, col, a, w=12):
    if a <= 0.004: return
    c = col + (int(255 * a),); d.line([p0, p1], fill=INK + (int(200 * a),), width=w + 6); d.line([p0, p1], fill=c, width=w)
    (x1, y1), (x0, y0) = p1, p0; L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L; s = w * 2.4
    d.polygon([(x1 + ux * s, y1 + uy * s), (x1 - uy * s * 0.8, y1 + ux * s * 0.8), (x1 + uy * s * 0.8, y1 - ux * s * 0.8)], fill=c, outline=INK + (int(200 * a),))


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


P_FRONT, P_SPILL, P_COMP, P_BACK, P_TOPBACK = (0.0, -0.36, 1.08), (0.15, -0.75, 0.03), (0.06, 0.215, 0.22), (0.24, 0.37, 1.05), (0.0, 0.40, 1.95)


def label(t):
    k = shot(t)
    if k == 0: return "3D MODEL · DOOR LEFT OPEN"
    if k == 1: return "FLOOR LEVEL · COLD AIR SINKS" if t < 8.6 else "GOING ROUND THE BACK"
    if k in (2, 3): return "CUTAWAY · SIDE PANEL REMOVED" if t > T_PANEL[0] else "THE BACK OF THE FRIDGE"
    if k == 4: return "WHOLE KITCHEN · DOOR STILL OPEN"
    return ""


NOTES = [(0.0, B[2], "closed kitchen · door left open · compressor runs nonstop"),
         (B[2], B[4], "dots = model of the flows · example: 100 W compressor, COP 2 (real fridges 2–6)"),
         (B[4], CTA, "net heat = electricity used (energy is conserved) · same +100 W for any COP")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    lab = label(t)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if k == 0:
        a = 1.0 if t < 0.02 else fade(t, 0, B[1])
        panel(d, (60, 320, 900, 530), a)
        ctext(d, 338, [("FRIDGE OPEN ", GOLD), ("ALL DAY", WH)], fB(60), a)
        ctext(d, 428, [("kitchen ", WH), ("colder", COLD), (" or ", WH), ("warmer", RED), ("?", WH)], fB(56), a)
        pill(d, 110, 580, [("A · ", GOLD), ("colder", COLD)], fB(46), fade(t, T_COLDER - 0.2, B[1]))
        pill(d, 110, 660, [("B · ", GOLD), ("warmer", RED)], fB(46), fade(t, T_WARMER - 0.15, B[1]))
    elif k == 1:
        a = fade(t, B[1] + 0.05, B[2])
        if t < T_LOOK - 0.15:
            panel(d, (60, 320, 900, 530), a)
            ctext(d, 338, [("cold air ", COLD), ("spills out low", WH)], fB(56), a)
            ctext(d, 428, [("feels like ", WH), ("A · colder", COLD), ("…", WH)], fB(56), fade(t, T_A - 0.15, B[2]))
            tag(d, t, P_SPILL, 60, -230, [("cold, dense air → floor", COLD)], fB(34), fade(t, T_SPILLS, T_LOOK - 0.15), COLD)
        else:
            panel(d, (60, 320, 900, 440), a); ctext(d, 338, [("…but look ", WH), ("BEHIND", GOLD), (" it", WH)], fB(56), a)
    elif k in (2, 3):
        a = fade(t, B[2] + 0.05, B[4])
        if t < T_PUMPS - 0.15:
            aa = fade(t, max(B[2] + 0.05, T_MAKE - 0.45), B[4]); panel(d, (60, 320, 900, 440), aa); ctext(d, 338, [("a fridge ", WH), ("doesn't make cold", GOLD)], fB(54), aa)
        elif t < T_COMP - 0.15:
            panel(d, (60, 320, 900, 440), a); ctext(d, 338, [("it ", WH), ("PUMPS HEAT", GOLD)], fB(60), a)
        else:
            panel(d, (60, 320, 900, 530), a)
            ctext(d, 338, [("heat out = heat in + work", WH)], fB(50), a)
            v = [("300", RED) if t > T_300 - 0.1 else ("?", GR), (" = ", WH), ("200", GOLD) if t > T_200 - 0.1 else ("?", GR), (" + ", WH), ("100 W", TEAL) if t > T_100 - 0.1 else ("?", GR)]
            ctext(d, 428, v, fB(58), a)
        # projected labels on the model
        tag(d, t, P_FRONT, -40, -40, [("heat IN", GOLD), (" from room air", WH)] if t < T_200 - 0.1 else [("−200 W", GOLD), (" taken from the room", WH)], fB(34),
            fade(t, T_FRONT - 0.1, B[4]) * (1.0 if project(t, P_FRONT) else 0), GOLD)
        tag(d, t, P_BACK, 40, 60, [("heat OUT", RED), (" at the coils", WH)] if t < T_300 - 0.1 else [("+300 W", RED), (" to the room", WH)], fB(34), fade(t, T_COILS - 0.1, B[4]), RED)
        tag(d, t, P_COMP, 40, 70, [("compressor", WH)] if t < T_100 - 0.1 else [("compressor ", WH), ("100 W", TEAL)], fB(34), fade(t, T_COMP - 0.1, B[4]), TEAL)
    elif k == 4:
        a = fade(t, B[4] + 0.05, B[5]); X = 675                           # panel on the right: the pendant lamp (left) stays visible
        panel(d, (450, 320, 900, 590), a)
        ctext(d, 336, [("−200", GOLD)] + ([(" + 300", RED)] if t > T_PLUS - 0.1 else []), fB(58), a, X)
        ctext(d, 418, [("= ", WH), ("+100 W", RED)], fB(58), fade(t, T_GAINS - 0.1, B[5]), X)
        if t < T_B - 0.15: ctext(d, 508, [("kitchen ", WH), ("GAINS heat", RED)], fB(40), fade(t, T_GAINS - 0.1, B[5]), X)
        else: ctext(d, 502, [("B · WARMER ", RED), ("✓", TEAL)], fB(50), fade(t, T_B - 0.15, B[5]), X)
        if t > T_LIGHT - 0.2:
            r = pill(d, 120, 1250, [("= a ", WH), ("100 W bulb", GOLD), (" that never switches off", WH)], fB(34), fade(t, T_LIGHT - 0.2, B[5]))
        tag(d, t, (0.0, -0.36, 1.25), -330, -60, [("−200 W", GOLD)], fB(36), fade(t, T_MINUS, B[5]), GOLD)
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((90, 320, 870, 900), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 344, [("Your turn:", GR)], fB(44), a)
        ctext(d, 408, [("so how does an", WH)], fB(50), fade(t, T_AC - 0.2, DUR + 1, 0.3))
        ctext(d, 476, [("AIR CONDITIONER", GOLD)], fB(60), fade(t, T_AC - 0.1, DUR + 1, 0.3))
        ctext(d, 550, [("cool a room?", WH)], fB(50), fade(t, T_AC + 0.5, DUR + 1, 0.3))
        ctext(d, 625, [("answer in the comments", GR)], fB(32), fade(t, T_AC + 0.9, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 690, [("Thank you for watching!", WH)], fB(46), ah)
        if ah > 0.01: heart(d, 480, 795, 30 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 840, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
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


def env(tt, pts):
    return np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])


def beds(sr, n, rng):
    """continuous sounds following what is on screen"""
    tt = np.arange(n) / sr
    # cold air spill: soft airy rush, grows with the door opening, loud in the floor shot, quieter later
    spill = band(rng.normal(0, 1, n), sr, 250, 2500); spill /= np.max(np.abs(spill))
    e_sp = np.array([smooth((door_angle(x) - 28) / 25) for x in tt[::480]]); e_sp = np.interp(tt, tt[::480], e_sp)
    e_sp *= env(tt, [(0, 0.5), (4.5, 0.6), (4.6, 1.0), (8.4, 1.0), (10.0, 0.35), (23.2, 0.35), (DUR, 0.25)])
    # compressor hum (motor 50 Hz family + casing noise) + refrigerant hiss: audible once we are behind the fridge, louder at the push-in
    hum = sum(a * np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) for f, a in ((50, 0.5), (100, 1.0), (150, 0.35), (200, 0.25), (300, 0.12)))
    hum = hum / np.max(np.abs(hum)) + band(rng.normal(0, 1, n), sr, 80, 400) / 6
    e_h = env(tt, [(0, 0.08), (8.4, 0.15), (10.0, 0.45), (16.2, 0.45), (17.3, 0.95), (18.6, 0.6), (23.2, 0.30), (DUR, 0.22)])
    hiss = band(rng.normal(0, 1, n), sr, 2500, 8000); hiss /= np.max(np.abs(hiss))
    e_hs = env(tt, [(0, 0), (T_LOOP, 0), (T_LOOP + 0.4, 0.25), (23.2, 0.25), (23.3, 0.08), (DUR, 0.06)])
    # warm air rising at the back: low soft rush
    warm = band(rng.normal(0, 1, n), sr, 60, 600); warm /= np.max(np.abs(warm))
    e_w = env(tt, [(0, 0), (T_OUT, 0), (T_OUT + 0.6, 0.45), (21.5, 0.45), (22.0, 0.7), (23.2, 0.7), (23.3, 0.3), (DUR, 0.2)])
    return spill * e_sp * 0.30 + hum * e_h * 0.30 + hiss * e_hs * 0.20 + warm * e_w * 0.30


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(4)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.03) for c in CUTS]
    ev += [(0.0, "thud", {"mass": 0.25}, 0.05), (0.02, "whoosh", {"dur": 0.6}, 0.05)]                 # door seal releases, door swings
    ev += [(2.05, "thud", {"mass": 0.15}, 0.03)]                                                         # door stops at full opening
    ev += [(8.45, "whoosh", {"dur": 1.4}, 0.04)]                                                         # camera orbit round the side
    ev += [(T_PANEL[0], "metal_hit", {"size": 0.6, "hardness": 0.6}, 0.03), (T_PANEL[0] + 0.05, "whoosh", {"dur": 0.8}, 0.05)]   # cutaway panel slides out
    ev += [(T_B + 0.02, "glass_ping", {"size": 0.45}, 0.045), (T_BULB, "metal_hit", {"size": 0.05, "hardness": 1.8}, 0.05)]       # answer ping, lamp switch click
    ev += [(T_100 + 0.05, "glass_ping", {"size": 0.3}, 0.02), (T_200 + 0.05, "glass_ping", {"size": 0.35}, 0.02), (T_300 + 0.05, "glass_ping", {"size": 0.4}, 0.02)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf)
    bd = beds(sr, n, rng); cta = int(CTA * sr); bd[cta:] *= np.linspace(1, 0.4, n - cta)
    buf += bd * 0.55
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
            if not os.path.exists(p): p = f"{D}/{src}/s_{float(s):05.2f}.png" if src else p
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
