"""Composite IG-018 'The kettle clicks off by itself — how does it know?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): soft steam from the spout / lid / water surface, CLICK tags,
A/B/C choices, part tags (steam tube, snap disc, steel / brass layers, push rod, contacts), growth tags (+76 um / +48 um, shown x200),
moving teal steam arrows along the hidden tube, POWER OFF, answer, follow-up, thank-you; karaoke captions; model notes.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (boiling bed following boil(t), steam hiss, switch clicks on the lever
moves, snap clicks of both discs, landing ticks of the demo disc, lid click), NO music, loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic18"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)

T_A, T_B, T_C = wt(1, "A"), wt(1, "B"), wt(1, "C")
T_HOW = wt(0, "How"); T_NEVER = wt(0, "never")
T_HIDDEN, T_SWITCH = wt(2, "hidden"), wt(2, "switch")
T_DISC3, T_TWO = wt(3, "disc"), wt(3, "two")
T_BRASS4, T_76, T_STEEL4 = wt(4, "brass"), wt(4, "seventy"), wt(4, "steel")
T_BEND = wt(5, "bend")
T_BOILS6 = wt(6, "boils")
T_ANS, T_SO = wt(7, "Answer"), wt(7, "So")
T_THANK, T_LIKE = wt(8, "Thanks"), wt(8, "Like")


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


def tag(d, t, p3, dx, dy, parts, f, a, col=WH):
    """pill offset from a projected 3D point, with a thin leader line and a dot on the point"""
    if a <= 0.004: return
    p = project(t, p3)
    if p is None: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); x = max(70, min(p[0] + dx, 900 - tw)); y = max(250, min(p[1] + dy, 1290))
    cx, cy = x + tw / 2, y + f.size / 2 + 4
    d.line([(p[0], p[1]), (cx, cy)], fill=INK + (int(170 * a),), width=7); d.line([(p[0], p[1]), (cx, cy)], fill=col + (int(240 * a),), width=3)
    d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=col + (int(255 * a),), outline=INK + (int(200 * a),), width=2)
    pill(d, x, y, parts, f, a, out=col)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def label(t):
    if t < T2: return ""
    if t < T3: return "CUTAWAY · front half removed"
    if t < T4: return "MACRO · half section"
    if t < T5: return "MODEL · growth shown ×200"
    if t < T_DOMED - 0.12: return "MODEL · bend shown ×3"
    if t < T6: return "MODEL · snap disc"
    if t < T_SNAPS - 0.35: return "CUTAWAY · water boiling"
    if t < T7: return "MACRO · SLOW MOTION"
    return ""


NOTES = [(T2, T4, "model, simplified · switch unit after the Strix-type steam control"),
         (T4, T5, "brass α = 19 × 10⁻⁶ /K · steel α = 12 × 10⁻⁶ /K · 100 mm strips, +40 °C"),
         (T5, T_DOMED - 0.12, "real 2 × 0.25 mm strip, +40 °C: tip moves ≈ 4 mm (Timoshenko 1925)"),
         (T6, T7, "steam reaches the disc through the tube only when the water boils")]

# ---- 2D steam: deterministic puffs rising from a projected source, blurred
_rng = np.random.default_rng(181)
PUFFS = [dict(ph=_rng.random(), dx=_rng.normal(0, 1), sz=_rng.uniform(0.6, 1.4), sw=_rng.uniform(0, 6.28)) for _ in range(46)]
SPOUT = (-0.106, 0.0, 0.236); LIDGAP = (-0.010, 0.0, 0.262)


def steam_src(t):
    """list of (3D source, strength, width) for the visible steam this frame"""
    out = []
    if t < T2: out.append((SPOUT, boil(t), 0.6))
    if T7 <= t:
        lk = lid_k(t); out.append((SPOUT, boil(t) * (1 - lk), 0.6)); out.append((LIDGAP, boil(t) * lk, 1.6))
    if cutaway(t) and boil(t) > 0.35: out.append(((-0.010, 0.002, Z_WATER + 0.004), (boil(t) - 0.35) / 0.65 * 0.7, 2.2))
    return out


def steam_layer(t):
    src = [s for s in steam_src(t) if s[1] > 0.01]
    if not src: return None
    L = Image.new("L", (W_ // 4, H_ // 4), 0); d = ImageDraw.Draw(L)
    for (p3, st, wd) in src:
        for k, pf in enumerate(PUFFS):
            life = 1.7; u = (pf["ph"] + t / life) % 1.0
            age_z = 0.10 * u * (1 + 0.3 * pf["sz"])
            q = (p3[0] + (0.012 * pf["dx"] * wd) * (0.3 + u) + 0.006 * math.sin(pf["sw"] + t * 1.7), p3[1], p3[2] + age_z)
            pp = project(t, q)
            if pp is None: continue
            pr = project(t, (q[0] + 0.010 * (0.4 + 1.6 * u) * pf["sz"] * (0.7 + 0.3 * wd), q[1], q[2]))
            r = abs(pr[0] - pp[0]) if pr else 20
            a = st * min(1.0, u * 12) * (1 - u) ** 1.4 * 230
            x, y = pp[0] / 4, pp[1] / 4; r4 = max(3, r / 4 * 1.5)
            d.ellipse([x - r4, y - r4, x + r4, y + r4], fill=int(min(255, a)))
    Lb = L.filter(ImageFilter.GaussianBlur(7)).resize((W_, H_), Image.BILINEAR)
    Lc = L.filter(ImageFilter.GaussianBlur(3)).resize((W_, H_), Image.BILINEAR)
    sh = Image.new("RGBA", (W_, H_), (140, 150, 158, 0)); sh.putalpha(Lb.point(lambda v: int(min(255, v * 0.7))))
    lay = Image.new("RGBA", (W_, H_), (252, 252, 250, 0)); lay.putalpha(Lc.point(lambda v: int(min(255, v * 1.25))))
    sh.alpha_composite(lay); return sh


def tube_arrows(d, t, a, phase_speed=1.2):
    """moving teal chevrons along the hidden tube (projected), direction = top -> switch"""
    if a <= 0.004: return
    pts = [project(t, tube_pt(u)) for u in np.linspace(0, 1, 90)]
    if any(p is None for p in pts): return
    for k in range(7):
        u = ((k / 7) + t * phase_speed * 0.25) % 1.0; i = int(u * 88)
        p0, p1 = np.array(pts[i]), np.array(pts[i + 1]); v = p1 - p0; n = np.linalg.norm(v)
        if n < 1e-3: continue
        v /= n; w = np.array([-v[1], v[0]]); s = 16
        tri = [tuple(p0 + v * s), tuple(p0 - v * s * 0.6 + w * s * 0.8), tuple(p0 - v * s * 0.6 - w * s * 0.8)]
        d.polygon(tri, fill=TEAL + (int(250 * a),), outline=INK + (int(200 * a),))


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    sl = steam_layer(t)
    if sl is not None: o.alpha_composite(sl)
    d = ImageDraw.Draw(o)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    LEVER = (0.0822 * math.cos(-0.42) + 0.004, 0.0822 * math.sin(-0.42), 0.036)
    if t < T1:
        a = 1.0 if t < T1 - 0.2 else fade(t, 0, T1)
        panel(d, (60, 252, 900, 420), a)
        ctext(d, 262, [("IT ", WH), ("CLICKS OFF", GOLD), (" BY ITSELF", WH)], fB(56), a)
        ctext(d, 340, [("never touches the water · ", GR), ("HOW?", GOLD)], fB(44), a)
        fc = fade(t, T_BOILS - 0.03, T_BOILS + 1.1, 0.1)
        if fc > 0: tag(d, t, LEVER, -260, -230, [("CLICK!", GOLD)], fB(58), fc, GOLD)
        fh = fade(t, T_HOW - 0.1, T1 + 0.2)
        if fh > 0: pill(d, 480, 1180, [("How does it ", WH), ("KNOW?", GOLD)], fB(60), fh, out=GOLD, center=True)
    elif t < T2:
        a = fade(t, T1, T2); panel(d, (60, 252, 900, 360), a)
        ctext(d, 262, [("How does it ", WH), ("KNOW", GOLD), ("?", WH)], fB(58), a)
        for k, (tt, txt) in enumerate(((T_A, "water temperature"), (T_B, "the sound"), (T_C, "the steam"))):
            fa = fade(t, tt - 0.1, T2)
            pill(d, 110, 900 + k * 104, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(50), fa)
    elif t < T3:
        a = fade(t, T_HIDDEN - 0.15, T3)
        tube_arrows(d, t, a)
        tag(d, t, tube_pt(0.35), 120, -150, [("steam tube", TEAL)], fB(40), a, TEAL)
        tag(d, t, (DISC_C[0], 0.0, DISC_C[2]), -330, 130, [("switch", GOLD)], fB(40), fade(t, T_SWITCH - 0.15, T3), GOLD)
    elif t < T4:
        a = fade(t, T3, T4)
        tag(d, t, (DISC_C[0] - 0.004, 0.0, DISC_C[2] + DISC_H + 0.0004), -320, -250, [("snap disc", GOLD)], fB(42), fade(t, T_DISC3 - 0.15, T4), GOLD)
        tag(d, t, (DISC_C[0] + 0.006, 0.0, DISC_C[2] + 0.0008), 150, -170, [("steel", WH)], fB(40), fade(t, T_TWO - 0.1, T4), GR)
        tag(d, t, (DISC_C[0] + 0.007, 0.0, DISC_C[2] - 0.0001), 170, 120, [("brass", GOLD)], fB(40), fade(t, T_TWO + 0.15, T4), GOLD)
        tag(d, t, (0.0525, 0.0, 0.0372), 140, -300, [("from the tube", TEAL)], fB(36), a * 0.95, TEAL)
        tag(d, t, (0.047, 0.001, Z_PLATE - 0.0050), -330, -60, [("heater", RED)], fB(36), a * 0.95, RED)
    elif t < T5:
        g = grow(t)
        a = fade(t, T4, T5); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("both heated ", WH), (f"+{int(round(40 * g))} °C", RED)], fB(56), a)
        yb = -0.012; ys = 0.006
        Lb = STRIP_L + B_DL * GROW_X * g; Ls = STRIP_L + S_DL * GROW_X * g
        tag(d, t, (BX + Lb, yb, STRIP_Z), -180, 190, [("brass ", GOLD), (f"+{int(round(76 * g))} µm", GOLD)], fB(44), fade(t, T_BRASS4 + 0.5, T5), GOLD)
        tag(d, t, (BX + Ls, ys, STRIP_Z), -200, -230, [("steel ", WH), (f"+{int(round(48 * g))} µm", WH)], fB(44), fade(t, T_BRASS4 + 0.5, T5), GR)
        p0 = project(t, (BX, -0.026, 0.0085)); p1 = project(t, (BX + 0.10, -0.026, 0.0085))
        if p0 and p1: pill(d, (p0[0] + p1[0]) / 2 - 200, p0[1] + 40, [("100 mm", GR)], fB(34), a, center=True)
    elif t < T_DOMED - 0.12:
        a = fade(t, T5, T_DOMED - 0.12); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("BONDED", GOLD), (" → it must ", WH), ("BEND", GOLD)], fB(54), a)
        tag(d, t, (BX + 0.03, 0.0, STRIP_Z + LAYER - 0.0006 * 0), -40, -230, [("brass (grows more)", GOLD)], fB(38), fade(t, T5 + 0.2, T_DOMED), GOLD)
        tag(d, t, (BX + 0.045, 0.0, STRIP_Z - LAYER), 0, 200, [("steel", WH)], fB(38), fade(t, T5 + 0.2, T_DOMED), GR)
    elif t < T6:
        a = fade(t, T_DOMED - 0.12, T6); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("a ", WH), ("DOMED", GOLD), (" disc ", WH), ("SNAPS", GOLD)], fB(56), a)
        fc = fade(t, SNAP_DEMO - 0.02, T6, 0.08)
        if fc > 0: pill(d, 480, 1170, [("CLICK!", GOLD)], fB(70), fc, out=GOLD, center=True)
    elif t < T7:
        if t < T_SNAPS - 0.35:
            fa = fade(t, T_RUSH - 0.3, T_SNAPS - 0.35); tube_arrows(d, t, fa, 2.4)
            tag(d, t, tube_pt(0.40), 110, -140, [("hot ", RED), ("STEAM", WH)], fB(44), fa, TEAL)
            fb_ = fade(t, T_BOILS6 - 0.1, T_SNAPS - 0.35)
            pill(d, 480, 330, [("100 °C · ", GOLD), ("BOILING", WH)], fB(48), fb_, center=True)
        else:
            tube_arrows(d, t, fade(t, T_SNAPS - 0.35, SNAP_K + 0.8), 2.4)
            tag(d, t, (DISC_C[0] - 0.006, 0.0, DISC_C[2] + disc_mid(t)), -330, -260, [("disc ", WH), ("SNAPS", GOLD)], fB(44), fade(t, SNAP_K - 0.05, T7), GOLD)
            tag(d, t, (DISC_C[0] + 0.0012, 0.0, DISC_C[2] - 0.0070), 150, -40, [("rod pushes", WH)], fB(40), fade(t, T_ROD - 0.1, T7), GR)
            tag(d, t, (0.036 + 0.034, 0.0, 0.0215), 40, 150, [("contacts ", WH), ("OPEN", RED)], fB(42), fade(t, T_APART - 0.1, T7), RED)
            fp = fade(t, T_POWER - 0.05, T7, 0.08)
            if fp > 0: pill(d, 480, 330, [("POWER ", WH), ("OFF", RED)], fB(64), fp, out=RED, center=True)
    elif t < T8:
        a = fade(t, T_ANS - 0.15, T8); panel(d, (60, 252, 900, 420), a, GOLD)
        ctext(d, 262, [("C · ", GOLD), ("THE STEAM ", WH), ("✓", TEAL)], fB(62), a)
        ctext(d, 344, [("it trips when the water boils", GR)], fB(40), a)
        fq = fade(t, T_SO - 0.15, T8 + 0.2)
        if fq > 0: pill(d, 480, 1070, [("LID OPEN", GOLD), (" → why does it", WH)], fB(46), fq, center=True); pill(d, 480, 1156, [("keep on boiling?", WH)], fB(46), fq, center=True)
    if t >= T8:
        a = fade(t, T8, DUR + 1, 0.3)
        d.rounded_rectangle((70, 312, 890, 760), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 336, [("Your turn: ", GR), ("LID OPEN", GOLD)], fB(44), a)
        ctext(d, 400, [("why does it keep boiling?", WH)], fB(46), a)
        ctext(d, 486, [("Thank you for watching!", WH)], fB(48), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 600, 30 * (1 + 0.08 * math.sin((t - T8) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 660, [("Like & follow for more puzzles", GR)], fB(34), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1452, 480 + tw / 2 + 18, 1490], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1340
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def disc_mid(t): return snap_kettle(t) * DISC_H


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def env(tt, fn):
    ts = tt[::480]; e = np.array([fn(x) for x in ts]); return np.interp(tt, ts, e)


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(18); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.10, "whoosh", {"dur": 0.3}, 0.018) for c in HARD]
    ev += [(T_BOILS, "gear_tick", {"size": 0.9}, 0.55), (T_BOILS + 0.012, "thud", {"mass": 0.15}, 0.12)]          # switch flips off (hook)
    ev += [(T_POWER, "gear_tick", {"size": 0.9}, 0.45)]
    ev += [(SNAP_DEMO, "metal_hit", {"size": 0.12, "hardness": 1.0}, 0.55), (SNAP_DEMO, "gear_tick", {"size": 0.2}, 0.45)]
    # demo disc landings (zero crossings of the bounce)
    prev = 0.0
    for x in np.arange(SNAP_DEMO + 0.04, T6, 1 / 960):
        z = disc_bounce(x)
        if prev > 0 and z <= 0: ev.append((x, "metal_hit", {"size": 0.2}, 0.18 if x < SNAP_DEMO + 0.25 else 0.08))
        prev = z
    ev += [(SNAP_K, "metal_hit", {"size": 0.1}, 0.35), (SNAP_K + 0.01, "gear_tick", {"size": 0.15}, 0.3)]
    ev += [(T_APART, "gear_tick", {"size": 0.35}, 0.22)]
    ev += [(T_LID - 0.12, "gear_tick", {"size": 1.0}, 0.3), (T5 + 0.75, "gear_tick", {"size": 0.5}, 0.15)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.6
    # boiling bed: bubbles + rumble, following boil(t) (only in kettle shots)
    wat = sfx.water(DUR + 0.1)[:n]; rum = band(rng.normal(0, 1, n), sr, 60, 500); rum /= np.max(np.abs(rum))
    eb = env(tt, lambda x: 0.0 if bench(x) else boil(x) ** 1.4)
    buf += (wat * 0.10 + rum * 0.08) * eb
    # steam hiss: spout / lid steam + the rush down the tube
    hiss = band(rng.normal(0, 1, n), sr, 2500, 9000); hiss /= np.max(np.abs(hiss))
    def eh(x):
        if bench(x): return 0.0
        h = sum(s for _, s, _ in steam_src(x)) * 0.6
        if T6 <= x < T7: h += 0.9 * fade(x, T_RUSH - 0.3, SNAP_K + 0.8, 0.3)
        return min(1.0, h)
    buf += hiss * env(tt, eh) * 0.06
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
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
