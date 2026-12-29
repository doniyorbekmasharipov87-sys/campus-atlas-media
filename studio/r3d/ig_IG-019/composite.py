"""Composite IG-019 'Why does a tape measure stand out straight in mid-air?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): hook title, STANDS / FLOPS tags, A/B/C choices, teal traced
cross-sections of the two cut pieces, 0.15 mm and 3 mm dimensions, the ~450x stiffness card, FLATTENS / FOLD tags, cutaway tags,
answer, follow-up, thank-you; karaoke captions; model notes.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (blade ratchet ticks at a rate following the paid-out speed,
steel 'tock' when the curve snaps flat, swing whoosh, hook clack on full retraction, soft cut whooshes), NO music,
loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic19"); W_, H_ = 1080, 1920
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
T_SAME2 = wt(0, "same")
T_ONE2 = wt(2, "One")
T_FIFTY = wt(4, "fifty")
T_SPOT = wt(5, "spot")
T_ANS, T_TRY = wt(7, "Answer"), wt(7, "Try")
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


def tag(d, t, p3, dx, dy, parts, f, a, col=WH, ymin=250, ymax=1290):
    if a <= 0.004: return
    p = project(t, p3)
    if p is None: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); x = max(70, min(p[0] + dx, 900 - tw)); y = max(ymin, min(p[1] + dy, ymax))
    cx, cy = x + tw / 2, y + f.size / 2 + 4
    d.line([(p[0], p[1]), (cx, cy)], fill=INK + (int(170 * a),), width=7); d.line([(p[0], p[1]), (cx, cy)], fill=col + (int(240 * a),), width=3)
    d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=col + (int(255 * a),), outline=INK + (int(200 * a),), width=2)
    pill(d, x, y, parts, f, a, out=col)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def label(t):
    if t < T1: return "MODEL · same steel, same thickness"
    if t < T2: return ""
    if t < T3: return "CUT SECTIONS · real size 25 × 0.15 mm"
    if t < T4: return "MACRO · flat strip, end-on"
    if t < T5: return "MACRO · curved tape, end-on"
    if t < T6: return "MODEL · fold shown" if t >= T_CUT5 else ""
    if t < T7: return "CUTAWAY · near half removed"
    return ""


NOTES = [(T3, T5, "model blade: 25 mm wide, 0.15 mm steel, arc 3 mm deep"),
         (T_FOUR - 0.2, T5, "I curved 3.14 mm⁴ vs flat 0.0070 mm⁴ → ×446 (calc.py)"),
         (T_CUT5, T6, "real tapes fold where the bending is largest, near the case")]


def tip(t, w):
    s, x, z, th, dep = blade_line(t, w); b = case_base(w); return (b[0] + x[0], b[1], b[2] + z[0])


def section_line(t, zz, dep, n=40):
    pts = []
    for y in np.linspace(-BW / 2, BW / 2, n):
        p = project(t, (BENCH_X + (0.0 if dep == 0 else -0.002) + 0.0003, BENCH_Y + y, zz - dep * (1 - (2 * y / BW) ** 2)))
        if p is None: return None
        pts.append(p)
    return pts


def trace(d, pts, a, col=TEAL, w=6):
    if pts is None or a <= 0.004: return
    d.line(pts, fill=INK + (int(170 * a),), width=w + 5, joint="curve"); d.line(pts, fill=col + (int(250 * a),), width=w, joint="curve")


def arrow_v(d, x, y0, y1, a, col=GOLD):
    if a <= 0.004: return
    if abs(y1 - y0) < 70:          # small gap: arrows outside, pointing in
        lo, hi = min(y0, y1), max(y0, y1); c_ = col + (int(250 * a),)
        d.line([(x, lo - 60), (x, hi + 60)], fill=c_, width=4)
        d.polygon([(x, lo), (x - 11, lo - 20), (x + 11, lo - 20)], fill=c_); d.polygon([(x, hi), (x - 11, hi + 20), (x + 11, hi + 20)], fill=c_)
        return
    d.line([(x, y0), (x, y1)], fill=col + (int(250 * a),), width=4)
    for y, s in ((y0, 1), (y1, -1)): d.polygon([(x, y), (x - 10, y + 16 * s), (x + 10, y + 16 * s)], fill=col + (int(250 * a),))


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < T1:
        a = fade(t, 0, T_STAND - 0.1, 0.12) if t < T_STAND - 0.3 else fade(t, 0, T_STAND - 0.1)
        if t < 0.25: a = 1.0
        panel(d, (440, 1060, 900, 1318), a)
        ctext(d, 1072, [("SAME ", WH), ("STEEL", GOLD), (".", WH)], fB(64), a, cx=670)
        ctext(d, 1158, [("one ", WH), ("STANDS", TEAL)], fB(50), a, cx=670)
        ctext(d, 1230, [("one ", WH), ("FLOPS", RED)], fB(50), a, cx=670)
        tag(d, t, tip(t, "A"), -120, -190, [("STANDS", TEAL)], fB(48), fade(t, T_STAND - 0.1, T1 + 0.3), TEAL)
        tag(d, t, tip(t, "B"), 170, -420, [("FLOPS", RED)], fB(48), fade(t, T_FLOPS - 0.1, T1 + 0.3), RED, ymax=1170)
    elif t < T2:
        a = fade(t, T1, T2); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("Why does one ", WH), ("STAND", TEAL), ("?", WH)], fB(56), a)
        for k, (tt, txt) in enumerate(((T_A, "harder steel"), (T_B, "a spring in the case"), (T_C, "its shape"))):
            pill(d, 478, 1000 + k * 96, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(40), fade(t, tt - 0.1, T2))
    elif t < T3:
        fa = fade(t, T_ONE2 - 0.1, T3); fc = fade(t, T_CURVED2 - 0.15, T3)
        trace(d, section_line(t, BENCH_Z[0], 0.0), fa, RED); trace(d, section_line(t, BENCH_Z[1], DEPTH), fc, TEAL)
        pf = project(t, (BENCH_X, BENCH_Y + BW / 2, BENCH_Z[0])); pc = project(t, (BENCH_X, BENCH_Y + BW / 2, BENCH_Z[1]))
        if pf: tag(d, t, (BENCH_X, BENCH_Y + BW / 2, BENCH_Z[0]), 40, 60, [("FLAT", RED)], fB(48), fa, RED)
        if pc: tag(d, t, (BENCH_X, BENCH_Y + BW / 2, BENCH_Z[1]), 40, -150, [("CURVED", TEAL)], fB(48), fc, TEAL)
        a = fade(t, T2, T3); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("slice across: ", WH), ("the SHAPE", GOLD)], fB(54), a)
    elif t < T4:
        trace(d, section_line(t, BENCH_Z[0], 0.0), fade(t, T3, T4), RED, 5)
        a = fade(t, T3, T4); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("FLAT: only ", WH), ("0.15 mm", GOLD), (" of steel", WH)], fB(52), a)
        p0 = project(t, (BENCH_X, BENCH_Y - BW / 2 + 0.004, BENCH_Z[0] + BT / 2)); p1 = project(t, (BENCH_X, BENCH_Y - BW / 2 + 0.004, BENCH_Z[0] - BT / 2))
        fd = fade(t, T_POINT - 0.15, T4)
        if p0 and p1 and fd > 0:
            x = p0[0]; arrow_v(d, x, p0[1] - 90, p0[1] - 4, fd); arrow_v(d, x, p1[1] + 90, p1[1] + 4, fd)
            pill(d, x + 30, p0[1] - 170, [("0.15 mm", GOLD)], fB(50), fd, out=GOLD)
    elif t < T5:
        trace(d, section_line(t, BENCH_Z[1], DEPTH), fade(t, T4, T5), TEAL, 6)
        a = fade(t, T4, T5); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("CURVED: same steel, ", WH), ("3 mm", GOLD), (" deep", WH)], fB(50), a)
        pe = project(t, (BENCH_X - 0.002, BENCH_Y - BW / 2 + 0.0005, BENCH_Z[1])); pb = project(t, (BENCH_X - 0.002, BENCH_Y, BENCH_Z[1] - DEPTH))
        fd = fade(t, T_THREE - 0.15, T5)
        if pe and pb and fd > 0:
            x = max(110, pe[0] - 10); d.line([(pb[0], pb[1]), (x - 20, pb[1])], fill=GOLD + (int(190 * fd),), width=3); d.line([(pe[0], pe[1]), (x - 20, pe[1])], fill=GOLD + (int(190 * fd),), width=3)
            arrow_v(d, x, pe[1], pb[1], fd); pill(d, x + 30, pe[1] - 120, [("3 mm", GOLD)], fB(50), fd, out=GOLD)
        fs = fade(t, T_FOUR - 0.1, T5, 0.12)
        if fs > 0:
            sc_ = 1.0 + 0.10 * max(0.0, 1 - (t - T_FOUR) / 0.35)
            panel(d, (120, 1050, 840, 1230), fs, GOLD)
            ctext(d, 1062, [("≈ ", GOLD), ("450×", GOLD)], fB(int(84 * sc_)), fs)
            ctext(d, 1170, [("stiffer to bend · this model", WH)], fB(40), fs)
    elif t < T6:
        if t < T_CUT5:
            a = fade(t, T5, T_CUT5); panel(d, (60, 312, 900, 420), a)
            ctext(d, 322, [("push it ", WH), ("TOO FAR", RED), ("…", WH)], fB(56), a)
        else:
            kp = blade_pt(t, "A", ext(t, "A") - FOLD_A)
            tag(d, t, kp, 120, -160, [("curve ", WH), ("FLATTENS", RED)], fB(44), fade(t, T_FLAT5 - 0.05, T_FOLDS + 0.1), RED)
            tag(d, t, kp, 120, -60, [("FOLDS", RED)], fB(56), fade(t, T_FOLDS - 0.05, T6), RED, ymin=330)
    elif t < T7:
        a = fade(t, T6, T7); panel(d, (60, 312, 900, 420), a)
        ctext(d, 322, [("flat ", GOLD), ("→ it ", WH), ("rolls up", TEAL)], fB(56), a)
        bx, by, bz = case_base("A")
        tag(d, t, (bx + SPOOL[0] - RC * 0.7, by - BW / 2, bz + SPOOL[1] + RC * 0.7), 60, 230, [("flat on the reel", GOLD)], fB(42), fade(t, T6 + 0.3, T7), GOLD)
        e = ext(t, "A")
        if e > 0.02: tag(d, t, (bx + min(e, 0.05) * 0.6, by - BW / 2, bz + MOUTH_Z), -380, -230, [("curved outside", TEAL)], fB(42), fade(t, T_ROLLS - 0.1, T7), TEAL)
    elif t < T8:
        a = fade(t, T_ANS - 0.15, T8); panel(d, (60, 252, 900, 420), a, GOLD)
        ctext(d, 262, [("C · ", GOLD), ("ITS SHAPE ", WH), ("✓", TEAL)], fB(62), a)
        ctext(d, 344, [("a curve keeps the steel far apart", GR)], fB(40), a)
        fq = fade(t, T_TRY - 0.15, T8 + 0.2)
        if fq > 0: pill(d, 480, 1070, [("PAPER GUTTER", GOLD), (" → how far", WH)], fB(46), fq, center=True); pill(d, 480, 1156, [("can it reach?", WH)], fB(46), fq, center=True)
    if t >= T8:
        a = fade(t, T8, DUR + 1, 0.3)
        d.rounded_rectangle((70, 312, 890, 760), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 336, [("Your turn: ", GR), ("PAPER GUTTER", GOLD)], fB(44), a)
        ctext(d, 400, [("how far can it reach?", WH)], fB(46), a)
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 486, [("Thank you for watching!", WH)], fB(48), ah)
        if ah > 0.01: heart(d, 480, 600, 30 * (1 + 0.08 * math.sin((t - T8) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 660, [("Like & follow for more puzzles", GR)], fB(34), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES[::-1] if a_ <= t < b_), None)
    if note:
        f = fI(28); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1448, 480 + tw / 2 + 18, 1494], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1340
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def audio():
    from scipy.io import wavfile
    sr = 48000; n = int(DUR * sr)
    ev = [(c - 0.10, "whoosh", {"dur": 0.3}, 0.02) for c in HARD]
    # blade ratchet: one soft tick per 4 mm of blade paid out or wound in (both cases where visible), louder when fast
    for w in "AB":
        acc = 0.0; prev = ext(0, w)
        for x in np.arange(0, DUR, 1 / 600):
            if w == "B" and not show_b(x): prev = ext(x, w); continue
            e = ext(x, w); dv = abs(e - prev); prev = e
            if dv > 0.02: continue                      # shot change, not motion
            acc += dv
            if acc >= 0.004 and not (T2 <= x < T5):
                sp = dv * 600; acc = 0.0
                ev.append((x, "gear_tick", {"size": 0.55 if w == "A" else 0.7}, min(0.30, 0.05 + 0.07 * sp)))
    ev += [(T_KINK0 + 0.08, "metal_hit", {"size": 0.08, "hardness": 0.6}, 0.35), (T_KINK0 + 0.09, "thud", {"mass": 0.08}, 0.12)]   # the curve snaps flat
    ev += [(T_KINK1 + 0.05, "whoosh", {"dur": 0.6}, 0.05)]
    ev += [(T7 - 0.25, "metal_hit", {"size": 0.15, "hardness": 0.9}, 0.32), (T7 - 0.25, "thud", {"mass": 0.12}, 0.15)]           # hook stops at the mouth
    sfx.track(DUR, ev, f"{D}/sfx.wav")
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
        os.makedirs(f"{D}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else "hi"
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D}/{sd}/s_{float(s):05.2f}.png"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
