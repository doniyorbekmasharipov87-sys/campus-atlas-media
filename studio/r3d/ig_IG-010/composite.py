"""Composite IG-010 'Why is there a bend under every sink?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps, overlays projected
through the render camera (flow dots #328F83 moving along the real drain line while water runs, sewer-air puffs (illustration) blocked by
the water plug / rising through the straight pipe / passing over the evaporated seal, seal-depth bracket weir->dip, A/B choice, answer,
follow-up question, thank-you), karaoke captions in the safe zone. Audio = Edge voice (en-US-AndrewNeural) + motion-synced SFX
(running tap + drain flow, gurgle when it stops, drips, ring clink on the flange / plop / tink in the U, soft air hiss when the puffs move,
refill pour), NO music, loudnorm -14 LUFS, TP <= -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic10"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
TEAL_D, RED_D = (50, 143, 131), (185, 75, 66)
AIR = (122, 138, 104)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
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
        if w["text"].lower().startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    raise KeyError(word)


T_BEND = wt(0, "bend"); T_RINGS, T_STOPW, T_SEE = wt(1, "rings"), wt(1, "stop"), wt(1, "see")
T_STAYS = wt(2, "stays"); T_PLUG, T_FIVE = wt(3, "plug"), wt(3, "five")
T_SEWER, T_CANT = wt(4, "sewer"), wt(4, "can't")
T_RISE = wt(5, "rise"); T_B, T_SEAL, T_BONUS = wt(6, "B"), wt(6, "seal"), wt(6, "Catching")
T_EVAP, T_SMELL, T_FIX, T_POUR = wt(7, "evaporates"), wt(7, "smell"), wt(7, "fix"), wt(7, "pour")
T_TOILET, T_THANK, T_LIKE = wt(8, "toilet"), wt(8, "Thank"), wt(8, "Like")


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * H_
    return (W_ / 2 + f * (d @ xc) / z, H_ / 2 - f * (d @ yc) / z)


def P(t, x, z): return project(t, (x, -0.001, z))


def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(210 * a),)) if out else None, width=3)


def pill(d, x, y, parts, f, a, out=None):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts)
    d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + f.size + 16], radius=18, fill=INK + (int(220 * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


PATH = trap_path(); SEGL = np.hypot(*np.diff(PATH, axis=0).T); CUML = np.concatenate([[0], np.cumsum(SEGL)]); PLEN = CUML[-1]


def along(s):
    s = min(max(s, 0), PLEN); i = min(len(SEGL) - 1, int(np.searchsorted(CUML, s) - 1)); i = max(i, 0)
    u = (s - CUML[i]) / max(1e-9, SEGL[i]); return PATH[i] + (PATH[i + 1] - PATH[i]) * u


def flowing(t):
    L = levels(t)
    return L is not None and (t < T_SETTLE - 0.2 or TAP2_ON + 0.35 <= t < TAP2_OFF + 0.6)


def flow_dots(d, t, a):
    """teal motion markers moving with the water along the drain line (0.45 m/s in the trap)"""
    if a <= 0.004: return
    L = levels(t); r = 7
    for k in range(40):
        s = (k * 0.032 + t * 0.45) % PLEN
        x, z = along(s)
        if z > 0.69: continue
        if x < 0.002 and z > L[0] + 0.002: pass                     # falling stream in the tailpiece
        if 0.03 < x < XR + 0.01 and z > max(L[0], L[1]) + 0.003: continue
        if x > XR + 0.01 and (levels(t)[2] < 0.05): continue
        p = P(t, x, z)
        if p: d.ellipse([p[0] - r - 2, p[1] - r - 2, p[0] + r + 2, p[1] + r + 2], fill=(250, 250, 245, int(220 * a))); d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=TEAL_D + (int(255 * a),))


def puff(d, p, s, a):
    if not p or a <= 0.004: return
    for dx, dy, k in ((-0.55, 0.1, 0.8), (0.5, -0.1, 0.75), (0.0, -0.45, 0.85), (0.0, 0.25, 1.0)):
        rr = s * k; d.ellipse([p[0] + dx * s - rr, p[1] + dy * s - rr, p[0] + dx * s + rr, p[1] + dy * s + rr], fill=AIR + (int(165 * a),))


AIR_IN = [(XSTK, 0.16), (XSTK, ZARM), (XR + 0.035, ZARM), (XR + 0.01, WEIR + 0.012)]
AIR_STRAIGHT = [(XSTK, 0.16), (XSTK, ZARM), (0.04, ZARM), (0.0, 0.54), (0.0, 0.73), (0.0, 0.80), (-0.02, 0.98)]
AIR_OPEN = [(XSTK, 0.16), (XSTK, ZARM), (XR + 0.035, ZARM), (XR, 0.47), (XR - 0.004, 0.425), (0.075, 0.4062), (0.045, 0.4062), (0.015, 0.4062), (0.0, 0.425), (0.0, 0.73), (0.0, 0.80), (0.02, 0.98)]


def poly_at(pts, s):
    pts = np.array(pts); L = np.hypot(*np.diff(pts, axis=0).T); C = np.concatenate([[0], np.cumsum(L)]); s = min(max(s, 0), C[-1])
    i = max(0, min(len(L) - 1, int(np.searchsorted(C, s) - 1))); u = (s - C[i]) / max(1e-9, L[i]); return pts[i] + (pts[i + 1] - pts[i]) * u, C[-1]


def air(d, t, pts, t0, a, blocked=False, size=15, speed=0.16):
    """puffs released every 0.35 s from t0 travel along pts; if blocked they gather at the end and jiggle"""
    if a <= 0.004 or t < t0: return
    _, Lt = poly_at(pts, 0)
    for k in range(40):
        tk = t0 + k * 0.35
        if tk > t: break
        s = (t - tk) * speed
        if s > Lt:
            if not blocked: continue
            j = k % 6; p0, _ = poly_at(pts, Lt - 0.004 * j)
            p0 = (p0[0] + 0.004 * math.sin(t * 7 + k) + 0.003 * (j % 3), p0[1] + 0.002 * math.cos(t * 9 + k))
        else:
            p0, _ = poly_at(pts, s); p0 = (p0[0] + 0.0025 * math.sin(t * 6 + k), p0[1])
        q = P(t, p0[0], p0[1]); puff(d, q, size * (1 + 0.15 * math.sin(t * 5 + k)), a * (1 - 0.7 * max(0, (s - Lt * 0.85) / (Lt * 0.15)) if (not blocked and s > Lt * 0.85) else a))


def dash(d, p0, p1, col, a, w=5, n=14):
    if not p0 or not p1: return
    for i in range(0, n, 2):
        u0, u1 = i / n, (i + 1) / n
        d.line([(p0[0] + (p1[0] - p0[0]) * u0, p0[1] + (p1[1] - p0[1]) * u0), (p0[0] + (p1[0] - p0[0]) * u1, p0[1] + (p1[1] - p0[1]) * u1)], fill=col + (int(255 * a),), width=w)


def bracket(d, t, a, top=WEIR, bot=DIP, text="7 cm"):
    """seal depth: dashed lines at the crown weir and at the dip, bracket left of the inlet leg"""
    if a <= 0.004: return
    dash(d, P(t, -0.03, top), P(t, XR + 0.03, top), GOLD, a, 4, 22); dash(d, P(t, -0.03, bot), P(t, XR - 0.02, bot), GOLD, a, 4, 22)
    x = -RO - 0.016; p0, p1 = P(t, x, top), P(t, x, bot)
    if not p0 or not p1: return
    c = GOLD + (int(255 * a),); d.line([p0, p1], fill=INK + (int(200 * a),), width=12); d.line([p0, p1], fill=c, width=6)
    for p in (p0, p1): d.line([(p[0] - 14, p[1]), (p[0] + 14, p[1])], fill=c, width=6)
    f = fB(40); tw = d.textlength(text, font=f); pill(d, p0[0] - tw - 60, (p0[1] + p1[1]) / 2 - 28, [(text, GOLD)], f, a)


def label(t):
    if t < 6.0: return "CUTAWAY · tap running · real time"
    if t < 18.1: return "CUTAWAY · tap off · real time"
    if t < 21.6: return "WITHOUT THE BEND · comparison"
    if t < 26.4: return "WITH THE BEND · water seal"
    if t < TAP2_ON - 0.1: return "TIME-LAPSE · a drain nobody uses"
    if t < CTA: return "REFILL · real time"
    return ""


NOTES = [(0.0, 9.2, "3D model · 1 ½-inch chrome P-trap · sewer air shown as an illustration"),
         (9.2, 18.1, "plumbing code: trap seal 2–4 in (5–10 cm) · IPC §1002.4 · this model: 7 cm"),
         (18.1, 21.6, "illustration: a drain without a trap lets sewer air straight in"),
         (21.6, 26.4, "the trap also catches heavy things like rings — a bonus, not its job"),
         (26.4, CTA, "rarely used drains lose their seal by evaporation (County of Brant, wastewater odours)")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if flowing(t): flow_dots(d, t, 1.0)
    if t < 2.15:
        a = 1.0 if t < 0.02 else fade(t, 0, 2.15)
        panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("Why is there a", WH)], fB(58), a); ctext(d, 418, [("BEND", GOLD), (" under every sink?", WH)], fB(58), a)
        c = P(t, 0.045, 0.43)
        if c and t > 0.5:
            ra = fade(t, 0.5, 2.15); rr = 120 + 8 * math.sin(t * 5)
            d.ellipse([c[0] - rr, c[1] - rr * 0.9, c[0] + rr, c[1] + rr * 0.9], outline=GOLD + (int(255 * ra),), width=7)
    elif t < 6.0:
        a = fade(t, 2.15, 6.0); panel(d, (60, 318, 900, 600), a)
        ctext(d, 334, [("What is the bend for?", WH)], fB(52), a)
        pill(d, 110, 420, [("A · ", GOLD), ("catch dropped rings", WH)], fB(42), fade(t, T_RINGS - 0.2, 6.0))
        pill(d, 110, 500, [("B · ", GOLD), ("stop something unseen", WH)], fB(42), fade(t, T_STOPW - 0.2, 6.0))
    elif t < 9.2:
        a = fade(t, 6.0, 9.2); panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("tap ", WH), ("OFF", RED), (" …", WH)], fB(58), a)
        ctext(d, 418, [("but water ", WH), ("STAYS", TEAL), (" in the bend", WH)], fB(52), fade(t, T_STAYS - 0.15, 9.2))
    elif t < 13.0:
        a = fade(t, 9.2, 13.0); panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("a ", WH), ("WATER PLUG", TEAL)], fB(60), a); ctext(d, 418, [("5–10 cm", GOLD), (" deep", WH)], fB(56), fade(t, T_FIVE - 0.15, 13.0))
        bracket(d, t, fade(t, T_FIVE - 0.15, 13.0))
    elif t < 18.1:
        a = fade(t, 13.0, 18.1); panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("sewer air", RED), (" from the pipe", WH)], fB(54), a)
        ctext(d, 418, [("can't get ", WH), ("THROUGH", TEAL)], fB(56), fade(t, T_CANT - 0.15, 18.1))
        air(d, t, AIR_IN, 13.3, fade(t, 13.3, 18.1), blocked=True)
        if t > T_CANT - 0.1:
            p = P(t, XR + 0.012, WEIR + 0.03); aa = fade(t, T_CANT - 0.1, 18.1)
            if p: pill(d, p[0] + 40, p[1] - 130, [("✕ ", RED), ("blocked", WH)], fB(40), aa)
        bracket(d, t, 0.55 * fade(t, 13.0, 18.1), text="7 cm")
    elif t < 21.6:
        a = fade(t, 18.1, 21.6); panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("no bend:", WH)], fB(56), a); ctext(d, 418, [("smell rises ", WH), ("UP", RED)], fB(60), fade(t, T_RISE - 0.15, 21.6))
        air(d, t, AIR_STRAIGHT, 18.25, fade(t, 18.2, 21.6), speed=0.30)
    elif t < 26.4:
        a = fade(t, 21.6, 26.4); panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("Answer: ", WH), ("B", GOLD)], fB(64), fade(t, T_B - 0.15, 26.4) if t > 21.7 else a)
        ctext(d, 424, [("a ", WH), ("WATER SEAL", TEAL)], fB(58), fade(t, T_SEAL - 0.15, 26.4))
        air(d, t, AIR_IN, 21.7, 0.8 * fade(t, 21.7, 26.4), blocked=True, speed=0.2)
        if t > T_BONUS - 0.1:
            rs = ring_state(t); p = P(t, rs[0], rs[1]) if rs else None
            if p: pill(d, p[0] - 330, p[1] + 60, [("ring caught: ", WH), ("bonus", GOLD)], fB(38), fade(t, T_BONUS - 0.1, 26.4))
    elif t < CTA:
        a = fade(t, 26.4, CTA); panel(d, (60, 318, 900, 520), a)
        L = levels(t)
        if t < T_SMELL - 0.15:
            ctext(d, 334, [("unused drain:", WH)], fB(54), a); ctext(d, 418, [("water ", WH), ("EVAPORATES", GOLD)], fB(56), fade(t, T_EVAP - 0.2, CTA))
        elif t < T_FIX - 0.15:
            ctext(d, 334, [("seal gone →", WH)], fB(54), a); ctext(d, 418, [("smell ", WH), ("COMES BACK", RED)], fB(56), a)
        else:
            ctext(d, 334, [("the fix:", WH)], fB(54), a); ctext(d, 418, [("pour in ", WH), ("WATER", TEAL)], fB(58), fade(t, T_POUR - 0.2, CTA))
        if L and t < TAP2_ON + 0.5:
            top = max(L[0], L[1]); depth = (top - DIP) * 100
            if depth > 0: bracket(d, t, fade(t, 26.5, TAP2_ON + 0.5), top=top, bot=DIP, text=f"{depth:.0f} cm" if depth >= 0.95 else "<1 cm")
            else: pill(d, 70, 1150, [("seal: ", WH), ("OPEN", RED)], fB(44), fade(t, EVAP1 - 0.9, TAP2_ON + 0.5))
        if seal_open(t) or (L and TAP2_ON <= t < TAP2_ON + 0.7):
            t0 = 29.55; air(d, t, AIR_OPEN, t0, fade(t, t0, TAP2_ON + 0.7), speed=0.22, size=13)
        else:
            air(d, t, AIR_IN, 26.5, fade(t, 26.5, 29.6), blocked=True, speed=0.2)
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((90, 318, 870, 900), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 342, [("Your turn:", GR)], fB(44), a)
        ctext(d, 408, [("where is the bend", WH)], fB(52), fade(t, wt(8, "where") - 0.1, DUR + 1, 0.3))
        ctext(d, 478, [("in a ", WH), ("TOILET?", GOLD)], fB(64), fade(t, T_TOILET - 0.1, DUR + 1, 0.3))
        ctext(d, 578, [("answer in the comments", GR)], fB(36), fade(t, T_TOILET + 0.5, DUR + 1, 0.3))
        ctext(d, 660, [("Thank you for watching!", WH)], fB(46), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 772, 30 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 826, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1452, 480 + tw / 2 + 18, 1490], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1340
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 78], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def env(tt, fn):
    ts = tt[::480]; e = np.array([fn(x) for x in ts]); return np.interp(tt, ts, e)


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(10); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    # cut whooshes (very soft), ring, drips, gurgle
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.025) for c in HARD]
    t1 = RING_T0 + math.sqrt(2 * (1.12 - (ZDRAIN + 0.004)) / 9.81)
    zw = levels(3.3)[0]; tw_ = None
    for k in range(1, 400):
        x = t1 + k / 400
        if ring_state(x)[1] <= zw: tw_ = x; break
    tb = next(t1 + k / 200 for k in range(1, 400) if abs(ring_state(t1 + k / 200)[1] - 0.3898) < 1e-4)
    ev += [(t1, "glass_ping", {"size": 0.05}, 0.20), (t1 + 0.012, "metal_hit", {"size": 0.03, "hardness": 1.6}, 0.12), (t1 + 0.09, "glass_ping", {"size": 0.08}, 0.08), (tb, "metal_hit", {"size": 0.05, "hardness": 0.6}, 0.05)]
    for x in (T_STOP + 0.55, T_STOP + 1.45, T_STOP + 2.9, TAP2_OFF + 0.7): ev += [(x, "water", {"dur": 0.12}, 0.08)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.6
    # plop when the ring enters the water
    pl = sfx.water(0.25); i = int(tw_ * sr); buf[i:i + len(pl)] += pl[: n - i] * 0.10
    # running tap + drain flow: hiss + bubbly water texture, follows the valve and the trap flow
    hiss = band(rng.normal(0, 1, n), sr, 900, 9000); hiss /= np.max(np.abs(hiss))
    bub = sfx.water(DUR); bub = bub[:n] if len(bub) >= n else np.pad(bub, (0, n - len(bub)))
    low = band(rng.normal(0, 1, n), sr, 60, 500); low /= np.max(np.abs(low))
    tap = env(tt, lambda x: 1.0 if stream_span(x) is not None else 0.0); tap = np.convolve(tap, np.ones(2400) / 2400, mode="same")
    drn = env(tt, lambda x: max(tail_stream(x), basin_water(x)) if levels(x) is not None else 0.0); drn = np.convolve(drn, np.ones(2400) / 2400, mode="same")
    buf += hiss * tap * 0.22 + bub * drn * 0.30 + low * drn * 0.25
    # gurgle as the flow stops (air pulled through the last water), and at the end of the refill
    for g0 in (T_STOP + 0.35, TAP2_OFF + 0.35):
        gg = sfx.water(0.9) * np.exp(-np.linspace(0, 3, int(0.9 * sr))); i = int(g0 * sr); buf[i:i + len(gg)] += gg * 0.22
    # soft air hiss while the sewer-air puffs move (illustration)
    air_e = env(tt, lambda x: 1.0 if (13.3 <= x < 15.8 or 18.25 <= x < 21.4 or 29.55 <= x < TAP2_ON + 0.5) else 0.0); air_e = np.convolve(air_e, np.ones(9600) / 9600, mode="same")
    ah = band(rng.normal(0, 1, n), sr, 200, 2500); ah /= np.max(np.abs(ah)); buf += ah * air_e * 0.07
    # cta: quiet room
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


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
