"""Composite IG-011 'Will melting ice overflow a full glass?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps,
overlays (question + A/B/C, water-line marker projected through the same camera, cutaway labels 100 mL below / 9 mL above, time-lapse
level gauge, answer, sea-ice follow-up, thank-you, karaoke captions), audio = Edge voice + motion-synced SFX (ice clink as the cube
drifts against the glass at the start, soft crackle while the ice melts in the time-lapse, water trickle, cut whooshes, room tone),
NO music, two-pass loudnorm -14 LUFS / TP -1.5 dBTP.
python3 composite.py times | audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic11"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED, BLUE = (86, 190, 174), (216, 163, 74), (214, 104, 94), (150, 178, 206)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{VD}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)


def wt(sec, word, nth=0):
    k = 0
    for w in json.load(open(f"{VD}/v{sec}/w.json"))["words"]:
        if w["text"].lower().startswith(word.lower()):
            if k == nth: return VOICE[sec] + w["start"]
            k += 1
    raise KeyError(word)


T_OVER, T_STAY, T_DROP = wt(0, "overflow"), wt(0, "stay"), wt(0, "drop")
T_NINE, T_FREEZE, T_BELOW = wt(1, "nine"), wt(1, "freezes"), wt(1, "below")
T_WEIGHT, T_G100, T_ML100 = wt(2, "weight"), wt(2, "hundred"), wt(2, "hundred", 1)
T_109, T_EXTRA = wt(3, "nine"), wt(3, "extra")
T_MELT, T_EXACT = wt(4, "melt"), wt(4, "exactly")
T_HOLE, T_LEVEL, T_B = wt(5, "hole"), wt(5, "level"), wt(5, "B.")
T_SEA, T_TELL, T_THANK, T_FOLLOW = wt(6, "sea"), wt(6, "Tell"), wt(6, "Thank"), wt(6, "follow")
B = shot_bounds
LIFT = 0.004


def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))


def project(t, p):
    (loc, tgt), lens = cam(t)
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


def pill(d, x, y, parts, col, a, size=34, center=True):
    if a <= 0.004: return
    f = fB(size); tw = sum(d.textlength(s, font=f) for s, _ in parts); al = int(245 * a)
    bx = x - tw / 2 if center else x; bx = max(60, min(900 - tw, bx)); y = max(250, min(1330, y))
    d.rounded_rectangle((bx - 14, y - 6, bx + tw + 14, y + size + 12), 14, fill=INK + (int(220 * a),), outline=col + (al,), width=3)
    for s, c in parts: d.text((bx, y), s, font=f, fill=c + (al,)); bx += d.textlength(s, font=f)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


def dashed(d, x0, x1, y, col, a, w=4, dash=18, gap=10):
    if a <= 0.004: return
    x = x0
    while x < x1: d.line((x, y, min(x1, x + dash), y), fill=col + (int(240 * a),), width=w); x += dash + gap


def waterline(d, t, a, label=True, side="left"):
    """teal dashed line on the real water line of the cut plane (x from -r to +r at y = 0, z = ZW)"""
    p0 = project(t, (-r_in(ZW), 0.0, ZW + LIFT)); p1 = project(t, (r_in(ZW), 0.0, ZW + LIFT))
    if not p0 or not p1: return
    y = (p0[1] + p1[1]) / 2; dashed(d, p0[0] - 30, p1[0] + 30, y, TEAL, a)
    if label: pill(d, p0[0] - 10 if side == "left" else p1[0] - 200, y - 62, [("WATER LINE", TEAL)], TEAL, a, 28, center=False)
    return y


NOTES = [(0.0, B[1], "3D model · 100 g ice cube in fresh water"),
         (B[1], B[4], "cutaway model · ice 0.917 g/mL, water 1.000 g/mL"),
         (B[4], B[5], "time-lapse · ideal: same temperature, no evaporation"),
         (B[5], CTA, "real glasses: the level can shift by a hair as the water cools")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); k = shot(t)
    if k == 0:
        a = 1.0 if t < 0.02 else fade(t, 0, B[1] - 0.05)
        panel(d, (60, 300, 900, 520), a)
        ctext(d, 318, [("FULL GLASS ", WH), ("+ ICE", BLUE)], fB(62), a)
        ctext(d, 410, [("melts → will it ", GR), ("OVERFLOW", RED), ("?", GR)], fB(50), a)
        for j, (lt, txt, col, ts) in enumerate((("A", "overflows", RED, T_OVER), ("B", "stays level", TEAL, T_STAY), ("C", "drops", BLUE, T_DROP))):
            pill(d, 230 + 250 * j if j != 1 else 480, 560, [(lt + " · ", GR), (txt, WH)], col, fade(t, 0.9 + 0.3 * j, B[1] - 0.05), 36)
        yw = waterline(d, t, fade(t, 1.4, B[1] - 0.05), label=False)
        if yw: pill(d, 640, yw - 66, [("brim-full", TEAL)], TEAL, fade(t, 1.4, B[1] - 0.05), 28, center=False)
    elif k in (1, 2, 3):
        pill(d, 60, 250, [("CUTAWAY", WH)], BLUE, fade(t, B[1], B[4]), 28, center=False)
        waterline(d, t, fade(t, B[1] + 0.3, B[4] + 0.2))
        a = fade(t, B[1] + 0.05, B[4]); panel(d, (60, 320, 900, 480), a)
        if t < T_WEIGHT - 0.4:
            ctext(d, 336, [("freezing: water ", GR), ("+9 %", GOLD), (" volume", GR)], fB(50), fade(t, T_NINE - 0.15, T_WEIGHT - 0.4) if t > T_NINE - 0.15 else 0)
            ctext(d, 336, [("cut it ", GR), ("open", WH)], fB(56), fade(t, B[1], T_NINE - 0.15)) if t < T_NINE - 0.15 else None
            ctext(d, 410, [("91.7 %", TEAL), (" of the cube below the surface", GR)], fB(32), fade(t, T_BELOW - 0.2, T_WEIGHT - 0.4))
        elif t < T_109 - 0.8:
            ctext(d, 336, [("pushes aside its own ", GR), ("WEIGHT", TEAL)], fB(48), fade(t, T_WEIGHT - 0.4, T_109 - 0.8))
            ctext(d, 410, [("100 g", WH), (" of ice → ", GR), ("100 mL", TEAL), (" of water moved", GR)], fB(34), fade(t, T_G100 - 0.1, T_109 - 0.8))
        else:
            ctext(d, 336, [("the cube: ", GR), ("109 mL", GOLD)], fB(56), fade(t, T_109 - 0.8, B[4]))
            ctext(d, 410, [("100 mL", TEAL), (" below  +  ", GR), ("9 mL", GOLD), (" above", GR)], fB(36), fade(t, T_EXTRA - 0.2, B[4]))
        # side tags on the cut face
        if t > T_BELOW - 0.2 and t < B[4]:
            a_, p_, zc, _ = ice_pose(t); q = project(t, (a_ * 0.75, 0.0, zc - a_ * 0.35 + LIFT))
            if q and t > T_G100 - 0.1: pill(d, q[0] + 40, q[1], [("100 mL", TEAL)], TEAL, fade(t, T_G100 - 0.1, B[4]), 34, center=False)
            q2 = project(t, (a_ * 0.75, 0.0, zc + a_ + 0.006 + LIFT))
            q2 = project(t, (a_ * 0.75, 0.0, (zc + a_ + ZW) / 2 + LIFT))
            if q2 and t > T_EXTRA - 0.2: pill(d, q2[0] + 40, max(520, q2[1] - 24), [("9 mL", GOLD)], GOLD, fade(t, T_EXTRA - 0.2, B[4]), 34, center=False)
    elif k == 4:
        pill(d, 60, 250, [("TIME-LAPSE", WH)], BLUE, fade(t, B[4], B[5]), 28, center=False)
        waterline(d, t, fade(t, B[4], B[5] + 0.2))
        a = fade(t, B[4] + 0.05, B[5]); panel(d, (60, 320, 900, 480), a)
        if t < T_HOLE - 0.3:
            ctext(d, 336, [("100 g", WH), (" of ice → ", GR), ("100 mL", TEAL), (" of water", GR)], fB(46), fade(t, T_MELT + 0.6, T_HOLE - 0.3))
            ctext(d, 336, [("let it ", GR), ("melt", BLUE)], fB(56), fade(t, B[4], T_MELT + 0.6)) if t < T_MELT + 0.6 else None
        else:
            ctext(d, 336, [("it fills the ", GR), ("hole", TEAL), (" exactly", GR)], fB(52), fade(t, T_HOLE - 0.3, B[5]))
        ctext(d, 410, [("level change: ", GR), ("0.0 mm", TEAL)], fB(36), fade(t, T_MELT + 0.6, B[5]))
        # ice left (live)
        pill(d, 60, 1300, [("ice left ", GR), (f"{100 * melt_frac(t):3.0f} g", WH)], BLUE, fade(t, B[4] + 0.3, B[5]), 30, center=False)
    elif k == 5:
        yw = waterline(d, t, fade(t, B[5] + 0.1, B[6]), label=False)
        a = fade(t, B[5] + 0.05, B[6]); panel(d, (60, 320, 900, 480), a)
        ctext(d, 336, [("still brim-full", WH)], fB(56), a)
        ctext(d, 410, [("not one drop spills", TEAL)], fB(38), fade(t, T_LEVEL - 0.1, B[6]))
        pill(d, 480, 560, [("B · ", GR), ("stays level ✓", TEAL)], TEAL, fade(t, T_B - 0.15, B[6]), 40)
    if k == 6:
        a = fade(t, CTA, DUR + 1, 0.3)
        d.rounded_rectangle((70, 300, 890, 760), 40, fill=INK + (int(225 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 320, [("B ✓ ", TEAL), ("the level stays the same", WH)], fB(44), a)
        ctext(d, 400, [("Why does melting ", WH), ("SEA", BLUE), (" ice", WH)], fB(48), fade(t, T_SEA - 0.6, DUR + 1, 0.3))
        ctext(d, 460, [("still raise the ocean ", WH), ("a little", GOLD), ("?", WH)], fB(48), fade(t, T_SEA - 0.2, DUR + 1, 0.3))
        ctext(d, 540, [("tell us below", GR)], fB(34), fade(t, T_TELL - 0.05, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 610, [("Thank you for watching!", WH)], fB(44), ah, 455)
        if ah > 0.01: heart(d, 790, 635, 24 * (1 + 0.08 * math.sin((t - CTA) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 684, [("Like & follow for a new puzzle", GR)], fB(32), fade(t, T_FOLLOW - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA:
        f = fI(24); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1492, 480 + tw / 2 + 18, 1530], radius=18, fill=INK + (180,)); ctext(d, 1496, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1398
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 78], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def band(x, sr, lo, hi):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / sr); F[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(F, len(x))


def crackle(sr, n, rng):
    """melting-ice crackle: sparse tiny clicks whose rate follows the melt speed (time-lapse), plus a faint trickle"""
    out = np.zeros(n); tt = np.arange(n) / sr
    rate = np.array([max(0.0, melt_frac(x - 0.01) - melt_frac(x + 0.01)) / 0.02 for x in tt[::sr // 100]]); rate = np.interp(tt, tt[::sr // 100], rate)
    clicks = rng.random(n) < rate * 45 / sr
    for i in np.nonzero(clicks)[0]:
        L = int(sr * 0.006); seg_ = rng.normal(0, 1, L) * np.exp(-np.arange(L) / (sr * 0.0012))
        out[i:i + L] += seg_[:max(0, min(L, n - i))] * rng.uniform(0.3, 1.0)
    out = band(out, sr, 1500, 9000); out /= max(1e-9, np.max(np.abs(out)))
    tr = band(rng.normal(0, 1, n), sr, 400, 3000) * (1 + 0.6 * np.sin(2 * np.pi * 7 * tt) * np.sin(2 * np.pi * 1.3 * tt)); tr /= np.max(np.abs(tr))
    return out * 0.8 + tr * np.clip(rate / max(1e-9, rate.max()), 0, 1) * 0.25


def audio():
    from scipy.io import wavfile
    rng = np.random.default_rng(7)
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.03) for c in CUTS]
    ev += [(0.05, "glass_ping", {"size": 0.22}, 0.05), (1.9, "glass_ping", {"size": 0.20}, 0.03)]      # cube nudging the glass (it drifts)
    ev += [(B[1] + 0.05, "glass_ping", {"size": 0.35}, 0.02)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.5; n = len(buf)
    buf += crackle(sr, n, rng) * 0.22
    bed = band(rng.normal(0, 1, n), sr, 80, 900); bed /= np.max(np.abs(bed)); buf += bed * 0.012
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le", f"{D}/premix.wav"], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{D}/premix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/premix.wav", "-af", af, "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok", js["input_i"])


def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    if src is None: assert im.size == (W_, H_), im.size                       # native frames only, never scaled
    else: im = im.resize((W_, H_))                                              # preview stills only
    im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")


def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "times":
        open(f"{HERE}/composite_times.py", "w").write(f"T_BELOW = {T_BELOW:.3f}\nT_EXTRA = {T_EXTRA:.3f}\n"); print(open(f"{HERE}/composite_times.py").read())
    elif c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True); sd = sys.argv[3] if len(sys.argv) > 3 else None
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{sd}/s_{float(s):05.2f}.png"
            im = Image.open(p).convert("RGBA").resize((W_, H_)); im.alpha_composite(overlay(i / FPS)); im.convert("RGB").save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
