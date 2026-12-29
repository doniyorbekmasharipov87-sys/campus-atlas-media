"""Composite IG-017 'Wobbly shelf: why does one diagonal make it rigid?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): hook panel, A/B tags, push arrows, STILL SWAYS / HOLDS stamps,
parallel marks on the shelves, hinge ring on the screw, rectangle -> parallelogram outline with unchanged side lengths, two triangles,
+4 cm extension vs 2 mm on the strap end, answer, follow-up X question, thank-you; karaoke captions.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (wood creak that follows the sway speed, push thuds, strap ring when
it takes the load, soft pops for the previews, cut whooshes), NO music, loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D_ = os.environ.get("TC", "/home/claude/ic17"); W_, H_ = 1080, 1920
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
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)


def wt(sec, word, nth=0):
    k = 0
    for w in WJ[sec]:
        if w["text"].lower().strip('.,!?:;').startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    raise KeyError(word)


T_ONE, T_WHICH = wt(0, "ONE"), wt(0, "which")
T_A, T_B = wt(1, "A"), wt(1, "B")
T_SWAYS, T_PAR = wt(2, "still"), wt(2, "parallel")
T_HINGE, T_FOLDS, T_NOSIDE = wt(3, "hinges"), wt(3, "folds"), wt(3, "no")
T_HOLDS, T_TRI, T_CANT = wt(4, "holds"), wt(4, "two"), wt(4, "can't")
T_TEN, T_FOUR, T_STEEL, T_TWO = wt(5, "ten"), wt(5, "four"), wt(5, "Steel"), wt(5, "two")
T_WINS, T_TURN, T_X = wt(6, "wins"), wt(6, "Your"), wt(6, "X")
CTA = T_TURN - 0.1
T_THANK, T_LIKE = wt(7, "Thank"), wt(7, "Like")
yF, yB = -D / 2, D / 2
RF, RB = yF - POST / 2 - 0.020, yB + POST / 2 + 0.020      # rail outer faces
YS = RB + 0.0016                                            # strap plane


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


def P(t, x0, h, y): return project(t, frame_pt(x0, h, y, t))


def arrow(d, p0, p1, col, a, w=12):
    if a <= 0.004 or p0 is None or p1 is None: return
    x0, y0 = p0; x1, y1 = p1; ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); hl = min(44, L * 0.45)
    bx, by = x1 - hl * math.cos(ang), y1 - hl * math.sin(ang)
    for c, ww in ((INK, w + 8), (col, w)):
        d.line([(x0, y0), (bx, by)], fill=c + (int(255 * a),), width=ww)
    tri = [(x1, y1), (bx + hl * 0.6 * math.sin(ang), by - hl * 0.6 * math.cos(ang)), (bx - hl * 0.6 * math.sin(ang), by + hl * 0.6 * math.cos(ang))]
    d.polygon(tri, fill=col + (int(255 * a),), outline=INK + (int(255 * a),))


def dashed(d, p0, p1, col, a, w=6, dash=18):
    if a <= 0.004 or p0 is None or p1 is None: return
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = max(1, int(L / dash))
    for k in range(0, n, 2):
        u0, u1 = k / n, min(1, (k + 1) / n)
        d.line([(lerp(p0[0], p1[0], u0), lerp(p0[1], p1[1], u0)), (lerp(p0[0], p1[0], u1), lerp(p0[1], p1[1], u1))], fill=col + (int(255 * a),), width=w)


def push_arrow(d, t, tp, a_end):
    """gold push arrow pointing at the top-left post, from the left"""
    a = fade(t, tp - 0.35, a_end, 0.15)
    if a <= 0: return
    tip = P(t, XL - POST / 2 - 0.01, HTOP - 0.10, RF)
    if tip is None: return
    k = smooth((t - tp + 0.35) / 0.35); tail = (tip[0] - 150 + 40 * (1 - k), tip[1]); tip2 = (tip[0] - 8 - 30 * (1 - k), tip[1])
    arrow(d, tail, tip2, GOLD, a, 14); pill(d, tail[0] - 10, tip[1] + 44, [("PUSH", GOLD)], fB(38), a)


def stamp(d, txt, col, t, t0, t1, y=1196):
    a = fade(t, t0, t1, 0.12)
    if a <= 0: return
    s = 1.0 + 0.25 * (1 - smooth((t - t0) / 0.2)); f = fB(int(70 * s)); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([480 - tw / 2 - 28, y - 12, 480 + tw / 2 + 28, y + f.size + 22], radius=24, fill=INK + (int(225 * a),), outline=col + (int(255 * a),), width=5)
    d.text((480 - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))


def label(t):
    if t < T2: return ""
    if t < T3: return "MODEL · pin joints (loose screws)"
    if t < T3B: return "MACRO · slowed ×4"
    if t < T4: return "FRONT VIEW · model"
    if t < T5: return "MODEL · steel strap on the back"
    if t < T6: return "MACRO · view from behind the shelf"
    return ""


NOTES = [(T2, T3, "model: every joint is one loose screw = a pin · the floor holds the feet"),
         (T3B, T4, "pin to pin: 80 cm wide × 180 cm tall · bar lengths never change"),
         (T4, T5, "30 × 3 mm steel strap, screwed at the bottom-left and top-right joints"),
         (T5, T6, "S235 steel yields at 0.11 % strain (235 / 210 000) → 2.2 mm on a 1.97 m strap")]


def rect_pts(t, y, th=None):
    """four pin joints of the frame outline at depth y: bottom-left, bottom-right, top-right, top-left"""
    if th is None: th = theta(t)
    out = []
    for x0, h in ((XL, H0), (XR, H0), (XR, HTOP), (XL, HTOP)):
        px, pz = post_pt(x0, h, th); out.append(project(t, (px, y, pz)))
    return out


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < T1:                                           # hook
        a = 1.0 if t < T1 - 0.2 else fade(t, 0, T1)
        panel(d, (60, 252, 900, 418), a)
        ctext(d, 262, [("Add ", WH), ("ONE", GOLD), (" bar", WH)], fB(66), a)
        ctext(d, 344, [("Which one stops the ", WH), ("wobble", RED), ("?", WH)], fB(50), a)
        # sway arrows at the top rail (follow the motion)
        p = P(t, 0.0, HTOP - 0.17, RF); v = top_dx(t + 0.02) - top_dx(t)
        if p:
            s = 1 if v >= 0 else -1; aa = min(1.0, abs(v) / 0.0035) * a
            arrow(d, (p[0] - 70 * s, p[1]), (p[0] + 80 * s, p[1]), TEAL, aa, 10)
    elif t < T2:                                         # options
        gb = smooth((t - GB_T + 0.05) / 0.30)
        if gb > 0.001:                                   # tint the gold preview strap (AgX renders the emissive gold pale)
            th = theta(t); x0, z0 = post_pt(XL, H0, th); x1, z1 = post_pt(XR, HTOP, th); L = math.hypot(x1 - x0, z1 - z0)
            ux, uz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = -uz * 0.018, ux * 0.018; yy = yF - 0.085 - 0.009
            xe, ze = x0 + (x1 - x0) * gb, z0 + (z1 - z0) * gb
            q = [project(t, (x0 + nx, yy, z0 + nz)), project(t, (xe + nx, yy, ze + nz)), project(t, (xe - nx, yy, ze - nz)), project(t, (x0 - nx, yy, z0 - nz))]
            if all(q): d.polygon(q, fill=GOLD + (150,))
        a = fade(t, T1, T2); panel(d, (60, 312, 900, 470), a)
        ctext(d, 322, [("A", TEAL), (" · another shelf", WH)], fB(52), fade(t, T_A - 0.1, T2))
        ctext(d, 396, [("B", GOLD), (" · one diagonal", WH)], fB(52), fade(t, T_B - 0.1, T2))
        pa = project(t, (XR + 0.05, yF - 0.10, H_A)); pb = project(t, (-0.22, yF - 0.085, 0.42))
        if pa: pill(d, pa[0] + 18, pa[1] - 40, [("A", TEAL)], fB(60), fade(t, T_A - 0.05, T2))
        if pb: pill(d, pb[0] + 34, pb[1] - 30, [("B", GOLD)], fB(60), fade(t, T_B - 0.05, T2))
    elif t < T3:                                         # A: still sways
        a = fade(t, T2, T3); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("A", TEAL), (" · one more shelf", WH)], fB(52), a)
        push_arrow(d, t, TP_A, TP_A + 0.75)
        stamp(d, "STILL SWAYS", RED, t, TP_A + 0.55, T3)
        pa = fade(t, T_PAR - 0.15, T3)
        if pa > 0:
            for h in LEVELS + [H_A]:
                p0, p1 = P(t, XL - 0.04, h, RF), P(t, XR + 0.04, h, RF)
                if p0 and p1: d.line([p0, p1], fill=INK + (int(170 * pa),), width=11); d.line([p0, p1], fill=TEAL + (int(255 * pa),), width=6)
            pp = P(t, XR + 0.05, H_A, RF)
            if pp: pill(d, pp[0] + 30, pp[1] - 26, [("all parallel", TEAL)], fB(38), pa)
    elif t < T3B:                                        # macro hinge
        c = project(t, (post_pt(XL, HTOP, theta(t))[0], RF - 0.003, post_pt(XL, HTOP, theta(t))[1]))
        a = fade(t, T3 + 0.1, T3B)
        if c and a > 0:
            r = 34
            d.ellipse([c[0] - r - 4, c[1] - r - 4, c[0] + r + 4, c[1] + r + 4], outline=INK + (int(170 * a),), width=12)
            d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=TEAL + (int(255 * a),), width=7)
            pill(d, c[0] - 60, c[1] + 120, [("1 screw = a ", WH), ("hinge", TEAL)], fB(48), fade(t, T_HINGE - 0.2, T3B))
    elif t < T4:                                         # rectangle -> parallelogram
        a = fade(t, T3B, T4)
        r0 = rect_pts(t, RF, 0.0); r1 = rect_pts(t, RF)
        if all(r0) and all(r1):
            lean = abs(theta(t)) > 1e-3
            if lean:
                for i in range(4): dashed(d, r0[i], r0[(i + 1) % 4], WH, 0.8 * a, 5)
            d.line(r1 + [r1[0]], fill=INK + (int(170 * a),), width=14); d.line(r1 + [r1[0]], fill=TEAL + (int(255 * a),), width=8)
            for p in r1: d.ellipse([p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13], fill=GOLD + (int(255 * a),), outline=INK + (int(255 * a),), width=3)
            top = ((r1[2][0] + r1[3][0]) / 2, (r1[2][1] + r1[3][1]) / 2); left = ((r1[0][0] + r1[3][0]) / 2, (r1[0][1] + r1[3][1]) / 2)
            pill(d, top[0], top[1] + 34, [("80 cm", GOLD)], fB(40), a, center=True)
            pill(d, left[0] + 26, left[1] - 26, [("180 cm", GOLD)], fB(40), a)
        panel(d, (60, 312, 900, 400), a)
        if t < T_FOLDS - 0.2: ctext(d, 322, [("4 sides · ", WH), ("4 hinges", TEAL)], fB(52), a)
        elif t < T_NOSIDE - 0.1: ctext(d, 322, [("it ", WH), ("folds", RED), (" sideways", WH)], fB(52), a)
        else: ctext(d, 322, [("same sides", GOLD), (", new shape", WH)], fB(52), a)
    elif t < T5:                                         # B: holds, two triangles
        a = fade(t, T4, T5)
        ta = fade(t, T_TRI - 0.1, T5)
        if ta > 0:
            bl, br, tr, tl = [project(t, (x, YS, z)) for x, z in ((XL, H0), (XR, H0), (XR, HTOP), (XL, HTOP))]
            if all((bl, br, tr, tl)):
                k2 = fade(t, T_TRI + 0.35, T5)
                d.polygon([bl, br, tr], fill=GOLD + (int(62 * ta),)); d.line([bl, br, tr, bl], fill=GOLD + (int(255 * ta),), width=7)
                d.polygon([bl, tl, tr], fill=TEAL + (int(55 * k2),)); d.line([bl, tl, tr, bl], fill=TEAL + (int(255 * k2),), width=7)
                pill(d, 480, 1196, [("3 fixed sides → ", WH), ("1 shape", GOLD)], fB(46), fade(t, T_CANT - 0.15, T5), center=True)
        panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("B", GOLD), (" · one diagonal", WH)], fB(52), a)
        push_arrow(d, t, TP_B, TP_B + 0.9)
        stamp(d, "HOLDS", TEAL, t, TP_B + 0.35, T_TRI - 0.25)
    elif t < T6:                                         # +4 cm vs 2 mm
        a = fade(t, T5, T6); panel(d, (60, 312, 900, 470 if t >= T_STEEL - 0.1 else 400), a)
        ctext(d, 322, [("sway 10 cm → strap ", WH)] + ([("+4 cm", GOLD)] if t >= T_FOUR - 0.2 else [("?", GOLD)]), fB(50), a)
        ctext(d, 396, [("steel gives ", WH), ("≈ 2 mm", RED)], fB(50), fade(t, T_STEEL - 0.1, T6))
        ux, uz = W / math.hypot(W, H), H / math.hypot(W, H)
        e0 = project(t, (XR, YS + 0.002, HTOP)); k = smooth((t - T_FOUR + 0.2) / 0.6)
        e1 = project(t, (XR + 0.040 * k * ux, YS + 0.002, HTOP + 0.040 * k * uz))
        ea = fade(t, T_FOUR - 0.2, T6)
        if e0 and e1 and ea > 0:
            d.line([e0, e1], fill=INK + (int(180 * ea),), width=16); d.line([e0, e1], fill=GOLD + (int(255 * ea),), width=9)
            if k > 0.95: pill(d, e1[0] + 30, e1[1] - 20, [("+40 mm", GOLD)], fB(40), ea)
        sa = fade(t, T_TWO - 0.15, T6)
        if e0 and sa > 0:
            e2 = project(t, (XR + 0.0022 * ux, YS + 0.002, HTOP + 0.0022 * uz))
            d.ellipse([e0[0] - 16, e0[1] - 16, e0[0] + 16, e0[1] + 16], outline=RED + (int(255 * sa),), width=6)
            pill(d, e0[0] - 300, e0[1] + 60, [("steel: 2.2 mm", RED)], fB(40), sa)
            pill(d, 480, 1196, [("needed ", WH), ("18×", GOLD), (" more than steel can stretch", WH)], fB(38), fade(t, T_TWO + 0.6, T6), center=True)
    elif t < CTA:                                        # answer
        a = fade(t, T6, CTA + 0.2); panel(d, (60, 252, 900, 418), a)
        ctext(d, 262, [("B", GOLD), (" wins", WH)], fB(66), a)
        ctext(d, 344, [("1 diagonal = 2 triangles = ", WH), ("rigid", TEAL)], fB(44), a)
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        bl, br, tr, tl = [project(t, (x, YS, z)) for x, z in ((XL, H0), (XR, H0), (XR, HTOP), (XL, HTOP))]
        xa = fade(t, T_X - 0.6, DUR + 1, 0.3) * 0.9
        if all((bl, br, tr, tl)) and xa > 0: dashed(d, tl, br, TEAL, xa, 7); dashed(d, bl, tr, TEAL, xa, 7)
        d.rounded_rectangle((70, 312, 890, 800), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 334, [("Your turn:", GR)], fB(40), a)
        ctext(d, 392, [("why do shelves use", WH)], fB(50), fade(t, T_TURN + 0.5, DUR + 1, 0.3))
        ctext(d, 456, [("TWO thin wires", GOLD), (" in an ", WH), ("X", TEAL), ("?", WH)], fB(52), fade(t, T_X - 0.9, DUR + 1, 0.3))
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
    rng = np.random.default_rng(17); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.10, "whoosh", {"dur": 0.3}, 0.03) for c in HARD]
    ev += [(GA_T, "glass_ping", {"size": 0.5}, 0.05), (GB_T, "glass_ping", {"size": 0.42}, 0.05)]
    ev += [(TP_A, "thud", {"mass": 0.6}, 0.30), (TP_B, "thud", {"mass": 0.8}, 0.42), (TP_B + 0.01, "metal_hit", {"size": 1.4, "hardness": 0.3}, 0.10)]
    ev += [(T3 + 0.05, "gear_tick", {"size": 0.3}, 0.06)]
    sfx.track(DUR, ev, f"{D_}/sfx_ev.wav")
    _, base = wavfile.read(f"{D_}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.6
    # wood creak: stick-slip pulses whose rate and level follow the sway speed (only while the frame is free to move)
    ts = tt[::240]; spd = np.array([abs(top_dx(x + 0.01) - top_dx(x)) / 0.01 for x in ts]); spd = np.interp(tt, ts, spd)
    lvl = np.clip(spd / 0.35, 0, 1) ** 0.8
    rate = 18 + 60 * lvl; ph = np.cumsum(rate) / sr; puls = (np.sin(2 * np.pi * ph) ** 16)
    cr = band(rng.normal(0, 1, n), sr, 250, 1600); cr /= np.max(np.abs(cr))
    body = band(rng.normal(0, 1, n), sr, 90, 300); body /= np.max(np.abs(body))
    buf += (cr * puls * 0.55 + body * 0.25) * lvl * 0.42
    room = band(rng.normal(0, 1, n), sr, 60, 900); room /= np.max(np.abs(room)); buf += room * 0.006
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
            if im.size != (W_, H_): im = im.resize((W_, H_))     # preview only (low-res test stills); final frames assert native size
            im.alpha_composite(overlay(i / FPS)); im.convert("RGB").save(f"{D_}/ov/o_{float(s):05.2f}.jpg", quality=88)
