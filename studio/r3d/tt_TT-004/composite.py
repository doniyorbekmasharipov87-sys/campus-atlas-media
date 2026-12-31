"""Composite TT-004 'Ohjaamo: yoshlar uchun bepul maslahat' (TikTok, Uzbek): NATIVE 1080x1920 Cycles PNG frames (no scaling),
60 fps. Overlays in Uzbek (Latin): hook, puzzle (A/B/C), answer C + OHJAAMO, 15-29, free / no appointment / walk in,
specialists, residence-permit advice, languages, address (Itis, 2nd floor), hours (+ holiday note), other cities,
'not a guarantee', follow-up question, share line, thank-you + like/follow; karaoke captions; 'AI ovoz · 3D illyustratsiya'
label; source notes. Text kept in y 250-1500, x < 918 (TikTok buttons).
Audio = Edge voice (uz-UZ-MadinaNeural, +0 %) + motion-synced SFX (paper flutter + landings, wooden plinth/plate/tile
knocks, door creak, coin spin + clink, passport flap, card slide, bubble pops, pin drop + bounces, clock ticks, pawn taps,
room tone), NO music, loudnorm -14 LUFS, TP -1.5.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/tt4"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []; ws = []
    for w in WJ[i]:
        if w["text"] == "ni" and ws: ws[-1]["text"] = ws[-1]["text"].rstrip('"') + "ni"; ws[-1]["end"] = w["end"]; continue
        ws.append(dict(w))
    for w in ws:
        cur.append(dict(text=w["text"].replace('"', ''), start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"].rstrip('"')[-1] in ".,;:?!—": CHUNKS.append(cur); cur = []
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



NOTES = [(0.0, TL[3], "3D illyustratsiya: umumiy buyumlar (logotiplar va haqiqiy odamlar yo'q)"),
         (TL[3], TL[9], "manba: hel.fi · nuorten.hel.fi — Ohjaamo Helsinki"),
         (TL[9], TL[11], "manba: nuorten.hel.fi · 31.12: 12–15 · 1.1 va 6.1 yopiq"),
         (TL[11], TL[12], "manba: vantaa.fi · tampere.fi · turku.fi"),
         (TL[12], TL[13], "manzil va vaqtni borishdan oldin tekshiring: hel.fi")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); s = shot(t)
    f = fB(26); lab = "AI ovoz · 3D illyustratsiya"; tw = d.textlength(lab, font=f)
    d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (190,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < TL[1]:
        a = 1.0 if t < 0.3 else fade(t, 0.0, TL[1] + 0.05)
        panel(d, (80, 330, 880, 560), a)
        ctext(d, 344, [("QAYERDAN", GOLD)], fB(66), a)
        ctext(d, 440, [("boshlash kerak?", WH)], fB(pop(t, 1.0, 60)), a)
        pill(d, 480, 600, [("ish · o'qish · ", WH), ("hujjatlar", TEAL)], fB(44), fade(t, 0.9, TL[1] + 0.05), out=TEAL, center=True)
    elif t < TL[3]:
        a = fade(t, TL[1], TL[3] + 0.05)
        pill(d, 480, 330, [("TOPISHMOQ", GOLD)], fB(40), a, out=GOLD, center=True)
        panel(d, (80, 410, 880, 600), a)
        ctext(d, 424, [("Bepul maslahat", GOLD)], fB(56), a)
        ctext(d, 506, [("uchun nima kerak?", WH)], fB(50), a)
        for k, (tt, txt, c) in enumerate(((T_A, "oldindan yozilish", RED), (T_B, "pul to'lash", RED), (T_C, "hech narsa", TEAL))):
            pill(d, 480, 650 + k * 86, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(pop(t, tt, 42)), fade(t, tt - 0.1, TL[3] + 0.05), center=True)
    elif t < TL[4]:
        a = fade(t, TL[3], TL[4] + 0.05)
        panel(d, (80, 380, 880, 540), a, GOLD)
        ctext(d, 398, [("C ✓ ", GOLD), ("hech narsa", WH)], fB(pop(t, T_ANS, 62)), a)
        pill(d, 480, 590, [("OHJAAMO", TEAL)], fB(pop(t, T_OHJ, 64)), fade(t, T_OHJ - 0.15, TL[4] + 0.05), out=TEAL, center=True)
    elif t < TL[5]:
        a = fade(t, TL[4], TL[5] + 0.05)
        panel(d, (80, 340, 880, 560), a, TEAL)
        ctext(d, 352, [("15", GOLD if t >= T_15 - 0.1 else GR), (" – ", WH), ("29", GOLD if t >= T_29 - 0.1 else GR), (" yosh", WH)], fB(pop(t, T_29, 84)), a)
        ctext(d, 470, [("yoshlar uchun shahar xizmati", GR)], fB(36), a)
    elif t < TL[6]:
        a = fade(t, TL[5], TL[6] + 0.05)
        a0 = fade(t, TL[5], T_KIRIB - 0.25)          # the 0 EUR panel clears the doorway sign when the door opens
        panel(d, (80, 340, 880, 500), a0, GOLD)
        ctext(d, 356, [("0 €", GOLD), (" · BEPUL", WH)], fB(pop(t, T_BEPUL, 72)), a0)
        pill(d, 480, 550, [("yozilish ", WH), ("shart emas ✓", TEAL)], fB(pop(t, T_YOZ, 44)), fade(t, T_YOZ - 0.15, TL[6] + 0.05), out=TEAL, center=True)
        pill(d, 480, 646, [("shunchaki ", WH), ("kirib keling", GOLD)], fB(pop(t, T_KIRIB, 44)), fade(t, T_KIRIB - 0.15, TL[6] + 0.05), center=True)
    elif t < TL[7]:
        a = fade(t, TL[6], TL[7] + 0.05)
        pill(d, 480, 340, [("U YERDA MUTAXASSISLAR", GOLD)], fB(38), a, out=GOLD, center=True)
        labs = (("ish qidirish", TEAL), ("o'qish maslahati", TEAL), ("ijtimoiy ishchi", TEAL), ("qarz maslahati", TEAL))
        for k, (txt, c) in enumerate(labs):
            pill(d, 480, 430 + k * 84, [("✓ ", GOLD), (txt, WH)], fB(pop(t, T_P[k], 42)), fade(t, T_P[k] - 0.12, TL[7] + 0.05), center=True)
    elif t < TL[8]:
        a = fade(t, TL[7], TL[8] + 0.05)
        panel(d, (80, 340, 880, 600), a, TEAL)
        ctext(d, 354, [("Muhojirlarga ham", WH)], fB(50), a)
        ctext(d, 432, [("yashash ruxsati", GOLD)], fB(pop(t, T_RUX, 54)), fade(t, T_RUX - 0.15, TL[8] + 0.05))
        ctext(d, 506, [("+ immigratsiya", TEAL)], fB(pop(t, T_IMM, 48)), fade(t, T_IMM - 0.15, TL[8] + 0.05))
    elif t < TL[9]:
        a = fade(t, TL[8], TL[9] + 0.05)
        pill(d, 480, 340, [("TIL", GOLD)], fB(40), a, out=GOLD, center=True)
        for k, (lab_, nm) in enumerate((("FI", "fin"), ("SV", "shved"), ("EN", "ingliz"))):
            pill(d, 480, 430 + k * 84, [(lab_ + " · ", GOLD), (nm, WH)], fB(pop(t, T_L[k], 44)), fade(t, T_L[k] - 0.12, TL[9] + 0.05), center=True)
    elif t < TL[10]:
        a = fade(t, TL[9], TL[10] + 0.05)
        panel(d, (80, 340, 880, 600), a, TEAL)
        ctext(d, 354, [("Helsinki: ", WH), ("Itis", GOLD)], fB(pop(t, T_ITIS, 58)), a)
        ctext(d, 440, [("2-qavat", TEAL)], fB(pop(t, T_QAV, 52)), fade(t, T_QAV - 0.15, TL[10] + 0.05))
        ctext(d, 520, [("Itäkatu 1–7 · Itäkeskus metro", GR)], fB(34), fade(t, T_ITA - 0.1, TL[10] + 0.05))
    elif t < TL[11]:
        a = fade(t, TL[10], TL[11] + 0.05)
        panel(d, (80, 340, 880, 560), a, GOLD)
        ctext(d, 354, [("Du – Ju", WH)], fB(pop(t, T_JU, 60)), a)
        ctext(d, 446, [("12:00 – 16:00", GOLD)], fB(pop(t, T_4, 66)), fade(t, T_12 - 0.15, TL[11] + 0.05))
    elif t < TL[12]:
        a = fade(t, TL[11], TL[12] + 0.05)
        pill(d, 480, 340, [("BOSHQA SHAHARLARDA HAM", GOLD)], fB(38), a, out=GOLD, center=True)
        for k, nm in enumerate(("Vantaa", "Tampere", "Turku")):
            pill(d, 480, 430 + k * 84, [("📍 " if False else "• ", TEAL), (nm, WH)], fB(pop(t, T_CITY[k], 44)), fade(t, T_CITY[k] - 0.12, TL[12] + 0.05), center=True)
    elif t < TL[13]:
        a = fade(t, TL[12], TL[13] + 0.05)
        pill(d, 480, 360, [("ish kafolati ", WH), ("emas", RED)], fB(pop(t, T_KAF, 46)), a, out=RED, center=True)
        panel(d, (80, 470, 880, 640), fade(t, T_LEKIN - 0.15, TL[13] + 0.05), TEAL)
        ctext(d, 486, [("birinchi qadam", WH)], fB(pop(t, T_QADAM, 54)), fade(t, T_LEKIN - 0.15, TL[13] + 0.05))
        ctext(d, 566, [("yolg'iz emas ✓", TEAL)], fB(46), fade(t, T_QADAM, TL[13] + 0.05))
    else:
        a = fade(t, TL[13], DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 800), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 340, [("Ohjaamo · 15–29 · bepul ", GR), ("✓", TEAL)], fB(38), a)
        ctext(d, 404, [("Qaysi yordam kerak?", WH)], fB(46), a)
        ctext(d, 470, [("Izohda yozing · ", GR), ("do'stingizga yuboring", TEAL)], fB(34), fade(t, T_IZOH - 0.1, DUR + 1, 0.3))
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 548, [("Tomosha uchun rahmat!", WH)], fB(50), ah)
        if ah > 0.01: heart(d, 480, 660, 30 * (1 + 0.08 * math.sin((t - T_THANK) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 722, [("Layk bosing va obuna bo'ling", GR)], fB(36), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES[::-1] if a_ <= t < b_), None)
    if note:
        f = fI(28); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        yn = 1448
        d.rounded_rectangle([480 - tw / 2 - 18, yn, 480 + tw / 2 + 18, yn + 46], radius=18, fill=INK + (180,)); ctext(d, yn + 8, [(note, GR)], f, 0.95)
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


def flutter(dur=0.45):
    tt = np.arange(int(SR * dur)) / SR; s = sfx._noise(dur, lo=900, hi=6000)[:len(tt)]
    env = np.sin(np.pi * tt / dur) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(9, 14) * tt)); s = s * env
    return s / (np.max(np.abs(s)) + 1e-9)


def paper_land():
    tt = np.arange(int(SR * 0.12)) / SR
    s = sfx._noise(0.12, lo=500, hi=7000)[:len(tt)] * np.exp(-tt * 45) + 0.5 * np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 60)
    return s / np.max(np.abs(s))


def knock(f0=520, k=40, dur=0.2):
    """wooden object set down on a wooden table"""
    tt = np.arange(int(SR * dur)) / SR; s = np.zeros_like(tt)
    for f, kk, a in ((f0, k, 1.0), (f0 * 2.1, k * 1.4, 0.45), (f0 * 3.6, k * 2.0, 0.25), (f0 * 0.3, k * 0.8, 0.5)): s += a * np.sin(2 * np.pi * f * tt) * np.exp(-kk * tt)
    s += sfx._noise(dur, lo=1500, hi=9000)[:len(tt)] * np.exp(-tt * 250) * 0.5
    return s / np.max(np.abs(s))


def soft_tone(f=880, d=0.35, k=9):
    tt = np.arange(int(SR * d)) / SR; s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * k) * np.minimum(1, tt * 300)
    return s / np.max(np.abs(s))


def tick():
    tt = np.arange(int(SR * 0.03)) / SR; s = np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt * 300) + sfx._noise(0.03, lo=2000, hi=8000)[:len(tt)] * np.exp(-tt * 400) * 0.5
    return s / np.max(np.abs(s))


def creak(dur=0.8):
    tt = np.arange(int(SR * dur)) / SR; f = 180 + 60 * np.sin(2 * np.pi * 1.3 * tt) + 40 * tt
    ph = 2 * np.pi * np.cumsum(f) / SR; s = (np.sin(ph) + 0.4 * np.sin(2.7 * ph)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * tt) ** 2)
    s *= np.sin(np.pi * tt / dur) ** 1.2; s = lp(s, 1800); return s / np.max(np.abs(s))


def coin_spin(dur=0.75):
    tt = np.arange(int(SR * dur)) / SR; s = np.sin(2 * np.pi * 2600 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * (6 + 10 * tt) * tt)) * np.exp(-tt * 2)
    return s / np.max(np.abs(s))


def pop_snd():
    tt = np.arange(int(SR * 0.09)) / SR; f = 500 + 900 * np.exp(-tt * 40); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 50)
    return s / np.max(np.abs(s))


def audio():
    n = int(SR * DUR) + SR; buf = np.zeros(n)

    def add(t0, s, g):
        i = int(t0 * SR)
        if i < 0: s = s[-i:]; i = 0
        e = min(n, i + len(s)); buf[i:e] += s[:e - i] * g

    for i in range(NP):   # paper forms swirl and land
        if P_LAND[i] > -0.2: add(P_LAND[i] - 1.2, flutter(1.2), 0.03); add(P_LAND[i] - 0.01, paper_land(), 0.07)
    for k in range(3):    # plinths rise (knock when they settle), hop on their option, A/B sink, C chime
        t0 = TL[1] + 0.25 + 0.4 * k; add(t0 + 0.4, knock(430 + 40 * k), 0.06)
        tw = (T_A, T_B, T_C)[k] - 0.1; add(tw + 0.33, knock(480 + 40 * k, 50, 0.15), 0.045)
    add(T_ANS - 0.05, sfx.whoosh(0.5), 0.02); add(T_ANS - 0.05, soft_tone(988, 0.5, 6), 0.03)
    add(T_OHJ - 0.35, sfx.whoosh(0.6), 0.02); add(T_OHJ + 0.25, knock(260, 30, 0.3), 0.06)
    add(TL[4] + 0.4, knock(380), 0.05); add(T_15 + 0.25, knock(560), 0.05); add(T_29 + 0.25, knock(600), 0.05)
    for k in range(5): add(T_15 + 0.3 + k * (TL[5] - T_15) / 5.5, knock(900, 80, 0.08), 0.025)   # pawn steps along the ruler
    add(T_BEPUL - 0.25, coin_spin(0.75), 0.03); add(T_BEPUL + 0.5, knock(2400, 30, 0.25), 0.04); add(T_BEPUL + 0.62, knock(2600, 45, 0.15), 0.025)
    add(T_KIRIB - 0.35, creak(0.9), 0.035); add(T_KIRIB + 0.5, soft_tone(784, 0.5, 6), 0.02)
    for k in range(4): add(min(T_P[k] - 0.12, TL[6] + 0.05 + 0.3 * k) + 0.38, knock(520 + 60 * k, 45, 0.15), 0.05)
    add(TL[7] - 0.05, sfx.whoosh(0.6), 0.02); add(T_RUX - 0.35, flutter(0.7), 0.035); add(T_RUX + 0.35, paper_land(), 0.06)
    add(T_IMM - 0.25, flutter(0.6), 0.03); add(T_IMM + 0.35, paper_land(), 0.05)
    for k in range(3): add(T_L[k] - 0.1, pop_snd(), 0.03)
    tz = T_ITIS - 0.5; add(tz - 0.05, sfx.whoosh(0.5), 0.02)
    for dt_, g in ((0.45, 0.07), (0.61, 0.03), (0.70, 0.015)): add(tz + dt_, knock(1100, 70, 0.12), g)
    add(T_QAV - 0.1, soft_tone(1046, 0.5, 6), 0.03)
    for k in range(int((T_4 + 0.6 - T_12 + 0.3) / 0.07)): add(T_12 - 0.3 + 0.07 * k, tick(), 0.02)
    for tt_ in np.arange(TL[10], TL[11], 0.5): add(tt_, tick(), 0.012)
    for k in range(5): add(T_DU + (T_JU + 0.3 - T_DU) * k / 4.0, knock(1500, 70, 0.08), 0.025)
    for k in range(3): add(T_CITY[k] + 0.2, knock(700, 55, 0.15), 0.04)
    for k in range(2): t0 = T_QADAM - 0.2 + 0.18 * k; add(t0 + 0.5, knock(900 + 120 * k, 70, 0.12), 0.05)
    for c in HARD: add(c - 0.06, sfx.whoosh(0.3), 0.012)
    room = lp(sfx._noise(n / SR, lo=40, hi=700)[:n], 400); room /= np.max(np.abs(room)); buf += room * 0.03
    buf = buf[:int(SR * DUR)]; buf /= np.max(np.abs(buf)) / 0.8
    wavfile.write(f"{D}/sfx.wav", SR, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR}", "-ar", "48000", "-ac", "2", f"{D}/mix_raw.wav"], check=True)
    # two-pass loudnorm (linear) -> -14 LUFS, TP -1.5
    import json as _j, re as _re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{D}/mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = _j.loads(r[r.rindex("{"):r.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/mix_raw.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
        "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")

def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA")
    assert im.size == (W_, H_), im.size
    im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")


def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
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
