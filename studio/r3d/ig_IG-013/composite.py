"""Composite IG-013 'An EMPTY lift going down - why does the motor have to work?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps,
overlays projected through the render camera (mass labels on the car and the counterweight, direction arrows, motor power meter driven
by the model P = unbalance x g x v, A/B choice, answer table, follow-up question, thank-you), karaoke captions in the safe zone
(y 250-1500, clear of the right 15 %). Audio = Edge voice (en-US-AndrewNeural) + motion-synced SFX (traction-machine hum that follows
the rope speed and the load, rope/sheave rumble, guide-shoe swish, soft cut whooshes, brake/regeneration tone), NO music,
loudnorm -14 LUFS, TP <= -1.5 dBTP.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic13"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
TEAL_D, RED_D = (50, 143, 131), (185, 75, 66)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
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
        if w["text"].lower().startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    raise KeyError(word)


T_A, T_B1 = wt(1, "A"), wt(1, "B")
T_ROPES, T_CWW = wt(2, "ropes"), wt(2, "counterweight")
T_CAR3, T_CW3, T_HALF = wt(3, "car"), wt(3, "counterweight"), wt(3, "half")
T_UP4, T_MOT4, T_KW = wt(4, "up"), wt(4, "motor"), wt(4, "kilowatts")
T_FULL5, T_HEAVY5, T_BRK5, T_FEED5 = wt(5, "full"), wt(5, "heavier"), wt(5, "brakes"), wt(5, "feed")
T_B6, T_EMPTY6, T_FULL6 = wt(6, "B"), wt(6, "empty"), wt(6, "full")
T_POW7, T_THANK, T_LIKE = wt(7, "power"), wt(7, "Thanks"), wt(7, "Like")


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens, _ = cam_at(t)
    loc, tgt, p = np.array(loc, float), np.array(tgt, float), np.array(p, float)
    zc = -(tgt - loc); zc /= np.linalg.norm(zc); xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc); yc = np.cross(zc, xc)
    d = p - loc; z = -d @ zc
    if z <= 1e-6: return None
    f = lens / 24.0 * H_
    return (W_ / 2 + f * (d @ xc) / z, H_ / 2 - f * (d @ yc) / z)


def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)


def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(218 * a),), outline=(out + (int(210 * a),)) if out else None, width=3)


def pill(d, x, y, parts, f, a, out=None, center=False):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts)
    if center: x -= tw / 2
    x = max(70, min(x, 900 - tw))
    d.rounded_rectangle([x - 18, y - 8, x + tw + 18, y + f.size + 16], radius=18, fill=INK + (int(222 * a),), outline=(out + (int(230 * a),)) if out else None, width=3)
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (int(255 * a),)); x += d.textlength(s, font=f)


def arrow(d, p0, p1, col, a, w=14):
    if not p0 or not p1 or a <= 0.004: return
    c = col + (int(255 * a),); d.line([p0, p1], fill=INK + (int(170 * a),), width=w + 8); d.line([p0, p1], fill=c, width=w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); L = 2.6 * w
    pts = [p1, (p1[0] - L * math.cos(ang - 0.45), p1[1] - L * math.sin(ang - 0.45)), (p1[0] - L * math.cos(ang + 0.45), p1[1] - L * math.sin(ang + 0.45))]
    d.polygon(pts, fill=c)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def meter(d, t, a, y=1110):
    """motor power meter of the ideal model: P = (unbalance) g v; red = driving, teal = braking / feeding back"""
    if a <= 0.004: return
    P = power_kw(t); x0, x1 = 110, 850; xm = (x0 + x1) / 2
    d.rounded_rectangle([x0 - 30, y - 70, x1 + 30, y + 120], 26, fill=INK + (int(225 * a),))
    lab = "MOTOR DRIVES" if P > 0.05 else ("MOTOR BRAKES" if P < -0.05 else "MOTOR")
    col = RED if P > 0.05 else TEAL
    ctext(d, y - 58, [(lab + "  ", col), (f"{P:+.1f} kW", WH)], fB(40), a)
    d.rounded_rectangle([x0, y + 10, x1, y + 44], 17, fill=(70, 78, 86, int(255 * a)))
    k = max(-1.0, min(1.0, P / 6.0)); xe = xm + k * (x1 - xm)
    if abs(k) > 0.01: d.rounded_rectangle([min(xm, xe), y + 10, max(xm, xe), y + 44], 17, fill=col + (int(255 * a),))
    d.line([(xm, y + 2), (xm, y + 52)], fill=WH + (int(255 * a),), width=3)
    f = fB(24); d.text((x0, y + 58), "← feeds back", font=f, fill=GR + (int(255 * a),)); tw = d.textlength("uses power →", font=f); d.text((x1 - tw, y + 58), "uses power →", font=f, fill=GR + (int(255 * a),))
    ctext(d, y + 84, [("model: 500 kg × 9.81 m/s² × 1.0 m/s", GR)], fI(24), a)


def label(t):
    k = shot(t)[2]
    if k == "car1": return "CUTAWAY · 10-stop lift · EMPTY car · 1.0 m/s"
    if k == "top": return "MACHINE ROOM · traction sheave"
    if k == "cross": return "CUTAWAY · car ↓  counterweight ↑"
    if k == "motor": return "MACHINE ROOM · empty car going down"
    if k == "car2": return "FULL car · 40 × 25 kg test weights"
    if k == "brake": return "MACHINE ROOM · full car going down"
    if k == "answer": return "FULL car ↓  counterweight ↑"
    return ""


NOTES = [(0.0, VOICE[2] - 0.1, "3D model · traction lift with counterweight · real time"),
         (VOICE[2] - 0.1, VOICE[3], "4 steel ropes: car → traction sheave → deflector sheave → counterweight"),
         (VOICE[3], VOICE[4], "counterweight = car + 40–50 % of the rated load (TK Elevator) · model: 50 %"),
         (VOICE[4], R2_CUT, "ideal model: no friction, rope mass and losses left out"),
         (R2_CUT, VOICE[6] - 0.1, "regenerative drives return power when a heavy car goes down (Otis ReGen)"),
         (VOICE[6] - 0.1, CTA, "same 500 kg unbalance → same ≈ 5 kW in both hard cases (ideal model)")]


def mass_tag(d, t, x, z, parts, a, out=None, dx=0):
    p = project(t, (x, -0.75, z))
    if p and -400 < p[1] < 2300:                       # keep the tag clear of the top panel and of the captions / notes (y 1320-1500)
        pill(d, p[0] + dx, min(1240, max(560, p[1] - 30)), parts, fB(40), a, out, center=True)


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    lab = label(t); zc, v = car(t); zw = cw_z(t); k = shot(t)[2]
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < VOICE[1] - 0.05:
        a = 1.0 if t < 0.02 else fade(t, 0, VOICE[1] - 0.05)
        panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("EMPTY", GOLD), (" lift going ", WH), ("DOWN", TEAL)], fB(58), a)
        ctext(d, 418, [("does the motor ", WH), ("WORK?", GOLD)], fB(58), a)
    elif t < VOICE[2] - 0.1:
        a = fade(t, VOICE[1] - 0.05, VOICE[2] - 0.1); panel(d, (60, 318, 900, 600), a)
        ctext(d, 334, [("Does the motor work?", WH)], fB(52), a)
        pill(d, 110, 420, [("A · ", GOLD), ("no, gravity does it", WH)], fB(42), fade(t, T_A - 0.2, VOICE[2] - 0.1))
        pill(d, 110, 500, [("B · ", GOLD), ("yes, it works hard", WH)], fB(42), fade(t, T_B1 - 0.2, VOICE[2] - 0.1))
    elif t < VOICE[3]:
        a = fade(t, VOICE[2] - 0.1, VOICE[3]); panel(d, (60, 318, 900, 520), a)
        if t < T_CWW - 0.25:
            ctext(d, 334, [("follow the ", WH), ("ROPES", TEAL)], fB(58), a); ctext(d, 418, [("over the wheel at the top", WH)], fB(44), fade(t, T_ROPES + 0.3, VOICE[3]))
            p0, p1 = project(t, (TSX - TSR, -0.2, TSZ - 0.55)), project(t, (TSX - TSR, -0.2, TSZ - 0.05))
            arrow(d, p0, p1, TEAL, fade(t, T_ROPES, T_CWW - 0.25), 10)
        else:
            ctext(d, 334, [("a 2nd weight:", WH)], fB(54), a); ctext(d, 418, [("the ", WH), ("COUNTERWEIGHT", GOLD)], fB(56), a)
            mass_tag(d, t, CWX, zw + CWH / 2, [("counterweight", GOLD)], fade(t, T_CWW, VOICE[3]), GOLD)
    elif t < VOICE[4]:
        a = fade(t, VOICE[3], VOICE[4]); panel(d, (60, 318, 900, 520), a)
        ctext(d, 334, [("car ", WH), ("1000 kg", WH), ("  ·  counterweight ", WH), ("1500 kg", GOLD)], fB(42), a)
        ctext(d, 418, [("= car + ", WH), ("½ full load", GOLD), (" (1000 kg)", GR)], fB(44), fade(t, T_HALF - 0.15, VOICE[4]))
        mass_tag(d, t, CARX, zc + 1.2, [("CAR ", WH), ("1000 kg", WH), (" · empty", GR)], fade(t, T_CAR3 - 0.1, VOICE[4]), None, -20)
        mass_tag(d, t, CWX, zw + 0.7, [("1500 kg", GOLD)], fade(t, T_CW3 - 0.1, VOICE[4]), GOLD, -40)
    elif t < R2_CUT:
        a = fade(t, VOICE[4], R2_CUT); panel(d, (60, 318, 900, 520), a)
        if k == "cross":
            ctext(d, 334, [("empty car ", WH), ("DOWN", TEAL), (" =", WH)], fB(54), a)
            ctext(d, 418, [("heavier side ", WH), ("UP", RED)], fB(56), fade(t, T_UP4 - 0.3, R2_CUT))
            p = project(t, (CWX + CWW / 2 + 0.12, -0.75, zw + CWH / 2))
            if p: xa = min(860, p[0]); arrow(d, (xa, 1180), (xa, 640), RED, fade(t, T_UP4 - 0.3, R2_CUT), 16)
            mass_tag(d, t, CWX, zw + 0.7, [("+500 kg ", RED), ("must go up", WH)], fade(t, VOICE[4] + 0.6, R2_CUT), RED, -150)
        else:
            ctext(d, 334, [("the motor lifts ", WH), ("500 kg", RED)], fB(54), a)
            ctext(d, 418, [("≈ ", WH), ("5 kW", GOLD), (" at 1 m/s", WH)], fB(56), fade(t, T_KW - 0.5, R2_CUT))
            meter(d, t, fade(t, T_MOT4 - 0.2, R2_CUT))
    elif t < VOICE[6] - 0.1:
        a = fade(t, R2_CUT, VOICE[6] - 0.1); panel(d, (60, 318, 900, 520), a)
        if k == "car2":
            ctext(d, 334, [("FULL", GOLD), (" car: +1000 kg", WH)], fB(56), a)
            ctext(d, 418, [("car side ", WH), ("2000", RED), (" > 1500 kg", WH)], fB(50), fade(t, T_HEAVY5 - 0.2, VOICE[6]))
            mass_tag(d, t, CARX, zc + 1.0, [("1000 kg load", GOLD)], fade(t, T_FULL5 - 0.1, VOICE[6]), GOLD)
        else:
            ctext(d, 334, [("the motor only ", WH), ("BRAKES", TEAL)], fB(54), a)
            ctext(d, 418, [("and can ", WH), ("feed power back", TEAL)], fB(50), fade(t, T_FEED5 - 0.3, VOICE[6]))
            meter(d, t, a)
            c = project(t, (TSX, 0.17, TSZ + 0.18))
            if c:
                rr = 80 + 6 * math.sin(t * 6); aa = fade(t, T_BRK5 - 0.3, VOICE[6] - 0.1)
                d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], outline=TEAL + (int(255 * aa),), width=7)
    elif t < CTA:
        a = fade(t, VOICE[6] - 0.1, CTA); panel(d, (60, 318, 900, 760), a)
        ctext(d, 334, [("Answer: ", WH), ("B", GOLD)], fB(64), fade(t, T_B6 - 0.15, CTA) if t > VOICE[6] + 0.05 else a)
        rows = [("empty ↓", "DRIVES", RED, T_EMPTY6), ("full ↑", "DRIVES", RED, T_FULL6), ("empty ↑", "brakes", TEAL, T_FULL6 + 0.5), ("full ↓", "brakes", TEAL, T_FULL6 + 0.5)]
        for i, (s1, s2, c2, ta) in enumerate(rows):
            x = 110 + (i // 2) * 400; y = 440 + (i % 2) * 74
            aa = fade(t, ta - 0.15, CTA); f = fB(40)
            if aa > 0: d.text((x, y), s1, font=f, fill=WH + (int(255 * aa),)); d.text((x + 185, y), s2, font=f, fill=c2 + (int(255 * aa),))
        ctext(d, 624, [("same 500 kg difference → ≈ 5 kW", GR)], fB(34), fade(t, T_FULL6, CTA))
    if t >= CTA:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((90, 318, 870, 900), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 342, [("Your turn:", GR)], fB(44), a)
        ctext(d, 408, [("when does a lift need", WH)], fB(50), fade(t, CTA + 0.1, DUR + 1, 0.3))
        ctext(d, 478, [("almost ", WH), ("NO POWER?", GOLD)], fB(62), fade(t, T_POW7 - 0.4, DUR + 1, 0.3))
        ctext(d, 578, [("answer in the comments", GR)], fB(36), fade(t, T_POW7 + 0.4, DUR + 1, 0.3))
        ctext(d, 660, [("Thank you for watching!", WH)], fB(46), fade(t, T_THANK - 0.05, DUR + 1, 0.3)); ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        if ah > 0.01: heart(d, 480, 772, 30 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 826, [("Like & follow for more puzzles", GR)], fB(30), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1452, 480 + tw / 2 + 18, 1490], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1340
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 78], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def env(tt, fn):
    ts = tt[::480]; e = np.array([fn(x) for x in ts]); return np.interp(tt, ts, e)


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(13); sr = 48000; n = int(DUR * sr); tt = np.arange(n) / sr
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.03) for c in HARD]
    ev += [(T_CROSS - 0.35, "whoosh", {"dur": 0.9}, 0.10)]                               # counterweight passes the car
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5
    spd = env(tt, lambda x: abs(car(x)[1]))                                               # rope speed 0..1 m/s
    # where is the camera: machine room (motor loud) or shaft (motor distant, rope/shoe noise)
    mr = env(tt, lambda x: 1.0 if shot(x)[2] in ("top", "motor", "brake") else 0.25); mr = np.convolve(mr, np.ones(1200) / 1200, mode="same")
    pw = env(tt, lambda x: power_kw(x))
    # traction machine: electric hum (2 x mains-like + harmonics, pitch follows the speed) + inverter whine; load raises the level
    f0 = 100.0; ph = 2 * np.pi * np.cumsum(f0 * (0.6 + 0.4 * spd)) / sr
    hum = np.sin(ph) * 0.6 + np.sin(2 * ph) * 0.3 + np.sin(3 * ph + 1) * 0.12
    wph = 2 * np.pi * np.cumsum(900 + 1300 * spd) / sr; whine = np.sin(wph) * 0.05
    load = 0.55 + 0.45 * np.abs(pw) / 5.0
    buf += (hum + whine) * spd * load * mr * 0.32
    # regeneration: slightly different inverter tone while braking
    reg = np.clip(-pw / 5.0, 0, 1); buf += np.sin(2 * np.pi * np.cumsum(np.full(n, 1650.0)) / sr) * 0.03 * reg * spd * mr
    # ropes over the sheave + guide shoes on the rails: band noise following the speed
    rope = band(rng.normal(0, 1, n), sr, 120, 1800); rope /= np.max(np.abs(rope))
    shoe = band(rng.normal(0, 1, n), sr, 1500, 7000); shoe /= np.max(np.abs(shoe))
    rr = sfx.roll(DUR, speed=1.0); rr = rr[:n] if len(rr) >= n else np.pad(rr, (0, n - len(rr)))
    buf += rope * spd * 0.10 * mr + rr * spd * 0.05 + shoe * spd * (1.2 - mr) * 0.05
    # air in the shaft (room tone)
    buf += band(rng.normal(0, 1, n), sr, 60, 400) / 8 * 0.05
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
            im = Image.open(p)
            if im.size != (W_, H_): im = im.resize((W_, H_))           # preview only (stills test at low res); the video asserts native size
            im = im.convert("RGBA"); im.alpha_composite(overlay(i / FPS)); im.convert("RGB").save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
