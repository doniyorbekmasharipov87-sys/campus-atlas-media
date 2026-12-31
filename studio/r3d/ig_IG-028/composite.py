"""Composite IG-028 'How does a click pen remember: out, then in?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (callouts projected through the render camera onto the 3D parts): question, TIP OUT / TIP IN badge (from the real
mechanism state), A/B, cutaway note, spring / refill / rotator / button-teeth labels, 'inside wall, unrolled' map labels
(notch -> tip OUT, channel -> tip IN, +45 deg twists), answer, 90 deg per click + click counter to one full turn, patent note,
follow-up question, thank-you; karaoke captions. Audio = Edge voice (en-US-AndrewNeural, +10 %) + motion-synced SFX (plastic
click pair per click: snap when the teeth twist the rotator at the bottom of the press, click when the fins land in the notch or
the channel; slowed clicks keep the same events; cutaway slide; spring creak), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic28"); W_, H_ = 1080, 1920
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
MAPON = lambda t: map_scale(t) > 0.98


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def tw_(d, parts, f): return sum(d.textlength(s, font=f) for s, _ in parts)


def ctext(d, y, parts, f, a=1.0, cx=470):
    if a <= 0.004: return
    x = cx - tw_(d, parts, f) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def pill(d, x, y, parts, f, a, out=None, center=False, alpha=205):
    if a <= 0.004: return None
    tw = tw_(d, parts, f)
    if center: x = x - tw / 2
    x = max(40, min(x, 905 - tw)); y = max(250, min(y, 1440))
    d.rounded_rectangle([x - 16, y - 8, x + tw + 16, y + f.size + 14], radius=18, fill=INK + (int(alpha * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)
    return (x - tw - 16, y - 8, x + 16, y + f.size + 14)


def callout(d, t, p3, parts, f, a, lx, ly, col=GOLD, out=None):
    if a <= 0.004: return
    q = project(t, p3); box = pill(d, lx, ly, parts, f, a, out=out)
    if q is None or box is None: return
    bx = min(max(q[0], box[0]), box[2]); by = box[3] if q[1] > box[3] else (box[1] if q[1] < box[1] else (box[1] + box[3]) / 2)
    d.line([(bx, by), q], fill=INK + (int(150 * a),), width=7); d.line([(bx, by), q], fill=col + (int(255 * a),), width=3)
    d.ellipse([q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9], fill=col + (int(255 * a),), outline=INK + (int(180 * a),), width=2)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def note(d, lines, a, y):
    if a <= 0.01: return
    f = fI(28); tw = max(d.textlength(l, font=f) for l in lines)
    d.rounded_rectangle([470 - tw / 2 - 18, y, 470 + tw / 2 + 18, y + 10 + 40 * len(lines)], radius=20, fill=INK + (int(170 * a),))
    for k, l in enumerate(lines): ctext(d, y + 6 + 40 * k, [(l, GR)], f, 0.95 * a)


def mp3(th, z, depth=1.0):
    """world point on the unrolled-wall map for (theta, z) of the pen"""
    x, zz = map_xz(th, z); return (x, MAP_Y - depth, zz)


def n_clicks_done(t, first):
    return sum(1 for c in CLICKS[first:first + 4] if t >= c[0] + c[1] + c[2] + c[3] * 0.6)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    zf, phi, P, pr = mech(t); out = state_out(t)
    # ---- hook question
    if t < VOICE[1]:
        a = 1.0 if t < VOICE[1] - 0.25 else fade(t, 0, VOICE[1])
        d.rounded_rectangle((120, 250, 820, 420), 30, fill=INK + (int(215 * a),))
        ctext(d, 262, [("SAME CLICK.", WH)], fB(62), a); ctext(d, 338, [("OPPOSITE ", GOLD), ("RESULT?", WH)], fB(62), a)
    # ---- TIP badge (real state) in the hook and in the mechanism shots
    if t < T_LOOK - 1.0 or (T_PUSH - 0.3 < t < T_HOW - 0.6):
        ba = 1.0 if t < T_LOOK - 1.3 else (fade(t, T_PUSH - 0.3, T_HOW - 0.6) if t > T_PUSH - 0.5 else fade(t, -1, T_LOOK - 1.0))
        if MAPON(t): pill(d, 800, 760, [("TIP ", WH), (("OUT" if out else "IN"), GOLD if out else TEAL)], fB(42), ba, out=(GOLD if out else TEAL), center=True)
        else: pill(d, 470, 1330, [("TIP ", WH), (("OUT" if out else "IN"), GOLD if out else TEAL)], fB(50), ba, out=(GOLD if out else TEAL), center=True)
    # ---- A / B
    if VOICE[1] - 0.15 <= t < VOICE[2]:
        pill(d, 470, 300, [("A", GOLD), ("  a tiny latch flips", WH)], fB(44), fade(t, T_A - 0.15, VOICE[2]), center=True)
        pill(d, 470, 390, [("B", GOLD), ("  a hidden part turns", WH)], fB(44), fade(t, T_B - 0.15, VOICE[2]), center=True)
    # ---- inside: tip end (spring, refill), then rotator / teeth
    if VOICE[2] - 0.05 <= t < T_PUSH:
        pill(d, 470, 262, [("CUTAWAY", TEAL), (" · front half removed", WH)], fB(38), fade(t, T_LOOK + 0.3, T_SPRING - 0.05), center=True)
        tz = zf - REFILL_L; zs = 8.0 + (tz + 20.0 - 8.0) * 0.55
        callout(d, t, (-1.95, 0.0, zs), [("spring", GOLD)], fB(42), fade(t, T_SPRING - 0.1, T_UNDER - 0.1), 90, 700)
        callout(d, t, (1.3, -1.0, tz + 30.0), [("refill", WH)], fB(42), fade(t, T_REFILL - 0.1, T_UNDER - 0.1), 650, 520, col=WH)
        if t >= T_REFILL:
            pa = fade(t, T_REFILL, T_UNDER - 0.1)
            if pa > 0.01:   # 'pushes up' arrow next to the refill
                q = project(t, (3.4, -1.0, tz + 14.0)); q2 = project(t, (3.4, -1.0, tz + 24.0))
                if q and q2:
                    d.line([q, q2], fill=GOLD + (int(255 * pa),), width=9)
                    ang = math.atan2(q2[1] - q[1], q2[0] - q[0]); hd = [q2, (q2[0] - 30 * math.cos(ang - 0.5), q2[1] - 30 * math.sin(ang - 0.5)), (q2[0] - 30 * math.cos(ang + 0.5), q2[1] - 30 * math.sin(ang + 0.5))]
                    d.polygon(hd, fill=GOLD + (int(255 * pa),))
        callout(d, t, (R_HUB * 0.7, -R_HUB * 0.7, zf - 3.0), [("rotator", GOLD)], fB(44), fade(t, T_NOTCHED - 0.1, T_PUSH), 650, 900)
        callout(d, t, (-1.6, -1.6, P + 2.5), [("button", TEAL)], fB(40), fade(t, T_UNDER + 0.3, T_PUSH), 90, 560, col=TEAL)
    # ---- map (unrolled inside wall)
    if MAPON(t) and t < T_HOW - 0.6:
        ma = fade(t, T_MAP1 - 0.05, T_HOW - 0.6)
        q = project(t, (0.0, MAP_Y - 1.0, 97.75))
        if q: pill(d, q[0], q[1] - 22, [("inside wall, ", GR), ("unrolled", WH)], fB(30), ma, center=True)
        if T_PUSH - 0.3 <= t < T_FINS:
            callout(d, t, (-1.4, -1.6, P + 1.0), [("button teeth", TEAL)], fB(38), fade(t, T_PUSH - 0.2, T_FINS), 60, 480, col=TEAL)
            callout(d, t, (R_FIN * math.cos(math.radians(phi - 10)), R_FIN * math.sin(math.radians(phi - 10)) - 0.3, zf - 1.5) if math.sin(math.radians(phi - 10)) < 0 else
                    (R_FIN * math.cos(math.radians(phi + 170)), R_FIN * math.sin(math.radians(phi + 170)) - 0.3, zf - 1.5), [("fin", GOLD)], fB(40), fade(t, T_PUSH, T_FINS), 780, 600)
            pill(d, 720, 480, [("slow motion", GR)], fB(30), fade(t, T_PUSH, T_FINS))
            pill(d, 470, 262, [("① teeth twist ", WH), ("+45°", GOLD)], fB(44), fade(t, T_TEETH - 0.15, T_LETGO - 0.1), center=True, out=GOLD)
            pill(d, 470, 262, [("② slopes twist ", WH), ("+45°", GOLD)], fB(44), fade(t, T_SLOPES - 0.15, T_FINS - 0.05), center=True, out=GOLD)
        if T_FINS - 0.1 <= t < T_ANS:
            callout(d, t, mp3(90.0 - 1.5, B0 + S - 0.15, 0.9), [("NOTCH", GOLD), (" → tip OUT", WH)], fB(34), fade(t, T_NOTCH - 0.25, T_NEXT + 0.2), 50, 955)
            callout(d, t, mp3(180.0, B0 + 3.2, 0.9), [("CHANNEL", TEAL), (" → tip IN", WH)], fB(34), fade(t, T_CHAN - 0.3, T_ANS), 640, 955, col=TEAL)
            pill(d, 720, 480, [("slow motion", GR)], fB(30), fade(t, T_NEXT, T_HIDES2 + 0.3))
    if T_LOOK + 1.0 <= t < T_PUSH:
        note(d, ["cutaway · generic model, not a specific brand"], fade(t, T_LOOK + 1.2, T_PUSH - 0.2), 1300)
    # ---- answer, quarter turn, four clicks
    if T_ANS - 0.1 <= t < T_HOW - 0.3:
        pill(d, 470, 262, [("Answer: ", WH), ("B", GOLD), ("  the rotator turns", WH)], fB(44), fade(t, T_ANS - 0.1, T_QUARTER - 0.1), center=True, out=GOLD)
        pill(d, 470, 262, [("90°", GOLD), (" per click", WH)], fB(56), fade(t, T_QUARTER - 0.1, T_FOUR - 0.9), center=True, out=GOLD)
        pill(d, 470, 470, [("Parker patent US3205863 (filed 1953)", GR)], fB(30), fade(t, T_PARKER - 0.1, T_FOUR - 0.9), center=True)
        if t >= T_FOUR - 0.95:
            k = n_clicks_done(t, 8)
            pill(d, 470, 262, [("clicks ", WH), (f"{k}", GOLD), ("   turn ", WH), (f"{90 * k}°", TEAL)], fB(54), fade(t, T_FOUR - 0.95, T_HOW - 0.3), center=True)
            pill(d, 470, 470, [("4 clicks = ", WH), ("1 full turn", GOLD)], fB(44), fade(t, T_FULL - 0.2, T_HOW - 0.3), center=True, out=GOLD)
    # ---- follow-up and thank-you
    if T_HOW - 0.3 <= t < CTA:
        pill(d, 470, 262, [("How many turns did", WH)], fB(50), fade(t, T_HOW - 0.3, CTA), center=True)
        pill(d, 470, 350, [("YOUR pen make today?", GOLD)], fB(56), fade(t, T_HOW + 0.2, CTA), center=True, out=GOLD)
    if t >= CTA - 0.1:
        pill(d, 470, 498, [("4 clicks = 1 turn. ", GOLD), ("Count yours!", GR)], fB(40), fade(t, CTA + 0.05, DUR + 1, 0.3), center=True, out=GOLD)
        b = fade(t, CTA - 0.1, DUR + 1, 0.3)
        d.rounded_rectangle((170, 260, 770, 460), 32, fill=INK + (int(200 * b),))
        ctext(d, 276, [("Thank you for watching!", WH)], fB(42), b)
        if b > 0.01: heart(d, 470, 360, 26 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * b)))
        ctext(d, 400, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    # ---- karaoke captions (bottom; in the map shots between mechanism and map edge they go below the top labels)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 800: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 470 - tw / 2; y = 1414 if not MAPON(t) else 1440
            if MAPON(t) and ch[0]["start"] < T_HOW - 0.6: y = 362
            d.rounded_rectangle([x - 22, y - 10, x + tw + 22, y + 72], radius=24, fill=INK + (206,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def click_events():
    """(time, kind) of the two click sounds of every click, read from the solved mechanism: snap = rotator starts to turn at the
    bottom of the press; land = fins reach the notch apex / the channel (end of the release twist)"""
    ev = []
    for (c0, tp, th, tr) in CLICKS:
        ts = np.arange(c0, c0 + tp + th + tr + 0.02, 1 / 600.0); ph = np.array([mech(x)[1] for x in ts])
        moving = np.nonzero(np.abs(np.diff(ph)) > 1e-6)[0]
        if len(moving): ev.append((ts[moving[0]], "snap", tp)); ev.append((ts[moving[-1] + 1], "land", tr))
    return ev


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(28); sr = 48000; n = int(DUR * sr)
    ev = [(T_CUT0, "whoosh", {"dur": 0.9}, 0.018), (T_CLOSE0 + 0.05, "whoosh", {"dur": 0.9}, 0.016), (T_CLOSE1 - 0.03, "gear_tick", {"size": 0.5}, 0.04),
          (T_MAP0, "whoosh", {"dur": 0.5}, 0.008), (T_MAPX0, "whoosh", {"dur": 0.45}, 0.008)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5
    def plastic(level, bright, dur=0.035):
        m = int(dur * sr); x = rng.normal(0, 1, m) * np.exp(-np.arange(m) / sr * (180 + 120 * bright))
        x = band(np.pad(x, (0, 600)), sr, 900 + 1200 * bright, 9000)[:m + 600]
        tk = sfx.gear_tick(0.12 + 0.1 * (1 - bright)); tk = tk[:m + 600] if len(tk) >= m + 600 else np.pad(tk, (0, m + 600 - len(tk)))
        y = 0.65 * x / np.max(np.abs(x)) + 0.55 * tk; return level * y / np.max(np.abs(y))
    for tt, kind, d_ in click_events():
        slow = d_ > 0.5
        s = plastic(0.55 if kind == "snap" else 0.95, 0.4 if kind == "snap" else 0.8)
        if slow: s *= 0.8
        i0 = int(tt * sr); j = min(n, i0 + len(s)); buf[i0:j] += s[:j - i0]
    # spring: soft metallic creak while it compresses in the slowed clicks
    for (c0, tp, th, tr) in CLICKS:
        if tp > 0.5:
            m = int((tp + th + tr) * sr); i0 = int(c0 * sr); cr = band(rng.normal(0, 1, m), sr, 2500, 6000)
            e = np.sin(np.linspace(0, math.pi, m)) ** 2; cr = cr / np.max(np.abs(cr)) * e * 0.03; j = min(n, i0 + m); buf[i0:j] += cr[:j - i0]
    buf += band(rng.normal(0, 1, n), sr, 80, 900) / 60 * 0.08                          # faint room tone
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.34[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14.2:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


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
