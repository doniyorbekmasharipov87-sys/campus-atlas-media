"""Composite IG-021 'The escalator climbs - why don't the steps tilt?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D parts): hook 30 deg / LEVEL?, coffee-stays-flat clue, A/B/C,
wheel-pair and track tags, constant wheel-to-wheel offset bars, track-gap readouts, 40 cm x sin 30 = 20 cm dimension, turnaround
tags, answer, follow-up, thank-you; karaoke captions; model notes.
Audio = Edge voice (en-US-AndrewNeural, +12 %) + motion-synced SFX (escalator drive rumble, wheel ticks on the track joints once per
step = every 0.8 s, comb clacks at the landing, sprocket tooth ticks every 0.27 s at the turnaround, panel lift-off clank, cut
whooshes), NO music, loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic21"); W_, H_ = 1080, 1920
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

T_WHY = wt(0, "why"); T_LEVEL0 = wt(0, "level")
T_A, T_B, T_C = wt(1, "A"), wt(1, "B"), wt(1, "C")
T_WHEELS2 = wt(2, "wheels")
T_CHAIN3, T_OTHER3, T_SECOND3 = wt(3, "chain"), wt(3, "other"), wt(3, "second")
T_PAR4, T_TURN4, T_LEVEL4 = wt(4, "parallel"), wt(4, "turn"), wt(4, "level")
T_SPACING5, T_FLAT5 = wt(5, "spacing"), wt(5, "flat")
T_FORTY6, T_THIRTY6, T_TWENTY6 = wt(6, "forty"), wt(6, "thirty"), wt(6, "twenty")
T_TURN7, T_UPSIDE7 = wt(7, "turn"), wt(7, "upside")
T_TWO8, T_SO8, T_SIXTY8 = wt(8, "two"), wt(8, "So"), wt(8, "sixty")
T_THANK, T_LIKE = wt(9, "Thanks"), wt(9, "Like")
CUTS = [T_CUT, T3, T4, T5, T6, T7, T8]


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


def tag(d, t, p3, dx, dy, parts, f, a, col=WH, ymin=330, ymax=1225):
    if a <= 0.004: return
    p = project(t, p3)
    if p is None: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); x = max(70, min(p[0] + dx, 900 - tw)); y = max(ymin, min(p[1] + dy, ymax))
    cx, cy = x + tw / 2, y + f.size / 2 + 4
    d.line([(p[0], p[1]), (cx, cy)], fill=INK + (int(170 * a),), width=7); d.line([(p[0], p[1]), (cx, cy)], fill=col + (int(240 * a),), width=3)
    d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=col + (int(255 * a),), outline=INK + (int(200 * a),), width=2)
    pill(d, x, y, parts, f, a, out=col)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def W3(k, t, uv, y):
    A, ph = step_pts(k, t); w = to_world(A, ph, uv); return (w[0], y, w[1])


def nearest_step(t, x, phi0=True):
    best = None
    for k in range(NSTEP):
        A, ph = step_pts(k, t)
        if ph == 0.0 and (best is None or abs(A[0] - x) < best[1]): best = (k, abs(A[0] - x))
    return best[0]


K_CUT = nearest_step((T_CUT + T3) / 2, 3.05)          # tagged step in the first cutaway shot
K_PAR = [nearest_step((T4 + T5) / 2, x) for x in (2.25, 2.95, 3.65)]
K_NUM = NUM_STEP
K_TOP = nearest_step((T5 + T6) / 2, 6.55)


def label(t):
    if t < T_CUT: return "MODEL · generic escalator · real speed 0.5 m/s"
    if t < T7: return "CUTAWAY · side panel removed · 0.5 m/s"
    if t < T8: return "CUTAWAY · under the top floor"
    return "MODEL · generic escalator"


NOTES = [(T_CUT, T7, "simplified generic design · real escalators vary"),
         (T6, T7, "step pitch 40 cm · EN 115-1: max 30° (35° only up to 6 m rise, 0.5 m/s)"),
         (T7, T8, "drive sprocket 24 teeth · 3 chain links per step")]


def wline(d, t, a3, b3, col, a, w=5):
    pa, pb = project(t, a3), project(t, b3)
    if pa is None or pb is None or a <= 0.004: return
    d.line([pa, pb], fill=INK + (int(160 * a),), width=w + 4); d.line([pa, pb], fill=col + (int(255 * a),), width=w)
    for p in (pa, pb): d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=col + (int(255 * a),))


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = label(t); f = fB(26); tw = d.textlength(lab, font=f)
    d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    yc_l, yc_t = -Y_CHAIN, -Y_TRAIL
    if t < T1:
        a = 1.0 if t < 0.3 else fade(t, 0.0, T1 + 0.1)
        panel(d, (90, 330, 870, 560), a)
        ctext(d, 346, [("It climbs ", WH), ("30°", GOLD)], fB(66), a)
        ctext(d, 440, [("but every step stays ", WH), ("LEVEL", TEAL), ("?", WH)], fB(int(52 * (1 + 0.08 * max(0.0, 1 - (t - T_LEVEL0) / 0.3))) if t > T_LEVEL0 else 52), a)
        A, ph = step_pts(MUG_STEP, t); m = to_world(A, ph, (0.17, 0.355))
        tag(d, t, (m[0], 0.18, m[1]), 140, -250, [("coffee: ", WH), ("still flat", TEAL)], fB(40), fade(t, T_WHY - 0.1, T1 + 0.1), TEAL, ymin=620, ymax=1200)
    elif t < T_CUT:
        a = fade(t, T1, T_CUT + 0.05); pill(d, 480, 340, [("What keeps them ", WH), ("level", TEAL), ("?", WH)], fB(50), a, out=GOLD, center=True)
        for k, (tt, txt, c) in enumerate(((T_A, "a motor tilts each step", WH), (T_B, "two wheel pairs, two tracks", WH), (T_C, "gravity", WH))):
            pill(d, 480, 450 + k * 96, [("ABC"[k] + " · ", GOLD), (txt, c)], fB(44), fade(t, tt - 0.1, T_CUT + 0.05), center=True)
    elif t < T3:
        k = K_CUT
        tag(d, t, W3(k, t, (0, 0), yc_l), -330, -330, [("wheel pair ", WH), ("1", TEAL)], fB(46), fade(t, T_WHEELS2 - 0.35, T3), TEAL)
        tag(d, t, W3(k, t, tuple(V), yc_t), 120, 260, [("wheel pair ", WH), ("2", GOLD)], fB(46), fade(t, T_WHEELS2 - 0.15, T3), GOLD)
    elif t < T4:
        k = FOCUS_STEP
        tag(d, t, W3(k, t, (0, 0), -0.625), -360, -360, [("CHAIN", TEAL), (" pulls", WH)], fB(46), fade(t, T_CHAIN3 - 0.2, T4), TEAL)
        tag(d, t, W3(k, t, (0.0, -WHR - 0.006), yc_l), -60, 60, [("track ", WH), ("1", TEAL)], fB(46), fade(t, T_CHAIN3 + 0.3, T4), TEAL)
        tag(d, t, W3(k, t, (V[0], V[1] - WHR - 0.006), yc_t), 40, 40, [("track ", WH), ("2", GOLD)], fB(46), fade(t, T_SECOND3 - 0.15, T4), GOLD)
    elif t < T5:
        a = fade(t, T4 + 0.1, T5 + 0.05)
        for k in range(NSTEP):          # every level step in view: the bar between its two wheel centres (always horizontal)
            if step_pts(k, t)[1] != 0.0: continue
            ym = -(Y_CHAIN + Y_TRAIL) / 2; pa, pb = project(t, W3(k, t, (0, 0), ym)), project(t, W3(k, t, tuple(V), ym))
            if pa and pb and all(60 < p[0] < 1020 and 300 < p[1] < 1290 for p in (pa, pb)):
                wline(d, t, W3(k, t, (0, 0), ym), W3(k, t, tuple(V), ym), GOLD, fade(t, T_PAR4 - 0.2, T5 + 0.05))
        pill(d, 480, 340, [("2 tracks ", WH), ("PARALLEL", TEAL)], fB(52), fade(t, T_PAR4 - 0.15, T5 + 0.05), out=TEAL, center=True)
        pill(d, 480, 440, [("same wheel gap → ", GR), ("tilt 0°", GOLD)], fB(44), fade(t, T_TURN4 - 0.15, T5 + 0.05), center=True)
        if t > T_LEVEL4 - 0.1: pill(d, 480, 1210, [("the step stays ", WH), ("LEVEL", TEAL)], fB(48), fade(t, T_LEVEL4 - 0.1, T5 + 0.05), out=TEAL, center=True)
    elif t < T6:
        # track gap readout: slope part vs flat part (vertical gap between the two tracks' wheel lines)
        a = fade(t, T_SPACING5 - 0.4, T6 + 0.05)
        xs = 5.15; zs = work_xz(FLAT + RL * ANG + (xs - X_INC0) / math.cos(ANG))[1]
        wline(d, t, (xs, yc_l, zs), (xs, yc_t, zs - 0.173), GOLD, a, 4)
        tag(d, t, (xs, yc_t, zs - 0.09), 40, 170, [("gap ", WH), ("17 cm", GOLD)], fB(44), a, GOLD)
        tag(d, t, (6.3, yc_t, H - 0.02), -120, 210, [("gap ", WH), ("0", TEAL), (" → flat", WH)], fB(44), fade(t, T_SPACING5 + 0.3, T6 + 0.05), TEAL)
        pill(d, 480, 340, [("tracks ", WH), ("change spacing", GOLD)], fB(50), fade(t, T5 + 0.2, T6 + 0.05), out=GOLD, center=True)
        if t > T_FLAT5 - 0.2: pill(d, 480, 440, [("→ a ", GR), ("FLAT", TEAL), (" floor", WH)], fB(46), fade(t, T_FLAT5 - 0.2, T6 + 0.05), center=True)
    elif t < T7:
        k = K_NUM; u0, _, zt = TREAD
        n1 = W3(k, t, (u0, zt), -0.40); n2 = W3(k + 1, t, (u0, zt), -0.40)
        wline(d, t, n1, n2, GOLD, fade(t, T_FORTY6 - 0.2, T7 + 0.05), 5)
        wline(d, t, n2, (n2[0], -0.40, n1[2]), TEAL, fade(t, T_TWENTY6 - 0.25, T7 + 0.05), 5)
        wline(d, t, n1, (n2[0], -0.40, n1[2]), GR, fade(t, T_THIRTY6 - 0.2, T7 + 0.05), 3)
        tag(d, t, ((n1[0] + n2[0]) / 2, -0.40, (n1[2] + n2[2]) / 2), -380, -300, [("40 cm", GOLD)], fB(52), fade(t, T_FORTY6 - 0.2, T7 + 0.05), GOLD)
        tag(d, t, (n2[0], -0.40, (n1[2] + n2[2]) / 2), 90, 120, [("20 cm", TEAL)], fB(52), fade(t, T_TWENTY6 - 0.25, T7 + 0.05), TEAL)
        tag(d, t, (n1[0] + 0.08, -0.40, n1[2] + 0.02), -300, 230, [("30°", WH)], fB(48), fade(t, T_THIRTY6 - 0.2, T7 + 0.05), WH)
        panel(d, (120, 330, 840, 450), fade(t, T_TWENTY6 - 0.3, T7 + 0.05), GOLD)
        ctext(d, 350, [("40 cm × sin 30° = ", WH), ("20 cm", TEAL)], fB(52), fade(t, T_TWENTY6 - 0.3, T7 + 0.05))
    elif t < T8:
        a = fade(t, T7 + 0.05, T8 + 0.05)
        pill(d, 480, 1120, [("under the floor: steps ", WH), ("turn over", GOLD)], fB(44), fade(t, T_TURN7 - 0.2, T8 + 0.05), out=GOLD, center=True)
        tag(d, t, (XT1 + RS * 0.55, -0.625, H - RS + RS * 0.55), 60, -290, [("drive ", WH), ("sprocket", TEAL)], fB(44), fade(t, T7 + 0.3, T8 + 0.05), TEAL)
        tag(d, t, (XT1 - 0.6, 0.0, H - 2 * RS - 0.05), -260, 280, [("upside down", GOLD), (" ←", WH)], fB(44), fade(t, T_UPSIDE7 - 0.25, T8 + 0.05), GOLD)
    elif t < T9:
        a = fade(t, T8 + 0.05, T9); panel(d, (60, 330, 900, 520), a, GOLD)
        ctext(d, 344, [("B · ", GOLD), ("TWO TRACKS ", WH), ("✓", TEAL)], fB(64), a)
        ctext(d, 436, [("no motor, no gravity trick", GR)], fB(40), fade(t, T_TWO8 - 0.15, T9))
        fq = fade(t, T_SO8 - 0.15, T9 + 0.2)
        if fq > 0: pill(d, 480, 1180, [("Why not ", WH), ("60°", GOLD), ("?", WH)], fB(56), fq, out=GOLD, center=True)
    if t >= T9:
        a = fade(t, T9, DUR + 1, 0.3)
        d.rounded_rectangle((70, 330, 890, 780), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 354, [("Your turn: why can't it climb ", GR)], fB(40), a)
        ctext(d, 414, [("at ", WH), ("60°", GOLD), ("?", WH)], fB(50), a)
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 500, [("Thank you for watching!", WH)], fB(48), ah)
        if ah > 0.01: heart(d, 480, 620, 30 * (1 + 0.08 * math.sin((t - T9) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 680, [("Like & follow for more puzzles", GR)], fB(34), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES[::-1] if a_ <= t < b_), None)
    if note:
        f = fI(26); tw = d.textlength(note, font=f)
        while tw > 800: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([60, 1310, 60 + tw + 36, 1352], radius=18, fill=INK + (180,)); d.text((78, 1316), note, font=f, fill=GR)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1392
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def audio():
    ev = [(c - 0.06, "whoosh", {"dur": 0.3}, 0.10) for c in CUTS]
    ev += [(T_CUT + 0.02, "metal_hit", {"size": 0.9, "hardness": 0.4}, 0.30), (T_CUT + 0.03, "thud", {"mass": 0.6}, 0.20)]
    # a wheel crosses a track joint once per step pitch (every P / SPEED = 0.8 s): soft double tick (chain wheel, then trailer)
    t = 0.35
    while t < DUR - 0.2:
        ev += [(t, "gear_tick", {"size": 0.6}, 0.10), (t + (V[0] / SPEED), "gear_tick", {"size": 0.7}, 0.08)]; t += P / SPEED
    # comb clacks at the landing shots (a step passes the comb every 0.8 s)
    for t0, t1 in ((T5, T6), (0.0, T_CUT), (T8, DUR)):
        t = t0 + 0.2
        while t < t1: ev.append((t, "metal_hit", {"size": 0.25, "hardness": 0.5}, 0.05)); t += P / SPEED
    # sprocket tooth ticks at the turnaround (a chain roller seats every (P/3)/SPEED = 0.27 s)
    t = T7 + 0.1
    while t < T8: ev.append((t, "gear_tick", {"size": 0.45}, 0.16)); t += (P / 3) / SPEED
    beds = [(0.0, DUR, "roll", {"speed": 0.25}, 0.22)]
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds)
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
        "-c:v", "libx264", "-preset", "medium", "-b:v", "11M", "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else "hi"
        for s_ in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s_) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D}/{sd}/s_{float(s_):05.2f}.png"
            frame(i, p).save(f"{D}/ov/o_{float(s_):05.2f}.jpg", quality=88)
