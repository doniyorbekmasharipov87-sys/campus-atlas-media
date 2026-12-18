"""Owner's New-Year 2027 greeting (owner order 18 Dec 2026). Composites an AI talking/greeting video of the owner (OmniHuman / Kling,
made from his own AI-edited portrait) with code-drawn festive layers:
  intro (≈2.2 s): the page's profile card in dark mode gets decorated — garland bulbs light up one by one, a Santa hat drops onto the
  avatar, sparkles, snow; then the avatar circle expands into the full video.
  main: soft falling snow, twinkling garland across the top, captions (karaoke from Scribe words when there is a voice; timed text lines
  for the silent TikTok version).
  outro (last ≈2.4 s): golden glowing "2027", greeting line, confetti.
Audio: voice (if any) + own synthesized festive bed (celesta-like plucks + sleigh-bell shaker; no third-party music), ducked, -14 LUFS.
Usage: python3 t_greet_2027.py <config.json>"""
import json, math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, ease

C = json.load(open(sys.argv[1]))
WD = C["workdir"]; INTRO = 2.2; OUT = 2.6
GOLD, WHITE, INK, RED = (255, 205, 90), (255, 255, 255), (15, 18, 30), (220, 40, 50)

# ---------- base video frames (decoded lazily, scaled/cropped to 1080x1920) ----------
def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return float(o.strip())
VID = C["video"]; VDUR = probe(VID) * C.get("slow", 1.0)
proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", VID, "-vf",
                         f"setpts={C.get('slow',1.0)}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
_cur = {"k": -1, "raw": None}
def vframe(k):   # sequential decode, keeps only the current frame (memory-safe)
    while _cur["k"] < k:
        raw = proc.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        _cur["raw"] = raw; _cur["k"] += 1
    return Image.frombytes("RGB", (W, H), _cur["raw"])
DUR = INTRO + VDUR

# ---------- words / caption lines ----------
WORDS = []
if C.get("words"):
    WORDS = [w for w in json.load(open(C["words"]))["words"] if w.get("type") == "word"]
    for w in WORDS: w["start"] += INTRO + C.get("audio_delay", 0); w["end"] += INTRO + C.get("audio_delay", 0)
LINES = C.get("lines", [])   # [[t_start_rel_to_video, text], ...] for the silent version

# ---------- decorative assets ----------
rnd = random.Random(7)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6), rnd.uniform(40, 110), rnd.uniform(0, 6.28)) for _ in range(140)]
BULBS = [(i / 15, rnd.choice([(255, 80, 80), (255, 210, 90), (110, 220, 140), (110, 170, 255), (255, 150, 230)])) for i in range(16)]
CONF = [(rnd.uniform(0, W), rnd.uniform(-900, 0), rnd.uniform(-1, 1), rnd.choice([GOLD, (255, 90, 90), (120, 220, 160), (130, 180, 255), WHITE])) for _ in range(120)]

def garland_pts(y0, sag, x0=-40, x1=W + 40, n=60):
    return [(x0 + (x1 - x0) * i / n, y0 + sag * math.sin(math.pi * i / n)) for i in range(n + 1)]

def draw_garland(layer, t, y0=70, sag=70, on=1.0):
    d = ImageDraw.Draw(layer, "RGBA"); pts = garland_pts(y0, sag)
    d.line(pts, fill=(40, 60, 40, 255), width=5)
    glow = Image.new("RGBA", layer.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for i, (u, col) in enumerate(BULBS):
        if u > on: continue
        x = -40 + (W + 80) * u; y = y0 + sag * math.sin(math.pi * u) + 18
        tw = 0.65 + 0.35 * math.sin(t * 5 + i * 1.3)
        g.ellipse([x - 34, y - 34, x + 34, y + 34], fill=col + (int(120 * tw),))
        d.rounded_rectangle([x - 8, y - 20, x + 8, y - 8], radius=3, fill=(70, 70, 70, 255))
        d.ellipse([x - 12, y - 10, x + 12, y + 18], fill=col + (255,))
        d.ellipse([x - 5, y - 6, x + 2, y + 2], fill=(255, 255, 255, 200))
    layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))

