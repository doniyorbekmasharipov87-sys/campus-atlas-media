"""Composite IG-008 'Right key, wrong key': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps, overlays (hook + A/B,
WRONG/RIGHT tags, cut-3 marker, pin-stack labels, shear line, +0.31 mm callout, gap ticks, 100,000 count, master-key question,
karaoke captions), audio = Edge voice + motion-synced SFX (key sliding in the keyway, pin clicks as each pin drops off a cut,
plug stopping against a pin, cam click and turn), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic8"); W_, H_ = 1080, 1920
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


T_WILL, T_WRONG0 = wt(0, "Will"), wt(0, "wrong")
T_SLIDES, T_JUMP, T_WONT = wt(1, "slides"), wt(1, "jump"), wt(1, "won't")
T_SPRING, T_TWO, T_EVERY, T_THIS, T_SHEAR = wt(2, "spring"), wt(2, "two"), wt(2, "every"), wt(2, "this"), wt(2, "shear")
T_ONECUT, T_ZERO, T_POKES, T_JAMS = wt(3, "one"), wt(3, "zero"), wt(3, "pokes"), wt(3, "jams")
T_RIGHT, T_LIFTS, T_LINE4, T_CLK, T_TURNS = wt(4, "right"), wt(4, "lifts"), wt(4, "line"), wt(4, "Click"), wt(4, "turns")
T_TEN, T_HUND = wt(5, "Ten"), wt(5, "hundred")
T_MASTER, T_TELL, T_THANK, T_FOLLOW = wt(6, "master"), wt(6, "Tell"), wt(6, "Thank"), wt(6, "follow")
B = SB


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens, _ = cam(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * H_
    return (W_ / 2 + f * (d @ xc) / z, H_ / 2 - f * (d @ yc) / z)


def plugpt(t, p):
    """plug-frame point (mm) -> world (rotated about x by the plug angle)"""
    a = math.radians(plug_angle(t)); x, y, z = p
    return (x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a))


def floatpt(t, j, p):
    loc, (rx, ry, rz) = float_keys(t)[j]; x, y, z = p
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    return (loc[0] + x, loc[1] + y, loc[2] + z)


def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(210 * a),)) if out else None, width=3)


def line(d, y, parts, f, a, cx=480):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([cx - tw / 2 - 22, y - 8, cx + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(210 * a),)); ctext(d, y, parts, f, a, cx)


def tag(d, t, q, parts, col, dx, dy, a, size=36, dot=True, ylo=590, yhi=1330):
    """pill label next to the projected point q (pixels) + leader line and dot; kept inside the safe zone"""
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


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


NOTES = [(B[0], B[1], "3D model · 10 cut depths, 0.32 mm apart (one maker's spec)"),
         (B[1], B[2], "training cutaway: the front half is milled away"),
         (B[2], B[3], "side view · real proportions"),
         (B[3], B[4], "macro · offset to scale: 0.31 mm"),
         (B[4], B[5], "right key 3-6-2-7-4 · wrong key 3-6-1-7-4"),
         (B[5], B[6], "theoretical count, before the maker's cutting rules")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    st = stacks(t)
    if k == 0:                                                                     # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1])
        panel(d, (60, 320, 900, 540), a)
        if t < T_WILL - 0.15:
            ctext(d, 338, [("THESE KEYS DIFFER BY", WH)], fB(52), a); ctext(d, 420, [("⅓ mm", GOLD)], fB(80), a)
        else:
            ctext(d, 338, [("Will the ", WH), ("WRONG", RED), (" key", WH)], fB(58), fade(t, T_WILL - 0.15, B[1])); ctext(d, 428, [("open the lock?", WH)], fB(58), fade(t, T_WILL - 0.15, B[1]))
        for j, (txt, col) in enumerate((("WRONG", RED), ("RIGHT", TEAL))):
            top = project(t, floatpt(t, j, (-31.5, 0, -0.6))); tag(d, t, top, [(txt, col)], col, 0, -40, fade(t, 0.0 if j == 0 else 0.0, B[1]) if t > 0.02 else 1.0, 40, dot=False, ylo=560)
            q = project(t, floatpt(t, j, (XP[2], -1.0, zcut(WRONG[2] if j == 0 else RIGHT[2]))))
            ring(d, q, 34, GOLD, 1.0 if t < 0.02 else fade(t, 0, B[1]))
        q0 = project(t, floatpt(t, 0, (XP[2], -1.0, zcut(WRONG[2])))); q1 = project(t, floatpt(t, 1, (XP[2], -1.0, zcut(RIGHT[2]))))
        if q0 and q1:
            cx, cy = (q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2 - 70; aa = 1.0 if t < 0.02 else fade(t, 0, B[1])
            d.line((q0[0] + 34, q0[1], cx, cy + 40), fill=GOLD + (int(220 * aa),), width=4); d.line((q1[0] - 34, q1[1], cx, cy + 40), fill=GOLD + (int(220 * aa),), width=4)
            tag(d, t, (cx, cy), [("cut 3", GOLD)], GOLD, 0, -30, aa, 34, dot=False, ylo=560)
        ab = fade(t, T_WILL + 0.4, B[1])
        line(d, 1210, [("A · ", GOLD), ("YES, it's so close", WH)], fB(40), ab); line(d, 1290, [("B · ", GOLD), ("NO, not even a little", WH)], fB(40), fade(t, T_WILL + 0.7, B[1]))
    elif k == 1:                                                                   # wrong key goes in, plug won't turn
        a = fade(t, B[1] + 0.05, B[2]); panel(d, (60, 320, 900, 470), a, RED)
        ctext(d, 334, [("the ", GR), ("WRONG", RED), (" key", WH)], fB(58), a)
        ctext(d, 410, [("slides in · the pins jump", GR)] if t < T_WONT - 0.2 else [("…but the plug ", GR), ("WON'T TURN", RED)], fB(36), a)
        if t > T_WONT - 0.2:
            q = project(t, plugpt(t, (PLUG_L * 0.5, -RP, -RP * 0.4))); tag(d, t, q, [("✗ stuck", RED)], RED, 60, 120, fade(t, T_WONT - 0.2, B[2]), 40)
    elif k == 2:                                                                   # inside one stack
        a = fade(t, B[2] + 0.05, B[3]); panel(d, (60, 320, 900, 470), a)
        if t < T_EVERY - 0.5:
            ctext(d, 334, [("each stack: ", GR), ("2 pins", GOLD), (" + spring", WH)], fB(52), a)
        else:
            ctext(d, 334, [("EVERY gap on the line", TEAL)], fB(52), a); ctext(d, 410, [("→ the plug can turn", GR)], fB(36), a)
        i = 4; kb, kt_, db, dt_ = st[i]
        tag(d, t, project(t, (XP[i], -PIN_R, (dt_ + CH_TOP) / 2)), [("spring", WH)], GR, 170, -40, fade(t, T_SPRING - 0.05, T_EVERY - 0.3), 36)
        tag(d, t, project(t, (XP[i], -PIN_R, (db + dt_) / 2)), [("driver pin", BLUE)], BLUE, 190, -20, fade(t, T_TWO - 0.05, T_EVERY - 0.3), 36)
        tag(d, t, project(t, (XP[i], -PIN_R, (kb + kt_) / 2)), [("key pin", GOLD)], GOLD, 190, 30, fade(t, T_TWO + 0.15, T_EVERY - 0.3), 36)
        tag(d, t, project(t, (PLUG_L + 0.3, -1.7, RP)), [("SHEAR LINE", TEAL)], TEAL, -80, -120, fade(t, T_THIS - 0.05, B[3]), 40)
        if t > T_EVERY - 0.3:
            for i in range(5):
                q = project(t, (XP[i], -PIN_R, st[i][1])); ok = abs(st[i][1] - RP) < 0.05
                ring(d, q, 20, TEAL if ok else RED, fade(t, T_EVERY - 0.3 + 0.12 * i, B[3]), 4)
    elif k == 3:                                                                   # macro on pin 3
        a = fade(t, B[3] + 0.05, B[4]); panel(d, (60, 320, 900, 470), a, RED)
        ctext(d, 334, [("cut 3 is ", GR), ("0.3 mm", GOLD), (" too shallow", GR)], fB(50), a)
        ctext(d, 410, [("about 3 sheets of paper", GR)] if t < T_JAMS - 0.2 else [("the pin ", GR), ("JAMS", RED), (" the plug", GR)], fB(36), a)
        q = project(t, plugpt(t, (XP[2], -PIN_R, st[2][1])))
        tag(d, t, q, [("+0.31 mm", RED), (" over the line", WH)], RED, 210, -150, fade(t, T_ZERO - 0.1, B[4]), 38)
        q2 = project(t, plugpt(t, (XP[1], -PIN_R, st[1][1]))); tag(d, t, q2, [("on the line ✓", TEAL)], TEAL, -150, 170, fade(t, T_ONECUT, T_POKES), 34)
    elif k == 4:                                                                   # right key
        a = fade(t, B[4] + 0.05, B[5]); panel(d, (60, 320, 900, 470), a, TEAL)
        ctext(d, 334, [("the ", GR), ("RIGHT", TEAL), (" key", WH)], fB(58), a)
        if t >= T_CLK - 0.05: ctext(d, 410, [("CLICK · ", GOLD), ("the plug turns 90°", WH)], fB(36), fade(t, T_CLK - 0.05, B[5]))
        elif t >= T_LIFTS - 0.1: ctext(d, 410, [("all 5 gaps on the line", TEAL)], fB(36), fade(t, T_LIFTS - 0.1, B[5]))
        if T_LIFTS - 0.1 <= t < T_CLK + 0.1:
            for i in range(5):
                q = project(t, plugpt(t, (XP[i], -PIN_R, st[i][1]))); ga = fade(t, T_LIFTS + 0.18 * i, T_CLK + 0.1)
                ring(d, q, 20, TEAL, ga, 4)
                if q and ga > 0.01: ctext(d, q[1] - 78, [("✓", TEAL)], fB(40), ga, q[0])
        if t > T_TURNS - 0.3:
            q = project(t, plugpt(t, (PLUG_L + 2.2, -2.6, 11.5))); tag(d, t, q, [("cam turns → bolt moves", GOLD)], GOLD, -300, 160, fade(t, T_TURNS - 0.3, B[5]), 34)
    elif k == 5:                                                                   # how many keys
        a = fade(t, B[5] + 0.05, B[6]); panel(d, (60, 320, 900, 560), a, GOLD)
        ctext(d, 334, [("10", GOLD), (" depths ", WH), ("×", GR), (" 5", GOLD), (" pins", WH)], fB(52), fade(t, T_TEN - 0.1, B[6]))
        ctext(d, 410, [("10⁵ = ", GR), ("100,000", GOLD)], fB(76), fade(t, T_HUND - 0.15, B[6]))
        ctext(d, 506, [("possible keys", GR)], fB(34), fade(t, T_HUND, B[6]))
    if t >= CTA:                                                                   # master key question + thank-you
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 690), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 340, [("How does ONE ", WH), ("MASTER KEY", GOLD)], fB(48), a)
        ctext(d, 404, [("open ", WH), ("every door", GOLD), ("?", WH)], fB(56), fade(t, CTA + 1.2, DUR + 1, 0.3))
        ctext(d, 478, [("tell us below", GR)], fB(34), fade(t, T_TELL - 0.05, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 548, [("Thank you for watching!", WH)], fB(44), ah, 455)
        if ah > 0.01: heart(d, 790, 573, 24 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 622, [("Like & follow for a new puzzle", GR)], fB(32), fade(t, T_FOLLOW - 0.05, DUR + 1, 0.3))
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


def events_from_motion():
    """pin clicks: a key pin drops by > 0.25 mm within one 1/240 s step (falls off a crest into a cut); plug stops; cam click"""
    ev = []; dt = 1 / 240; prev = None
    for tt in np.arange(B[1], DUR, dt):
        s = [x[0] for x in stacks(tt)]
        if prev is not None:
            for i in range(5):
                if prev[i] - s[i] > 0.25: ev.append((tt, "metal_hit", {"size": 0.05, "hardness": 1.8}, 0.020 + 0.004 * i))
        prev = s
    out = []
    for e in ev:                                                                  # merge clicks of the same pin closer than 40 ms
        if not out or e[0] - out[-1][0] > 0.04 or e[3] != out[-1][3]: out.append(e)
    return out


def slide_speed(tt):
    """key speed along the keyway (mm/s), from both keys"""
    v = 0.0
    for f in (ins_wrong, ins_right):
        a, b = f(tt - 0.004), f(tt + 0.004)
        if a is not None and b is not None: v += abs(b - a) / 0.008
    return v


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(8)
    ev = [(c - 0.10, "whoosh", {"dur": 0.32}, 0.030) for c in CUTS]
    ev += events_from_motion()
    for t0 in (7.95, 8.55, VOICE[3] + 6.35):                                    # plug stops against the jammed pin: hard little knock
        ev.append((t0 + 0.20, "metal_hit", {"size": 0.12, "hardness": 1.3}, 0.06))
    ev += [(T_CLICK + 0.02, "metal_hit", {"size": 0.22, "hardness": 1.1}, 0.10), (T_CLICK + 0.06, "thud", {"mass": 0.15}, 0.06),
           (T_CLICK + 1.40, "metal_hit", {"size": 0.3, "hardness": 0.9}, 0.06), (36.9, "metal_hit", {"size": 0.25, "hardness": 0.9}, 0.05)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf); tt = np.arange(n) / sr
    # key sliding in the keyway: metal-on-brass scrape whose level follows the real key speed
    sp = np.array([slide_speed(x) for x in tt[::sr // 200]]); sp = np.interp(tt, tt[::sr // 200], sp)
    scrape = band(rng.normal(0, 1, n), sr, 1800, 7500) * 0.6 + band(rng.normal(0, 1, n), sr, 300, 1200) * 0.4
    buf += scrape * np.clip(sp / 40.0, 0, 1) ** 0.7 * 0.22
    # plug turning (90 deg in 1.4 s, and back): soft brass-on-brass rotation hiss
    pa = np.array([plug_angle(x) for x in tt[::sr // 200]]); pa = np.interp(tt, tt[::sr // 200], pa); w = np.abs(np.gradient(pa, 1 / sr))
    buf += band(rng.normal(0, 1, n), sr, 500, 4000) * np.clip(w / 120.0, 0, 1) * 0.12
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
