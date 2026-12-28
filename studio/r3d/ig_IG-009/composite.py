"""Composite IG-009 'What really holds a suction cup on glass?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps, overlays
(hook + A/B, PRESS arrow, GLASS/RUBBER/air tags, seal ring, inside/outside pressure, push arrows, area + force numbers, live jar gauge,
answer, Moon question, thank-you, karaoke captions), audio = Edge voice + motion-synced SFX (rubber squeeze, air hiss under the lip,
seal 'thup', rubber spring-back, pump motor, release pop, weight landing on foam), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic9"); W_, H_ = 1080, 1920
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


T_WHAT, T_SUCK, T_PUSH0 = wt(0, "What"), wt(0, "suck"), wt(0, "push")
T_PRESS, T_SQZ = wt(1, "Press"), wt(1, "squeezed")
T_LET, T_SPRINGS, T_NOAIR, T_THINS = wt(2, "Let"), wt(2, "springs"), wt(2, "no"), wt(2, "thins")
T_OUTS, T_PRESSES, T_TEN, T_THAT = wt(3, "Outside"), wt(3, "presses"), wt(3, "ten"), wt(3, "That")
T_SIX, T_PERF, T_286, T_29, T_REAL = wt(4, "six"), wt(4, "perfect"), wt(4, "286"), wt(4, "29"), wt(4, "Real")
T_PUMP_W, T_NOTH, T_DROPS = wt(5, "pump"), wt(5, "Nothing"), wt(5, "drops")
T_NS, T_AIRP, T_MOON, T_TELL, T_THANK, T_FOLLOW = wt(6, "Nothing"), wt(6, "Air"), wt(6, "Would"), wt(6, "Tell"), wt(6, "Thank"), wt(6, "follow")
B = SB
ZB_J = -(J_DROP + J_RAD) - 1.75 - RING_R - RING_T - 4.0 - W_H - FALL_H - 10.0     # jar base-plate top (scene.py ZB)


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens, _ = cam(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross(np.array(cam_up(t), float), zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * H_
    return (W_ / 2 + f * (d @ xc) / z, H_ / 2 - f * (d @ yc) / z)


def cp(t, d, z, x=0.0):
    """cup-frame point (distance d from the glass, height z) of the window/section set -> pixels"""
    return project(t, (x, -d, z))


def jp_(t, x, d, z):
    """jar-set point (cup frame of the jar assembly, before falling) -> pixels"""
    return project(t, (JX + x, -d, JZ + z))


def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(210 * a),)) if out else None, width=3)


def line(d, y, parts, f, a, cx=480):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([cx - tw / 2 - 22, y - 8, cx + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(210 * a),)); ctext(d, y, parts, f, a, cx)


def tag(d, q, parts, col, dx, dy, a, size=36, dot=True, ylo=600, yhi=1330):
    """pill label offset from the projected point q (pixels) + leader line and dot; kept inside the safe zone"""
    if a <= 0.004 or q is None: return
    x, y = q; f = fB(size); tw = sum(d.textlength(s, font=f) for s, _ in parts); al = int(245 * a)
    bx = max(60, min(900 - tw, x + dx - tw / 2)); by = max(ylo, min(yhi, y + dy))
    if dot:
        ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (size + 14 if by < y else -6)), fill=INK + (al,), width=4)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + size + 14), 14, fill=INK + (int(220 * a),), outline=col + (al,), width=3)
    for s, c in parts: d.text((bx, by), s, font=f, fill=c + (al,)); bx += d.textlength(s, font=f)


def ring(d, q, r, col, a, w=5):
    if q is None or a <= 0.004: return
    d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), outline=col + (int(240 * a),), width=w)


def arrow(d, p0, p1, col, a, w=9, head=26):
    """arrow from p0 to p1 (pixels) with a dark outline for contrast"""
    if p0 is None or p1 is None or a <= 0.004: return
    x0, y0 = p0; x1, y1 = p1; L = math.hypot(x1 - x0, y1 - y0)
    if L < 1: return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L; bx, by = x1 - ux * head, y1 - uy * head
    tri = [(x1, y1), (bx - uy * head * 0.55, by + ux * head * 0.55), (bx + uy * head * 0.55, by - ux * head * 0.55)]
    al = int(250 * a)
    d.line((x0, y0, bx, by), fill=INK + (al,), width=w + 6); d.polygon(tri, fill=INK + (al,))
    d.line((x0, y0, bx, by), fill=col + (al,), width=w)
    tri2 = [(x1 - ux * 4, y1 - uy * 4), (bx - uy * head * 0.4 + ux * 2, by + ux * head * 0.4 + uy * 2), (bx + uy * head * 0.4 + ux * 2, by - ux * head * 0.4 + uy * 2)]
    d.polygon(tri2, fill=col + (al,))


def dashed_ellipse(d, pts, col, a, w=5, on=7):
    if a <= 0.004 or any(p is None for p in pts): return
    n = len(pts)
    for i in range(0, n, 2 * on // 2 if on > 1 else 2):
        seg_ = pts[i:i + on // 2 + 1]
        if len(seg_) > 1: d.line(seg_, fill=col + (int(240 * a),), width=w)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


NOTES = [         (B[1], B[2], "cutaway · dots = air molecules (not to scale)"),
         (B[2], B[3], "cutaway · outside air at sea level ≈ 101 kPa"),
         (B[3], B[4], "ideal maximum · real cups keep some air and leak"),
         (B[4], B[5], "model of the classic vacuum-jar test · inside ≈ 51 kPa")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if k == 0:                                                                     # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1])
        panel(d, (60, 320, 900, 650), a)
        ctext(d, 338, [("NO GLUE. ", GOLD), ("NO MAGNETS.", GOLD)], fB(56), a)
        ctext(d, 420, [("So what holds it?", WH)], fB(52), a if t < 0.02 else fade(t, 0.0, B[1]))
        ctext(d, 1500, [("3D model · 6 cm suction cup on glass · 200 g weight", GR)], fI(24), 0.0)
        line(d, 512, [("A · ", GOLD), ("it ", WH), ("SUCKS", RED), (" onto the glass", WH)], fB(38), 1.0 if t < 0.02 else fade(t, 0.0, B[1]))
        line(d, 580, [("B · ", GOLD), ("the ", WH), ("AIR PUSHES", TEAL), (" it on", WH)], fB(38), 1.0 if t < 0.02 else fade(t, 0.0, B[1]))
        tag(d, cp(t, 4.0, -RO + 2, -14), [("6 cm cup", WH)], GR, -230, 70, fade(t, 1.0, B[1]), 34, ylo=700)
        q = project(t, (0, -pivot()[1], pivot()[2] - 30))
        tag(d, q, [("200 g", GOLD)], GOLD, 230, 0, fade(t, 1.4, B[1]), 36, ylo=700)
    elif k == 1:                                                                   # press -> seal -> release (macro section)
        a = fade(t, B[1] + 0.05, B[2])
        h, g, off = sec_state(t); s0 = stem_base(h, g, off)
        panel(d, (60, 320, 900, 470), a, GOLD if t < T_LET - 0.1 else TEAL)
        if t < T_LET - 0.1:
            ctext(d, 334, [("PRESS", GOLD), (" it on", WH)], fB(58), a)
            ctext(d, 410, [("the air under it is squeezed out", GR)], fB(34), fade(t, T_PRESS + 0.6, B[2]))
        elif t < T_THINS - 0.3:
            ctext(d, 334, [("LET GO", TEAL)], fB(58), a)
            ctext(d, 410, [("rubber springs back · ", GR), ("SEALED", TEAL)] if t > T_NOAIR - 0.2 else [("the rubber springs back", GR)], fB(34), a)
        else:
            ctext(d, 334, [("same air, ", WH), ("2× the space", GOLD)], fB(52), a)
            ctext(d, 410, [("inside ≈ ", GR), ("½ pressure", GOLD), (" (model)", GR)], fB(34), a)
        if T_PRESS - 0.1 < t < T_SQ1 + 0.3:
            ap = fade(t, T_PRESS - 0.1, T_SQ1 + 0.3)
            arrow(d, cp(t, s0 + 10.8 + 12, 0), cp(t, s0 + 10.8 + 1.5, 0), GOLD, ap)
        tag(d, cp(t, -3.0, -22.0, 0.0), [("GLASS", WH)], GR, 120, 110, fade(t, B[1] + 0.3, T_LET), 34, ylo=520)
        tag(d, cp(t, d_out(18, h, g, off) - 0.6, -18.0), [("RUBBER", WH)], TEAL, -40, -230, fade(t, B[1] + 0.5, T_PRESS + 1.8), 34, ylo=520)
        if T_LIFT1 - 0.1 < t < T_SEAL + 0.4:
            tag(d, cp(t, 0.9, -(RS + 4.0)), [("air escapes", BLUE)], BLUE, -60, -200, fade(t, T_LIFT1 - 0.1, T_SEAL + 0.4), 34, ylo=520)
        if t > T_NOAIR - 0.2:
            ring(d, cp(t, 0.5, -(RS + RO) / 2), 38, TEAL, fade(t, T_NOAIR - 0.2, B[2]), 6)
            tag(d, cp(t, 0.5, -(RS + RO) / 2), [("seal", TEAL)], TEAL, -40, -150, fade(t, T_NOAIR - 0.1, B[2]), 34, dot=False, ylo=520)
        if t > T_THINS - 0.4:
            tag(d, cp(t, 2.0, -12.0), [("inside", WH), (" ≈ 51 kPa", GOLD)], GOLD, 0, -260, fade(t, T_THINS - 0.4, B[2]), 34, ylo=520)
    elif k == 2:                                                                   # outside air pushes
        a = fade(t, B[2] + 0.05, B[3]); panel(d, (60, 320, 900, 470), a, TEAL)
        if t < T_THAT - 0.2:
            ctext(d, 334, [("OUTSIDE: ", WH), ("101 kPa", TEAL)], fB(58), a)
            ctext(d, 410, [("≈ ", GR), ("10 tonnes", GOLD), (" on every m²", GR)] if t > T_TEN - 0.2 else [("air molecules hit the cup", GR)], fB(36), a)
        else:
            ctext(d, 334, [("THAT PUSH", TEAL), (" = THE GRIP", WH)], fB(58), a)
            ctext(d, 410, [("101 − 51 kPa pushes it on", GR)], fB(36), a)
        ap = fade(t, T_PRESSES - 0.2, B[3])
        for z in (-27.0, -20.0, -13.0, 13.0, 20.0, 27.0):
            do = d_out(abs(z), H_STUCK)
            arrow(d, cp(t, do + 16.0, z), cp(t, do + 2.0, z), GOLD, ap, 8, 22)
        tag(d, cp(t, 1.8, -14.0), [("inside", WH), (" ≈ 51 kPa", GOLD)], GOLD, 0, 120, fade(t, B[2] + 0.3, B[3]), 34, ylo=520)
    elif k == 3:                                                                   # the numbers (front view)
        a = fade(t, B[3] + 0.05, B[4]); panel(d, (60, 320, 900, 560), a, GOLD)
        if t < T_PERF - 0.1:
            ctext(d, 334, [("sealed circle ", WH), ("Ø 6 cm", GOLD)], fB(54), a)
            ctext(d, 414, [("area = π × 3² = ", GR), ("28.3 cm²", GOLD)], fB(40), fade(t, T_SIX + 0.6, B[4]))
        else:
            ctext(d, 334, [("perfect vacuum:", WH)], fB(46), a)
            ctext(d, 398, [("101 kPa × 28.3 cm² = ", GR), ("286 N", GOLD)], fB(42), fade(t, T_286 - 0.4, B[4]))
            ctext(d, 462, [("≈ ", GR), ("29 kg", GOLD)], fB(64), fade(t, T_29 - 0.15, B[4]))
        pts = [cp(t, -0.2, RS * math.sin(u), RS * math.cos(u)) for u in np.linspace(0, 2 * math.pi, 97)]
        dashed_ellipse(d, pts, GOLD, fade(t, T_SIX - 0.1, T_REAL + 0.2), 6, 6)
        if t > T_REAL - 0.15:
            line(d, 1250, [("real cups ", WH), ("leak", RED), (" → they hold ", WH), ("less", RED)], fB(40), fade(t, T_REAL - 0.15, B[4]))
            line(d, 1320, [("this model (½ pressure): ≈ 143 N", GR)], fB(30), fade(t, T_REAL + 0.8, B[4]))
    elif k == 4:                                                                   # vacuum jar
        a = fade(t, B[4] + 0.05, B[5]); panel(d, (60, 320, 900, 470), a, BLUE if t < T_DROP else RED)
        ctext(d, 334, [("PUMP THE AIR OUT", WH)] if t < T_DROP else [("it ", WH), ("DROPS", RED)], fB(58), a)
        ctext(d, 410, [("outside pressure falls…", GR)] if t < T_NOTH - 0.1 else [("nothing left to push it on", GR)], fB(36), a)
        p = p_out(t); gq = jp_(t, 74.0, 118.0 + 7.0, ZB_J + 46.0)
        tag(d, gq, [("outside ", WH), (f"{p:5.1f} kPa", RED if p < P_REL + 0.05 else TEAL)], BLUE, -330, -90, fade(t, T_PUMP - 0.3, B[5]), 38, ylo=600, yhi=1300)
        cq = jp_(t, -10.0, 6.0, 8.0)
        tag(d, cq, [("inside ≈ 51 kPa", GOLD)], GOLD, -250, -170, fade(t, T_PUMP + 0.2, T_DROP + 0.05), 34, ylo=520)
        if t > T_DROP - 0.05:
            tag(d, cq, [("below 51.4 kPa: grip < 200 g", RED)], RED, -150, -170, fade(t, T_DROP - 0.05, B[5]), 32, dot=False, ylo=520)
    if t >= T_NS - 0.35:                                                           # answer, Moon question, thank-you
        a = fade(t, T_NS - 0.35, DUR + 1, 0.3)
        if t < T_MOON - 0.1:
            d.rounded_rectangle((70, 320, 890, 560), 40, fill=INK + (int(225 * a),), outline=TEAL + (int(220 * a),), width=3)
            ctext(d, 344, [("NOTHING ", WH), ("SUCKS.", RED)], fB(64), fade(t, T_NS - 0.1, DUR + 1, 0.3))
            ctext(d, 440, [("AIR ", WH), ("PUSHES.", TEAL)], fB(76), fade(t, T_AIRP - 0.1, DUR + 1, 0.3))
        else:
            d.rounded_rectangle((70, 320, 890, 690), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
            ctext(d, 340, [("Would it work", WH)], fB(52), a)
            ctext(d, 406, [("on the ", WH), ("MOON", GOLD), ("?", WH)], fB(60), fade(t, T_MOON + 0.6, DUR + 1, 0.3))
            ctext(d, 484, [("tell us below", GR)], fB(34), fade(t, T_TELL - 0.05, DUR + 1, 0.3))
            ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
            ctext(d, 552, [("Thank you for watching!", WH)], fB(44), ah, 455)
            if ah > 0.01: heart(d, 790, 577, 24 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
            ctext(d, 624, [("Like & follow for a new puzzle", GR)], fB(32), fade(t, T_FOLLOW - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1492, 480 + tw / 2 + 18, 1530], radius=18, fill=INK + (180,)); ctext(d, 1496, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1448 if shot(t) == 0 else 1398
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 78], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def env(tt, a, b, ra=0.05, rb=0.08):
    return np.clip((tt - a) / ra, 0, 1) * np.clip((b - tt) / rb, 0, 1)


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(9)
    ev = [(c - 0.10, "whoosh", {"dur": 0.32}, 0.030) for c in CUTS]
    ev += [(T_APP1 - 0.01, "thud", {"mass": 0.15}, 0.05),                        # cup meets the glass
           (T_SEAL, "thud", {"mass": 0.25}, 0.07),                               # lip reseals: soft 'thup'
           (T_REL0 + 0.05, "thud", {"mass": 0.4}, 0.05),                         # rubber springs back
           (T_DROP, "thud", {"mass": 0.3}, 0.09), (T_DROP + 0.01, "metal_hit", {"size": 0.15, "hardness": 0.8}, 0.03),
           (T_LAND, "thud", {"mass": 1.4}, 0.12), (T_LAND + 0.03, "metal_hit", {"size": 0.12, "hardness": 0.9}, 0.05)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf); tt = np.arange(n) / sr
    # rubber squeeze (6.80-8.40): low creak whose level follows how fast h changes
    hs = np.array([sec_state(x)[0] for x in tt[::sr // 200]]); hs = np.interp(tt, tt[::sr // 200], hs); vh = np.abs(np.gradient(hs, 1 / sr))
    sq = band(rng.normal(0, 1, n), sr, 250, 1400) * (1 + 0.6 * np.sin(2 * np.pi * 23 * tt))
    buf += sq * np.clip(vh / 6.0, 0, 1) * 0.16 * ((tt > B[1]) & (tt < B[2]))
    # air escaping under the lifted lip: hiss scaled by the gap
    gs = np.array([sec_state(x)[1] for x in tt[::sr // 200]]); gs = np.interp(tt, tt[::sr // 200], gs)
    buf += band(rng.normal(0, 1, n), sr, 2500, 9000) * np.clip(gs / G_LIFT, 0, 1) * 0.10 * ((tt > B[1]) & (tt < B[2]))
    # vacuum pump: motor hum + piston chug at 8 Hz, while pumping in the jar shot; air hiss level ~ outside pressure
    on = env(tt, T_PUMP, B[5] + 0.05, 0.15, 0.1)
    hum = 0.5 * np.sin(2 * np.pi * 100 * tt) + 0.3 * np.sin(2 * np.pi * 200 * tt) + 0.15 * np.sin(2 * np.pi * 300 * tt)
    chug = band(rng.normal(0, 1, n), sr, 150, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 8 * tt)) ** 3
    po = np.array([p_out(x) for x in tt[::sr // 200]]); po = np.interp(tt, tt[::sr // 200], po)
    buf += on * (hum * 0.05 + chug * 0.12 + band(rng.normal(0, 1, n), sr, 1500, 7000) * (po / P0) * 0.05)
    bed = band(rng.normal(0, 1, n), sr, 80, 900); bed /= np.max(np.abs(bed)); buf += bed * 0.010
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le", f"{D}/premix.wav"], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{D}/premix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/premix.wav", "-af", af, "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok", js["input_i"], len(ev), "events")


def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    if src is None: assert im.size == (W_, H_), im.size                       # native frames only, never scaled
    else: im = im.resize((W_, H_))                                             # preview stills only (low-res test renders)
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
            if not os.path.exists(p): p = f"{D}/st/s_{float(s):05.2f}.jpg"
            frame(i, p if not p.endswith(f"f_{i:04d}.png") else None).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
