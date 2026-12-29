"""Composite IG-014 'A stopped clock or a slow clock — which is right more often?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): A/B tags, match flashes (gold ring around the dial), day counter and
lag arc (gold, from 12 back to B's hour hand), turn counter and 12:1 in the cutaway, formula 720 / 10 = 72, score 730 vs about 5, follow-up
question, thank-you; karaoke captions. Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (quartz tick on every step of clock B's
second hand, soft mechanical whirr while the teal true-time hands sweep, a click per day in the day counter, gear ratchet texture in the
cutaway, a chime on every match), NO music, loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic14"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
TEAL_D = (50, 143, 131)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[7]; CHUNKS = []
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


T_A, T_B = wt(1, "A"), wt(1, "B")
T_TWICE = wt(2, "twice"); T_RIGHT = wt(2, "Right")
T_ONEDAY, T_MONTH = wt(3, "one"), wt(3, "month")
T_GEARS, T_TWELVE, T_REPEATS = wt(4, "gears"), wt(4, "twelve"), wt(4, "repeats")
T_BEHIND, T_720, T_72 = wt(5, "behind"), wt(5, "seven"), wt(5, "seventy")
T_WINS, T_730, T_FIVE = wt(6, "wins"), wt(6, "seven"), wt(6, "five")
T_CARROLL, T_TURN, T_BACK = wt(7, "Lewis"), wt(7, "Your"), wt(7, "backwards")
T_THANK, T_LIKE = wt(8, "Thank"), wt(8, "Like")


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
    d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + f.size + 16], radius=18, fill=INK + (int(220 * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def dial_ring(d, t, clk, r, col, a, w=8):
    """circle on the dial plane of a clock (projected)"""
    if a <= 0.004: return
    pts = [project(t, dial_pt(clk, r, u, 0.012)) for u in np.linspace(0, 2 * math.pi, 120)]
    if any(p is None for p in pts): return
    d.line(pts + [pts[0]], fill=INK + (int(150 * a),), width=w + 6); d.line(pts + [pts[0]], fill=col + (int(255 * a),), width=w)


def lag_arc(d, t, ang, a):
    """gold sector on clock B: from 12 back (anticlockwise) to the slow hour hand = how far behind the clock is"""
    if a <= 0.004 or ang < 1e-3: return
    n = max(3, int(ang / 0.04)); r0, r1 = 0.040, 0.062
    outer = [project(t, dial_pt("B", r1, -u, 0.0102)) for u in np.linspace(0, ang, n)]
    inner = [project(t, dial_pt("B", r0, -u, 0.0102)) for u in np.linspace(ang, 0, n)]
    if any(p is None for p in outer + inner): return
    d.polygon(outer + inner, fill=GOLD + (int(150 * a),)); d.line(outer, fill=GOLD + (int(255 * a),), width=4)


def fmt_lag(m):
    m = int(round(m))
    if m < 60: return f"{m} min"
    h, r = divmod(m, 60); return f"{h} h" if r == 0 else f"{h} h {r:02d} min"


def label(t):
    if t < T2: return ""
    if t < T3: return "TIME-LAPSE · teal hands = true time"
    if t < T4: return "TIME-LAPSE · the same moment (12:00) every day"
    if t < T5: return "CUTAWAY · dial and second hand removed · fast-forward"
    if t < T6: return "TIME-LAPSE · the same moment (12:00) every day"
    if t < CTA: return ""
    return ""


NOTES = [(T2, T3, "model: clock A stopped at 10:10:37 · teal hands = the true time"),
         (T3, T4, "model: clock B loses exactly 10 min every 24 h · 12-hour dial"),
         (T4, T5, "3D model of the motion work: 12/36 and 10/40 teeth (illustrative) → 12 : 1"),
         (T5, T6, "right again when 12 h = 720 min behind: 720 ÷ 10 = 72 days")]


def gap_caption_y(t):
    """caption y in the two-clock shots: centred in the wall gap between the clocks"""
    pa, pb = project(t, dial_pt("A", R_CASE, math.pi, 0.0)), project(t, dial_pt("B", R_CASE, 0.0, 0.0))
    if pa is None or pb is None: return 930
    return (pa[1] + pb[1]) / 2 - 40


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    two = t < T2 or t >= T6
    if t < T2:
        panel(d, (60, 252, 900, 418), 1.0 if t < T2 - 0.2 else fade(t, 0, T2))
        ctext(d, 262, [("STOPPED", RED), (" or ", WH), ("SLOW", GOLD), ("?", WH)], fB(66), 1.0 if t < T2 - 0.2 else fade(t, 0, T2))
        ctext(d, 344, [("Which is right more often?", WH)], fB(50), 1.0 if t < T2 - 0.2 else fade(t, 0, T2))
        pa, pb = project(t, dial_pt("A", R_CASE + 0.02, math.pi / 2, 0)), project(t, dial_pt("B", R_CASE + 0.02, math.pi / 2, 0))
        aa = 1.0 if t < 0.02 else fade(t, 0, T2)
        if pa: pill(d, pa[0] + 4, pa[1] - 74, [("A", GOLD)], fB(64), aa); pill(d, pa[0] + 4, pa[1] + 14, [("STOPPED", RED)], fB(38), aa)
        if pb: pill(d, pb[0] + 4, pb[1] - 74, [("B", GOLD)], fB(64), aa); pill(d, pb[0] + 4, pb[1] + 14, [("−10 min", GOLD)], fB(38), aa); pill(d, pb[0] + 4, pb[1] + 76, [("a day", WH)], fB(34), aa)
    elif t < T3:
        a = fade(t, T2, T3); panel(d, (60, 312, 900, 470), a)
        n = (1 if t >= M1_T - 0.02 else 0) + (1 if t >= M2_T - 0.02 else 0)
        ctext(d, 322, [("A", GOLD), (" · stopped at ", WH), ("10:10", RED)], fB(54), a)
        ctext(d, 396, [("right: ", WH), (f"{n}×", GOLD), (" in one day" if n == 2 else "", WH)], fB(50), a)
        for mt in (M1_T, M2_T):
            fa = fade(t, mt - 0.05, mt + (0.55 if mt == M1_T else 0.9), 0.12)
            if fa > 0:
                dial_ring(d, t, "A", R_DIAL + 0.004 + 0.006 * (t - mt + 0.05), GOLD, fa, 9)
                c = project(t, dial_pt("A", 0.0, 0, 0.02))
                if c: pill(d, c[0], c[1] + 150, [("RIGHT!", GOLD)], fB(54), fa, center=True)
    elif t < T4 or T5 <= t < T6:
        st = clock_B(t); dd = st.get("day", 0.0); lag_arc_v = st.get("lag", 0.0); lag = 10.0 * math.floor(dd + 1e-6)
        a = fade(t, T3, T4) if t < T4 else fade(t, T5, T6); panel(d, (60, 312, 900, 470), a)
        ctext(d, 322, [("DAY ", WH), (f"{int(math.floor(dd + 1e-6))}", GOLD)], fB(60), a)
        matched = t >= D72_T - 0.03 and t >= T5
        ctext(d, 400, ([("clock B: ", WH), (fmt_lag(lag), RED), (" behind", WH)] if not matched else [("12 h behind = ", WH), ("looks RIGHT", GOLD)]), fB(46), a)
        lag_arc(d, t, TWO_PI * lag_arc_v / 720.0 if lag_arc_v < 719.5 else 0.0, a * 0.95)
        if t >= T5:
            fa = fade(t, D72_T - 0.05, T6, 0.12)
            if fa > 0:
                rr = R_DIAL + 0.004 + 0.006 * min(1.0, t - D72_T + 0.05); dial_ring(d, t, "B", rr, GOLD, fa if t < D72_T + 1.0 else 0.75 * fa, 9)
            fb_ = fade(t, T_72 - 0.15, T6)
            if fb_ > 0: pill(d, 480, 1196, [("720 min ÷ 10 min/day = ", WH), ("72 days", GOLD)], fB(44), fb_, center=True)
    elif t < T5:
        a = fade(t, T4, T5); panel(d, (60, 312, 900, 470), a)
        st = clock_B(t); m0 = hands(420.0)[1]; turns = (st["m_total"] - m0) / TWO_PI
        ctext(d, 322, [("minute hand: ", WH), (f"{int(math.floor(turns + 1e-6))}", TEAL), (" turns", WH)], fB(50), a)
        nt = int(math.floor(turns + 1e-6)); ctext(d, 396, [("hour hand: ", WH), (f"{nt}/12" if nt < 12 else "1", GOLD), (" turn", WH)], fB(50), a)
        fb_ = fade(t, T_TWELVE - 0.15, T5)
        if fb_ > 0: pill(d, 480, 1196, [("36/12 × 40/10 = ", WH), ("12 : 1", GOLD)], fB(46), fb_, center=True)
        # gear tags (projected): hour wheel rim and the minute wheel arbor
        pa_ = project(t, (MW_TAG[0], CLK_Y + 0.0125, ZB + MW_TAG[1])); pb_ = project(t, (HW_TAG[0], CLK_Y + 0.0085, ZB + HW_TAG[1]))
        ga = fade(t, T_GEARS - 0.1, T5)
        if pb_: pill(d, pb_[0] - 250, pb_[1] - 120, [("hour wheel · 40", GOLD)], fB(36), ga)
        if pa_: pill(d, min(pa_[0] + 10, 882 - d.textlength("minute wheel · 36/10", font=fB(36))), pa_[1] + 90, [("minute wheel · 36/10", WH)], fB(36), ga)
    elif t < CTA:
        a = fade(t, T6, CTA); panel(d, (60, 252, 900, 360), fade(t, T_WINS - 0.15, CTA))
        ctext(d, 262, [("STOPPED", RED), (" clock wins", WH)], fB(56), fade(t, T_WINS - 0.15, CTA))
        pa, pb = project(t, dial_pt("A", R_CASE + 0.02, math.pi / 2, 0)), project(t, dial_pt("B", R_CASE + 0.02, math.pi / 2, 0))
        if pa: pill(d, pa[0] + 4, pa[1] - 74, [("A", GOLD)], fB(64), a); pill(d, pa[0] + 4, pa[1] + 14, [("730×", GOLD)], fB(54), fade(t, T_730 - 0.15, CTA)); pill(d, pa[0] + 4, pa[1] + 96, [("a year", WH)], fB(34), fade(t, T_730 - 0.15, CTA))
        if pb: pill(d, pb[0] + 4, pb[1] - 74, [("B", GOLD)], fB(64), a); pill(d, pb[0] + 4, pb[1] + 14, [("≈5×", GOLD)], fB(54), fade(t, T_FIVE - 0.15, CTA)); pill(d, pb[0] + 4, pb[1] + 96, [("a year", WH)], fB(34), fade(t, T_FIVE - 0.15, CTA))
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 312, 890, 820), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 334, [("Lewis Carroll's puzzle, 1898", GR)], fB(36), fade(t, T_CARROLL - 0.1, DUR + 1, 0.3))
        ctext(d, 394, [("Your turn: a clock that", WH)], fB(48), fade(t, T_TURN - 0.1, DUR + 1, 0.3))
        ctext(d, 456, [("runs ", WH), ("BACKWARDS", GOLD)], fB(62), fade(t, T_BACK - 0.25, DUR + 1, 0.3))
        ctext(d, 532, [("how often is it right?", WH)], fB(48), fade(t, T_BACK + 0.2, DUR + 1, 0.3))
        ctext(d, 616, [("Thank you for watching!", WH)], fB(44), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 718, 28 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 764, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1452, 480 + tw / 2 + 18, 1490], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = gap_caption_y(t) if two else 1340
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


# tag anchor points of the motion work (local dial coords x, y -> world x = x, z = ZB + y)
MW_TAG = (MWX + 0.016 * math.cos(PHI), MWY + 0.016 * math.sin(PHI))
HW_TAG = (-0.016 * math.cos(PHI), -0.016 * math.sin(PHI))


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def env(tt, fn):
    ts = tt[::480]; e = np.array([fn(x) for x in ts]); return np.interp(tt, ts, e)


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(14); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.10, "whoosh", {"dur": 0.3}, 0.02) for c in HARD]
    # quartz ticks: every step of clock B's second hand while it runs in real time (shots 1-2 and from T6)
    for k in range(0, int(T3) + 1): ev.append((k + 0.012, "gear_tick", {"size": 0.12}, 0.16 if k < T2 else 0.07))
    for k in range(0, int(DUR - T6) + 1): ev.append((T6 + k + 0.012, "gear_tick", {"size": 0.12}, 0.16))
    # chimes on every match
    for mt in (M1_T, M2_T, D72_T): ev.append((mt, "glass_ping", {"size": 0.22}, 0.22))
    # a soft click for every counted day
    prev = 0
    for x in np.arange(T3, T6, 1 / 240):
        dd = day_B(x)
        if dd is None: continue
        if int(dd + 1e-6) > prev and (x < T4 or x >= T5):
            if int(dd + 1e-6) - prev >= 1: ev.append((x, "gear_tick", {"size": 0.06}, 0.045))
            prev = int(dd + 1e-6)
        if T5 <= x and prev < 30: prev = 30
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.6
    # soft mechanical whirr while the teal hands sweep (shot 2) and while the motion work turns (shot 4), speed-following
    whirr = band(rng.normal(0, 1, n), sr, 400, 3500); whirr /= np.max(np.abs(whirr))
    def spd_A(x):
        if not (T2 <= x < T3): return 0.0
        g0, g1 = ghost_A(x), ghost_A(x + 0.02)
        return 0.0 if g0 is None or g1 is None else min(1.0, abs(g1 - g0) / 0.02 / 330.0)
    def spd_G(x):
        if not (T4 <= x < T5): return 0.0
        return min(1.0, abs(clock_B(x + 0.02)["m_total"] - clock_B(x)["m_total"]) / 0.02 / (TWO_PI * 2.4))
    ea = env(tt, spd_A); eg = env(tt, spd_G)
    am = 0.55 + 0.45 * np.sin(TWO_PI * 22 * tt) ** 2                # tooth-rate flutter
    buf += whirr * ea * am * 0.10
    # cutaway: tooth ratchet of the cannon pinion (12 teeth per minute-hand turn), quiet
    ratch = np.zeros(n); last = None
    for x in np.arange(T4, T5, 1 / 960):
        k = math.floor(clock_B(x)["m_total"] / (TWO_PI / 12))
        if last is not None and k != last:
            i = int(x * sr); tk = sfx.gear_tick(0.05)[: int(0.03 * sr)]; ratch[i:i + len(tk)] += tk[: n - i] * 0.35
        last = k
    buf += ratch * 0.18 + whirr * eg * am * 0.06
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
