"""Composite IG-015 'A light ball on a heavy ball: can it bounce higher than it fell?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): mass tags, A/B/C options, 1 m line, velocity arrows (v, 2v, 2.65 v),
speed-squared formula, height lines (1 m drop, 7.0 m perfect, 3.3 m real-ball estimate), basketball 0.42 m, energy split, follow-up question,
thank-you; karaoke captions. Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (rubber 'pok' on every tennis-ball bounce,
deep basketball impact on the floor, slowed in slow motion, air rush while the tennis ball climbs), NO music, loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic15"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = S8; CHUNKS = []
WJ = [json.load(open(f"{VD}/v{i}/w.json"))["words"] for i in range(len(VOICE))]
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)

T_LOW, T_SAME, T_HIGH, T_PERF, T_START = W(1, "Lower"), W(1, "same"), W(1, "higher"), W(1, "perfect"), W(1, "started")
T_FLOOR, T_SPEED = W(2, "floor"), W(2, "speed")
T_FALL, T_2V = W(3, "falling"), W(3, "two")
T_BACK, T_PLUS, T_ALM = W(4, "back"), W(4, "plus"), W(4, "Almost")
T_SQ, T_265, T_ONE, T_7UP = W(5, "squared"), W(5, "two"), W(5, "One"), W(5, "seven", 1)
T_BBQ, T_ENERGY, T_BARELY = W(6, "basketball"), W(6, "energy"), W(6, "barely")
T_REAL, T_THREE, T_TRIPLE = W(7, "Real"), W(7, "three"), W(7, "triple")
T_TURN, T_THIRD, T_HOW = W(8, "Your"), W(8, "third"), W(8, "How")
T_THANK, T_LIKE = W(9, "Thank"), W(9, "Like")
PPV = 120.0                         # arrow pixels per v


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(210 * a),)) if out else None, width=3)


def pill(d, x, y, parts, f, a, out=None, center=False):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts)
    if center: x = x - tw / 2
    x = min(max(x, 40), 900 - tw)
    d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + f.size + 16], radius=18, fill=INK + (int(220 * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def arrow(d, x, y0, y1, col, a, w=14):
    """vertical arrow from y0 to y1 (screen px), outlined"""
    if a <= 0.004 or abs(y1 - y0) < 8: return
    s = 1 if y1 > y0 else -1; hl = min(34, abs(y1 - y0) * 0.5); ye = y1 - s * hl
    for c, ww, e in ((INK, w + 8, 5), (col, w, 0)):
        al = int(255 * a) if c is col else int(170 * a)
        d.line([(x, y0), (x, ye)], fill=c + (al,), width=ww)
        d.polygon([(x - 22 - e, ye - s * e), (x + 22 + e, ye - s * e), (x, y1 + s * e)], fill=c + (al,))


def ring(d, c, r, col, a, w=6):
    if a > 0.004 and c: d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=col + (int(255 * a),), width=w)


def hline(d, t, z, col, a, x0=-0.62, x1=0.40, txt=None, f=None, dash=True, yy=None, ty=0.0):
    """horizontal height line on the wall plane (projected), with an optional label at its right end"""
    if a <= 0.004: return
    yy = WALL_Y - 0.03 if yy is None else yy; p0, p1 = project(t, (x0, yy, z)), project(t, (x1, yy, z))
    if not p0 or not p1: return
    n = 26 if dash else 1
    for k in range(n):
        u0, u1 = k / n, (k + (0.62 if dash else 1.0)) / n
        q0 = (p0[0] + (p1[0] - p0[0]) * u0, p0[1] + (p1[1] - p0[1]) * u0); q1 = (p0[0] + (p1[0] - p0[0]) * u1, p0[1] + (p1[1] - p0[1]) * u1)
        d.line([q0, q1], fill=INK + (int(150 * a),), width=10); d.line([q0, q1], fill=col + (int(255 * a),), width=5)
    if txt: pill(d, p1[0] + 24, p1[1] - (f.size + 8) / 2 + ty, txt, f, a)
    return p0, p1


def label(t):
    k = shot(t)
    return ["3D MODEL · slow motion ×12", "MODEL · a perfect ball alone · real time", "SUPER SLOW MOTION · model",
            "SLOW MOTION · model", "SLOW MOTION ×5 · model", "SLOW MOTION ×3 · model", ""][k]


NOTES = [(S1, S2, "model: perfectly elastic ball, no air drag"),
         (S2, S5, "model: perfectly elastic balls · tiny gap between them · basketball 600 g, tennis ball 58 g"),
         (S5, S6, "speed ×2.65 → height ×2.65² ≈ 7 (no air drag)"),
         (S7, S8, "heights from where the balls collide · real = estimate with measured bounce losses")]


def pc(t, which):
    st = balls(t); c = st["bb"] if which == "b" else (st["tb"] if which == "t" else st["pp"])
    return project(t, c) if c else None


def pr(t, which):
    """projected radius in px"""
    st = balls(t); c = st["bb"] if which == "b" else st["tb"]; r = RB if which == "b" else RT
    p0, p1 = project(t, c), project(t, (c[0] + r, c[1], c[2]))
    return abs(p1[0] - p0[0]) if p0 and p1 else 0


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if k == 0:
        a = 1.0 if t < S1 - 0.2 else fade(t, 0, S1)
        panel(d, (60, 312, 900, 486), a)
        ctext(d, 322, [("1 m DROP", GOLD), (" · stacked", WH)], fB(60), a)
        ctext(d, 404, [("How high will the ", WH), ("TENNIS BALL", (196, 214, 96)), (" fly?", WH)], fB(44), a)
        pb, pt = pc(t, "b"), pc(t, "t"); ag = fade(t, 0.9, S1)
        if pb: pill(d, pb[0] + pr(t, "b") + 30, pb[1] - 24, [("basketball ", WH), ("600 g", GOLD)], fB(36), ag)
        if pt: pill(d, pt[0] + pr(t, "t") + 30, pt[1] - 30, [("tennis ball ", WH), ("58 g", GOLD)], fB(36), ag)
    elif k == 1:
        a = fade(t, S1, S2); panel(d, (60, 312, 900, 470), a)
        xs = [(T_LOW, "A", "lower"), (T_SAME, "B", "the same"), (T_HIGH, "C", "much higher")]
        f = fB(40); y = 330; x = 92
        for tt, L_, s in xs:
            aa = fade(t, tt - 0.1, S2) * a
            if aa > 0: d.text((x, y), L_, font=fB(46), fill=GOLD + (int(255 * aa),)); d.text((x + 38, y + 4), " " + s, font=f, fill=WH + (int(255 * aa),))
            x += 38 + d.textlength(" " + s, font=f) + 40
        ctext(d, 402, [("alone: back to ", WH), ("1 m", TEAL)], fB(42), fade(t, T_PERF - 0.1, S2) * a)
        hline(d, t, H0 + 0.0, TEAL, fade(t, T_PERF - 0.1, S2), x0=-0.30, x1=0.22, txt=[("1 m", TEAL)], f=fB(38))
    elif k == 2:
        pb, pt = pc(t, "b"), pc(t, "t"); rb, rt = pr(t, "b"), pr(t, "t")
        tau = balls(t)["tau"]; a = fade(t, S2, S5)
        panel(d, (60, 312, 900, 470), a)
        if t < T_FALL - 0.3:
            ctext(d, 322, [("BASKETBALL", (232, 150, 96)), (" hits first", WH)], fB(52), a)
            if t < T_SPEED - 0.2: ctext(d, 398, [("both falling at ", WH), ("v", TEAL)], fB(46), a)
            else: ctext(d, 398, [("bounces up at ", WH), ("v", GOLD)], fB(46), fade(t, T_SPEED - 0.2, S5))
        elif t < T_BACK - 0.1:
            ctext(d, 322, [("TENNIS BALL", (196, 214, 96)), (" still falls at ", WH), ("v", TEAL)], fB(46), a)
            ctext(d, 398, [("they meet at ", WH), ("2v", GOLD)], fB(48), fade(t, T_2V - 0.15, S5))
        else:
            ctext(d, 322, [("2v", GOLD), (" back + its own ", WH), ("v", GOLD), (" ≈ ", WH), ("3v", GOLD)], fB(52), fade(t, T_BACK - 0.1, S5))
            ctext(d, 398, [("real masses: ", WH), ("2.65 v", GOLD)], fB(46), fade(t, T_ALM - 0.15, S5))
        if pb and pt:
            xa = pb[0] + rb + 70; xt = pt[0] - rt - 70
            # basketball arrow: falling v before the floor, rising v after it
            if tau < TF0 + 0.0005: arrow(d, xa, pb[1] - 60, pb[1] - 60 + PPV, (232, 150, 96), fade(t, S2 + 0.1, S5))
            elif tau > TF1 - 0.0001: arrow(d, xa, pb[1] + 60, pb[1] + 60 - PPV, GOLD, fade(t, T_SPEED - 0.25, S5))
            vt = state(tau)[3] / V0
            if tau < TC0 + 0.0002:
                at = fade(t, S2 + 0.1, S5) if t < T_FALL - 0.5 else 1.0
                arrow(d, xt, pt[1] - 40, pt[1] - 40 + PPV, TEAL, at)
                if T_FALL - 0.3 < t: pill(d, xt - 150, pt[1] + 10, [("v", TEAL)], fB(46), fade(t, T_FALL - 0.2, S5))
            elif tau > TC1 - 0.0001:
                arrow(d, xt, pt[1] + 30, pt[1] + 30 - PPV * vt, GOLD, fade(t, T_BACK - 0.2, S5)); pill(d, xt - 210, pt[1] - 80, [("2.65 v" if tau > TC1 + 0.0004 else f"{vt:.2f} v", GOLD)], fB(46), fade(t, T_BACK - 0.2, S5))
            if T_SPEED - 0.2 < t < T_BACK - 0.1 and tau > TF1 - 0.0001: pill(d, xa + 52, pb[1] - 30, [("v", GOLD)], fB(46), fade(t, T_SPEED - 0.2, T_BACK))
            if T_2V - 0.2 < t < T_BACK + 0.4:
                g = fade(t, T_2V - 0.2, T_BACK + 0.4); my = (pb[1] - rb + pt[1] + rt) / 2
                pill(d, pb[0] + rb + 140, my - 30, [("closing ", WH), ("2v", GOLD)], fB(42), g)
    elif k == 3:
        pt = pc(t, "t"); a = fade(t, S5, S6); panel(d, (60, 312, 900, 470), a)
        ctext(d, 322, [("height grows with ", WH), ("speed²", GOLD)], fB(50), a)
        if t < T_265 - 0.1: ctext(d, 398, [("speed ×2.65 → height ×", WH), ("?", GOLD)], fB(46), a)
        else: ctext(d, 398, [("2.65² ≈ ", WH), ("7.0", GOLD)], fB(52), fade(t, T_265 - 0.1, S6))
        if pt: ring(d, pt, pr(t, "t") + 16, GOLD, a, 6)
        if pt and t > T_ONE - 0.1: pill(d, 480, 1196, [("1 m down → ", WH), ("7 m up", GOLD)], fB(48), fade(t, T_ONE - 0.1, S6), center=True)
    elif k == 4:
        pb = pc(t, "b"); a = fade(t, S6, S7); panel(d, (60, 312, 900, 470), a)
        ctext(d, 322, [("basketball: ", WH), ("0.65 v", GOLD), (" → ", WH), ("0.42 m", GOLD)], fB(48), a)
        ctext(d, 398, [("energy now: tennis ", WH), ("62 %", TEAL), (" · basket ", WH), ("38 %", GOLD)], fB(40), fade(t, T_ENERGY - 0.2, S7))
        zap = RB + 0.41
        hline(d, t, zap - RB, GOLD, fade(t, T_BARELY - 0.3, S7), x0=-0.34, x1=0.20, txt=[("0.42 m", GOLD)], f=fB(38), yy=0.0)
    elif k == 5:
        a = fade(t, S7, S8); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("1 m", WH), (" drop → ", WH), ("7.0 m", TEAL), (" up", WH)], fB(52), a)
        zc = ZT_C - RT                         # tennis-ball bottom when it leaves the basketball
        hline(d, t, zc + 1.0, (52, 73, 94), a, x0=-0.55, x1=0.25, txt=[("1 m drop", WH)], f=fB(34), ty=-48)
        hline(d, t, zc + (Z_APEX - ZT_C), TEAL, fade(t, S7 + 0.3, S8), x0=-0.55, x1=0.25, txt=[("perfect: ", WH), ("7.0 m", TEAL)], f=fB(38))
        hline(d, t, zc + 3.28, GOLD, fade(t, T_THREE - 0.2, S8), x0=-0.55, x1=0.25, txt=[("real: ", WH), ("≈ 3.3 m", GOLD)], f=fB(38))
        hline(d, t, zc, GR, a * 0.8, x0=-0.55, x1=0.25)
        pt = pc(t, "t")
        if pt: ring(d, pt, 22, GOLD, a, 5)
        if t > T_TRIPLE - 0.2: pill(d, 480, 900, [("real balls: still ", WH), ("> 3×", GOLD), (" the drop", WH)], fB(44), fade(t, T_TRIPLE - 0.2, S8), center=True)
    if k == 6:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 312, 890, 820), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 334, [("Your turn:", GR)], fB(38), fade(t, T_TURN - 0.1, DUR + 1, 0.3))
        ctext(d, 394, [("add a ", WH), ("3rd, lighter", GOLD), (" ball", WH)], fB(52), fade(t, T_THIRD - 0.25, DUR + 1, 0.3))
        ctext(d, 466, [("how high could it go?", WH)], fB(50), fade(t, T_HOW - 0.1, DUR + 1, 0.3))
        ctext(d, 600, [("Thank you for watching!", WH)], fB(44), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 704, 28 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 752, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
        pp = pc(t, "p")
        if pp: pill(d, pp[0] + 60, pp[1] - 40, [("table-tennis ball ", WH), ("2.7 g", GOLD)], fB(32), fade(t, T_THIRD - 0.2, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        ny = 1262 if k == 5 else 1452
        d.rounded_rectangle([480 - tw / 2 - 18, ny, 480 + tw / 2 + 18, ny + 38], radius=18, fill=INK + (180,)); ctext(d, ny + 4, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1404 if k == 0 else 1340
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


# ---------------- audio
def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def bonk(sr, slow=1.0, big=True, rng=None):
    """rubber ball impact: pressurised-shell ring + body thump + short slap; slow motion lowers the pitch and stretches it"""
    dur = 0.45 * slow ** 0.5; t = np.arange(int(dur * sr)) / sr
    if big: f0, fr, dk = 150 / slow ** 0.5, 520 / slow ** 0.5, 18 / slow ** 0.5
    else: f0, fr, dk = 420 / slow ** 0.5, 1250 / slow ** 0.5, 38 / slow ** 0.5
    s = np.sin(2 * np.pi * f0 * t * (1 - 0.25 * t)) * np.exp(-t * dk) + 0.35 * np.sin(2 * np.pi * fr * t) * np.exp(-t * dk * 2.2)
    nz = band(rng.normal(0, 1, len(t)), sr, 300, 5000 / slow ** 0.3) * np.exp(-t * 90 / slow ** 0.5) * 0.45
    s = s + nz; return s / np.max(np.abs(s))


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(15); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    buf = np.zeros(n)
    def put(t0, x, g):
        i = int(t0 * sr)
        if 0 <= i < n: m_ = min(len(x), n - i); buf[i:i + m_] += x[:m_] * g
    for c in HARD: put(c - 0.10, sfx.whoosh(0.3), 0.025)
    # shot 1: solo tennis ball bounces (contact every period, real time)
    T = 2 * math.sqrt(2 * H0 / G)
    for j in range(1, 12):
        c = S1 + T / 2 + (j - 1) * T
        if c < S2: put(c, bonk(sr, 1.0, False, rng), 0.55)
    # shot 2: super slow motion - basketball on the floor, then the ball-ball contact (pitched down)
    def first_s(f, a, b, target):
        xs = np.arange(a, b, 1 / 600)
        for x in xs:
            if f(x) >= target: return x
        return None
    s_f = first_s(lambda x: float(WARP_SUPER(x)), S2, S5, TF0); s_c = first_s(lambda x: float(WARP_SUPER(x)), S2, S5, TC0)
    if s_f: put(s_f, bonk(sr, 6.0, True, rng), 0.9)
    if s_c: put(s_c, bonk(sr, 4.0, False, rng), 0.6)
    put(T_BACK - 0.05, sfx.whoosh(0.9), 0.06)
    # shot 3: air rush while the tennis ball climbs, following its speed
    ws = band(rng.normal(0, 1, n), sr, 250, 3000); ws /= np.max(np.abs(ws))
    def spd(x):
        if not (S5 <= x < S6): return 0.0
        return min(1.0, abs(balls(x + 0.02)["tb"][2] - balls(x)["tb"][2]) / 0.02 / 2.6)
    ts = tt[::480]; e = np.interp(tt, ts, np.array([spd(x) for x in ts])); buf += ws * e * 0.10
    # shot 4: basketball lands again (slowed ~x5)
    s_l = first_s(lambda x: 1.0 if (WARP_BB(x) > TC1 + 0.1 and state(WARP_BB(x))[0] <= RB) else 0.0, S6, S7, 1.0)
    if s_l: put(s_l, bonk(sr, 2.2, True, rng), 0.55)
    # shot 5: wide replay (x3): stack hits the floor, basketball lands again
    s_w = first_s(lambda x: float(WARP_WIDE(x)), S7, S8, TF0)
    if s_w: put(s_w, bonk(sr, 1.8, True, rng), 0.45); put(s_w + 0.01, bonk(sr, 1.6, False, rng), 0.3)
    s_w2 = first_s(lambda x: 1.0 if (float(WARP_WIDE(x)) > TC1 + 0.1 and state(float(WARP_WIDE(x)))[0] <= RB) else 0.0, S7, S8, 1.0)
    if s_w2: put(s_w2, bonk(sr, 1.6, True, rng), 0.25)
    # quiet room tone everywhere (no music)
    buf += band(rng.normal(0, 1, n), sr, 80, 900) * 0.004
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    print("sfx events: floor", s_f, "contact", s_c, "land", s_l, "wide", s_w, s_w2)
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    assert im.size == (W_, H_), im.size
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
        os.makedirs(f"{D}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else "st"
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D}/{sd}/s_{float(s):05.2f}.png"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
