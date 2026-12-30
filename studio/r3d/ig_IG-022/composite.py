"""Composite IG-022 '23 people: is a shared birthday more likely than not?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): question + A/B, people / pairs counters with gold rings
on the counted pins, date tag of the newest marble, MATCH ring on 15 Apr, live gauge value next to the gold bar, 30 / 50 people
results, answer card, 'your birthday' tags, follow-up question, thank-you; karaoke captions; honesty notes (model assumptions,
one random example). Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (thread stretch rustle, marble landings
on beech = wooden tocks + small bounce ticks, ceramic click when marble 23 lands on marble 19, gauge bar slide, soft cut whooshes),
NO music, loudnorm -14 LUFS. python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic22"); W_, H_ = 1080, 1920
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

T_DONT = wt(2, "don't"); T_COUNTP = wt(2, "count", 1)
T_TIME = wt(3, "time"); T_TAKEN = wt(4, "chance")
T_PCT = wt(5, "percent")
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


def scr(t, p):
    q = project(t, p); return q if q is not None else (-999, -999)


def ring(d, t, c, r, z, col, a, w=6):
    if a <= 0.004: return
    pts = [project(t, (c[0] + r * math.cos(u), c[1] + r * math.sin(u), z)) for u in np.linspace(0, 2 * math.pi, 90)]
    if any(p is None for p in pts): return
    d.line(pts + [pts[0]], fill=INK + (int(120 * a),), width=w + 5); d.line(pts + [pts[0]], fill=col + (int(255 * a),), width=w)


def square(d, t, c, h, z, col, a, w=6):
    if a <= 0.004: return
    pts = [scr(t, (c[0] + sx * h, c[1] + sy * h, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    d.line(pts + [pts[0]], fill=INK + (int(120 * a),), width=w + 5); d.line(pts + [pts[0]], fill=col + (int(255 * a),), width=w)


def pairs_done(t): return sum(1 for k in range(253) if thread_grow(t, k) >= 0.999)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    # ---- hook: question + A / B (frame 0 already showing the question)
    if t < VOICE[2]:
        a = 1.0 if t < VOICE[2] - 0.25 else fade(t, 0, VOICE[2])
        d.rounded_rectangle((120, 250, 820, 400), 30, fill=INK + (int(198 * a),))
        ctext(d, 262, [("23 people.", WH), (" Do two", WH)], fB(54), a); ctext(d, 326, [("share a ", WH), ("BIRTHDAY?", GOLD)], fB(56), a)
        pill(d, 470, 430, [("A", GOLD), ("  more likely than not", WH)], fB(40), fade(t, T_A - 0.15, VOICE[2]), center=True)
        pill(d, 470, 510, [("B", GOLD), ("  no — you'd need ~180", WH)], fB(40), fade(t, T_B - 0.15, VOICE[2]), center=True)
        p = scr(t, (0.0, 0.0, 0.0))
        pill(d, p[0], p[1] - 30, [("each thread = ", WH), ("1 pair", TEAL)], fB(36), fade(t, T_CLUE + 0.2, T_A - 0.1), center=True)
        pill(d, p[0], p[1] - 30, [("365 ÷ 2 ≈ 183?", GR)], fB(38), fade(t, T_180 - 0.2, VOICE[2]), center=True)
    # ---- count people, then pairs
    if VOICE[2] - 0.05 <= t < T_CAL:
        a = fade(t, VOICE[2] - 0.05, T_CAL)
        n = pins_lit(t)
        for k in range(min(n, NP)): ring(d, t, PIN[k], 0.016, PIN_H, GOLD, a * (1 - fade(t, T_COUNTP, T_CAL) * 0.0) * (1.0 if t < T_COUNTP + 0.2 else max(0.0, 1 - (t - T_COUNTP - 0.2) / 0.3)), 5)
        pill(d, 470, 280, [("count PEOPLE: ", WH), (f"{max(n, 0)}", GOLD)], fB(48), fade(t, T_DONT - 0.1, T_COUNTP + 0.3) if t < T_COUNTP + 0.3 else 0.0, center=True)
        if t >= T_COUNTP - 0.1:
            k = pairs_done(t); big = t >= T_253 - 0.1
            pill(d, 470, 280, [("count PAIRS: ", WH), (f"{k}", GOLD if not big else GOLD)], fB(56 if big else 48), fade(t, T_COUNTP - 0.1, T_CAL), center=True, out=GOLD if big else None)
            if k == 253: ctext(d, 372, [("23 × 22 ÷ 2 = ", WH), ("253", GOLD)], fB(44), fade(t, T_253 - 0.05, T_CAL))
    # ---- calendar tray: people counter, newest date, live gauge value, match
    if is_cal(t):
        a = fade(t, T_CAL, T_BACK)
        n = n_landed(t); p = gauge(t)
        la = a * (1 - fade(t, T_MACRO0 + 0.2, T_MACRO1 + 0.6, 0.4))
        if la > 0.01:
            yl = CY + (16 - 0.5) * PITCH + BORDER * 0.5 + 0.015
            for m_ in range(1, 13):
                q = scr(t, (cell_xy(m_, 1)[0], yl, TRAY_T)); f = fB(26); tw = d.textlength(MON[m_ - 1][0], font=f)
                d.text((q[0] - tw / 2, q[1] - 15), MON[m_ - 1][0], font=f, fill=INK + (int(235 * la),))
        pill(d, 470, 262, [("people: ", WH), (f"{n}", GOLD)], fB(46), a * (1 - fade(t, T_MACRO0 + 0.4, T_MACRO1 - 0.2)), center=True)
        if n > 0 and not (T_MACRO0 + 0.4 <= t < T_MACRO1 - 0.2):
            tip = scr(t, (G_X, G_Y0 + p * G_LEN, 0.022))
            if 200 < tip[0] < 1075 and 0 < tip[1] < 1900: pill(d, tip[0] - 210, min(1236, max(330, tip[1] - 26)), [(f"{100 * p:.1f} %", GOLD)], fB(40), a)
        h = scr(t, (G_X, G_Y0 + 0.5 * G_LEN, 0.02))
        pill(d, h[0] - 150, h[1] - 22, [("½", TEAL)], fB(36), fade(t, T_TAKEN - 0.1, T_MACRO0 + 0.3) * a)
        # newest marble's date (first 23 people)
        for k in range(min(n, 23) - 1, -1, -1):
            if t - LAND[k] < 0.55 and k != MATCH_B:
                m_, d_ = DATES[k]; q = scr(t, (*cell_xy(m_, d_), 0.03))
                pill(d, q[0] + 22, q[1] - 66 if q[1] - 66 < 1240 else q[1] - 66 - 2 * 0 - 0 + min(0, 1240 - (q[1] - 66)), [(f"{MON[m_ - 1]} {d_}", WH)], fB(30), fade(t, LAND[k] - 0.02, LAND[k] + 0.55, 0.08))
                break
        if t >= LAND[MATCH_B] - 0.05:
            m_, d_ = DATES[MATCH_A]; c = cell_xy(m_, d_); ma = fade(t, LAND[MATCH_B], T_BACK)
            square(d, t, c, PITCH * 0.55, TRAY_T + 0.001, GOLD, ma, 6)
            q = scr(t, (c[0], c[1] - PITCH * 0.6, TRAY_T))
            pill(d, q[0], q[1] + 14, [("MATCH!", GOLD), (f"  {MON[m_ - 1]} {d_} ×2", WH)], fB(40), fade(t, LAND[MATCH_B], T_MACRO1 - 0.1), center=True, out=GOLD)
        if T_507 - 0.1 <= t < T_BACK:
            pill(d, 470, 262, [("23 people → ", WH), ("50.7 %", GOLD)], fB(52), fade(t, T_507 - 0.1, T_30 - 0.15), center=True, out=GOLD)
            pill(d, 470, 262, [("30 people → ", WH), ("70.6 %", GOLD)], fB(52), fade(t, T_30 - 0.1, T_50 - 0.15), center=True)
            pill(d, 470, 262, [("50 people → ", WH), ("97.0 %", GOLD)], fB(52), fade(t, T_50 - 0.1, T_BACK), center=True)
        na = fade(t, T_CAL + 0.2, T_BACK) * (1 - fade(t, T_MACRO0, T_MACRO1))
        if na > 0.01:
            f = fI(30); l1, l2 = "model: 365 equally likely days, 29 Feb ignored", "marbles = one random example"
            tw = max(d.textlength(l1, font=f), d.textlength(l2, font=f))
            d.rounded_rectangle([470 - tw / 2 - 18, 1290, 470 + tw / 2 + 18, 1384], radius=20, fill=INK + (int(180 * na),))
            ctext(d, 1296, [(l1, GR)], f, 0.95 * na); ctext(d, 1340, [(l2, GR)], f, 0.95 * na)
    # ---- back at the table: answer, your birthday, follow-up, thank-you
    if t >= T_BACK:
        a = fade(t, T_BACK, DUR + 1, 0.3)
        pill(d, 470, 262, [("Answer: ", WH), ("A", GOLD), ("  ·  50.7 %", WH)], fB(50), fade(t, T_ANSWER - 0.15, T_YOUR - 0.1), center=True, out=GOLD)
        q = scr(t, (PIN[YOU][0], PIN[YOU][1] + 0.05, 0.1))
        pill(d, q[0], q[1] - 70, [("YOUR birthday", GOLD)], fB(36), fade(t, T_YOUR - 0.1, CTA), center=True)
        if t >= T_YOUR - 0.1 and t < CTA:
            k = sum(1 for j in range(1, NP) if thread_grow(t, PAIRS.index((0, j))) >= 0.999)
            pill(d, 470, 262, [("pairs with YOU: ", WH), (f"{k}", GOLD), (" of 253", GR)], fB(46), fade(t, T_YOUR - 0.1, T_253B - 0.15), center=True)
            pill(d, 470, 262, [("50 % needs ", WH), ("253 others", GOLD)], fB(50), fade(t, T_253B - 0.1, T_WHY - 0.15), center=True, out=GOLD)
            pill(d, 470, 262, [("Why so ", WH), ("many?", GOLD)], fB(58), fade(t, T_WHY - 0.1, CTA), center=True, out=GOLD)
        if t >= CTA - 0.1:
            pill(d, 470, 498, [("Why so ", WH), ("many?", GOLD), ("  Tell us below", GR)], fB(40), fade(t, CTA + 0.05, DUR + 1, 0.3), center=True, out=GOLD)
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
    rng = np.random.default_rng(22); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.08, "whoosh", {"dur": 0.28}, 0.012) for c in CUTS]
    for k in range(NB):            # landing + bounce ticks (bounce times from motion.marble: e = 0.30)
        tl = LAND[k]; v = 9.81 * T_FALL * E_BOUNCE; tb = tl; g = 0.10 if k < 30 else 0.07
        if k == MATCH_B: ev += [(tl, "glass_ping", {"size": 0.5}, 0.05), (tl, "thud", {"mass": 0.03}, 0.08)]
        else: ev += [(tl, "thud", {"mass": 0.03}, g), (tl + 0.002, "gear_tick", {"size": 0.25}, g * 0.35)]
        for _ in range(2):
            tb += 2 * v / 9.81; v *= E_BOUNCE; g *= 0.35; ev.append((tb, "gear_tick", {"size": 0.25}, g))
    ev.append((T_CLUE, "gear_tick", {"size": 0.3}, 0.03))
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.55
    # thread stretch rustle: noise following how many threads are growing right now
    fr_ = band(rng.normal(0, 1, n), sr, 1500, 8000); fr_ /= np.max(np.abs(fr_))
    def growing(x):
        if is_cal(x): return 0.0
        return min(1.0, sum(1 for k in range(253) if 0.02 < thread_grow(x, k) < 0.98 or 0.02 < thread_teal(x, k) < 0.98) / 6.0)
    buf += fr_ * env(tt, growing) * 0.10
    # gauge bar slide: soft wood friction while the bar moves
    sl = band(rng.normal(0, 1, n), sr, 400, 3000); sl /= np.max(np.abs(sl))
    def moving(x): return min(1.0, abs(gauge(x + 0.01) - gauge(x)) / 0.01 / 0.25) if is_cal(x) else 0.0
    buf += sl * env(tt, moving) * 0.06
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
