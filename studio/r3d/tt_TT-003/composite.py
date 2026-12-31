"""Composite TT-003 'Finlyandiyada ish qidirishda 3 ta filtr' (TikTok, Uzbek): NATIVE 1080x1920 Cycles PNG frames (no scaling),
60 fps. Overlays in Uzbek (Latin): hook, puzzle (A/B/C), answer C, official site note, the three filters with the example
card count (illustration: 22 cards), the empty-field trap, 'search with AND without filters', the asterisk tip (siivo*),
the job alert (no login, daily/weekly, up to 3 months), follow-up question, share line, thank-you + like/follow; karaoke
captions; 'AI ovoz · 3D illyustratsiya' label; source notes. Text kept in y 250-1500, x < 918 (TikTok buttons).
Audio = Edge voice (uz-UZ-MadinaNeural, +0 %) + motion-synced SFX (paper flutter + soft landings for every card, launches,
gate ok/no clicks, wooden tile clacks, envelope swish + soft chime, phone taps, room tone + faint wind), NO music,
loudnorm -14 LUFS, TP -1.5.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/tt3"); W_, H_ = 1080, 1920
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


N1 = sum(1 for i in range(NC) if passes(i, 0)); N2 = sum(1 for i in range(NC) if passes(i, 0) and passes(i, 1)); N3 = sum(1 for i in range(NC) if all(passes(i, k) for k in range(3)))
NOTES = [(0.0, TL[4], "3D illyustratsiya: umumiy ish e'lonlari (ish beruvchilar ko'rsatilmagan)"),
         (TL[4], TL[5], "ekrandagi sahifa — umumiy illyustratsiya, haqiqiy sayt emas"),
         (TL[5], TL[9], "manba: tyomarkkinatori.fi · How to browse vacancies"),
         (TL[9], TL[11], "tyomarkkinatori.fi: ba'zi e'lonlarda maydonlar bo'sh — filtrli va filtrsiz qidiring"),
         (TL[11], TL[12], "tyomarkkinatori.fi: * bir xil o'zakli so'zlarni topadi (masalan customer*)"),
         (TL[12], TL[13], "tyomarkkinatori.fi · Job alerts: login kerak emas, 3 oygacha amal qiladi")]


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); s = shot(t)
    f = fB(26); lab = "AI ovoz · 3D illyustratsiya"; tw = d.textlength(lab, font=f)
    d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (190,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < TL[1]:
        a = 1.0 if t < 0.3 else fade(t, 0.0, TL[1] + 0.05)
        panel(d, (80, 330, 880, 560), a)
        ctext(d, 344, [("MOS ISH", GOLD), (" E'LONLARI", WH)], fB(64), a)
        ctext(d, 440, [("yo'qolib qolyaptimi?", WH)], fB(pop(t, 1.0, 58)), a)
        pill(d, 480, 600, [("Finlyandiyada ", WH), ("ish qidirish", TEAL)], fB(46), fade(t, 1.4, TL[1] + 0.05), out=TEAL, center=True)
    elif t < TL[3]:
        a = fade(t, TL[1], TL[3] + 0.05)
        pill(d, 480, 330, [("TOPISHMOQ", GOLD)], fB(40), a, out=GOLD, center=True)
        panel(d, (80, 410, 880, 540), a)
        ctext(d, 428, [("3 ta filtr", GOLD), (" qo'ysangiz?", WH)], fB(58), a)
        for k, (tt, txt, c) in enumerate(((T_A, "faqat mos ishlar qoladi", TEAL), (T_B, "yaxshi e'lonlar ham yo'qoladi", RED), (T_C, "ikkalasi ham", GOLD))):
            pill(d, 480, 590 + k * 86, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(pop(t, tt, 42)), fade(t, tt - 0.1, TL[3] + 0.05), center=True)
    elif t < TL[4]:
        a = fade(t, TL[3], TL[4] + 0.05)
        panel(d, (80, 400, 880, 560), a, GOLD)
        ctext(d, 418, [("C ✓ ", GOLD), ("ikkalasi ham", WH)], fB(pop(t, T_ANS, 62)), a)
    elif t < TL[5]:
        a = fade(t, TL[4], TL[5] + 0.05)
        panel(d, (80, 330, 880, 520), a, TEAL)
        ctext(d, 346, [("Työmarkkinatori.fi", TEAL)], fB(pop(t, T_SITE, 56)), a)
        ctext(d, 430, [("rasmiy sayt · ish e'lonlari", WH)], fB(40), a)
    elif t < TL[9]:
        a = fade(t, TL[5], TL[9] + 0.05)
        panel(d, (90, 330, 870, 640), a)
        rows = ((TL[5] + 0.3, "1", "JOYLASHUV", "Helsinki", N1), (TL[6] + 0.3, "2", "KASB", "tozalash", N2), (TL[7] + 0.3, "3", "TIL", "ingliz", N3))
        for k, (tt, n, lab_, val, cnt) in enumerate(rows):
            aa = fade(t, tt - 0.1, TL[9] + 0.05)
            if aa <= 0: continue
            y = 350 + k * 96
            ctext(d, y, [(n + " ", GOLD), (lab_ + " → ", WH), (val, TEAL)], fB(pop(t, tt, 46)), aa, cx=480)
        c1, c2, c3 = (max(LAUNCH[k].values()) + FLY for k in range(3))
        cnt = NC if t < c1 else (N1 if t < c2 else (N2 if t < c3 else N3))
        if t >= TL[8]: cnt = N3
        pill(d, 480, 680, [("misol: ", GR), (f"{NC} e'lon", WH)] + ([(" → ", WH), (f"{cnt}", GOLD)] if cnt < NC else []), fB(pop(t, c1 if cnt == N1 else (c2 if cnt == N2 else c3), 44) if cnt < NC else 44), a, center=True)
        if t >= TL[8]:
            pill(d, 480, 780, [("ro'yxat qisqardi ", WH), ("✓", TEAL)], fB(44), fade(t, TL[8], TL[9] + 0.05), out=TEAL, center=True)
    elif t < TL[11]:
        a = fade(t, TL[9], TL[11] + 0.05)
        panel(d, (80, 330, 880, 540), a, RED)
        ctext(d, 346, [("Ba'zi e'lonlarda", WH)], fB(46), a)
        ctext(d, 420, [("Til: ", WH), ("—", RED), ("  (bo'sh)", GR)], fB(pop(t, TL[9] + 0.6, 56)), fade(t, TL[9] + 0.4, TL[11] + 0.05))
        if t >= TL[10]:
            pill(d, 480, 590, [("filtr ", WH), ("yaxshi e'lonni", GOLD), (" ham yashiradi", WH)], fB(pop(t, T_YASH, 40)), fade(t, TL[10], TL[11] + 0.05), out=RED, center=True)
            pill(d, 480, 690, [("filtr bilan ", WH), ("+", GOLD), (" filtrsiz qidiring ", WH), ("✓", TEAL)], fB(pop(t, T_FSIZ, 40)), fade(t, T_FSIZ - 0.2, TL[11] + 0.05), out=TEAL, center=True)
    elif t < TL[12]:
        a = fade(t, TL[11], TL[12] + 0.05)
        pill(d, 480, 330, [("MASLAHAT", GOLD)], fB(40), a, out=GOLD, center=True)
        panel(d, (80, 410, 880, 640), a)
        ctext(d, 424, [("siivo", WH), ("*", GOLD)], fB(pop(t, T_STAR, 84)), fade(t, TL[11] + 0.2, TL[12] + 0.05))
        ctext(d, 540, [("→ ", GR), ("siivooja", TEAL)], fB(pop(t, T_OJA, 44)), fade(t, T_OJA - 0.15, TL[12] + 0.05), cx=330)
        ctext(d, 540, [("· ", GR), ("siivous", TEAL)], fB(pop(t, T_US, 44)), fade(t, T_US - 0.15, TL[12] + 0.05), cx=640)
    elif t < TL[13]:
        a = fade(t, TL[12], TL[13] + 0.05)
        panel(d, (80, 330, 880, 560), a, TEAL)
        ctext(d, 346, [("Ish ogohlantirishi", WH)], fB(pop(t, T_OGOH, 52)), a)
        ctext(d, 420, [("yangi e'lon → e-pochtangizga", GR)], fB(36), a)
        ctext(d, 476, [("kunlik yoki haftalik · 3 oygacha", GR)], fB(30), a)
        pill(d, 480, 610, [("login ", WH), ("kerak emas ✓", TEAL)], fB(pop(t, T_LOGIN, 46)), fade(t, T_LOGIN - 0.2, TL[13] + 0.05), out=TEAL, center=True)
    else:
        a = fade(t, TL[13], DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 800), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 340, [("3 filtr + filtrsiz qidiruv ", GR), ("✓", TEAL)], fB(38), a)
        ctext(d, 404, [("Qaysi kasb bo'yicha izlayapsiz?", WH)], fB(44), a)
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
    """paper card through the air: soft band-passed noise with a flapping amplitude"""
    tt = np.arange(int(SR * dur)) / SR; s = sfx._noise(dur, lo=900, hi=6000)[:len(tt)]
    env = np.sin(np.pi * tt / dur) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(9, 14) * tt)); s = s * env
    return s / (np.max(np.abs(s)) + 1e-9)


def paper_land():
    """card settling on paper/felt: tiny tap + papery hiss"""
    tt = np.arange(int(SR * 0.12)) / SR
    s = sfx._noise(0.12, lo=500, hi=7000)[:len(tt)] * np.exp(-tt * 45) + 0.5 * np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 60)
    return s / np.max(np.abs(s))


def clack():
    """wooden tile on a wooden desk"""
    tt = np.arange(int(SR * 0.18)) / SR; s = np.zeros_like(tt)
    for f, k, a in ((820, 38, 1.0), (1730, 55, 0.5), (2950, 80, 0.3), (210, 30, 0.4)): s += a * np.sin(2 * np.pi * f * tt) * np.exp(-k * tt)
    s += sfx._noise(0.18, lo=1500, hi=9000)[:len(tt)] * np.exp(-tt * 250) * 0.6
    return s / np.max(np.abs(s))


def soft_tone(f=880, d=0.35, k=9):
    tt = np.arange(int(SR * d)) / SR; s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * k) * np.minimum(1, tt * 300)
    return s / np.max(np.abs(s))


def tap():
    tt = np.arange(int(SR * 0.04)) / SR; s = sfx._noise(0.04, lo=800, hi=5000)[:len(tt)] * np.exp(-tt * 180); return s / np.max(np.abs(s))


def audio():
    n = int(SR * DUR) + SR; buf = np.zeros(n)

    def add(t0, s, g):
        i = int(t0 * SR)
        if i < 0: s = s[-i:]; i = 0
        e = min(n, i + len(s)); buf[i:e] += s[:e - i] * g

    # cascade: every card flutters down and lands on the pile (frame-exact landing = DROP_T)
    for i in range(NC):
        add(DROP_T[i] - 0.55, flutter(0.6), 0.030); add(DROP_T[i] - 0.01, paper_land(), 0.07)
    # three filter stages: launch flutter, gate click (ok high / no low), landing
    for k in range(3):
        for i, tl in LAUNCH[k].items():
            add(tl, flutter(FLY), 0.03); add(tl + FLY - 0.01, paper_land(), 0.06)
            tc = gate_x_cross(i, k)
            add(tc, soft_tone(1320 if passes(i, k) else 520, 0.18, 22), 0.02 if passes(i, k) else 0.022)
    # rescue of the blank card
    add(T_RESCUE, flutter(1.0), 0.04); add(T_RESCUE + 0.99, paper_land(), 0.08); add(T_RESCUE + 1.0, soft_tone(1046, 0.5, 6), 0.03)
    # answer + lamps on in the puzzle
    add(T_ANS - 0.02, soft_tone(988, 0.45, 7), 0.03)
    # letter tiles land (wood clacks), suffix tiles
    for j in range(len(TILES)):
        t0 = TL[11] - 0.4 + 0.07 * j if j < 5 else T_SIIVO + 0.25
        add(t0 + 0.45, clack(), 0.07)
    for w in ("OJA", "US"):
        t0 = (T_OJA if w == "OJA" else T_US) - 0.15
        for j in range(len(w)): add(t0 + 0.40 + 0.03 * j, clack(), 0.05)
    # phone: typing taps for 'siivo*', alert sheet + subscribe chime, envelope swish
    for k in range(6): add(T_SIIVO - 0.1 + 0.09 * k, tap(), 0.025)
    add(T_OGOH - 0.3, sfx.whoosh(0.4), 0.02); add(T_LOGIN - 0.3, soft_tone(1175, 0.5, 6), 0.035); add(T_OGOH - 0.2, sfx.whoosh(1.0), 0.03)
    for c in HARD: add(c - 0.06, sfx.whoosh(0.3), 0.015)
    # room tone + faint wind at the window
    room = lp(sfx._noise(n / SR, lo=40, hi=700)[:n], 400); room /= np.max(np.abs(room)); buf += room * 0.03
    wind = lp(sfx._noise(n / SR, lo=80, hi=900)[:n], 500); wind /= np.max(np.abs(wind)); buf += wind * 0.025 * (1 + 0.5 * np.sin(np.arange(n) / SR * 0.7))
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
