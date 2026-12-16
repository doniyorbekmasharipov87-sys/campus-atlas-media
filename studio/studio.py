"""Campus Atlas mini studio: 9:16 frames with PIL, flat-shaded 3D meshes, synth audio, ffmpeg encode."""
import numpy as np, wave, subprocess, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_DIR = "/usr/share/fonts/opentype/inter/"

PALETTES = {
    "night":  dict(bg=(12, 16, 32), fg=(238, 242, 255), dim=(150, 160, 195), acc=(255, 196, 84),  c=[(255,122,89),(255,196,84),(110,214,150),(80,180,255),(170,130,255)]),
    "paper":  dict(bg=(245, 240, 230), fg=(30, 30, 40), dim=(110, 105, 100), acc=(220, 70, 50),   c=[(220,70,50),(40,110,200),(240,170,40),(60,160,110),(140,80,170)]),
    "neon":   dict(bg=(6, 6, 10),    fg=(240, 255, 250), dim=(120, 140, 140), acc=(0, 255, 200),   c=[(0,255,200),(255,0,140),(120,90,255),(255,220,0),(0,170,255)]),
    "ocean":  dict(bg=(8, 30, 44),   fg=(230, 248, 255), dim=(140, 180, 200), acc=(255, 160, 90),  c=[(255,160,90),(90,220,230),(250,240,200),(120,170,255),(255,110,130)]),
    "forest": dict(bg=(18, 30, 22),  fg=(236, 244, 230), dim=(150, 175, 150), acc=(250, 210, 110), c=[(250,210,110),(150,220,140),(240,130,90),(120,200,220),(220,160,230)]),
}

def font(weight, size):
    return ImageFont.truetype(FONT_DIR + f"Inter-{weight}.otf", size)

def ease(u):
    u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3

def fade(t, a, b):
    return ease((t - a) / (b - a))

def mix(c1, c2, a):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))

def ctext(d, y, s, f, col, bg, a=1.0, x=None):
    if a <= 0: return
    tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2 if x is None else x, y), s, font=f, fill=mix(bg, col, a))

def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def ctext_block(d, y, s, f, col, bg, a=1.0, maxw=920, lh=1.25):
    for i, line in enumerate(wrap(d, s, f, maxw)):
        ctext(d, y + i * f.size * lh, line, f, col, bg, a)

# ---------- 3D ----------
def rot(ax, ay, az=0.0):
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Ry = np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    Rz = np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Rz @ Ry @ Rx

def project(P, cx=W/2, cy=H/2, scale=380, dist=6.0):
    z = P[..., 2] + dist
    f = scale * dist / z
    return np.stack([cx + P[..., 0] * f, cy - P[..., 1] * f], -1), z

def grid_mesh(fn, nu, nv, u0, u1, v0, v1):
    u = np.linspace(u0, u1, nu); v = np.linspace(v0, v1, nv)
    U, V = np.meshgrid(u, v, indexing="ij")
    P = fn(U, V)  # (nu,nv,3)
    quads = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            quads.append((i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1))
    return P.reshape(-1, 3), np.array(quads)

def draw_mesh(d, verts, quads, R, colfn, light=(0.3, 0.6, 0.75), cx=W/2, cy=H/2, scale=380, offset=(0,0,0), two_sided=True, outline=None):
    V = verts @ R.T + np.array(offset)
    P2, z = project(V, cx, cy, scale)
    q = quads
    a, b, c = V[q[:, 0]], V[q[:, 1]], V[q[:, 2]]
    n = np.cross(b - a, c - a); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    L = np.array(light); L = L / np.linalg.norm(L)
    lam = n @ L
    if two_sided: lam = np.abs(lam)
    zc = z[q].mean(1)
    order = np.argsort(-zc)
    for k in order:
        if not two_sided and n[k, 2] > 0: continue
        base = colfn(k)
        sh = 0.35 + 0.65 * max(0.0, lam[k])
        col = tuple(int(min(255, ch * sh)) for ch in base)
        pts = [tuple(P2[i]) for i in q[k]]
        d.polygon(pts, fill=col, outline=outline)
    return P2, z

# ---------- audio ----------
def synth(dur, pings=(), chord_at=None, base=130.81, sr=44100, pad_level=0.025, path="audio.wav"):
    n = int(sr * dur); a = np.zeros(n); t = np.arange(n) / sr
    pad = sum(np.sin(2 * np.pi * f * t) for f in (base, base * 1.5, base * 2)) * pad_level
    pad *= np.minimum(1, t / 2) * np.minimum(1, (dur - t) / 1.5); a += pad
    tt = np.arange(int(sr * 1.2)) / sr
    for (tk, f0, amp) in pings:
        env = np.exp(-tt * 5) * np.minimum(1, tt / 0.005)
        p = amp * env * (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(4 * np.pi * f0 * tt))
        i = int(tk * sr)
        if i < n: a[i:i + len(p)] += p[:n - i]
    if chord_at is not None:
        tc = np.arange(int(sr * 3)) / sr
        ch = sum(np.sin(2 * np.pi * f * tc) for f in (523.25, 659.25, 783.99)) * 0.09 * np.exp(-tc * 1.2)
        i = int(chord_at * sr)
        if i < n: a[i:i + len(ch)] += ch[:n - i]
    a = np.clip(a / max(1e-9, np.abs(a).max()) * 0.8, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())
    return path

