"""Composite IG-025 'How does your phone feel your finger through glass?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): question + A/B/C, glove 'no response', exploded-view
labels, macro labels + RX signal meter (illustrative), scan dots + touch centroid, answer card, glove vs sausage, rain question,
thank-you; karaoke captions; honesty notes (model, tinted electrodes, slowed scan). Audio = Edge voice (en-US-AndrewNeural, +8 %)
+ motion-synced SFX (fingertip / glove / sausage taps on glass, registered-touch tick, glass lift + set-down, soft pulse ticks
on the rows, field swell, rain drops), NO music, loudnorm -14 LUFS. python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic25"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (244, 243, 238), (200, 203, 199)
TEAL, GOLD, RED = (86, 190, 174), (226, 172, 80), (214, 104, 94)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def tw_(d, parts, f): return sum(d.textlength(s, font=f) for s, _ in parts)


def ctext(d, y, parts, f, a=1.0, cx=470):
    if a <= 0.004: return
    x = cx - tw_(d, parts, f) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def pill(d, x, y, parts, f, a, out=None, center=False, alpha=205):
    if a <= 0.004: return
    tw = tw_(d, parts, f)
    if center: x = x - tw / 2
    x = max(40, min(x, 905 - tw)); y = max(250, min(y, 1320))
    d.rounded_rectangle([x - 16, y - 8, x + tw + 16, y + f.size + 14], radius=18, fill=INK + (int(alpha * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def scr(t, p):
    q = project(t, p); return q if q is not None else (-999, -999)


def leader(d, p0, p1, col, a):
    if a <= 0.004: return
    d.line([p0, p1], fill=INK + (int(150 * a),), width=7); d.line([p0, p1], fill=col + (int(255 * a),), width=3)
    d.ellipse([p1[0] - 7, p1[1] - 7, p1[0] + 7, p1[1] + 7], fill=col + (int(255 * a),), outline=INK + (int(200 * a),), width=2)


def note(d, lines, a, y=1290):
    if a <= 0.01: return
    f = fI(30); tw = max(d.textlength(l, font=f) for l in lines)
    d.rounded_rectangle([470 - tw / 2 - 18, y, 470 + tw / 2 + 18, y + 14 + 44 * len(lines)], radius=20, fill=INK + (int(180 * a),))
    for k, l in enumerate(lines): ctext(d, y + 6 + 44 * k, [(l, GR)], f, 0.95 * a)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); sc = scene_of(t)
    CP = (C[0], C[1], Z_TOP)
    # ---- hook: question (frame 0) + A/B/C
    if t < T_CUT:
        a = 1.0 if t < VOICE[2] - 0.25 else fade(t, 0, VOICE[2])
        if a > 0.01:
            d.rounded_rectangle((110, 250, 830, 400), 30, fill=INK + (int(198 * a),))
            ctext(d, 262, [("No button. No hole.", WH)], fB(52), a); ctext(d, 326, [("How does it ", WH), ("FEEL", GOLD), (" you?", WH)], fB(56), a)
        for k, (tt, lbl) in enumerate(((T_A, "pressure"), (T_B, "the heat of your skin"), (T_C, "electricity"))):
            pill(d, 470, 440 + 82 * k, [("ABC"[k], GOLD), ("  " + lbl, WH)], fB(42), fade(t, tt - 0.15, VOICE[2] + 0.2), center=True)
        p = scr(t, CP)
        pill(d, p[0] + 60, p[1] + 40, [("barely pressed", GR)], fB(34), fade(t, T_PRESS - 0.1, T_HOW + 0.2))
        # clue: glove
        pill(d, 470, 440, [("Clue: ", GOLD), ("wool glove", WH)], fB(46), fade(t, T_CLUE - 0.1, T_CUT), center=True)
        if t >= C_GLOVE1 - 0.02:
            pill(d, p[0] - 40, p[1] + 70, [("✗ ", RED), ("no response", WH)], fB(42), fade(t, C_GLOVE1 - 0.02, T_CUT), out=RED)
    # ---- exploded view
    if sc == "cut":
        a = fade(t, T_CUT, T_MACRO)
        lg = scr(t, (C[0] - 0.012, C[1] + 0.012, Z_TOP + glass_lift(t)))
        pill(d, 120, 470, [("cover glass", WH)], fB(40), fade(t, T_GLASS - 0.1, T_ROWS) * (glass_lift(t) > 0.004), center=False)
        if glass_lift(t) > 0.004: leader(d, (240, 540), lg, WH, fade(t, T_GLASS - 0.1, T_ROWS))
        pill(d, 470, 300, [("see-through ", WH), ("electrode grid", GOLD)], fB(44), fade(t, T_GRID - 0.15, T_ROWS - 0.1), center=True)
        pill(d, 470, 300, [("rows ", TEAL), ("send pulses", WH)], fB(46), fade(t, T_ROWS - 0.1, T_COLS - 0.1), center=True)
        pill(d, 470, 300, [("columns ", GOLD), ("listen", WH)], fB(46), fade(t, T_COLS - 0.1, T_MACRO), center=True)
        note(d, ["exploded view · electrodes tinted to show", "grid pitch ≈ 5 mm (typical 4–6 mm)"], a * fade(t, T_GRID, T_MACRO))
    # ---- macro section
    if sc == "macro":
        a = fade(t, T_MACRO, T_SCAN)
        Z0 = 0.0012
        pill(d, 470, 280, [("at every ", WH), ("crossing", GOLD)], fB(46), fade(t, T_CROSS - 0.1, T_FIELD - 0.1), center=True)
        pill(d, 470, 280, [("electric ", WH), ("field", TEAL), (" through the glass", WH)], fB(44), fade(t, T_FIELD - 0.1, T_FINGER - 0.1), center=True)
        pill(d, 470, 280, [("finger = ", WH), ("conductor", GOLD)], fB(46), fade(t, T_FINGER - 0.05, T_STEAL - 0.1), center=True)
        pill(d, 470, 280, [("it ", WH), ("steals", GOLD), (" field lines", WH)], fB(46), fade(t, T_STEAL - 0.1, T_SIGNAL - 0.1), center=True, out=GOLD)
        pill(d, 470, 280, [("signal ", WH), ("drops", RED)], fB(50), fade(t, T_SIGNAL - 0.1, T_SCAN), center=True, out=RED)
        la = a * (1 - fade(t, C_MACRO - 0.4, T_SCAN, 0.3))
        for (p3, lbl, col, ox, oy) in (((MX - 0.0022, M_CUT, Z0 + 0.0005), "cover glass", WH, -200, -190),
                                       ((MX + 0.0012, M_CUT + 0.001, Z0), "TX row", TEAL, -60, 110),
                                       ((MX + 0.0011, P / 2 - 0.0005, Z0), "RX column", GOLD, -380, -90)):
            q = scr(t, p3); fa = la * fade(t, T_MACRO + 0.2, T_SCAN)
            if fa > 0.01 and 0 < q[0] < 1080:
                lp = (max(60, min(900, q[0] + ox)), max(330, min(1300, q[1] + oy)))
                leader(d, (lp[0] + 30, lp[1] + 10), q, col, fa); pill(d, lp[0], lp[1], [(lbl, col)], fB(36), fa)
        # RX signal meter (model, illustrative)
        ma = fade(t, T_FIELD, T_SCAN)
        if ma > 0.01:
            s = signal(t) if t >= T_STEAL - 0.2 else 1.0
            x0, y0, h = 836, 560, 520
            d.rounded_rectangle([x0 - 24, y0 - 86, x0 + 70, y0 + h + 70], 22, fill=INK + (int(200 * ma),))
            ctext(d, y0 - 76, [("RX", GOLD)], fB(36), ma, cx=x0 + 23)
            d.rectangle([x0, y0, x0 + 46, y0 + h], fill=(60, 66, 72, int(255 * ma)))
            fh = h * s; col = TEAL if s > 0.95 else RED
            d.rectangle([x0, y0 + h - fh, x0 + 46, y0 + h], fill=col + (int(255 * ma),))
            ctext(d, y0 + h + 10, [(f"{100 * s:.0f}%", WH)], fB(30), ma, cx=x0 + 23)
        note(d, ["model · field lines illustrative", "electrode thickness exaggerated"], a * fade(t, T_FIELD, T_SCAN), y=372)
    # ---- scan view
    if sc == "scan":
        a = fade(t, T_SCAN, T_EXT2); r = scan_row(t)
        for i in range(NCOL):
            for j in range(NROW):
                dr = drop_at(i, j)
                if dr < 0.05: continue
                seen = r is not None and r <= j + 0.3 or t > SCAN1 + 0.3
                if not seen: continue
                q = scr(t, (XC[i], YR[j], Z_GRID)); rr = 8 + 30 * dr
                d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=GOLD + (int(150 * a * min(1, 0.4 + dr)),), outline=INK + (int(200 * a),), width=3)
        if r is not None and t < SCAN1 + 0.3:
            q0 = scr(t, (XC[0] - 0.004, YR[min(NROW - 1, int(round(r)))], Z_GRID)); q1 = scr(t, (XC[-1] + 0.004, YR[min(NROW - 1, int(round(r)))], Z_GRID))
        pill(d, 470, 280, [("check every ", WH), ("crossing", GOLD)], fB(46), fade(t, T_CHECKS - 0.15, T_HUNDRED - 0.1), center=True)
        pill(d, 470, 280, [("≈ 120", GOLD), (" scans a second", WH)], fB(46), fade(t, T_HUNDRED - 0.1, T_FINDS - 0.1), center=True)
        pill(d, 470, 280, [("finds the ", WH), ("dip", GOLD)], fB(50), fade(t, T_FINDS - 0.1, T_EXT2), center=True, out=GOLD)
        ca = fade(t, T_FINDS - 0.05, T_EXT2)
        if ca > 0.01:
            cx, cy = centroid(); q = scr(t, (cx, cy, Z_GRID)); R = 46
            d.ellipse([q[0] - R, q[1] - R, q[0] + R, q[1] + R], outline=WH + (int(255 * ca),), width=5)
            d.line([q[0] - 70, q[1], q[0] + 70, q[1]], fill=WH + (int(255 * ca),), width=4); d.line([q[0], q[1] - 70, q[0], q[1] + 70], fill=WH + (int(255 * ca),), width=4)
            pill(d, q[0] - 210, q[1] + 90, [("touch found ", WH), ("between", GOLD), (" crossings", WH)], fB(34), ca)
        note(d, ["x-ray view · scan shown slowed down", "touch sampling 120 Hz typical (60–240 Hz)"], a)
    # ---- answer, glove vs sausage, rain, thank-you
    if sc == "ext2":
        pill(d, 470, 270, [("Answer: ", WH), ("C", GOLD), ("  electricity", WH)], fB(52), fade(t, T_ANSWER - 0.15, T_GLOVE2 - 0.1), center=True, out=GOLD)
        pill(d, 470, 360, [("your finger ", WH), ("joins the circuit", TEAL)], fB(42), fade(t, T_JOINS - 0.15, T_GLOVE2 - 0.1), center=True)
        p = scr(t, (C[0], C[1], Z_TOP))
        pill(d, 470, 270, [("glove ", WH), ("✗ ", RED), ("insulator", GR)], fB(46), fade(t, C_GLOVE2 - 0.05, T_SAUS - 0.05), center=True, out=RED)
        pill(d, 470, 270, [("sausage ", WH), ("✓ ", TEAL), ("salty & wet = conductor", GR)], fB(42), fade(t, C_SAUS - 0.02, VOICE[8] - 0.05), center=True, out=TEAL)
        pill(d, 470, 270, [("Why can ", WH), ("rain", TEAL), (" tap by itself?", WH)], fB(46), fade(t, VOICE[8] - 0.05, CTA), center=True, out=GOLD)
        for k, (x, y, tl) in enumerate(DROPS):
            q = scr(t, (x, y, Z_TOP)); pill(d, q[0] + 26, q[1] - 70, [("tap?", GOLD)], fB(32), fade(t, tl + 0.05, CTA + 0.2))
        if t >= CTA - 0.1:
            pill(d, 470, 498, [("Rain taps? ", WH), ("Tell us below", GR)], fB(40), fade(t, CTA + 0.05, DUR + 1, 0.3), center=True, out=GOLD)
            b = fade(t, T_THANK - 0.1, DUR + 1, 0.3)
            d.rounded_rectangle((170, 260, 770, 460), 32, fill=INK + (int(200 * b),))
            ctext(d, 276, [("Thank you for watching!", WH)], fB(42), b)
            if b > 0.01: heart(d, 470, 360, 26 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * b)))
            ctext(d, 400, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    # ---- karaoke captions
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 800: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 470 - tw / 2; y = 1414
            d.rounded_rectangle([x - 22, y - 10, x + tw + 22, y + 72], radius=24, fill=INK + (206,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def env(tt, fn):
    ts = tt[::240]; e = np.array([fn(x) for x in ts]); return np.interp(tt, ts, e)


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(25); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.08, "whoosh", {"dur": 0.28}, 0.010) for c in CUTS]
    for tc, kind in contacts():
        if kind == "finger": ev += [(tc, "thud", {"mass": 0.02}, 0.05), (tc + 0.003, "gear_tick", {"size": 0.9}, 0.020), (tc + 0.03, "gear_tick", {"size": 0.15}, 0.018)]   # skin on glass + registered tick
        elif kind == "glove": ev += [(tc, "thud", {"mass": 0.05}, 0.045)]                                                                                               # muffled, no tick
        else: ev += [(tc, "thud", {"mass": 0.03}, 0.06), (tc + 0.03, "gear_tick", {"size": 0.15}, 0.018)]
    ev += [(T_CUT + 0.15, "whoosh", {"dur": 0.6}, 0.012), (T_MACRO - 0.30, "thud", {"mass": 0.02}, 0.03)]                  # glass lifts, sets down
    t = T_ROWS - 0.1
    while t < T_MACRO - 0.1:                                                                                                # soft pulse ticks while the row pulse runs (one per row passed)
        ev.append((t, "gear_tick", {"size": 1.2}, 0.006)); t += 0.045 * 2
    for x, y, tl in DROPS: ev += [(tl, "glass_ping", {"size": 1.6}, 0.016), (tl, "thud", {"mass": 0.01}, 0.018)]
    ev.append((C_MACRO, "thud", {"mass": 0.02}, 0.03))
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.55
    hum = band(rng.normal(0, 1, n), sr, 150, 1200); hum /= np.max(np.abs(hum))                                             # faint field swell while the lines grow / bend
    def act(x):
        if scene_of(x) != "macro": return 0.0
        g = sum(1 for k in range(len(ARCS)) if 0.02 < arc_grow(x, k) < 0.98) / 10.0
        return min(1.0, g + 3 * abs(steal(x + 0.01) - steal(x)) / 0.01 * 0.1)
    buf += hum * env(tt, act) * 0.05
    buf += band(rng.normal(0, 1, n), sr, 80, 900) / 60 * 0.08                                                              # faint room tone
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    if im.size != (W_, H_): im = im.resize((W_, H_))     # only for low-res check stills; the video asserts native size below
    im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")


def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF):
        src = f"{D}/fr/f_{i:04d}.png"; assert Image.open(src).size == (W_, H_), src
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else "st"
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D}/{sd}/s_{float(s):05.2f}.png"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
