"""Composite IG-027 'The lighter weight wins the see-saw — why?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D things): hook panel with 2 kg / 1 kg tags, A/B choice, PULL arrow,
LIGHT SIDE WINS stamp, slowed x4 label, 10 cm / 30 cm distance bars from the axle, weight x distance counters (20 vs 30),
live 1 kg x distance readout while it slides (30 -> 20 = balanced -> 22 tips), answer, door-handle follow-up, thank-you; karaoke captions.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (lock-pin slide, beam on the rubber pad, stirrup clinks, slide rumble,
soft cut whooshes, room tone), NO music, loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D_ = os.environ.get("TC", "/home/claude/ic27"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
WJ = [json.load(open(f"{VD}/v{i}/w.json"))["words"] for i in range(len(VOICE))]
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        parts = w["text"].split(" "); n = len(parts); L = w["end"] - w["start"]     # Edge sometimes merges "10 is 20" into one boundary
        if cur and w["start"] + v0 - cur[-1]["end"] > 0.22: CHUNKS.append(cur); cur = []
        for k, ptxt in enumerate(parts):
            cur.append(dict(text=ptxt, start=v0 + w["start"] + L * k / n, end=v0 + w["start"] + L * (k + 1) / n))
            if len(cur) >= 4 or ptxt[-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)


def wt(sec, word, nth=0): return wtime(sec, word, nth)


T_WHICH, T_DOWN = wt(0, "Which"), wt(0, "down")
T_A, T_B = wt(1, "A"), wt(1, "B")
T_PULL, T_WINS = wt(2, "Pull"), wt(2, "wins")
T_DIST, T_HEAVY, T_LIGHT = wt(3, "distance"), wt(3, "heavy"), wt(3, "light")
T_WD, T_2X, T_1X, T_BEATS = wt(4, "weight"), wt(4, "2"), wt(4, "1"), wt(4, "beats")
T_BAL, T_FAR, T_WINS2 = wt(5, "balances"), wt(5, "farther"), wt(5, "wins")
T_SOB, T_TURN, T_DOOR = wt(6, "So"), wt(6, "Your"), wt(6, "door")
CTA = T_TURN - 0.1
T_THANK, T_LIKE = wt(7, "Thank"), wt(7, "Like")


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


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def arrow(d, p0, p1, col, a, w=12):
    if a <= 0.004 or p0 is None or p1 is None: return
    x0, y0 = p0; x1, y1 = p1; ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); hl = min(44, L * 0.45)
    bx, by = x1 - hl * math.cos(ang), y1 - hl * math.sin(ang)
    for c, ww in ((INK, w + 8), (col, w)):
        d.line([(x0, y0), (bx, by)], fill=c + (int(255 * a),), width=ww)
    tri = [(x1, y1), (bx + hl * 0.6 * math.sin(ang), by - hl * 0.6 * math.cos(ang)), (bx - hl * 0.6 * math.sin(ang), by + hl * 0.6 * math.cos(ang))]
    d.polygon(tri, fill=col + (int(255 * a),), outline=INK + (int(255 * a),))


def dashed(d, p0, p1, col, a, w=6, dash=18):
    if a <= 0.004 or p0 is None or p1 is None: return
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = max(1, int(L / dash))
    for k in range(0, n, 2):
        u0, u1 = k / n, min(1, (k + 1) / n)
        d.line([(lerp(p0[0], p1[0], u0), lerp(p0[1], p1[1], u0)), (lerp(p0[0], p1[0], u1), lerp(p0[1], p1[1], u1))], fill=col + (int(255 * a),), width=w)


def stamp(d, txt, col, t, t0, t1, y=1196):
    a = fade(t, t0, t1, 0.12)
    if a <= 0: return
    s = 1.0 + 0.25 * (1 - smooth((t - t0) / 0.2)); f = fB(int(70 * s)); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([480 - tw / 2 - 28, y - 12, 480 + tw / 2 + 28, y + f.size + 22], radius=24, fill=INK + (int(225 * a),), outline=col + (int(255 * a),), width=5)
    d.text((480 - tw / 2, y), txt, font=f, fill=col + (int(255 * a),))


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def wcent(t, heavy):
    """projected centre of a weight body"""
    x = XH if heavy else xl(t); sw = swing_h(t) if heavy else swing_l(t); L = 0.112 if heavy else 0.104
    px, _, pz = beam_pt(x, 0.0, t); return project(t, (px + L * math.sin(sw), -0.0, pz - L * math.cos(sw)))


def bp(t, x, z=0.0, y=-BT / 2 - 0.002): return project(t, beam_pt(x, z, t, y))


def label(t):
    if T2 <= t < T_REP: return "MODEL · real time"
    if T_REP <= t < T3: return "REPLAY · slowed ×4"
    if T3 <= t < T5: return "FRONT VIEW · model"
    if T5 <= t < T6: return "MODEL · real time"
    return ""


NOTES = [(T2, T3, "lock pin out → only the weights can turn the beam"),
         (T3, T4, "beam pivots at its centre, so its own weight turns neither way"),
         (T4, T5, "torque = weight × distance · 1 kg·cm ≈ 0.098 N·m (g = 9.81 m/s²)"),
         (T5, T6, "balance: 2 kg × 10 cm = 1 kg × 20 cm")]


def dimbar(d, p0, p1, col, txt, a, off=70):
    """horizontal distance bar (screen) below two projected points, end ticks + value pill"""
    if a <= 0.004 or p0 is None or p1 is None: return
    y = (max(p0[1], p1[1]) + off) if off > 0 else (min(p0[1], p1[1]) + off); k = a
    for c, w in ((INK, 12), (col, 6)):
        d.line([(p0[0], y), (p1[0], y)], fill=c + (int(255 * k),), width=w)
        for p in (p0, p1): d.line([(p[0], y - 22), (p[0], y + 22)], fill=c + (int(255 * k),), width=w)
    for p in (p0, p1): dashed(d, p, (p[0], y - 22), col, 0.7 * k, 4, 12)
    pill(d, (p0[0] + p1[0]) / 2, y + 30 if off > 0 else y - 86, [(txt, col)], fB(46), a, center=True)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    tagH = lambda a: (lambda c: c and pill(d, c[0], c[1] - 20, [("2 kg", GOLD)], fB(46), a, center=True))(wcent(t, True))
    tagL = lambda a: (lambda c: c and pill(d, c[0], c[1] - 20, [("1 kg", TEAL)], fB(46), a, center=True))(wcent(t, False))
    if t < T1:                                           # hook
        a = 1.0 if t < T1 - 0.2 else fade(t, 0, T1)
        panel(d, (60, 312, 900, 478), a)
        ctext(d, 322, [("2 kg", GOLD), (" vs ", WH), ("1 kg", TEAL)], fB(66), a)
        ctext(d, 404, [("Which side goes ", WH), ("DOWN", RED), ("?", WH)], fB(50), a)
        tagH(a); tagL(a)
    elif t < T2:                                         # options
        a = fade(t, T1, T2); panel(d, (60, 312, 900, 470), a)
        ctext(d, 322, [("A", GOLD), (" · the heavy side", WH)], fB(52), fade(t, T_A - 0.1, T2))
        ctext(d, 396, [("B", TEAL), (" · the light side", WH)], fB(52), fade(t, T_B - 0.1, T2))
        for heavy, tt, col, s in ((True, T_A, GOLD, "A"), (False, T_B, TEAL, "B")):
            c = wcent(t, heavy); aa = fade(t, tt - 0.05, T2)
            if c and aa > 0:
                bob = 10 * math.sin((t - tt) * 7); pill(d, c[0], c[1] - 40, [(s, col)], fB(62), aa, center=True)
                arrow(d, (c[0], c[1] + 70 + bob), (c[0], c[1] + 170 + bob), col, aa, 12)
    elif t < T_REP:                                      # pull the pin -> light side wins
        a = fade(t, T2, T_REP); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("Pull the pin…", WH)] if t < T_REL1 + T_STOP1 else [("the ", WH), ("light", TEAL), (" side wins!", WH)], fB(52), a)
        pa = fade(t, T_PULL - 0.25, T_REL1 + 0.15, 0.12); pc = project(t, (0.022, -0.035 - pin_out(t), ZA - 0.009))
        if pc and pa > 0: arrow(d, (pc[0] + 10, pc[1] + 20), (pc[0] - 120, pc[1] + 110), GOLD, pa, 12); pill(d, pc[0] - 250, pc[1] + 120, [("PULL", GOLD)], fB(40), pa)
        tagH(fade(t, T2, T_REP)); tagL(fade(t, T2, T_REP))
        stamp(d, "LIGHT SIDE WINS", TEAL, t, T_REL1 + T_STOP1, T_REP + 0.1)
    elif t < T3:                                         # replay x4: motion arc on the light end
        a = fade(t, T_REP, T3)
        tagL(a); c = wcent(t, False)
        if c and t > T_REP + 0.25: arrow(d, (c[0] + 120, c[1] - 120), (c[0] + 120, c[1] + 40), TEAL, a, 14)
    elif t < T4:                                         # distances
        a = fade(t, T3, T4); panel(d, (60, 312, 900, 400), a)
        ctext(d, 322, [("The secret: ", WH), ("DISTANCE", GOLD)], fB(52), a)
        ax = bp(t, 0.0); h1 = bp(t, XH); l1 = bp(t, 0.30)
        dimbar(d, h1, ax, GOLD, "10 cm", fade(t, T_HEAVY - 0.1, T4), -120)
        dimbar(d, ax, l1, TEAL, "30 cm", fade(t, T_LIGHT - 0.1, T4), -120)
        if ax: d.ellipse([ax[0] - 14, ax[1] - 14, ax[0] + 14, ax[1] + 14], outline=WH + (int(255 * a),), width=5)
        if ax: pill(d, ax[0], ax[1] + 70, [("pivot", WH)], fB(36), fade(t, T_HEAVY - 0.1, T4), center=True)
        tagH(a); tagL(a)
    elif t < T5:                                         # weight x distance
        a = fade(t, T4, T5); panel(d, (60, 312, 900, 400 if t < T_2X - 0.1 else (474 if t < T_1X - 0.1 else 548)), a)
        ctext(d, 322, [("weight × distance", WH)], fB(52), fade(t, T_WD - 0.1, T5))
        ctext(d, 396, [("2 kg × 10 cm = ", WH), ("20", GOLD)], fB(52), fade(t, T_2X - 0.1, T5))
        ctext(d, 470, [("1 kg × 30 cm = ", WH), ("30", TEAL)], fB(52), fade(t, T_1X - 0.1, T5))
        tagH(a); tagL(a)
        for heavy, tt, col, ln in ((True, T_2X, GOLD, 110), (False, T_1X, TEAL, 165)):
            c = wcent(t, heavy); aa = fade(t, tt + 0.3, T5)
            if c and aa > 0: arrow(d, (c[0], c[1] + 60), (c[0], c[1] + 60 + ln), col, aa, 14)
        stamp(d, "30 > 20", TEAL, t, T_BEATS - 0.3, T5, y=1180)
    elif t < T6:                                         # slide the 1 kg: live readout
        a = fade(t, T5, T6); panel(d, (60, 312, 900, 474), a)
        x = xl(t); v = round(x * 100, 1); vs = f"{v:.0f}" if abs(v - round(v)) < 0.05 else f"{v:.1f}"
        col = TEAL if v > 20.05 else (WH if v > 19.95 and v < 20.05 else GOLD)
        ctext(d, 322, [("left  2 × 10 = ", WH), ("20", GOLD)], fB(50), a)
        ctext(d, 396, [("right 1 × " + vs + " = ", WH), (vs, col if abs(v - 20) > 0.05 else WH)], fB(50), a)
        tagH(a); tagL(a)
        ax = bp(t, 0.0); lw = bp(t, x)
        dimbar(d, ax, lw, TEAL, f"{vs} cm", a, 170)
        stamp(d, "BALANCED", WH, t, T_BAL - 0.05, T_FAR - 0.1, y=1180)
        stamp(d, "LIGHT SIDE WINS", TEAL, t, T_WINS2 - 0.1, T6, y=1180)
    elif t < CTA:                                        # answer
        a = fade(t, T6, CTA + 0.2); panel(d, (60, 312, 900, 478), a)
        ctext(d, 322, [("B", TEAL), (" · the light side", WH)], fB(66), a)
        ctext(d, 404, [("distance", GOLD), (" beats weight", WH)], fB(48), a)
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 312, 890, 800), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 334, [("Your turn:", GR)], fB(40), a)
        ctext(d, 392, [("why is a ", WH), ("door handle", GOLD)], fB(52), fade(t, T_TURN + 0.5, DUR + 1, 0.3))
        ctext(d, 456, [("far from the ", WH), ("hinges", TEAL), ("?", WH)], fB(52), fade(t, T_DOOR - 0.2, DUR + 1, 0.3))
        ctext(d, 552, [("Thank you for watching!", WH)], fB(46), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 664, 28 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 716, [("Like & follow for more puzzles", GR)], fB(32), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1452, 480 + tw / 2 + 18, 1490], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1330
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(27); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.10, "whoosh", {"dur": 0.3}, 0.025) for c in (T1, T2, T_REP, T3, T4, T5, T6)]
    ev += [(T_PIN1, "gear_tick", {"size": 0.5}, 0.10), (T_PIN1 + 0.28, "metal_hit", {"size": 0.25, "hardness": 0.5}, 0.05)]   # pin slides out, clears the plate
    ev += [(T_REL1 + T_STOP1, "thud", {"mass": 0.45}, 0.40), (T_REL1 + T_STOP1 + 0.01, "metal_hit", {"size": 0.5, "hardness": 0.25}, 0.06)]   # beam on the rubber pad, stirrup clink
    t_rep_hit = T_REP + 0.25 + SLOW * T_STOP1
    ev += [(t_rep_hit, "thud", {"mass": 0.9}, 0.32)]                                                                                        # slowed replay: deeper, softer
    ev += [(T_PIN2, "gear_tick", {"size": 0.5}, 0.10), (T_PIN2 + 0.28, "metal_hit", {"size": 0.25, "hardness": 0.5}, 0.05)]
    ev += [(T_HIT2, "thud", {"mass": 0.45}, 0.38), (T_HIT2 + 0.01, "metal_hit", {"size": 0.5, "hardness": 0.25}, 0.05)]
    ev += [(0.05, "metal_hit", {"size": 0.4, "hardness": 0.2}, 0.03)]                                                                       # weight just hung: faint stirrup clink at frame 0
    beds = [(T_MV0, T_MV1, "roll", {"speed": 0.35}, 0.10), (T_MV2, T_MV3, "roll", {"speed": 0.25}, 0.08)]                                # stirrup pin sliding in the slot
    sfx.track(DUR, ev, f"{D_}/sfx_ev.wav", beds=beds)
    _, base = wavfile.read(f"{D_}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.6
    room = band(rng.normal(0, 1, n), sr, 60, 900); room /= np.max(np.abs(room)); buf += room * 0.006
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D_}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D_}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D_}/mix.wav"], check=True); print("mix ok")


def frame(i, src=None):
    im = Image.open(src or f"{D_}/fr/f_{i:04d}.png").convert("RGBA")
    assert im.size == (W_, H_), im.size
    im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")


def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D_}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D_}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else "st"
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D_}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D_}/{sd}/s_{float(s):05.2f}.png"
            im = Image.open(p).convert("RGBA")
            if im.size != (W_, H_): im = im.resize((W_, H_))     # preview only (low-res test stills); final frames assert native size
            im.alpha_composite(overlay(i / FPS)); im.convert("RGB").save(f"{D_}/ov/o_{float(s):05.2f}.jpg", quality=88)
