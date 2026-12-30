"""Composite TT-001 'Helsinkida Yangi yil kechasi uyga qanday qaytasiz?' (TikTok, Uzbek): NATIVE 1080x1920 Cycles PNG frames
(no scaling), 60 fps. Overlays in Uzbek (Latin): hook, puzzle A/B/C, answer, last metros from Rautatientori, 15-minute interval,
extra I/P trains + last P 03.48, 1 January Sunday timetable, follow-up question, share line, thank-you + like/follow;
karaoke captions; 'AI ovoz · 3D illyustratsiya' label; source note. Text kept in y 250-1500, x < 918 (TikTok buttons).
Audio = Edge voice (uz-UZ-MadinaNeural, +0 %) + motion-synced SFX (firework launches, bursts and crackle - louder outdoors,
muffled under the canopy; metro arriving, braking, doors, leaving; commuter train passing; clock ticks; light winter wind),
NO music, loudnorm -14 LUFS, TP -1.5.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/tt1"); W_, H_ = 1080, 1920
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
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!—": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)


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


def pop(t, t0, base, k=0.10):
    return int(base * (1 + k * max(0.0, 1 - (t - t0) / 0.25))) if t >= t0 else base


NOTES = [(0.0, TL[2], "3D illyustratsiya: umumiy (generic) metro bekati"),
         (TL[4], TL[5], "31.12: juma jadvali + qo'shimcha tungi reyslar (HSL)"),
         (TL[5], TL[7], "manba: hsl.fi, 31.12.2026 jadvali · ketish vaqtlari"),
         (TL[7], TL[8], "ikkala liniya har 15 daqiqada (HSL)"),
         (TL[8], TL[10], "qo'shimcha P poyezdlari Helsinkidan: 02.18 · 02.48 · 03.18 · 03.48"),
         (TL[10], TL[12], "1-yanvar tunida tungi qatnov odatdagidek (HSL)")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); s = shot(t)
    f = fB(26); lab = "AI ovoz · 3D illyustratsiya"; tw = d.textlength(lab, font=f)
    d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (190,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < TL[2]:
        a = 1.0 if t < 0.3 else fade(t, 0.0, TL[2] + 0.05)
        pill(d, 480, 330, [("31-DEKABR · ", WH), ("00:00", GOLD)], fB(40), a, out=GOLD, center=True)
        panel(d, (80, 410, 880, 640), a)
        ctext(d, 424, [("YANGI YIL KECHASI", GOLD)], fB(66), a)
        ctext(d, 520, [("uyga qanday qaytasiz?", WH)], fB(pop(t, 1.8, 58)), a)
        pill(d, 480, 680, [("Metro ", WH), ("yarim tunda", RED), (" to'xtaydimi?", WH)], fB(46), fade(t, TL[1] - 0.1, TL[2] + 0.05), out=RED, center=True)
    elif t < TL[4]:
        a = fade(t, TL[2], TL[4] + 0.05)
        pill(d, 480, 330, [("TOPISHMOQ", GOLD)], fB(40), a, out=GOLD, center=True)
        panel(d, (80, 410, 880, 560), a); ctext(d, 424, [("31.12 kechasi ", WH), ("oxirgi metro", GOLD)], fB(52), a); ctext(d, 492, [("qachon ketadi?", WH)], fB(50), a)
        for k, (tt, txt) in enumerate(((T_A, "23:30"), (T_B, "00:00 (yarim tun)"), (T_C, "01:00 dan keyin"))):
            pill(d, 480, 610 + k * 86, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(pop(t, tt, 46)), fade(t, tt - 0.1, TL[4] + 0.05), center=True)
    elif t < TL[5]:
        a = fade(t, T_ANS - 0.1, TL[5] + 0.05)
        panel(d, (80, 330, 880, 520), a, GOLD)
        ctext(d, 344, [("C ✓ ", TEAL), ("01:00 dan keyin", WH)], fB(pop(t, T_ANS, 58)), a)
        ctext(d, 432, [("metro ", GR), ("≈ 2 soat", GOLD), (" uzoqroq", GR)], fB(pop(t, T_IKKI, 50)), fade(t, T_IKKI - 0.15, TL[5] + 0.05))
    elif t < TL[7]:
        a = fade(t, TL[5], TL[7] + 0.05)
        pill(d, 480, 330, [("Rautatientoridan ", WH), ("oxirgi metro", GOLD)], fB(42), a, center=True)
        for k, (tt, tm, dst) in enumerate(((T_136, "01.36", "Kivenlahti"), (T_MEL, "01.38", "Mellunmäki"), (T_VUO, "01.46", "Vuosaari"))):
            aa = fade(t, tt - 0.15, TL[7] + 0.05)
            pill(d, 480, 418 + k * 92, [(tm + "  ", GOLD), ("→ " + dst, WH)], fB(pop(t, tt, 52)), aa, out=GOLD, center=True)
    elif t < TL[8]:
        a = fade(t, TL[7], TL[8] + 0.05)
        panel(d, (130, 340, 830, 500), a, TEAL)
        ctext(d, 356, [("har ", WH), ("15 daqiqada", TEAL)], fB(pop(t, T_15, 64)), a)
        hh = clock_h(t); ctext(d, 438, [(f"{int(hh):02d}:{int(hh * 60 % 60):02d}", GR)], fB(40), a)
    elif t < TL[10]:
        a = fade(t, TL[8], TL[10] + 0.05)
        pill(d, 480, 330, [("AEROPORTGA", WH)], fB(40), a, center=True)
        panel(d, (80, 410, 880, 560), a)
        ctext(d, 424, [("qo'shimcha ", WH), ("I", TEAL), (" va ", WH), ("P", GOLD), (" poyezdlari", WH)], fB(pop(t, T_IP, 50)), a)
        ctext(d, 492, [("2 soatcha uzoqroq yuradi", GR)], fB(40), a)
        aa = fade(t, T_348 - 0.15, TL[10] + 0.05)
        panel(d, (130, 600, 830, 760), aa, GOLD)
        ctext(d, 612, [("oxirgi P · Helsinkidan", GR)], fB(38), aa); ctext(d, 668, [("03.48", GOLD)], fB(pop(t, T_348, 64)), aa)
    elif t < TL[12]:
        a = fade(t, TL[10], TL[12] + 0.05)
        panel(d, (80, 330, 880, 480), a)
        ctext(d, 344, [("1-YANVAR", GOLD)], fB(56), a); ctext(d, 414, [("yakshanba jadvali", WH)], fB(pop(t, T_YAK, 46)), fade(t, T_YAK - 0.15, TL[12] + 0.05))
        pill(d, 480, 530, [("Yo'lga chiqishdan oldin: ", WH), ("hsl.fi", TEAL)], fB(40), fade(t, T_HSL - 0.4, TL[12] + 0.05), out=TEAL, center=True)
    else:
        a = fade(t, TL[12], DUR + 1, 0.3)
        yb = 470 + 64 * smooth((t - T_IZOH + 0.1) / 0.3) + 266 * smooth((t - T_THANK + 0.05) / 0.3)
        d.rounded_rectangle((70, 320, 890, yb), 40, fill=INK + (int(222 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 340, [("Oxirgi metro: ", GR), ("01.36–01.46", GOLD)], fB(44), a)
        ctext(d, 404, [("Eng gavjum bekat qaysi?", WH)], fB(48), a)
        ctext(d, 470, [("Izohda yozing · ", GR), ("do'stingizga yuboring", TEAL)], fB(34), fade(t, T_IZOH - 0.1, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 548, [("Tomosha uchun rahmat!", WH)], fB(50), ah)
        if ah > 0.01: heart(d, 480, 660, 30 * (1 + 0.08 * math.sin((t - T_THANK) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 722, [("Layk bosing va obuna bo'ling", GR)], fB(36), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES[::-1] if a_ <= t < b_), None)
    if note:
        f = fI(28); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1448, 480 + tw / 2 + 18, 1494], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; yq = 1330
            d.rounded_rectangle([x - 24, yq - 10, x + tw + 24, yq + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, yq), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


# ---------------- audio
SR = 48000
rng = np.random.default_rng(3)


def lp(x, fc):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (fr / fc) ** 4); return np.fft.irfft(F, len(x))


def boom(dist):
    """firework burst: low thump + noise body, darker with distance; then sparse crackle"""
    d_ = 2.6; t = np.arange(int(SR * d_)) / SR
    body = sfx._noise(d_, lo=30, hi=900) * np.exp(-t * 5.5) + 0.8 * np.sin(2 * np.pi * 52 * t * (1 - 0.25 * t)) * np.exp(-t * 7)
    s = lp(body, 2200 * 300 / dist)
    cr = np.zeros_like(t)
    for _ in range(70):
        i = int(rng.uniform(0.35, 2.2) * SR); n = int(SR * 0.004)
        if i + n < len(cr): cr[i:i + n] += rng.normal(0, 1, n) * np.exp(-np.arange(n) / 40) * rng.uniform(0.2, 0.6)
    s = s / (np.max(np.abs(s)) + 1e-9) + lp(cr, 6000) * 0.5
    return s / (np.max(np.abs(s)) + 1e-9)


def launch():
    d_ = RISE; t = np.arange(int(SR * d_)) / SR
    s = sfx._noise(d_, lo=900, hi=5000) * (t / d_) ** 0.5 * np.exp(-t * 0.6) * 0.6
    return s / (np.max(np.abs(s)) + 1e-9)


def outdoor(t):
    """how open the camera is to the city (fireworks / wind level): outdoors 1, under the canopy 0.35, macro 0.25"""
    return {0: 1.0, 1: 0.55, 2: 0.35, 3: 0.3, 4: 0.25, 5: 0.9, 6: 1.0, 7: 1.0}[shot(t)]


def audio():
    n = int(SR * DUR) + SR; buf = np.zeros(n)

    def add(t0, s, g):
        i = int(t0 * SR)
        if i < 0: s = s[-i:]; i = 0
        e = min(n, i + len(s)); buf[i:e] += s[:e - i] * g

    for f in FW:
        tb = f["t0"] + RISE
        if tb + 2.0 < 0 or tb > DUR: continue
        dist = math.hypot(f["x"] - 40, f["y"] - 4, f["z"])
        g = 0.55 * outdoor(max(0.0, tb)) * (300 / dist)
        add(f["t0"], launch(), 0.10 * outdoor(max(0.0, f["t0"])))
        add(tb + 0.25, boom(dist), g)                    # sound arrives a little after the flash (compressed delay)
    # metro: approaching / braking / standing / doors / leaving; level from speed and camera distance
    tt = np.arange(0, DUR, 1 / 50)
    lev = np.zeros(len(tt)); bright = np.zeros(len(tt))
    for k, t in enumerate(tt):
        v = metro_speed(t); xf = metro_front(t); loc = cam(t)[0]
        dx = max(0.0, min(abs(loc[0] - (xf - TRAIN_L / 2)) - TRAIN_L / 2, 400)); dist = math.hypot(dx, loc[1] - YA)
        lev[k] = (v / V_IN) ** 0.8 * 12 / (6 + dist) * (1.0 if shot(t) != 6 else 0.5)
        xc = commuter_front(t); dxc = max(0.0, abs(loc[0] - (xc + CT_L / 2)) - CT_L / 2); lev[k] += 10 / (6 + math.hypot(dxc, loc[1] - YB)) * (1 if TL[8] < t < TL[10] else 0)
        bright[k] = v / V_IN
    env = np.interp(np.arange(n) / SR, tt, lev)
    rum = sfx._noise(n / SR, lo=40, hi=1400)[:n]; rum /= np.max(np.abs(rum)); buf += rum * env * 1.8
    # brake hiss near the stop, door thuds, a soft departure whoosh
    add(T_STOP - 2.5, lp(sfx._noise(2.6, lo=2500, hi=7000), 7000) * np.linspace(0, 1, int(SR * 2.6)) ** 2 * np.linspace(1, 0.2, int(SR * 2.6)), 0.05)
    add(T_STOP - 0.05, sfx.thud(0.8), 0.18)
    add(T_DOOR_O, sfx.whoosh(0.9), 0.06); add(T_DOOR_O + 0.95, sfx.thud(0.3), 0.10)
    add(T_DOOR_C, sfx.whoosh(0.9), 0.05); add(T_DOOR_C + 0.95, sfx.thud(0.3), 0.10)
    # clock ticks: one per second; during the 15-minute time-lapse a fast ratchet of ticks
    for k in range(int(DUR)):
        t = k + 0.02
        if shot(t) in (3, 4) and not (TL[7] + 0.2 < t < TL[8] - 0.4): add(t, sfx.gear_tick(0.7), 0.05)
    t = TL[7] + 0.2
    while t < TL[8] - 0.4: add(t, sfx.gear_tick(0.5), 0.035); t += 0.12
    for c in HARD: add(c - 0.06, sfx.whoosh(0.3), 0.025)
    # light winter wind / city ambience
    wind = lp(sfx._noise(n / SR, lo=80, hi=900)[:n], 600); wind /= np.max(np.abs(wind))
    wenv = np.interp(np.arange(n) / SR, tt, [0.05 + 0.05 * outdoor(t) for t in tt]); buf += wind * wenv
    buf = buf[:int(SR * DUR)]; buf /= np.max(np.abs(buf)) / 0.8
    wavfile.write(f"{D}/sfx.wav", SR, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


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
