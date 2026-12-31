"""Composite TT-002 'HSL chiptasi yo'lda tugasa nima bo'ladi?' (TikTok, Uzbek): NATIVE 1080x1920 Cycles PNG frames (no scaling),
60 fps. Overlays in Uzbek (Latin): hook, puzzle (AB 80 min, boarded at minute 75, A/B/C), answer B, the HSL rule (valid when you
board the LAST vehicle / enter the payment area), ticket badge running out on board, transfer, 82nd-minute contrast, zone times,
follow-up question, share line, thank-you + like/follow; karaoke captions; 'AI ovoz · 3D illyustratsiya' label; source notes.
Text kept in y 250-1500, x < 918 (TikTok buttons).
Audio = Edge voice (uz-UZ-MadinaNeural, +0 %) + motion-synced SFX (tram rumble from speed/distance, brakes, door chime + doors,
departure bell, bus engine + brake hiss + kneeling sigh, phone countdown ticks and the expiry tone, cuts, city/winter ambience),
NO music, loudnorm -14 LUFS, TP -1.5.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/tt2"); W_, H_ = 1080, 1920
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



NOTES = [(0.0, TL[1], "3D illyustratsiya: umumiy tramvay bekati, umumiy telefon chiptasi"),
         (TL[1], TL[4], "misol: AB chipta, amal qilish muddati 80 daqiqa (HSL)"),
         (TL[4], TL[7], "manba: hsl.fi · Ticket validity and interchanging"),
         (TL[7], TL[9], "hsl.fi: chipta oxirgi transportga chiqqanda / to'lov hududiga kirganda amal qilsa yetarli"),
         (TL[9], TL[11], "jarimadan saqlaning: chiptani chiqishdan oldin oling"),
         (TL[11], TL[12], "BC, DE: 80 · CD, CDE: 90 · BCD, BCDE: 100 · ABCDE: 110 daqiqa (HSL)")]


def badge(d, t, y=330):
    """small live ticket badge (top), used while the phone is off screen"""
    m = ticket_min(t); left = max(0.0, VALID - m) * 60; ok = left > 0
    col = TEAL if ok else RED
    txt = f"{int(left // 60):02d}:{int(left % 60):02d}"
    f = fB(44); tw = d.textlength("Chipta  " + txt, font=f); x = 480 - tw / 2
    d.rounded_rectangle([x - 22, y - 10, x + tw + 22, y + 62], radius=26, fill=INK + (225,), outline=col + (230,), width=3)
    d.text((x, y), "Chipta  ", font=f, fill=WH + (255,)); d.text((x + d.textlength("Chipta  ", font=f), y), txt, font=f, fill=col + (255,))
    return ok


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); s = shot(t)
    f = fB(26); lab = "AI ovoz · 3D illyustratsiya"; tw = d.textlength(lab, font=f)
    d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (190,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < TL[1]:
        a = 1.0 if t < 0.3 else fade(t, 0.0, TL[1] + 0.05)
        panel(d, (80, 330, 880, 560), a)
        ctext(d, 344, [("CHIPTA YO'LDA", GOLD)], fB(70), a)
        ctext(d, 444, [("tugasa-chi?", WH)], fB(pop(t, 1.0, 62)), a)
        pill(d, 480, 600, [("Jarima", RED), (" bormi?", WH)], fB(50), fade(t, 1.6, TL[1] + 0.05), out=RED, center=True)
    elif t < TL[4]:
        a = fade(t, TL[1], TL[4] + 0.05)
        pill(d, 480, 330, [("TOPISHMOQ", GOLD)], fB(40), a, out=GOLD, center=True)
        panel(d, (80, 410, 880, 560), fade(t, T_80 - 0.3, TL[4] + 0.05))
        ctext(d, 424, [("AB chipta = ", WH), ("80 daqiqa", GOLD)], fB(pop(t, T_80, 56)), fade(t, T_80 - 0.3, TL[4] + 0.05))
        ctext(d, 492, [("75-daqiqa", TEAL), (": tramvayga chiqdingiz", WH)], fB(40), fade(t, T_75 - 0.1, TL[4] + 0.05))
        if TL[2] <= t < TL[3]:
            pill(d, 480, 610, [("80-daqiqada ", WH), ("chipta tugaydi", RED)], fB(pop(t, T_TUG, 46)), fade(t, T_TUG - 0.2, TL[3] + 0.05), center=True)
        for k, (tt, txt, c) in enumerate(((T_A, "jarima", RED), (T_B, "hammasi joyida", TEAL), (T_C, "tushib, yangi chipta", GOLD))):
            pill(d, 480, 610 + k * 86, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(pop(t, tt, 46)), fade(t, tt - 0.1, TL[4] + 0.05), center=True)
    elif t < TL[7]:
        a = fade(t, TL[4], TL[7] + 0.05)
        if t < TL[5]:
            panel(d, (80, 430, 880, 580), fade(t, T_ANS - 0.1, TL[5] + 0.05), TEAL)
            ctext(d, 446, [("B ✓ ", TEAL), ("hammasi joyida", WH)], fB(pop(t, T_ANS, 60)), fade(t, T_ANS - 0.1, TL[5] + 0.05))
        else:
            panel(d, (80, 430, 880, 640), a, TEAL)
            ctext(d, 446, [("Chipta ", WH), ("OXIRGI", GOLD), (" transportga", WH)], fB(pop(t, T_OXIRGI, 48)), a)
            ctext(d, 512, [("chiqqanda amal qilsa — ", WH), ("bas", TEAL)], fB(48), a)
            if t >= TL[6]:
                pill(d, 480, 690, [("vaqt tugasa ham → ", WH), ("manzilgacha ✓", TEAL)], fB(pop(t, T_MANZIL, 44)), fade(t, TL[6], TL[7] + 0.05), out=TEAL, center=True)
        ok = badge(d, t)
        if not ok and T_EXPIRE is not None and t > T_EXPIRE and t < TL[6]:
            pill(d, 480, 690, [("chipta tugadi — ", WH), ("tramvayda davom ✓", TEAL)], fB(pop(t, T_EXPIRE, 42)), fade(t, T_EXPIRE, TL[6] + 0.05), out=TEAL, center=True)
    elif t < TL[9]:
        a = fade(t, TL[7], TL[9] + 0.05)
        if t < TL[8]:
            panel(d, (80, 330, 880, 410 if t < T_AVT - 0.2 else 540), a)
            ctext(d, 344, [("Chipta amal qilib turganda", WH)], fB(44), a)
            ctext(d, 420, [("avtobus", GOLD), (" → ", GR), ("tramvay", TEAL), (" → ", GR), ("metro", GOLD)], fB(pop(t, T_TRAM, 50)), fade(t, T_AVT - 0.2, TL[9] + 0.05))
        else:
            panel(d, (80, 330, 880, 560), a, GOLD)
            ctext(d, 344, [("Metro va poyezd:", WH)], fB(48), a)
            ctext(d, 420, [("to'lov hududiga", GOLD), (" kirishda", WH)], fB(pop(t, T_TOLOV, 48)), a)
            ctext(d, 488, [("chipta amal qilishi kerak", GR)], fB(38), a)
    elif t < TL[11]:
        a = fade(t, TL[9], TL[11] + 0.05)
        panel(d, (80, 330, 880, 430 if t < T_TUGAGAN - 0.3 else 540), fade(t, T_82 - 0.2, TL[11] + 0.05), RED)
        ctext(d, 344, [("82-daqiqa ", RED), ("✗", RED)], fB(pop(t, T_82, 64)), fade(t, T_82 - 0.2, TL[11] + 0.05))
        ctext(d, 436, [("chipta allaqachon tugagan", WH)], fB(42), fade(t, T_TUGAGAN - 0.3, TL[11] + 0.05))
        if t >= TL[10]:
            pill(d, 480, 590, [("Chiqishdan ", WH), ("OLDIN", GOLD), (" yangi chipta", WH)], fB(pop(t, T_YANGI, 46)), fade(t, TL[10], TL[11] + 0.05), out=GOLD, center=True)
    elif t < TL[12]:
        a = fade(t, TL[11], TL[12] + 0.05)
        nz = sum(1 for tt_ in (T_ZAB, T_ZAC, T_ZAD) if t >= tt_ - 0.25)
        panel(d, (130, 330, 830, 400 + 92 * nz + (12 if nz else 0)), a)
        ctext(d, 344, [("Vaqt zonaga bog'liq", GR)], fB(40), a)
        for k, (tt, z, mn) in enumerate(((T_ZAB, "AB", "80"), (T_ZAC, "ABC", "90"), (T_ZAD, "ABCD", "110"))):
            aa = fade(t, tt - 0.25, TL[12] + 0.05)
            if aa > 0: ctext(d, 410 + k * 92, [(z + "  ", WH), (mn + " daqiqa", GOLD)], fB(pop(t, tt, 58)), aa)
    else:
        a = fade(t, TL[12], DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 800), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 340, [("Oxirgi transportga chiqishda ", GR), ("✓", TEAL)], fB(40), a)
        ctext(d, 404, [("Sizda chipta yo'lda tugaganmi?", WH)], fB(46), a)
        ctext(d, 470, [("Izohda yozing · ", GR), ("do'stingizga yuboring", TEAL)], fB(34), fade(t, T_IZOH - 0.1, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 548, [("Tomosha uchun rahmat!", WH)], fB(50), ah)
        if ah > 0.01: heart(d, 480, 660, 30 * (1 + 0.08 * math.sin((t - T_THANK) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 722, [("Layk bosing va obuna bo'ling", GR)], fB(36), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES[::-1] if a_ <= t < b_), None)
    if note:
        f = fI(28); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        yn = 1000 if s in (0, 6) else 1448
        d.rounded_rectangle([480 - tw / 2 - 18, yn, 480 + tw / 2 + 18, yn + 46], radius=18, fill=INK + (180,)); ctext(d, yn + 8, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; yq = 890 if s in (0, 6) else 1330
            d.rounded_rectangle([x - 24, yq - 10, x + tw + 24, yq + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, yq), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


# ---------------- audio
SR = 48000
rng = np.random.default_rng(3)


def lp(x, fc):
    F = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (fr / fc) ** 4); return np.fft.irfft(F, len(x))


def bell():
    """tram bell 'ding': bright inharmonic modal strike"""
    tt = np.arange(int(SR * 1.4)) / SR; s = np.zeros_like(tt)
    for f, k, a in ((1180, 3.2, 1.0), (2950, 5.0, 0.5), (4310, 7.0, 0.3), (590, 2.5, 0.25)): s += a * np.sin(2 * np.pi * f * tt) * np.exp(-k * tt)
    return s / np.max(np.abs(s))


def chime(f0=880, n=2):
    tt = np.arange(int(SR * 0.22)) / SR; out = []
    for k in range(n):
        f = f0 * (1.0 if k == 0 else 0.84); out.append(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14) * np.minimum(1, tt * 400))
    return np.concatenate(out)


def phone_tone():
    tt = np.arange(int(SR * 0.5)) / SR
    s = (np.sin(2 * np.pi * 660 * tt) + 0.4 * np.sin(2 * np.pi * 990 * tt)) * np.exp(-tt * 7) * np.minimum(1, tt * 300)
    return s / np.max(np.abs(s))


def tick():
    tt = np.arange(int(SR * 0.03)) / SR; s = np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 260); return s / np.max(np.abs(s))


def audio():
    n = int(SR * DUR) + SR; buf = np.zeros(n)

    def add(t0, s, g):
        i = int(t0 * SR)
        if i < 0: s = s[-i:]; i = 0
        e = min(n, i + len(s)); buf[i:e] += s[:e - i] * g

    tt = np.arange(0, DUR, 1 / 50); lev = np.zeros(len(tt)); bl = np.zeros(len(tt))
    for k, t in enumerate(tt):
        loc = cam(t)[0]
        if t < TL[9]: v, xf = tram_speed(t), tram_front(t)
        else: v, xf = (tram2_speed(t) if t < T2_LEAVE else min(V_MAX, A_GO * (t - T2_LEAVE))), tram2_front_all(t)
        dx = max(0.0, abs(loc[0] - (xf - TRAM_L / 2)) - TRAM_L / 2); dist = math.hypot(dx, loc[1] - YA)
        lev[k] = (v / V_MAX) ** 0.8 * 10 / (5 + dist)
        xb = tramb_front(t); dxb = max(0.0, abs(loc[0] - (xb + TRAM_L / 2)) - TRAM_L / 2); lev[k] += 8 / (5 + math.hypot(dxb, loc[1] - YB))
        xs = bus_front(t); dxs = max(0.0, abs(loc[0] - (xs + 6.3)) - 6.3); bl[k] = (0.35 + 0.65 * bus_speed(t) / B_V) * 8 / (5 + math.hypot(dxs, loc[1] - 6.0))
        if shot(t) in (0, 1, 6): lev[k] *= 0.7; bl[k] *= 0.7
    env = np.interp(np.arange(n) / SR, tt, lev)
    rum = sfx._noise(n / SR, lo=40, hi=1600)[:n]; rum /= np.max(np.abs(rum)); buf += rum * env * 0.9
    # rail joints: soft clacks while trams roll
    benv = np.interp(np.arange(n) / SR, tt, bl)
    eng = sfx._noise(n / SR, lo=50, hi=420)[:n] + 0.6 * np.sin(2 * np.pi * 38 * np.arange(n) / SR); eng /= np.max(np.abs(eng)); buf += eng * benv * 0.5
    # tram 1: brake squeal before the stop, door chime + doors, departure bell
    add(T_STOP - 2.2, lp(sfx._noise(2.3, lo=2500, hi=7000), 7000) * np.linspace(0, 1, int(SR * 2.3)) ** 2 * np.linspace(1, 0.2, int(SR * 2.3)), 0.04)
    add(T_STOP - 0.05, sfx.thud(0.6), 0.10)
    add(T_DOOR_O - 0.25, chime(), 0.06); add(T_DOOR_O, sfx.whoosh(0.8), 0.05); add(T_DOOR_O + 0.85, sfx.thud(0.3), 0.07)
    add(T_DOOR_C - 0.35, chime(988, 3), 0.06); add(T_DOOR_C, sfx.whoosh(0.8), 0.05); add(T_DOOR_C + 0.85, sfx.thud(0.3), 0.08)
    add(T_LEAVE - 0.5, bell(), 0.07); add(T_LEAVE - 0.18, bell(), 0.06)
    # bus: brake hiss at the stop, kneeling sigh
    add(B_STOP - 0.1, lp(sfx._noise(1.2, lo=1800, hi=8000), 8000) * np.exp(-np.arange(int(SR * 1.2)) / SR * 3), 0.05)
    add(B_STOP + 0.9, lp(sfx._noise(0.9, lo=600, hi=5000), 5000) * np.exp(-np.arange(int(SR * 0.9)) / SR * 4), 0.03)
    # tram 2: brakes, stop, bell on leaving in the finale
    add(T2_STOP - 2.2, lp(sfx._noise(2.3, lo=2500, hi=7000), 7000) * np.linspace(0, 1, int(SR * 2.3)) ** 2 * np.linspace(1, 0.2, int(SR * 2.3)), 0.03)
    add(T2_STOP - 0.05, sfx.thud(0.6), 0.07); add(T2_LEAVE - 0.4, bell(), 0.05)
    # phone: soft ticks in the phone shots (one per displayed second change), expiry tone
    last = None
    for k in range(int(DUR * 60)):
        t = k / 60
        if shot(t) not in (0, 1, 6): last = None; continue
        sec = int(max(0.0, VALID - ticket_min(t)) * 60)
        if last is not None and sec != last and sec > 0: add(t, tick(), 0.025)
        last = sec
    if T_EXPIRE: add(T_EXPIRE, phone_tone(), 0.05)
    add(T_82 - 0.05, phone_tone()[: int(SR * 0.35)] * 0.8, 0.05)
    for c in HARD: add(c - 0.06, sfx.whoosh(0.3), 0.02)
    wind = lp(sfx._noise(n / SR, lo=80, hi=900)[:n], 600); wind /= np.max(np.abs(wind)); buf += wind * 0.07
    city = lp(sfx._noise(n / SR, lo=100, hi=2500)[:n], 1500); city /= np.max(np.abs(city)); buf += city * 0.025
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
