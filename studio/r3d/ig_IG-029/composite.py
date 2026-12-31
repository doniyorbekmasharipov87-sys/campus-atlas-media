"""Composite IG-029 'One handle: how does a single-lever tap mix hot and cold?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (callouts projected through the render camera onto the 3D parts): question, live FLOW / TEMPERATURE readout from the disc
model (discs.py: open area hollow ∩ hole), A/B, cutaway note, cartridge / ceramic discs / fixed disc / HOT-COLD-OUT labels, hollow,
lift and turn readouts (open mm², hot/cold share, model temperature), mixing formula, answer, follow-up, thank-you; karaoke captions.
Audio = Edge voice (en-US-AndrewNeural, +14 %) + motion-synced SFX (running water whose level follows the model flow and the falling
stream, lever slide + soft stop ticks, ceramic slide hiss when the disc moves, cutaway / exploded-view whooshes), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
from discs import HOT, COLD, OUT, T_HOT as TH_, T_COLD as TC_
D = os.environ.get("TC", "/home/claude/ic29"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (244, 243, 238), (200, 203, 199)
TEAL, GOLD, RED, BLUE = (86, 190, 174), (226, 172, 80), (214, 104, 94), (124, 170, 214)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
TOPV = lambda t: ghost(t) > 0.5 and z_udisc(t) < 0.5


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


def tcol(T):
    if T is None: return GR
    k = clamp((T - 10.0) / 50.0); return tuple(int(lerp(c0, c1, k)) for c0, c1 in zip(BLUE, RED))


def readout(d, t, a, y, big=False):
    """live model readout: FLOW bar (open area vs full) + temperature"""
    if a <= 0.01: return
    st = disc(t); q = st["flow"] / A_FULL; T = st["T"]
    f = fB(44 if big else 38); x0, x1 = 150, 790; h = 92 if big else 82
    d.rounded_rectangle([x0, y, x1, y + h], radius=24, fill=INK + (int(205 * a),))
    d.text((x0 + 24, y + 18), "FLOW", font=f, fill=GR + (int(255 * a),))
    bx0 = x0 + 24 + d.textlength("FLOW ", font=f); bx1 = bx0 + 200
    d.rounded_rectangle([bx0, y + 26, bx1, y + h - 26], radius=10, fill=(70, 78, 86, int(255 * a)))
    if q > 0.005: d.rounded_rectangle([bx0, y + 26, bx0 + max(16, 200 * min(1, q)), y + h - 26], radius=10, fill=TEAL + (int(255 * a),))
    s = "OFF" if T is None else f"{T:.0f} °C"
    d.text((x1 - 24 - d.textlength(s, font=f), y + 18), s, font=f, fill=tcol(T) + (int(255 * a),))


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    st = disc(t)
    # ---- hook question + live readout
    if t < VOICE[1]:
        a = 1.0 if t < VOICE[1] - 0.25 else fade(t, 0, VOICE[1])
        d.rounded_rectangle((170, 1040, 770, 1200), 30, fill=INK + (int(215 * a),))      # below lever and spout, so the moving handle stays visible
        ctext(d, 1050, [("ONE HANDLE.", WH)], fB(60), a); ctext(d, 1122, [("TWO ", GOLD), ("JOBS?", WH)], fB(60), a)
    if t < T_LOOK + 0.4:
        ra = 1.0 if t < T_LOOK else fade(t, -1, T_LOOK + 0.4)
        readout(d, t, ra, 1222, big=True)
        pill(d, 470, 1330, [("model readout", GR)], fI(24), ra * 0.95, center=True, alpha=150)
    # ---- A / B
    if VOICE[1] - 0.15 <= t < VOICE[2]:
        pill(d, 470, 280, [("A", GOLD), ("  two hidden valves", WH)], fB(46), fade(t, T_A - 0.15, VOICE[2]), center=True)
        pill(d, 470, 372, [("B", GOLD), ("  one plate: slides + turns", WH)], fB(46), fade(t, T_B - 0.15, VOICE[2]), center=True)
    # ---- inside: cartridge, discs, fixed disc, holes
    if VOICE[2] - 0.05 <= t < T_TOP + 0.1:
        pill(d, 470, 262, [("CUTAWAY", TEAL), (" · front half removed", WH)], fB(38), fade(t, T_LOOK + 0.3, T_BOTTOM - 0.2), center=True)
        callout(d, t, (-6.0, -14.0, 214.0), [("cartridge", GOLD)], fB(44), fade(t, T_CART - 0.15, T_BOTTOM - 0.3), 120, 420)
        callout(d, t, (-8.0, -9.0, Z_DISC + 1.0 + z_udisc(t)), [("2 ceramic discs", WH)], fB(42), fade(t, T_CER - 0.15, T_BOTTOM - 0.3), 470, 1180, col=WH)
        pill(d, 470, 262, [("exploded view", GR)], fB(34), fade(t, T_UP0 + 0.2, T_TOP + 0.1), center=True)
        callout(d, t, (9.0, 6.0, Z_DISC), [("FIXED disc", GOLD)], fB(42), fade(t, T_FIXED - 0.15, T_HOT - 0.1), 560, 1150)
        callout(d, t, (-4.6, -5.6, Z_DISC - 3.0), [("HOT", RED)], fB(48), fade(t, T_HOT - 0.12, T_TOP + 0.1), 90, 1150, col=RED, out=RED)
        callout(d, t, (4.6, -5.6, Z_DISC - 3.0), [("COLD", BLUE)], fB(48), fade(t, T_COLD - 0.12, T_TOP + 0.1), 600, 1150, col=BLUE, out=BLUE)
        callout(d, t, (0.0, 4.1, Z_DISC - 3.0), [("OUT", WH)], fB(48), fade(t, T_OUT - 0.12, T_TOP + 0.1), 400, 330, col=WH)
    if T_LOOK + 1.0 <= t < T_BOTTOM - 0.3:
        note(d, ["cutaway · generic model, not a specific brand"], fade(t, T_LOOK + 1.2, T_BOTTOM - 0.3), 1300)
    # ---- top view: hollow, lift, turn
    if T_TOP - 0.1 <= t < T_ANS + 0.2:
        hp = st["poly"]; c = hp.centroid
        callout(d, t, (c.x, c.y + 3.0, Z_DISC + 0.3 + z_udisc(t)), [("top disc: ", WH), ("hollow", GOLD), (" underneath", WH)], fB(38), fade(t, T_HOLLOW - 0.15, T_LIFT2 - 0.1), 120, 300, out=GOLD)
        if t >= T_LIFT2 - 0.2:
            la = fade(t, T_LIFT2 - 0.2, T_ANS + 0.2)
            lift = st["alpha"]; turn = st["psi"]
            pill(d, 470, 262, [("LIFT ", WH), (f"{lift:4.1f}°", TEAL), ("   TURN ", WH), (f"{turn:+.0f}°" if abs(turn) > 0.5 else "0°", GOLD)], fB(44), la, center=True)
            ah, ac = st["a_hot"], st["a_cold"]; la2 = la * (1 - fade(t, T_60 - 0.15, T_ANS + 1.0))
            pill(d, 470, 345, [("open: ", GR), (f"hot {ah:4.1f} mm²", RED), ("  ", WH), (f"cold {ac:4.1f} mm²", BLUE)], fB(36), la2, center=True)
            readout(d, t, la2, 420)
        pill(d, 700, 520, [("slowed", GR)], fB(28), fade(t, T_LIFT2 - 0.1, T_SLIDES2 + 0.9))
        if T_HALF - 0.15 <= t < T_ANS + 0.2:
            pill(d, 470, 350, [("(60 + 10) ÷ 2 = ", WH), ("35 °C", GOLD)], fB(50), fade(t, T_60 - 0.15, T_ANS + 0.2), center=True, out=GOLD)
            note(d, ["model: equal openings, equal pressure,", "flow ∝ open area · hot 60 °C, cold 10 °C"], fade(t, T_60 - 0.1, T_ANS + 0.2), 440)
    # ---- answer, follow-up, thank-you
    if T_ANS - 0.1 <= t < CTA:
        pill(d, 470, 262, [("Answer: ", WH), ("B", GOLD), ("  one plate, two motions", WH)], fB(44), fade(t, T_ANS - 0.1, T_SO - 0.1), center=True, out=GOLD)
        pill(d, 470, 352, [("lift = ", WH), ("how much", TEAL), ("   turn = ", WH), ("how hot", GOLD)], fB(42), fade(t, T_TWO - 0.1, T_SO - 0.1), center=True)
        pill(d, 470, 262, [("Why does your shower", WH)], fB(50), fade(t, T_SO - 0.1, CTA), center=True)
        pill(d, 470, 350, [("turn ", WH), ("HOT", RED), (" when someone ", WH), ("flushes?", GOLD)], fB(50), fade(t, T_SO + 0.3, CTA), center=True, out=GOLD)
    if t >= CTA - 0.1:
        pill(d, 470, 498, [("Lift = flow. ", TEAL), ("Turn = mix.", GOLD)], fB(40), fade(t, CTA + 0.05, DUR + 1, 0.3), center=True, out=GOLD)
        b = fade(t, CTA - 0.1, DUR + 1, 0.3)
        d.rounded_rectangle((170, 260, 770, 460), 32, fill=INK + (int(200 * b),))
        ctext(d, 276, [("Thank you for watching!", WH)], fB(42), b)
        if b > 0.01: heart(d, 470, 360, 26 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * b)))
        ctext(d, 400, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    # ---- karaoke captions (bottom)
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


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(29); sr = 48000; n = int(DUR * sr)
    ev = [(T_CUT0, "whoosh", {"dur": 0.9}, 0.018), (T_UP0, "whoosh", {"dur": 0.8}, 0.014), (T_DD0, "whoosh", {"dur": 0.6}, 0.010),
          (T_DN0, "whoosh", {"dur": 0.8}, 0.014), (T_CL0, "whoosh", {"dur": 0.9}, 0.016), (T_DD1 - 0.02, "gear_tick", {"size": 0.3}, 0.03), (T_DN1 - 0.02, "gear_tick", {"size": 0.5}, 0.04)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5
    # running water: level follows the model flow while the stream reaches the basin (sampled every 10 ms)
    tt = np.arange(0, DUR, 0.01); env = np.zeros_like(tt)
    for i, x in enumerate(tt):
        sp = stream_span(x, FALL_H)
        if sp is None: continue
        q = max(disc(x)["flow"], 4.0) / A_FULL if disc(x)["flow"] > 0.05 else 0.25
        land = sp[1] >= FALL_H - 0.01 and sp[0] < FALL_H - 5
        env[i] = (0.35 + 0.65 * math.sqrt(q)) * (1.0 if land else 0.15)
    e = np.interp(np.arange(n) / sr, tt, env)
    e = np.convolve(e, np.ones(960) / 960, mode="same")
    wat = sfx.water(DUR + 0.1)[:n] * 0.55 + band(rng.normal(0, 1, n), sr, 250, 2500) * 0.05
    wat = wat / np.max(np.abs(wat))
    buf += wat * e * 0.45
    # lever: soft slide noise while it moves + a soft tick when it stops; ceramic hiss when the disc slides / turns
    tt2 = np.arange(0, DUR, 1 / 600.0); lv = np.array([lever(x) for x in tt2]); sp_ = np.abs(np.diff(lv, axis=0)).sum(axis=1) * 600.0
    sp_ = np.append(sp_, 0.0); mv = np.interp(np.arange(n) / sr, tt2, np.clip(sp_ / 60.0, 0, 1))
    hiss = band(rng.normal(0, 1, n), sr, 2500, 9000); hiss /= np.max(np.abs(hiss))
    rum = band(rng.normal(0, 1, n), sr, 120, 900); rum /= np.max(np.abs(rum))
    buf += mv * (0.05 * hiss + 0.07 * rum)
    moving = sp_ > 3.0
    for i in range(1, len(moving)):
        if moving[i - 1] and not moving[i]:
            s = sfx.gear_tick(0.25) * 0.06; i0 = int(tt2[i] * sr); j = min(n, i0 + len(s)); buf[i0:j] += s[:j - i0]
    buf += band(rng.normal(0, 1, n), sr, 80, 900) / 60 * 0.08                          # faint room tone
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.34[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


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