def encode(frame_fn, dur, audio, out, stills=()):
    N = int(dur * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(N):
        p.stdin.write(frame_fn(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    for s in stills:
        frame_fn(s).save(out.replace(".mp4", f"_still{int(s*10)}.png"))
    return out

PALETTES.update({
    "ember": dict(bg=(20, 10, 14), fg=(255, 240, 230), dim=(180, 140, 140), acc=(255, 120, 60), c=[(255,120,60),(80,200,255),(255,210,90),(240,80,120),(150,230,180)]),
    "sand":  dict(bg=(236, 226, 206), fg=(40, 32, 28), dim=(120, 105, 90), acc=(30, 110, 140), c=[(30,110,140),(210,90,50),(90,140,70),(200,150,40),(120,70,120)]),
})

# ---------- AI clip helpers ----------
def load_clip(path, dur=None):
    """Decode a video into a list of 1080x1920 RGB uint8 arrays at FPS (scaled to fill, centre-cropped)."""
    cmd = ["ffmpeg", "-loglevel", "error", "-i", path]
    if dur: cmd += ["-t", str(dur)]
    cmd += ["-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (W * H * 3)
    return [np.frombuffer(raw, np.uint8, W * H * 3, k * W * H * 3).reshape(H, W, 3) for k in range(n)]

def clip_frame(frames, t, darken=0.0):
    """Frame of a decoded clip at time t (holds the last frame), optionally darkened toward black."""
    if not frames: return None
    f = frames[min(int(t * FPS), len(frames) - 1)]
    if darken > 0: f = (f.astype(np.float32) * (1 - darken)).astype(np.uint8)
    return Image.fromarray(f)

def shadow_text(d, y, s, f, col, a=1.0, x=None):
    """Centered text with a dark outline so it stays readable over video."""
    if a <= 0: return
    tw = d.textlength(s, font=f); xx = (W - tw) / 2 if x is None else x
    sw = max(3, f.size // 14)
    d.text((xx, y), s, font=f, fill=tuple(int(c * a) for c in col), stroke_width=sw, stroke_fill=(0, 0, 0))


# ---------- narration (Microsoft Edge neural TTS, free; counts as AI voice -> mark posts AI-generated) ----------
VOICE = "en-US-AndrewMultilingualNeural"

def _tts(text, path, voice=VOICE, rate="+0%"):
    import asyncio, certifi, os
    if os.path.exists("/root/.ccr/ca-bundle.crt"):
        certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
    import edge_tts
    async def go():
        await edge_tts.Communicate(text, voice, rate=rate).save(path)
    for _ in range(3):
        try:
            asyncio.run(go()); return path
        except Exception as e:
            err = e
    raise err

def _decode(path, sr=44100):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

def voice_cues(cues, wd, voice=VOICE, rate="+0%", gap=0.15, sr=44100):
    """cues: [(wanted_start_s, text)]. Each line starts at max(wanted, previous end + gap).
    Returns (list of (start, end, samples), end_time_of_last_line)."""
    placed, t_end = [], 0.0
    for i, (t0, text) in enumerate(cues):
        a = _decode(_tts(text, f"{wd}/vo_{i}.mp3", voice, rate), sr)
        st = max(t0, t_end + gap if placed else t0)
        placed.append((st, st + len(a) / sr, a)); t_end = st + len(a) / sr
    return placed, t_end

def mix_voice(music_wav, placed, out_wav, music_gain=0.45, sr=44100):
    """Mix narration over the music bed (bed ducked under speech) and loudness-normalise to -14 LUFS."""
    with wave.open(music_wav) as w:
        m = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    v = np.zeros_like(m); duck = np.ones_like(m)
    for st, en, a in placed:
        i = int(st * sr); j = min(len(m), i + len(a))
        v[i:j] += a[:j - i]
        k0, k1 = max(0, i - int(0.15 * sr)), min(len(m), j + int(0.3 * sr)); duck[k0:k1] = 0.45
    k = int(0.12 * sr); duck = np.convolve(duck, np.ones(k) / k, mode="same")
    y = m * music_gain * duck + v
    y = np.clip(y / max(1e-9, np.abs(y).max()) * 0.9, -1, 1)
    tmp = out_wav.replace(".wav", "_raw.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(sr), out_wav], check=True)
    return out_wav
