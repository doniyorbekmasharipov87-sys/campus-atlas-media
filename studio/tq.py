"""Shared helpers for voiced quiz/lab shorts (EN): Scribe word timing, karaoke captions, bright gradients, badges, A/B/C cards,
countdown ring and the final render (voice tempo, synth bed, loudnorm -14 LUFS, stills). Used by t_tq_*.py templates (18 Dec 2026+)."""
import json, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from studio import font, W, H, FPS, synth, ease

INK, RED, GREEN, WHITE, GOLD = (25, 30, 60), (235, 45, 70), (30, 160, 95), (255, 255, 255), (255, 200, 40)

class Words:
    def __init__(self, path, speed, lead=0.12, fix=None):
        fix = fix or {}
        self.w = [w for w in json.load(open(path))["words"] if w.get("type") == "word"]
        for w in self.w:
            w["start"] = w["start"] / speed + lead; w["end"] = w["end"] / speed + lead
            w["text"] = fix.get(w["text"], w["text"]).replace("'", "’")
        self.speed, self.lead = speed, lead
        self.dur = self.w[-1]["end"] + 1.8
    def at(self, token, nth=1, after=0.0):
        k = 0
        for w in self.w:
            t = w["text"].lower().rstrip(".,;:?!").replace("’", "'")
            if w["start"] >= after and (t == token.lower() or (token.endswith("*") and t.startswith(token[:-1].lower()))):
                k += 1
                if k == nth: return w["start"]
        raise KeyError(token)

def gradient(stops, seed=5, dots=60, dot_rgba=(255, 255, 255, 50)):
    """stops: list of RGB tuples top->bottom (evenly spaced)."""
    y = np.linspace(0, 1, H); n = len(stops) - 1; g = np.zeros((H, 3))
    for i in range(n):
        m = (y >= i / n) & (y <= (i + 1) / n); u = (y[m] - i / n) * n
        g[m] = np.array(stops[i]) * (1 - u[:, None]) + np.array(stops[i + 1]) * u[:, None]
    im = Image.fromarray(np.repeat(g[:, None, :], W, 1).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(seed)
    for _ in range(dots):
        x, y0, r = rnd.randint(0, W), rnd.randint(250, 1500), rnd.randint(6, 22)
        d.ellipse([x - r, y0 - r, x + r, y0 + r], fill=dot_rgba)
    return im.filter(ImageFilter.GaussianBlur(3))

def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)

def badge(d, y, s, f, bg, fg=WHITE, maxw=900):
    tw = d.textlength(s, font=f)
    if tw > maxw: f = font("Bold", int(f.size * maxw / tw)); tw = d.textlength(s, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 30, y - 10, (W + tw) / 2 + 30, y + f.size + 22], radius=24, fill=bg); ctext(d, y, s, f, fg)

def panel(d, y0, y1, fill=WHITE): d.rounded_rectangle([80, y0, W - 80, y1], radius=30, fill=fill)

def caption(d, words, t, y=1350, ink=INK, size=58):
    fC = font("Bold", size); chunks, cur = [], []
    for w in words.w:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ch in chunks:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            f = fC if tw < 940 else font("Bold", int(size * 940 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2
            d.rounded_rectangle([x - 28, y - 14, x + tw + 28, y + f.size + 22], radius=26, fill=ink)
            for w in ch:
                d.text((x, y), w["text"], font=f, fill=(255, 220, 60) if w["start"] <= t <= w["end"] + 0.1 else WHITE)
                x += d.textlength(w["text"] + " ", font=f)
            return

def options(d, t, opts, y0=1050, right=270, acc=RED, fO=None):
    """opts: list of (letter, text, t_appear)."""
    fO = fO or font("Bold", 50)
    for i, (L, txt, t0) in enumerate(opts):
        if t < t0: continue
        u = ease(min(1, (t - t0) / 0.3)); x0 = 90 + (1 - u) * 200; y = y0 + i * 92
        d.rounded_rectangle([x0, y, W - right, y + 78], radius=22, fill=WHITE)
        d.ellipse([x0 + 20, y + 12, x0 + 74, y + 66], fill=acc); ctext(d, y + 13, L, fO, WHITE, x=x0 + 47)
        d.text((x0 + 100, y + 12), txt, font=fO, fill=INK)

def countdown(d, t, marks, cx=900, cy=1145, acc=RED):
    for n, t0 in marks:
        if t0 <= t < t0 + 0.95:
            u = (t - t0) / 0.9
            d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=WHITE)
            d.arc([cx - 70, cy - 70, cx + 70, cy + 70], -90, -90 + 360 * (1 - u), fill=acc, width=14)
            ctext(d, cy - 50, str(n), font("Bold", 90), INK, x=cx)

def render(frame, words, wd, name, pings, still_times, base=146.83, music_vol=0.3, crf=21, pad_level=0.035):
    """pad_level=0 -> no music bed, only the soft pings (owner 20 Dec: voice, NO music; SFX ~-24 dB under the voice)."""
    out = f"{wd}/{name}.mp4"; dur = words.dur
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={words.speed}", f"{wd}/voice_fast.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(dur * FPS)):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    music = synth(dur, pings, base=base, pad_level=pad_level, path=f"{wd}/music.wav")
    L = int(words.lead * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice_fast.wav", "-i", music, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume={music_vol}[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in still_times:
        frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    return out
