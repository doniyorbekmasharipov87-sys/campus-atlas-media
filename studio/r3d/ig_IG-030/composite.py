"""Composite IG-030 'The pool looks shallow — how deep is it really?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): hook panel, A/B/C choice, 25 cm stripe bracket + SQUASHED
stamp, cutaway ray diagram (real path bending at the surface, back-traced straight line, 'brain sees it here' image point),
straight-down formula, 2.0 m vs 1.5 m depth bars with the dashed 'looks' floor, 60-degree slant ray with the ~1.0 m 'looks' floor,
answer, depth-sign call-out, fish follow-up, thank-you; karaoke captions.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (pool water lapping bed that follows the ripples, soft cut whooshes,
a light tick per option, a soft knock when the ray hits the surface), NO music, loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D_ = os.environ.get("TC", "/home/claude/ic30"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
WJ = [json.load(open(f"{VD}/v{i}/w.json"))["words"] for i in range(len(VOICE))]
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        parts = w["text"].split(" "); n = len(parts); L = w["end"] - w["start"]
        if cur and w["start"] + v0 - cur[-1]["end"] > 0.22: CHUNKS.append(cur); cur = []
        for k, ptxt in enumerate(parts):
            cur.append(dict(text=ptxt, start=v0 + w["start"] + L * k / n, end=v0 + w["start"] + L * (k + 1) / n))
            if len(cur) >= 4 or ptxt[-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
wt = wtime
T_HOW = wt(0, "How")
T_A, T_B, T_C = wt(1, "A"), wt(1, "B"), wt(1, "C")
T_EACH, T_UNDER, T_SQ = wt(2, "Each"), wt(2, "under"), wt(2, "squashed")
T_BENDS, T_BRAIN, T_SEEMS = wt(3, "bends"), wt(3, "brain"), wt(3, "seems")
T_DIV, T_2M, T_15 = wt(4, "divided"), wt(4, "2"), wt(4, "1.5")
T_WORSE, T_60, T_1M = wt(5, "worse"), wt(5, "60"), wt(5, "1")
T_SOB, T_CHECK, T_TURN, T_FISH = wt(6, "So"), wt(6, "Check"), wt(6, "Your"), wt(6, "fish")
T_THANK, T_LIKE = wt(7, "Thank"), wt(7, "Like")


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
    x = max(70, min(x, 900 - tw))
    d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + f.size + 16], radius=18, fill=INK + (int(220 * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def arrow(d, p0, p1, col, a, w=12):
    if a <= 0.004 or p0 is None or p1 is None: return
    x0, y0 = p0; x1, y1 = p1; ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); hl = min(40, L * 0.45)
    bx, by = x1 - hl * math.cos(ang), y1 - hl * math.sin(ang)
    for c, ww in ((INK, w + 8), (col, w)): d.line([(x0, y0), (bx, by)], fill=c + (int(255 * a),), width=ww)
    tri = [(x1, y1), (bx + hl * 0.6 * math.sin(ang), by - hl * 0.6 * math.cos(ang)), (bx - hl * 0.6 * math.sin(ang), by + hl * 0.6 * math.cos(ang))]
    d.polygon(tri, fill=col + (int(255 * a),), outline=INK + (int(255 * a),))


def seg(d, p0, p1, col, a, w=8, dash=0, prog=1.0):
    """line p0->p1 drawn up to fraction prog; dashed when dash > 0; dark outline"""
    if a <= 0.004 or p0 is None or p1 is None or prog <= 0: return
    p1 = (lerp(p0[0], p1[0], prog), lerp(p0[1], p1[1], prog)); L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    pieces = [(0, 1)] if not dash else [(k / max(1, int(L / dash)), min(1, (k + 1) / max(1, int(L / dash)))) for k in range(0, max(1, int(L / dash)), 2)]
    for c, ww in ((INK, w + 6), (col, w)):
        for u0, u1 in pieces:
            d.line([(lerp(p0[0], p1[0], u0), lerp(p0[1], p1[1], u0)), (lerp(p0[0], p1[0], u1), lerp(p0[1], p1[1], u1))], fill=c + (int(255 * a),), width=ww)


def dot(d, p, r, col, a):
    if p is None or a <= 0.004: return
    d.ellipse([p[0] - r - 4, p[1] - r - 4, p[0] + r + 4, p[1] + r + 4], fill=INK + (int(255 * a),)); d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col + (int(255 * a),))


def eye(d, p, a, s=34):
    if p is None or a <= 0.004: return
    x, y = p; A = int(255 * a)
    d.ellipse([x - s - 4, y - s * 0.55 - 4, x + s + 4, y + s * 0.55 + 4], fill=INK + (A,)); d.ellipse([x - s, y - s * 0.55, x + s, y + s * 0.55], fill=WH + (A,))
    d.ellipse([x - s * 0.42, y - s * 0.42, x + s * 0.42, y + s * 0.42], fill=TEAL + (A,)); d.ellipse([x - s * 0.2, y - s * 0.2, x + s * 0.2, y + s * 0.2], fill=INK + (A,))


def stamp(d, txt, col, t, t0, t1, y=1180):
    a = fade(t, t0, t1, 0.12)
    if a <= 0: return
    s = 1.0 + 0.25 * (1 - smooth((t - t0) / 0.2)); f = fB(int(70 * s)); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([480 - tw / 2 - 28, y - 12, 480 + tw / 2 + 28, y + f.size + 22], radius=24, fill=INK + (int(225 * a),), outline=col + (int(255 * a),), width=5)
    d.text((480 - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))


def P(t, x, z, y=PY): return project(t, (x, y, z))


def vbar(d, t, x, z0, z1, col, txt, a, side=1, dashed=False):
    """vertical depth bar in the pole plane from z0 to z1 with end ticks + value pill"""
    p0, p1 = P(t, x, z0), P(t, x, z1)
    if a <= 0.004 or p0 is None or p1 is None: return
    seg(d, p0, p1, col, a, 8, 16 if dashed else 0)
    for p in (p0, p1): seg(d, (p[0] - 22, p[1]), (p[0] + 22, p[1]), col, a, 6)
    pill(d, p0[0] + (30 if side > 0 else -30 - d.textlength(txt, font=fB(44))), (p0[1] + p1[1]) / 2 - 30, [(txt, col)], fB(44), a)


def label(t):
    k = shot(t)
    if k in (0, 1, 2, 4, 6): return "REAL RENDER · ray-traced water, n = 1.333"
    if k in (3, 5, 7): return "CUTAWAY · side view = true depth"
    return ""


NOTES = [(T2, T3, "the pole is straight: only the light coming out of the water bends"),
         (T3, T4, "refraction at the surface: n(water) = 1.333"),
         (T4, T5, "near-vertical view: apparent depth = real depth ÷ n"),
         (T5, T6, "60° view: meridional-ray model, h' = h·cos60° / (n·cos40.5°) = 0.99 m")]


def ray_fig(d, t, ta, xf, a, prog, show_img, s_eye=1.0, y=PY):
    (fx, fz), (sx, sz), (ex, ez), (ix, iz), hp = ray_oblique(ta, xf)
    F, S, E = P(t, fx, fz), P(t, sx, sz), P(t, sx + ex * s_eye, sz + ez * s_eye)
    u1 = min(1.0, prog * 2); u2 = max(0.0, min(1.0, prog * 2 - 1))
    seg(d, F, S, GOLD, a, 9, 0, u1)
    if u1 >= 1: seg(d, S, E, GOLD, a, 9, 0, u2)
    if u2 > 0.98: eye(d, E, a)
    if S and u1 >= 1:
        dn, up = P(t, sx, -0.55), P(t, sx, 0.45); seg(d, up, dn, WH, 0.55 * a, 3, 12)       # the normal (vertical) at the surface point
    if show_img > 0:
        I = P(t, ix, iz); seg(d, S, I, TEAL, show_img * a, 7, 16); dot(d, I, 12, TEAL, show_img * a); dot(d, F, 10, GOLD, a)
        return F, S, E, I
    dot(d, F, 10, GOLD, a); return F, S, E, None


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    lab = label(t)
    if lab and t > T1 - 0.05 and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if k == 0:                                          # hook
        a = 1.0 if t < T1 - 0.2 else fade(t, 0, T1)
        panel(d, (60, 1000, 900, 1166), a)          # below the pole (the pole top stays visible)
        ctext(d, 1010, [("Looks ", WH), ("1.5 m", TEAL), (" deep…", WH)], fB(62), a)
        ctext(d, 1092, [("How deep is it ", WH), ("REALLY", GOLD), ("?", WH)], fB(52), fade(t, min(T_HOW - 0.15, 0.9), T1))
    elif k == 1:                                        # options
        a = fade(t, T1, T2); panel(d, (60, 960, 900, 1196), a)
        ctext(d, 970, [("A", GOLD), (" · 1.5 m", WH)], fB(58), fade(t, T_A - 0.1, T2))
        ctext(d, 1046, [("B", TEAL), (" · 2.0 m", WH)], fB(58), fade(t, T_B - 0.1, T2))
        ctext(d, 1122, [("C", RED), (" · 1.2 m", WH)], fB(58), fade(t, T_C - 0.1, T2))
    elif k == 2:                                        # the pole
        a = fade(t, T2, T3); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("each stripe = ", WH), ("25 cm", GOLD)], fB(52), a)
        p0, p1 = project(t, (PX + 0.045, PY, 0.25)), project(t, (PX + 0.045, PY, 0.50))
        ab = fade(t, T_EACH - 0.1, T3)
        if p0 and p1 and ab > 0:
            seg(d, (p0[0] + 40, p0[1]), (p1[0] + 40, p1[1]), GOLD, ab, 7)
            for p in (p0, p1): seg(d, (p[0] + 22, p[1]), (p[0] + 58, p[1]), GOLD, ab, 6)
            pill(d, p0[0] + 74, (p0[1] + p1[1]) / 2 - 26, [("25 cm", GOLD)], fB(40), ab)
        q = project(t, (PX, PY, -0.30)); aq = fade(t, T_UNDER - 0.1, T3)
        if q and aq > 0: arrow(d, (q[0] + 230, q[1] - 70), (q[0] + 40, q[1]), TEAL, aq, 11); pill(d, q[0] + 150, q[1] - 140, [("under water", TEAL)], fB(38), aq)
        stamp(d, "SQUASHED!", TEAL, t, T_SQ - 0.05, T3 + 0.1, y=1190)
    elif k == 3:                                        # why: ray diagram (30 deg)
        a = fade(t, T3, T4); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("light ", WH), ("bends", GOLD), (" at the surface", WH)] if t < T_BRAIN - 0.1 else [("your brain draws a ", WH), ("straight line", TEAL)], fB(46), a)
        prog = smooth((t - (T3 + 0.3)) / 1.6); im = fade(t, T_BRAIN + 0.2, T4 + 1)
        F, S, E, I = ray_fig(d, t, 45, -1.9, a, prog, im, 0.7)
        if I and im > 0: pill(d, I[0] + 34, I[1] - 84, [("looks here", TEAL)], fB(40), im)
        if F: pill(d, F[0] - 160, F[1] - 130, [("real floor", GOLD)], fB(40), a * (1 - fade(t, T_SEEMS - 0.05, T4 + 1, 0.12)))
        stamp(d, "FLOOR SEEMS HIGHER", TEAL, t, T_SEEMS - 0.05, T4, y=1160)
    elif k == 4:                                        # straight down
        a = fade(t, T4, T4B); panel(d, (60, 312, 900, 474), a)
        ctext(d, 322, [("Looking straight down:", WH)], fB(48), a)
        ctext(d, 396, [("real depth ", GOLD), ("÷ 1.33", WH)], fB(56), fade(t, T_DIV - 0.1, T4B))
    elif k == 5:                                        # 2.0 m -> 1.5 m bars
        a = fade(t, T4B, T5); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("2.0 m", GOLD), (" ÷ 1.33 = ", WH), ("1.5 m", TEAL)], fB(54), a)
        vbar(d, t, PX - 0.55, 0.0, -DEPTH, GOLD, "real 2.0 m", fade(t, T4B, T5), side=-1)
        ag = fade(t, T_15 - 0.15, T5)
        g0, g1 = P(t, -2.4, -DEPTH / N_W), P(t, 0.3, -DEPTH / N_W); seg(d, g0, g1, TEAL, ag, 6, 18)
        vbar(d, t, PX + 0.35, 0.0, -DEPTH / N_W, TEAL, "looks 1.5 m", ag, side=1, dashed=True)
    elif k == 6:                                        # slant, real render
        a = fade(t, T5, T5B); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("At a slant: ", WH), ("even shallower", RED)], fB(48), fade(t, T5, T5B))
        q = project(t, (PX, PY, -0.05)); aq = fade(t, T_WORSE - 0.1, T5B)
        if q and aq > 0: arrow(d, (q[0] + 220, q[1] - 140), (q[0] + 40, q[1] - 30), RED, aq, 11); pill(d, q[0] + 120, q[1] - 210, [("pole looks bent", RED)], fB(38), aq)
    elif k == 7:                                        # 60 deg ray, looks ~1.0 m
        a = fade(t, T5B, T6); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("60°", GOLD), (" view: looks ", WH), ("≈ 1.0 m", RED)], fB(52), a)
        prog = smooth((t - (T5B + 0.15)) / 1.1); im = fade(t, T_1M - 0.6, T6 + 1)
        F, S, E, I = ray_fig(d, t, 60, -1.95, a, prog, im, 0.6)
        if S and prog > 0.6:
            ae = fade(t, T5B + 0.8, T6); c = (S[0], S[1]); r = 90
            d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], start=-90, end=-30, fill=GOLD + (int(255 * ae),), width=6)
            pill(d, c[0] - 60, c[1] - r - 70, [("60°", GOLD)], fB(36), ae)
        hp = ray_oblique(60, -1.95)[4]
        g0, g1 = P(t, -2.15, -hp), P(t, -0.9, -hp); seg(d, g0, g1, RED, im, 6, 18)
        vbar(d, t, -1.25, 0.0, -hp, RED, "looks ≈ 1.0 m", im, side=1, dashed=True)
        vbar(d, t, 0.05, 0.0, -DEPTH, GOLD, "real 2.0 m", a, side=1)
    elif t < CTA:                                       # answer at the depth sign
        a = fade(t, T6, CTA + 0.2); panel(d, (60, 312, 900, 478), a)
        ctext(d, 322, [("B", TEAL), (" · 2.0 m deep", WH)], fB(64), a)
        ctext(d, 404, [("check the ", WH), ("depth sign", GOLD), ("!", WH)], fB(48), fade(t, T_CHECK - 0.1, CTA + 0.2))
        q = project(t, (-2.45, -2.17, 0.16)); aq = fade(t, T_CHECK - 0.1, CTA + 0.2)
        if q and aq > 0: arrow(d, (q[0] - 10, q[1] - 300), (q[0], q[1] - 90), GOLD, aq, 12)
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 312, 890, 800), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 334, [("Your turn:", GR)], fB(40), a)
        ctext(d, 392, [("does a ", WH), ("fish", TEAL), (" see you", WH)], fB(52), fade(t, T_FISH - 0.3, DUR + 1, 0.3))
        ctext(d, 456, [("closer", GOLD), (" or ", WH), ("farther", GOLD), ("?", WH)], fB(52), fade(t, T_FISH + 0.2, DUR + 1, 0.3))
        ctext(d, 552, [("Thank you for watching!", WH)], fB(46), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 664, 28 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 716, [("Like & follow for more puzzles", GR)], fB(32), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1452, 480 + tw / 2 + 18, 1490], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1330
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(30); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.10, "whoosh", {"dur": 0.3}, 0.025) for c in SHOTS[1:9]]
    ev += [(x, "gear_tick", {"size": 0.3}, 0.05) for x in (T_A, T_B, T_C)]                                       # options tick in
    ev += [(T3 + 0.3 + 0.8, "glass_ping", {"size": 0.15}, 0.025), (T5B + 0.15 + 0.55, "glass_ping", {"size": 0.15}, 0.025)]   # ray reaches the surface
    sfx.track(DUR, ev, f"{D_}/sfx_ev.wav")
    _, base = wavfile.read(f"{D_}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.6
    # pool water bed: soft lapping against the tiles, amplitude follows the surface ripple at the near wall; quieter in the cutaways
    lap = band(rng.normal(0, 1, n), sr, 180, 1600); lap /= np.max(np.abs(lap))
    env = np.array([abs(ripple(-2.0, -2.0, x)) for x in tt[::480]]); env = np.interp(tt, tt[::480], env); env = 0.35 + 0.65 * env / env.max()
    cutg = np.array([0.45 if cut_mode(x) else 1.0 for x in tt[::480]]); cutg = np.interp(tt, tt[::480], cutg)
    buf += lap * env * cutg * 0.045
    drip = sfx.water(DUR); buf[:len(drip)] += drip[:n] * 0.012 * cutg[:len(drip)]
    room = band(rng.normal(0, 1, n), sr, 60, 700); room /= np.max(np.abs(room)); buf += room * 0.006
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D_}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D_}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D_}/mix.wav"], check=True); print("mix ok")


def frame(i, src=None):
    im = Image.open(src or f"{D_}/fr/f_{i:04d}.png").convert("RGBA")
    assert im.size == (W_, H_), im.size
    im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")


def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D_}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D_}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else "st"
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D_}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D_}/{sd}/s_{float(s):05.2f}.png"
            im = Image.open(p).convert("RGBA")
            if im.size != (W_, H_): im = im.resize((W_, H_))
            im.alpha_composite(overlay(i / FPS)); im.convert("RGB").save(f"{D_}/ov/o_{float(s):05.2f}.jpg", quality=88)
