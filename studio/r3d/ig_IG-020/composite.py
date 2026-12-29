"""Composite IG-020 'Why does a seat belt slide slowly but lock on a hard pull?': NATIVE 1080x1920 Cycles PNG frames (no scaling),
60 fps. Overlays (projected through the render camera where they mark 3D parts): hook GLIDES / LOCKS / HOW, A/B/C choices, part tags
(spool, teeth, heavy disc, light spring, pawl, steel ball, lever), live readouts (strap acceleration, disc lag), LOCKED stamps,
the UN R16 rule card, answer, follow-up, thank-you; karaoke captions; model notes.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (webbing glide hiss following the payout speed, soft ratchet
ticks of the pawl riding/locking, hard metal clack at every lock, ball roll, lever tick, cut whooshes), NO music,
loudnorm -14 LUFS, TP -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic20"); W_, H_ = 1080, 1920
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
T_HOW = wt(0, "How"); T_GLIDES = wt(0, "glides"); T_LOCKS0 = wt(0, "locks")
T_LOOK = wt(2, "Look"); T_RIDES = wt(3, "rides")
T_TURNS = wt(4, "turns")
T_ZERO, T_THREE6 = wt(6, "zero"), wt(6, "three")
T_STEEL = wt(7, "steel")
T_NOT8 = wt(8, "not")
HOOK_LOCK_T, HOOK_LOCK_MM = EV["hook"]
RULE_LOCK_T, RULE_LOCK_MM = EV["rule"][0], EV["rule"][1]
VEH_LOCK_T = EV["veh"][0]
REAL_MS = (HOOK_LOCK_T - T_YANK0) * 1000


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


def tag(d, t, p3, dx, dy, parts, f, a, col=WH, ymin=320, ymax=1270):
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
    if t < T_CUT2: return "MODEL · generic seat-belt retractor"
    if t < T4: return "CUTAWAY · cover removed"
    if t < T5: return "REAL SPEED · gentle pull"
    if t < T6: return "SLOW MOTION · simplified model"
    if t < T7: return "REAL SPEED"
    if t < T8: return "SLOW MOTION · vehicle sensor"
    return "CUTAWAY · simplified model"


NOTES = [(T_CUT2, T5, "simplified, generic design · real retractors vary"),
         (T5, T6, f"model: a 6 g yank locks after {HOOK_LOCK_MM:.0f} mm, in about {REAL_MS:.0f} ms"),
         (T6, T7, "UN Regulation No. 16, type 4 retractor (§6.2.5.3)"),
         (T7, T8, "UN R16: the vehicle sensor must lock at 0.45 g braking")]


def wpt(r, c, y): x, z = r * math.cos(-c), r * math.sin(-c); return (x, y, z)


def stamp(d, t, t0, text, y=1150, col=RED):
    a = fade(t, t0 - 0.02, 1e9, 0.08)
    if a <= 0: return
    s = 1.0 + 0.25 * max(0.0, 1 - (t - t0) / 0.18)
    pill(d, 480, y, [(text, col)], fB(int(72 * s)), a, out=col, center=True)


def speed(t):
    i = min(NF - 2, max(1, int(round(t * FPS)))); p = ST["pay"]
    v = (p[i + 1] - p[i - 1]) * FPS / 2
    return abs(v) if np.isfinite(v) else 0.0


def gauge(d, t, y, g_val, lag_deg, a, hot=False):
    if a <= 0.004: return
    panel(d, (110, y, 850, y + 150), a, RED if hot else None)
    ctext(d, y + 14, [("belt accel ", GR), (f"{g_val:.2f} g" if g_val < 0.1 else f"{g_val:.1f} g", RED if hot else TEAL), *((("   speed ", GR), (f"{speed(t) * 100:.0f} cm/s", WH)) if not hot else (("  · model yank", GR),))], fB(40), a)
    ctext(d, y + 82, [("disc lag ", GR), (f"{lag_deg:.0f}°", GOLD if lag_deg > 0.5 else TEAL)], fB(46), a)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); s = state(t)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < T1:
        a = 1.0 if t < 0.3 else fade(t, 0.0, T1 + 0.1)
        panel(d, (90, 960, 870, 1220), a)
        ctext(d, 974, [("SLOW pull → it ", WH), ("GLIDES", TEAL)], fB(56), a)
        ctext(d, 1050, [("YANK → it ", WH), ("LOCKS", RED)], fB(56), a)
        ctext(d, 1130, [("HOW DOES IT ", WH), ("KNOW?", GOLD)], fB(56 if t < T_HOW else int(56 * (1 + 0.08 * max(0.0, 1 - (t - T_HOW) / 0.3)))), a)
        if t >= HOOK_LOCK_T: stamp(d, t, HOOK_LOCK_T, "CLACK · LOCKED", 820)
    elif t < T_CUT2:
        a = fade(t, T1, T_CUT2 + 0.05); pill(d, 480, 880, [("What does it ", WH), ("sense", GOLD), ("?", WH)], fB(50), a, out=GOLD, center=True)
        for k, (tt, txt) in enumerate(((T_A, "speed"), (T_B, "acceleration"), (T_C, "friction"))):
            pill(d, 480, 990 + k * 100, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(46), fade(t, tt - 0.1, T_CUT2 + 0.05), center=True)
    elif t < T3:
        th = s["th"]
        tag(d, t, (-coil_r(s["pay"]) * 0.97, -0.006, 0.004), -200, -330, [("BELT on a ", WH), ("SPOOL", TEAL)], fB(44), fade(t, T_SPOOL2 - 0.15, T3), TEAL)
        tag(d, t, wpt(0.0225, math.radians(225), RING_Y[0]), -120, 330, [("ring of ", WH), ("TEETH", GOLD)], fB(44), fade(t, T_TEETH2 - 0.2, T3), GOLD, ymax=1230)
    elif t < T4:
        thd = s["th"] - s["lag"]
        tag(d, t, wpt(DISC_TR - 0.0005, thd + math.radians(60), DISC_Y[0]), 120, -300, [("HEAVY ", GOLD), ("DISC", WH)], fB(46), fade(t, T_DISC3 - 0.2, T4), GOLD)
        cs = s["th"] + HUB_LUG + 0.5 * ((DISC_LUG - s["lag"]) - HUB_LUG)
        tag(d, t, wpt(0.0084, cs, -0.0424), -300, -380, [("light ", WH), ("SPRING", TEAL)], fB(46), fade(t, T_SPRING3 - 0.2, T4), TEAL)
    elif t < T5:
        gauge(d, t, 330, max(0.0, s["acc"]), math.degrees(s["lag"]), fade(t, T4 + 0.1, T5 + 0.05))
        tp = tip_world(t)
        tag(d, t, tp, 60, 260, [("PAWL ", TEAL), ("stays in", WH)], fB(44), fade(t, T_TURNS - 0.3, T5), TEAL, ymax=1230)
    elif t < T6:
        hot = t >= T_LAGS - 0.2
        gauge(d, t, 330, 6.0, math.degrees(s["lag"]), fade(t, T5 + 0.05, T6 + 0.05), hot)
        tag(d, t, tip_world(t), -420, 280, [("PAWL ", TEAL), ("flips out", WH)], fB(44), fade(t, T_FLIPS - 0.1, T_CLICK - 0.05), TEAL, ymax=1230)
        if t >= T_CLICK: stamp(d, t, T_CLICK, "CLICK · LOCKED", 1150)
    elif t < T7:
        a = fade(t, T6 + 0.05, T7 + 0.05); panel(d, (80, 320, 880, 640), a, GOLD)
        ctext(d, 334, [("THE RULE", GOLD), ("  (UN R16)", GR)], fB(44), a)
        ctext(d, 402, [("below ", WH), ("0.8 g", TEAL), (" → must NOT lock", WH)], fB(44), fade(t, T_ZERO - 0.15, T7 + 0.05))
        ctext(d, 468, [("at ", WH), ("3 g", RED), (" → MUST lock", WH)], fB(44), fade(t, T_THREE6 - 0.15, T7 + 0.05))
        ctext(d, 538, [("within 50 mm of belt", GR)], fB(36), fade(t, T_THREE6 - 0.15, T7 + 0.05))
        g = s["acc"]; lk = bool(s["locked"])
        if t < RULE_LOCK_T: pill(d, 480, 1170, [(f"{speed(t) * 100:.0f} cm/s", WH), (" · accel ", GR), (f"{g:.2f} g" if g < 0.1 else f"{g:.1f} g", RED if g > 1 else TEAL), ((" · glides" if speed(t) > 0.005 else " · at rest") if g < 1 else " · yank!", WH)], fB(44), fade(t, T6 + 0.2, T7), center=True)
        else: stamp(d, t, RULE_LOCK_T, f"LOCKED after {RULE_LOCK_MM:.0f} mm", 1160)
    elif t < T8:
        a = fade(t, T7 + 0.05, T8 + 0.05); pill(d, 480, 340, [("HARD BRAKING ", RED), ("≥ 0.45 g", GOLD)], fB(50), a, out=RED, center=True)
        bx, bz = ball_pos(s["ball"])
        tag(d, t, (bx - BALL_R * 0.4, BALL_Y - BALL_R, bz + BALL_R * 0.2), -380, -260, [("STEEL ", WH), ("BALL", GOLD)], fB(44), fade(t, T_STEEL - 0.15, T8), GOLD, ymax=1060)
        _, end_, tip_ = lever(s["ball"]); mid = ((LEV_PIV[0] + end_[0]) / 2, (LEV_PIV[1] + end_[1]) / 2)
        tag(d, t, (mid[0], LEV_Y[0], mid[1]), 200, -330, [("lever ", WH), ("TRIPS", RED)], fB(44), fade(t, T_TRIPS - 0.15, T8), RED)
        if VEH_LOCK_T and t >= VEH_LOCK_T: stamp(d, t, VEH_LOCK_T, "LOCKED", 560)
        if t < T_STEEL: pill(d, 480, 440, [("the car slows → the ball rolls on", GR)], fB(34), fade(t, T7 + 0.4, T_STEEL + 0.2), center=True)
    elif t < T9:
        a = fade(t, T_ANS - 0.15, T9); panel(d, (60, 320, 900, 500), a, GOLD)
        ctext(d, 332, [("B · ", GOLD), ("ACCELERATION ", WH), ("✓", TEAL)], fB(62), a)
        ctext(d, 418, [("not speed: how ", GR), ("suddenly", GOLD), (" it moves", GR)], fB(40), fade(t, T_NOT8 - 0.15, T9))
        fq = fade(t, T_SO - 0.15, T9 + 0.2)
        if fq > 0: pill(d, 480, 1090, [("FAST but SMOOTH", GOLD), (" pull:", WH)], fB(46), fq, center=True); pill(d, 480, 1176, [("does it lock?", WH)], fB(46), fq, center=True)
    if t >= T9:
        a = fade(t, T9, DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 770), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 344, [("Your turn: ", GR), ("FAST but SMOOTH", GOLD)], fB(44), a)
        ctext(d, 408, [("pull — lock or glide?", WH)], fB(46), a)
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 494, [("Thank you for watching!", WH)], fB(48), ah)
        if ah > 0.01: heart(d, 480, 610, 30 * (1 + 0.08 * math.sin((t - T9) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 670, [("Like & follow for more puzzles", GR)], fB(34), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES[::-1] if a_ <= t < b_), None)
    if note:
        f = fI(28); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1448, 480 + tw / 2 + 18, 1494], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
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
    sr = 48000
    ev = [(c - 0.06, "whoosh", {"dur": 0.3}, 0.02) for c in HARD]
    # webbing glide: soft hiss bursts at a rate following the on-screen payout speed; pawl/ratchet ticks while the ring passes
    pay = ST["pay"]; th = ST["th"]; acc = 0.0; accw = 0.0
    for i in range(1, NF):
        t = i / FPS
        if any(abs(t - c) < 0.02 for c in HARD): continue
        dp = abs(pay[i] - pay[i - 1]) if np.isfinite(pay[i]) and np.isfinite(pay[i - 1]) else 0.0
        if dp > 0.05: continue
        accw += dp
        if accw >= 0.010 and not ST["locked"][i]:
            v = dp * FPS; accw = 0.0
            ev.append((t, "whoosh", {"dur": 0.10}, min(0.05, 0.006 + 0.10 * v)))
        dth = abs(th[i] - th[i - 1]) if np.isfinite(th[i]) and np.isfinite(th[i - 1]) else 0.0
        if dth > 1.0: continue
        acc += dth
        if acc >= PITCH and T_CUT2 <= t and not ST["locked"][i]:
            acc = 0.0; ev.append((t, "gear_tick", {"size": 0.25}, 0.05))
    # locks: hard metal clack + thud
    for tl, g in ((HOOK_LOCK_T, 0.55), (T_CLICK, 0.60), (RULE_LOCK_T, 0.55), (VEH_LOCK_T, 0.55)):
        if tl: ev += [(tl, "metal_hit", {"size": 0.12, "hardness": 0.9}, g), (tl + 0.004, "thud", {"mass": 0.10}, 0.22)]
    # pawl flipping out (slow motion): small tick; ball roll; lever tick on the disc tooth
    ev += [(T_FLIPS + 0.45, "gear_tick", {"size": 0.3}, 0.10)]
    ev += [(EV["veh"][3], "gear_tick", {"size": 0.35}, 0.16)]
    beds = [(T_ROLLS - 0.10, T_TRIPS - 0.05, "roll", {"speed": 0.35}, 0.08)]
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
        for s_ in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s_) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D}/{sd}/s_{float(s_):05.2f}.png"
            frame(i, p).save(f"{D}/ov/o_{float(s_):05.2f}.jpg", quality=88)
