"""Composite IG-016 'Two equal cookies — why does one look bigger?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): question + A/B/C tags, gold/teal outline rings on the centre
cookies, edge guides to the ruler (60 mm = 60 mm), 'next to GIANTS / MINIS' tags, Ebbinghaus name card, plate tags, follow-up question,
thank-you; karaoke captions. Compact, light panels (ChatGPT 29.12 feedback: no big repeated dark title panels).
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (cookies sliding on linen = friction noise following the real slide
speed, soft taps when a cookie lands on the stack / the table / a plate, a faint ceramic tick on the plates), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic16"); W_, H_ = 1080, 1920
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

T_BOTTOM0 = wt(0, "bottom"); T_MOST = wt(1, "most"); T_BIGGER1 = wt(1, "bigger")
T_SAME2 = wt(2, "same"); T_PERFECT = wt(3, "perfect"); T_SIXTY = wt(3, "sixty")
T_GIANTS = wt(4, "giants"); T_MINIS = wt(4, "minis"); T_COMP = wt(4, "comparison")
T_EBB = wt(5, "Ebbinghaus"); T_PORTION = wt(5, "portion"); T_BIGGERP = wt(5, "bigger")
T_MOONW = wt(6, "moon"); T_HORIZON = wt(6, "horizon")
T_THANK = wt(7, "Thanks"); T_LIKE = wt(7, "Like")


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
    x = max(40, min(x, 905 - tw))
    d.rounded_rectangle([x - 16, y - 8, x + tw + 16, y + f.size + 14], radius=18, fill=INK + (int(alpha * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def ring(d, t, c, r, z, col, a, w=7):
    """circle of radius r (m) around world point c at height z (projected)"""
    if a <= 0.004: return
    pts = [project(t, (c[0] + r * math.cos(u), c[1] + r * math.sin(u), z)) for u in np.linspace(0, 2 * math.pi, 140)]
    if any(p is None for p in pts): return
    d.line(pts + [pts[0]], fill=INK + (int(120 * a),), width=w + 5); d.line(pts + [pts[0]], fill=col + (int(255 * a),), width=w)


def scr(t, p):
    q = project(t, p); return q if q is not None else (-999, -999)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    side = is_side(t)
    # ---- hook: question + A / B / C (frame 0 already showing everything)
    if t < VOICE[2]:
        a = 1.0 if t < VOICE[2] - 0.25 else fade(t, 0, VOICE[2])
        d.rounded_rectangle((150, 250, 790, 392), 30, fill=INK + (int(196 * a),))
        ctext(d, 260, [("Which middle cookie", WH)], fB(54), a); ctext(d, 322, [("is ", WH), ("BIGGER?", GOLD)], fB(56), a)
        p1, p2 = scr(t, (G1[0] - R_C - 0.010, G1[1], H_C)), scr(t, (G2[0] - 0.068, G2[1], H_C))
        pill(d, p1[0] - 96, p1[1] - 34, [("A", GOLD)], fB(54), a); pill(d, p2[0] - 96, p2[1] - 34, [("B", GOLD)], fB(54), a)
        pill(d, 470, 412, [("A", GOLD), (" top  ·  ", WH), ("B", GOLD), (" bottom  ·  ", WH), ("C", GOLD), (" same", WH)], fB(36), fade(t, T_BOTTOM0 - 0.6, VOICE[2]), center=True)
        if t >= T_MOST - 0.1:
            fa = fade(t, T_MOST - 0.1, VOICE[2] - 0.3); ring(d, t, G2, R_C + 0.004, H_C, GOLD, fa, 6)
            p = scr(t, (G2[0] + 0.07, G2[1], 0)); pill(d, p[0] + 6, p[1] - 30, [("looks bigger?", GOLD)], fB(36), fade(t, T_BIGGER1 - 0.1, VOICE[2] - 0.3))
    # ---- neighbours gone: same?
    if VOICE[2] - 0.1 <= t < T_SIDE:
        a = fade(t, T_SAME2 - 0.2, T_SIDE)
        for c in (G1, G2): ring(d, t, c, R_C + 0.003, H_C, TEAL, a * (1.0 if t < T_SLIDE + 0.2 else 0.0), 6)
        pill(d, 470, 300, [("same?", TEAL)], fB(52), a * (1.0 if t < T_SLIDE + 0.3 else fade(t, 0, T_SLIDE + 0.5)), center=True)
        pill(d, 470, 300, [("lift it on top", WH)], fB(46), fade(t, T_SLIDE + 0.35, T_SIDE), center=True)
    # ---- side macro: edge guides to the ruler, 60 mm = 60 mm
    if side:
        a = fade(t, T_SIDE, T_BACK)
        for xx in (-R_C, R_C):
            p0, p1 = scr(t, (G1[0] + xx, G1[1], 2 * H_C + 0.002)), scr(t, (G1[0] + xx, G1[1] - 0.034, 0.0015))
            ga = fade(t, T_SIDE + 0.25, T_BACK)
            d.line([p0, p1], fill=INK + (int(120 * ga),), width=8); d.line([p0, p1], fill=GOLD + (int(255 * ga),), width=4)
        pill(d, 470, 300, [("C", GOLD), ("  ·  EXACT MATCH", WH)], fB(50), fade(t, T_PERFECT - 0.1, T_BACK), center=True, out=GOLD)
        pill(d, 470, 392, [("60 mm", GOLD), (" = ", WH), ("60 mm", GOLD)], fB(56), fade(t, T_SIXTY - 0.1, T_BACK), center=True)
    # ---- back: neighbours return, giants / minis
    if T_BACK <= t < T_PLATES:
        a = fade(t, T_BACK, T_PLATES)
        ra = fade(t, T_BACK + 0.1, T_RETURN0 + 0.3)
        for c in ((G1[0], G1[1]), mover(t)[:2]): ring(d, t, c, R_C + 0.003, H_C, TEAL, ra * 0.9, 6)
        pill(d, 470, 300, [("same cookies,  new neighbours", WH)], fB(40), fade(t, T_RETURN0, T_GIANT), center=True)
        p = scr(t, (G1[0], G1[1] - R_C - 0.004, H_C))
        pill(d, p[0], p[1] + 14, [("next to GIANTS", WH), (" → small", RED)], fB(36), fade(t, T_GIANTS - 0.3, T_MINI + 0.1), center=True)
        p = scr(t, (G2[0], G2[1] + 0.066, 0))
        pill(d, p[0], p[1] - 66, [("next to MINIS", WH), (" → big", GOLD)], fB(36), fade(t, T_MINIS - 0.3, T_NAME + 0.2), center=True)
        if t >= T_NAME - 0.1:
            ea = fade(t, T_EBB - 0.2, T_PLATES)
            pill(d, 470, 286, [("EBBINGHAUS ILLUSION", GOLD)], fB(52), ea, center=True)
            pill(d, 470, 368, [("Hermann Ebbinghaus, 1850–1909", GR)], fI(30), ea, center=True)
    # ---- plates
    if T_PLATES <= t < T_MOON:
        a = fade(t, T_PLATES, T_MOON)
        pill(d, 470, 260, [("same portion,  bigger plate", WH)], fB(40), fade(t, T_PLATES + 0.1, T_MOON), center=True)
        p = scr(t, (P1[0] + PL_BIG * 0.70, P1[1] + PL_BIG * 0.70, 0)); pill(d, p[0] - 60, p[1] - 20, [("28 cm", GR)], fB(34), a)
        p = scr(t, (P2[0] + PL_SMALL * 0.75, P2[1] + PL_SMALL * 0.70, 0)); pill(d, p[0] - 60, p[1] - 20, [("19 cm", GR)], fB(34), a)
        p = scr(t, (P1[0], P1[1] - R_C - 0.006, 0)); pill(d, p[0], p[1] + 8, [("60 mm", GOLD), (" → looks smaller", WH)], fB(32), fade(t, T_BIGGERP - 0.3, T_MOON), center=True)
        p = scr(t, (P2[0], P2[1] - R_C - 0.006, 0)); pill(d, p[0], p[1] + 8, [("60 mm", GOLD)], fB(32), fade(t, T_BIGGERP - 0.3, T_MOON), center=True)
    # ---- ending: follow-up question + thank-you
    if t >= T_MOON:
        a = fade(t, T_MOON + 0.05, DUR + 1, 0.3)
        k = smooth((t - (T_MOONW - 0.45)) / 0.35)                       # panel grows from a small pill to the full question card
        y1 = lerp(346, 560, k); x0, x1 = lerp(300, 110, k), lerp(640, 830, k)
        d.rounded_rectangle((x0, 270, x1, y1), 36 if k > 0.3 else 24, fill=INK + (int(205 * a),), outline=GOLD + (int(200 * a),), width=3)
        ctext(d, 290, [("Next puzzle:", GR)], fB(38), a)
        ctext(d, 346, [("Why does the ", WH), ("MOON", GOLD)], fB(52), fade(t, T_MOONW - 0.3, DUR + 1, 0.3))
        ctext(d, 414, [("look huge near the", WH)], fB(48), fade(t, T_MOONW - 0.1, DUR + 1, 0.3))
        ctext(d, 476, [("horizon?", GOLD)], fB(52), fade(t, T_HORIZON - 0.15, DUR + 1, 0.3))
        if t >= CTA - 0.1:
            b = fade(t, T_THANK - 0.1, DUR + 1, 0.3)
            d.rounded_rectangle((170, 590, 770, 790), 32, fill=INK + (int(200 * b),))
            ctext(d, 606, [("Thank you for watching!", WH)], fB(42), b)
            if b > 0.01: heart(d, 470, 690, 26 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * b)))
            ctext(d, 730, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    # ---- small notes (model / honesty)
    notes = [(T_SIDE, T_BACK, "side view, orthographic: cookies and ruler at the same scale", 1330),
             (T_BACK + 1.4, T_NAME, "not everyone sees the illusion equally strongly", 372)]
    nt = next(((n, y) for a_, b_, n, y in notes if a_ <= t < b_), None)
    if nt:
        note, ny = nt; f = fI(28); tw = d.textlength(note, font=f)
        while tw > 840: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([470 - tw / 2 - 16, ny - 4, 470 + tw / 2 + 16, ny + 36], radius=18, fill=INK + (170,)); ctext(d, ny, [(note, GR)], f, 0.95)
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
    rng = np.random.default_rng(16); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.08, "whoosh", {"dur": 0.28}, 0.012) for c in CUTS]
    # landings: stack, back on the table, cookies onto the plates
    ev += [(T_SLIDE_END - 0.04, "thud", {"mass": 0.05}, 0.10), (T_UNSTACK1 - 0.06, "thud", {"mass": 0.05}, 0.10)]
    for w_ in (1, 2):
        a = T_PLATES + (0.10 if w_ == 1 else 0.40) + 0.55 - 0.02
        ev += [(a, "thud", {"mass": 0.04}, 0.07), (a + 0.004, "glass_ping", {"size": 0.9}, 0.018)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.55
    # friction of cookies sliding on linen: noise whose level follows the summed slide speed of all neighbours (and the mover)
    fr_ = band(rng.normal(0, 1, n), sr, 900, 7000); fr_ /= np.max(np.abs(fr_))
    def speed(x):
        if is_side(x) or x >= T_PLATES: return 0.0
        v = 0.0
        for (grp, k, rx, ry, r, a) in NB:
            v += abs(nb_offset(x + 0.01, grp, k) - nb_offset(x, grp, k)) / 0.01 * (r / 0.03) ** 0.5
        p0, p1 = mover(x), mover(x + 0.01)
        if p0[2] < 0.002 and p1[2] < 0.002: v += math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 0.01
        return min(1.0, v / 0.9)
    e = env(tt, speed); grain = 0.6 + 0.4 * np.abs(band(rng.normal(0, 1, n), sr, 8, 40)) / 0.5
    buf += fr_ * e * np.clip(grain, 0, 1.4) * 0.16
    buf += band(rng.normal(0, 1, n), sr, 80, 900) / 60 * 0.08                          # faint room tone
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