def draw_snow(d, t, alpha=170):
    for x, y, r, v, ph in SNOW:
        yy = (y + t * v) % H; xx = x + 18 * math.sin(t * 0.8 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, alpha))

def santa_hat(size):
    S = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.polygon([(size * .12, size * .72), (size * .55, size * .05), (size * .95, size * .62)], fill=(205, 30, 45))
    d.polygon([(size * .55, size * .05), (size * .95, size * .62), (size * .78, size * .2)], fill=(170, 20, 35))
    d.rounded_rectangle([size * .05, size * .62, size * .98, size * .86], radius=size * .1, fill=(250, 250, 250))
    d.ellipse([size * .45, size * -.04, size * .68, size * .19], fill=(250, 250, 250))
    return S

def avatar_circle(img, size):
    im = img.copy(); w, h = im.size; s = int(w * 0.46); cx, cy = w // 2, int(h * C.get("face_y", 0.42))
    im = im.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255); im.putalpha(m); return im
KEY = Image.open(C["key"]).convert("RGB")
AV = avatar_circle(KEY, 300); HAT = santa_hat(230)
def _tile(path, t):
    o = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf", "scale=340:-1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    import io; im = Image.open(io.BytesIO(o)).convert("RGBA"); hh = im.height
    return im.crop((0, (hh - 440) // 2, 340, (hh - 440) // 2 + 440))
TILES = [_tile(p, t) for p, t in C["tiles"]]

def ctext(d, y, s, f, fill, x=None, stroke=0, sfill=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def intro(t):
    im = Image.new("RGBA", (W, H), (12, 14, 22, 255)); d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, H, 4): d.line([(0, i), (W, i)], fill=(18 + i // 90, 20 + i // 110, 34 + i // 70, 255))
    # profile card
    ax, ay = 230, 470
    ring = Image.new("RGBA", (360, 360), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
    for k in range(18): rd.arc([4, 4, 356, 356], k * 20 + t * 90, k * 20 + 14 + t * 90, fill=[(255, 90, 140), (255, 180, 60), (180, 90, 255)][k % 3] + (255,), width=10)
    im.alpha_composite(ring, (ax - 180, ay - 180)); im.alpha_composite(AV, (ax - 150, ay - 150))
    d = ImageDraw.Draw(im, "RGBA")
    d.text((440, 380), C["handle"], font=font("Bold", 52), fill=WHITE)
    d.text((440, 455), C["page_line"], font=font("Medium", 34), fill=(190, 195, 215))
    for i, lab in enumerate(C["buttons"]):
        x0 = 80 + i * 320; d.rounded_rectangle([x0, 700, x0 + 290, 790], radius=22, fill=(40, 44, 58, 255))
        ctext(d, 722, lab, font("Bold", 36), WHITE, x=x0 + 145)
        sn = ease(min(1, max(0, (t - 0.6 - i * 0.15) / 0.5)))   # snow caps
        if sn > 0:
            d.rounded_rectangle([x0 - 4, 694 - 14 * sn, x0 + 294, 712], radius=14, fill=(250, 252, 255, 255))
            for j in range(5): d.ellipse([x0 + 20 + j * 60, 700, x0 + 34 + j * 60, 700 + 26 * sn], fill=(250, 252, 255, 255))
    # grid tiles from the key image (blurred colourful thumbnails)
    for i, tile in enumerate(TILES):
        x0, y0 = 30 + (i % 3) * 345, 850 + (i // 3) * 450
        im.alpha_composite(tile, (x0, y0))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_garland(lay, t, y0=150, sag=90, on=ease(min(1, t / 1.2)))
    im.alpha_composite(lay)
    # hat drop
    hu = min(1, max(0, (t - 0.9) / 0.5)); bounce = math.sin(min(1, hu) * math.pi) * 18 if hu < 1 else 0
    hy = -260 + (ay - 250 + 260) * ease(hu) - bounce
    im.alpha_composite(HAT.rotate(-14, expand=True, resample=Image.BICUBIC), (ax - 165, int(hy)))
    d = ImageDraw.Draw(im, "RGBA"); draw_snow(d, t, 200)
    if t > 1.2:
        a = int(255 * ease(min(1, (t - 1.2) / 0.4)))
        f84 = font("Bold", 80); tw = d.textlength(C["intro_title"], font=f84)
        d.rounded_rectangle([(W - tw) / 2 - 36, 1300, (W + tw) / 2 + 36, 1420], radius=40, fill=(10, 12, 20, int(a * 0.85)))
        ctext(d, 1315, C["intro_title"], f84, GOLD + (a,), stroke=3, sfill=(80, 40, 0, a))
    return im

def caption(d, t):
    f = font("Bold", 54)
    if WORDS:
        chunks, cur = [], []
        for w in WORDS:
            cur.append(w)
            if len(cur) >= 4 or w["text"][-1] in ".,;:?!": chunks.append(cur); cur = []
        if cur: chunks.append(cur)
        for ch in chunks:
            if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
                txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=f)
                ff = f if tw < 940 else font("Bold", int(54 * 940 / tw)); tw = d.textlength(txt, font=ff); x = (W - tw) / 2; y = C.get("cap_y", 1400)
                d.rounded_rectangle([x - 26, y - 14, x + tw + 26, y + ff.size + 22], radius=26, fill=(10, 12, 20, 190))
                for w in ch:
                    d.text((x, y), w["text"], font=ff, fill=GOLD if w["start"] <= t <= w["end"] + 0.1 else WHITE); x += d.textlength(w["text"] + " ", font=ff)
                return
    elif LINES:
        tv = t - INTRO
        for i, (t0, txt) in enumerate(LINES):
            t1 = LINES[i + 1][0] if i + 1 < len(LINES) else VDUR - 2.0
            if t0 <= tv < t1:
                a = ease(min(1, (tv - t0) / 0.35)) * (1 - ease(max(0, (tv - (t1 - 0.3)) / 0.3)))
                tw = d.textlength(txt, font=f); ff = f if tw < 940 else font("Bold", int(54 * 940 / tw)); tw = d.textlength(txt, font=ff)
                x, y = (W - tw) / 2, C.get("cap_y", 1400) + 20 * (1 - a)
                d.rounded_rectangle([x - 26, y - 14, x + tw + 26, y + ff.size + 22], radius=26, fill=(10, 12, 20, int(190 * a)))
                d.text((x, y), txt, font=ff, fill=(255, 255, 255, int(255 * a)))

def outro(im, t, u):
    d = ImageDraw.Draw(im, "RGBA")
    for x, y0, dx, col in CONF:
        y = y0 + u * 1400 * (1 + abs(dx)); xx = x + dx * 60 * u * 3
        d.rectangle([xx, y, xx + 14, y + 24], fill=col + (255,))
    a = ease(min(1, u * 2.2)); s = 0.6 + 0.4 * ease(min(1, u * 2))
    f = font("Bold", int(250 * s)); txt = "2027"
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow); tw = g.textlength(txt, font=f)
    g.text(((W - tw) / 2, 1130 - 125 * s), txt, font=f, fill=(255, 190, 60, int(220 * a)))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im, "RGBA")
    d.text(((W - tw) / 2, 1130 - 125 * s), txt, font=f, fill=(255, 225, 140, int(255 * a)), stroke_width=4, stroke_fill=(150, 80, 10, int(255 * a)))
    if u > 0.3:
        b = ease(min(1, (u - 0.3) * 3)); ctext(d, 1390, C["outro_line"], font("Bold", 66), (255, 255, 255, int(255 * b)), stroke=3, sfill=(0, 0, 0, int(160 * b)))

def frame(t):
    if t < INTRO - 0.5:
        return intro(t).convert("RGB")
    k = int(max(0, t - INTRO) * FPS); base = vframe(k).convert("RGBA")
    if t < INTRO:   # circle reveal from the avatar
        u = ease((t - (INTRO - 0.5)) / 0.5); im = intro(t)
        r = 150 + u * 1500; m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([230 - r, 470 - r, 230 + r, 470 + r], fill=255)
        im.paste(base, (0, 0), m); base = im
    d = ImageDraw.Draw(base, "RGBA"); draw_snow(d, t, 150)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_garland(lay, t, y0=-10, sag=60); base.alpha_composite(lay)
    d = ImageDraw.Draw(base, "RGBA")
    if t < DUR - OUT: caption(d, t)
    else: outro(base, t, (t - (DUR - OUT)) / OUT)
    ctext(d, 1500, C["handle"], font("Medium", 32), (255, 255, 255, 170))
    return base.convert("RGB")

def bed(dur, path, sr=44100):
    n = int(sr * dur); a = np.zeros(n); beat = 60 / 96
    mel = [659.25, 783.99, 880.0, 783.99, 659.25, 587.33, 523.25, 587.33, 659.25, 659.25, 587.33, 523.25, 587.33, 659.25, 783.99, 659.25]
    chords = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
    tt = np.arange(int(sr * 1.6)) / sr
    def pluck(f, amp): return amp * np.exp(-tt * 3.2) * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt))
    k, t0 = 0, 0.0
    while t0 < dur:
        i = int(t0 * sr); p = pluck(mel[k % len(mel)], 0.16); a[i:i + len(p)] += p[:max(0, n - i)]
        if k % 4 == 0:
            for f in chords[(k // 4) % 4]:
                q = pluck(f / 2, 0.07); a[i:i + len(q)] += q[:max(0, n - i)]
        sh = 0.035 * np.random.RandomState(k).randn(int(sr * 0.06)) * np.exp(-np.arange(int(sr * 0.06)) / sr * 60)
        j = int((t0 + beat / 2) * sr); a[j:j + len(sh)] += sh[:max(0, n - j)]
        k += 1; t0 += beat / 2 if k % 2 else beat / 2
    ts = np.arange(n) / sr; a *= np.minimum(1, ts / 0.8) * np.minimum(1, (dur - ts) / 1.5)
    a = np.clip(a / max(1e-9, np.abs(a).max()) * 0.8, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())
    return path

if __name__ == "__main__":
    out = f"{WD}/{C['name']}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", f"{WD}/{C['name']}_v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    if C.get("music"):
        music = f"{WD}/{C['name']}_music.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", C["music"], "-t", f"{DUR:.2f}", "-af", f"afade=t=out:st={max(0, DUR-1.8):.2f}:d=1.8", "-ar", "44100", "-ac", "1", music], check=True)
    else:
        music = bed(DUR, f"{WD}/{C['name']}_bed.wav")
    if C.get("voice"):
        L = int((INTRO + C.get("audio_delay", 0)) * 1000)
        fc = (f"[1:a]adelay={L}|{L},aresample=44100,asplit=2[v][sc];[2:a]volume=0.30[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
              f"[v][md]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]")
        ins = ["-i", C["voice"], "-i", music]
    else:
        fc = "[1:a]volume=0.9,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]"; ins = ["-i", music]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{WD}/{C['name']}_v.mp4"] + ins + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.8, 1.6, INTRO - 0.2, INTRO + 1.5, DUR / 2, DUR - 1.2):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{s:.2f}", "-i", out, "-frames:v", "1", f"{WD}/{C['name']}_st_{int(s*10):04d}.png"])
    print(out, DUR)
