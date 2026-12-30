"""Composite IG-024 'How does a tiny ball control the ink in a ballpoint pen?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (callouts projected through the render camera onto the 3D parts): question + A/B, ring on the ball, part labels (1.0 mm
tungsten-carbide ball, brass socket, rolled-in rim, ink paste), 'slowed x5' tag, live line-length / ball-turn counter (from the
integrated motion), 1 turn = pi x 1 mm card, ink film label, STOP / plug / air labels, answer, follow-up question, thank-you;
honesty notes (cutaway model, film thickness exaggerated, marker dots illustrative); karaoke captions.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (ballpoint scratch on paper following the real writing speed,
soft rolling grain in the slowed shots, cutaway slide whoosh + brass click on closing, pen lift and turn), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic24"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (244, 243, 238), (200, 203, 199)
TEAL, GOLD, RED, BLUE = (86, 190, 174), (226, 172, 80), (214, 104, 94), (150, 170, 230)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)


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
    x = max(40, min(x, 905 - tw)); y = max(250, min(y, 1330))
    d.rounded_rectangle([x - 16, y - 8, x + tw + 16, y + f.size + 14], radius=18, fill=INK + (int(alpha * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)
    return (x - tw - 16, y - 8, x + 16, y + f.size + 14)


def callout(d, t, p3, parts, f, a, lx, ly, col=GOLD, out=None):
    """pill at (lx, ly) (left x, top y) with a leader line to the projected 3D point p3 (dot at the point)"""
    if a <= 0.004: return
    q = project(t, p3)
    box = pill(d, lx, ly, parts, f, a, out=out)
    if q is None or box is None: return
    bx = min(max(q[0], box[0]), box[2]); by = box[3] if q[1] > box[3] else (box[1] if q[1] < box[1] else (box[1] + box[3]) / 2)
    d.line([(bx, by), q], fill=INK + (int(150 * a),), width=7); d.line([(bx, by), q], fill=col + (int(255 * a),), width=3)
    d.ellipse([q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9], fill=col + (int(255 * a),), outline=INK + (int(180 * a),), width=2)


def ring2d(d, c, r, col, a, w=6):
    if a <= 0.004 or c is None: return
    d.ellipse([c[0] - r - 2, c[1] - r - 2, c[0] + r + 2, c[1] + r + 2], outline=INK + (int(120 * a),), width=w + 4)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=col + (int(255 * a),), width=w)


def ball_px(t):
    """screen centre + radius of the ball"""
    c = ball_center(t); q = project(t, c)
    loc, tgt, lens = camera(t); dist = np.linalg.norm(np.array(c) - np.array(loc))
    return q, lens / 36.0 * 1920 * R / dist


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def note(d, lines, a, y=1296, t=None):
    if a <= 0.01: return
    if t is not None:
        q, r = ball_px(t)
        if q is not None and q[1] + r > y - 10 and q[1] - r < y + 100: y = int(min(1330, max(y, q[1] + r + 20))) if q[1] + r + 20 < 1330 else int(q[1] - r - 120)
    f = fI(30); tw = max(d.textlength(l, font=f) for l in lines)
    d.rounded_rectangle([470 - tw / 2 - 18, y, 470 + tw / 2 + 18, y + 10 + 44 * len(lines)], radius=20, fill=INK + (int(180 * a),))
    for k, l in enumerate(lines): ctext(d, y + 6 + 44 * k, [(l, GR)], f, 0.95 * a)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    L2W = lambda p: pen_local_to_world(t, p)
    # ---- hook: question from frame 0, then A / B
    if t < VOICE[2]:
        a = 1.0 if t < VOICE[2] - 0.25 else fade(t, 0, VOICE[2])
        d.rounded_rectangle((110, 250, 830, 400), 30, fill=INK + (int(198 * a),))
        ctext(d, 262, [("Why doesn't a pen", WH)], fB(54), a); ctext(d, 326, [("LEAK", GOLD), (" — or ", WH), ("DRY OUT?", GOLD)], fB(56), a)
        pill(d, 470, 430, [("A", GOLD), ("  a hidden valve inside", WH)], fB(40), fade(t, T_A - 0.15, VOICE[2]), center=True)
        pill(d, 470, 510, [("B", GOLD), ("  the tiny ball IS the valve", WH)], fB(40), fade(t, T_B - 0.15, VOICE[2]), center=True)
        if t >= T_BALL1 - 0.15:
            q, r = ball_px(t); ring2d(d, q, max(26, r * 1.25), GOLD, fade(t, T_BALL1 - 0.15, VOICE[2]), 6)
    # ---- inside: parts
    if VOICE[2] - 0.05 <= t < T_ANS + 1.4:
        a = fade(t, T_LOOK + 0.9, T_ANS + 1.4)
        pill(d, 470, 262, [("CUTAWAY", TEAL), (" · front half removed", WH)], fB(38), fade(t, T_LOOK + 0.2, T_MM - 0.1), center=True)
        callout(d, t, L2W((0, -0.5 * 0.0, 0.0)), [("1.0 mm ", GOLD), ("tungsten-carbide ball", WH)], fB(36), fade(t, T_MM - 0.1, T_BRASS - 0.1), 80, 1180)
        callout(d, t, L2W((0.50, 0.0, 1.3)), [("brass ", GOLD), ("socket", WH)], fB(40), fade(t, T_BRASS - 0.1, T_RIM - 0.05), 560, 640)
        if T_RIM - 0.1 <= t < T_THICK:
            ra = fade(t, T_RIM - 0.1, T_THICK)
            callout(d, t, L2W((-LIP_RI - 0.02, 0.0, LIP_Z)), [("rim rolled in", GOLD)], fB(38), ra, 90, 420)
            callout(d, t, L2W((LIP_RI + 0.02, 0.0, LIP_Z)), [("opening < ball", WH)], fB(34), ra * fade(t, T_RIM + 0.5, T_THICK), 560, 1180)
        callout(d, t, L2W((0.0, 0.0, 1.35)), [("ink ", BLUE), ("paste", WH)], fB(40), fade(t, T_THICK + 0.05, T_WRITE - 0.1), 560, 430, col=BLUE)
        # rolling: slowed tag + live counter
        if T_WRITE - 0.1 <= t < T_STOP + 1.2:
            ca = fade(t, T_WRITE - 0.1, T_STOP + 1.2)
            ln = s_at(t) - s_at(T_WRITE - 0.1); tr = ln / (2 * math.pi * R)
            pill(d, 470, 262, [("line ", WH), (f"{ln:4.1f} mm", GOLD), ("   ball turns ", WH), (f"{tr:3.1f}", TEAL)], fB(42), ca, center=True)
            pill(d, 80, 440, [("slowed ×5", GR)], fB(32), fade(t, T_WRITE, T_STOP + 0.6))
        if T_THREE - 0.1 <= t < T_FILM - 0.1:
            pill(d, 470, 352, [("1 turn = π × 1 mm ≈ 3.14 mm → ", WH), ("3.2 turns/cm", GOLD)], fB(32), fade(t, T_THREE - 0.1, T_FILM - 0.1), center=True, out=GOLD)
        if T_FILM - 0.15 <= t < T_STOP:
            dv = last_dir(t); c = ball_center(t)
            p = (c[0] + 0.40 * dv[0], c[1] + 0.40 * dv[1] - 0.15, c[2] - 0.05)
            callout(d, t, p, [("ink film", BLUE), (" → paper", WH)], fB(38), fade(t, T_FILM - 0.15, T_STOP), 560, 1150, col=BLUE)
        # stop: plug, paste, air
        if T_STOP - 0.05 <= t < T_ANS:
            pill(d, 470, 352, [("STOP", RED)], fB(48), fade(t, T_STOP - 0.05, T_PLUG - 0.15), center=True)
            q, r = ball_px(t); ring2d(d, q, r * 1.08, GOLD, fade(t, T_PLUG - 0.1, T_PASTE - 0.1), 6)
            pill(d, 470, 352, [("ball = ", WH), ("PLUG", GOLD)], fB(48), fade(t, T_PLUG - 0.1, T_PASTE - 0.1), center=True, out=GOLD)
            pill(d, 470, 352, [("thick paste ", BLUE), ("can't squeeze past", WH)], fB(40), fade(t, T_PASTE - 0.1, T_AIR - 0.1), center=True)
            if t >= T_AIR - 0.1:
                aa = fade(t, T_AIR - 0.1, T_ANS)
                pill(d, 470, 352, [("air ", WH), ("✕", RED), (" can't reach the ink", WH)], fB(40), aa, center=True, out=RED)
                # air arrows from outside towards the rim, stopped by the ball (red bar)
                lip = project(t, L2W((-LIP_RO - 0.05, 0.0, LIP_Z + 0.05)))
                if lip is not None and aa > 0.01:
                    for k, dy in enumerate((-70, 0, 70)):
                        x0, y0 = lip[0] - 230, lip[1] + dy - 40; x1, y1 = lip[0] - 40, lip[1] + dy * 0.3
                        d.line([(x0, y0), (x1, y1)], fill=(230, 236, 242, int(230 * aa)), width=6)
                        ang = math.atan2(y1 - y0, x1 - x0); hd = [(x1, y1), (x1 - 22 * math.cos(ang - 0.45), y1 - 22 * math.sin(ang - 0.45)), (x1 - 22 * math.cos(ang + 0.45), y1 - 22 * math.sin(ang + 0.45))]
                        d.polygon(hd, fill=(230, 236, 242, int(230 * aa)))
                    d.line([(lip[0] - 20, lip[1] - 110), (lip[0] - 20, lip[1] + 110)], fill=RED + (int(255 * aa),), width=9)
        notes = ["cutaway model · ink film shown thicker", "teal dots = markers (illustrative)"]
        note(d, notes, fade(t, T_LOOK + 1.0, T_ANS + 0.3), t=t)
    # ---- answer, follow-up, thank-you
    if t >= T_ANS - 0.1:
        pill(d, 470, 262, [("Answer: ", WH), ("B", GOLD), ("  the ball is a rolling valve", WH)], fB(42), fade(t, T_ANS - 0.1, T_SO - 0.1), center=True, out=GOLD)
        if T_SO - 0.1 <= t < CTA:
            pill(d, 470, 262, [("So why does it quit", WH)], fB(50), fade(t, T_SO - 0.1, CTA), center=True)
            pill(d, 470, 350, [("UPSIDE DOWN?", GOLD)], fB(62), fade(t, T_UPSIDE - 0.15, CTA), center=True, out=GOLD)
        if t >= CTA - 0.1:
            pill(d, 470, 498, [("Upside down: why? ", GOLD), (" Tell us below", GR)], fB(40), fade(t, CTA + 0.05, DUR + 1, 0.3), center=True, out=GOLD)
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
            q, r = ball_px(t)
            if q is not None and r > 12 and abs(q[0] - 470) < tw / 2 + r + 30 and q[1] + r > y - 20 and q[1] - r < y + 82:
                y = int(min(y, q[1] - r - 100)) if q[1] - r - 100 > 560 else int(max(y, q[1] + r + 24))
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
    rng = np.random.default_rng(24); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(T_LOOK - 0.05, "whoosh", {"dur": 0.9}, 0.020), (T_CLOSE0 + 0.1, "whoosh", {"dur": 0.9}, 0.016), (T_CLOSE1 - 0.03, "gear_tick", {"size": 0.5}, 0.05),
          (T_STOP + 0.45, "gear_tick", {"size": 0.25}, 0.025), (T_LIFT0 + 0.05, "gear_tick", {"size": 0.35}, 0.03), (T_LIFT0 + 0.4, "whoosh", {"dur": 1.4}, 0.016)]
    # ball rolling: one very soft tick per half turn in the slowed shots (turn times from the integrated motion)
    k = 1; t0 = T_WRITE - 0.1
    for x in np.arange(t0, T_STOP + 0.6, 1 / 240):
        if turns_since(x, t0) >= 0.5 * k: ev.append((x, "gear_tick", {"size": 0.18}, 0.012)); k += 1
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.55
    # ballpoint on paper: dry scratch whose level/brightness follows the real writing speed (fast hook) and a softer grain in slow motion
    sc_ = band(rng.normal(0, 1, n), sr, 1800, 9000) * (1 + 0.6 * band(rng.normal(0, 1, n), sr, 8, 40) / 0.02); sc_ /= np.max(np.abs(sc_))
    def fastw(x): return speed(x) / V_FAST if x < T_LOOK + 0.6 else 0.0
    buf += sc_ * env(tt, fastw) * 0.14
    gr = band(rng.normal(0, 1, n), sr, 500, 3500); gr /= np.max(np.abs(gr))
    def sloww(x): return speed(x) / V_SLOW if T_WRITE - 0.2 < x < T_STOP + 0.6 else 0.0
    buf += gr * env(tt, sloww) * 0.05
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
