"""Compositor for the realistic-3D falling-slinky short (frames: r3d/scene_slinky.py, sim: r3d/slinky_sim.py, Edge voice, sfx.py).
NO music: natural SFX synced to the simulated coil contacts (each gap's first close) + clamp click + floor landing.
usage: python3 t_slinky.py FRAMEDIR SIM.npz VOICE.npy CUES.json OUT.mp4"""
import sys, math, json, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
import sfx

FR, SIMF, VO, CU, OUT = sys.argv[1:6]
WD = "/tmp/claude-0/sl"
W, H, FPS = 1080, 1920, 24
LAST = 407
TA, TB, TC = 2.4, 8.0, 17.5
d = np.load(SIMF); Z = d["z"]; HZ = float(d["hz"]); TBOT = float(d["t_bottom"]); TFLOOR = float(d["floor_t"])
voice = np.load(VO); SR = 44100; DUR = len(voice) / SR; NF = int(DUR * FPS)
cues = json.load(open(CU))

def sim_t(t):
    if t < TA: return 0.0
    if t < TB: return (t - TA) / 10.0
    return 0.13 + (t - TB) / 30.0
def scr_B(ts): return TA + ts * 10.0
def scr_C(ts): return TB + (ts - 0.13) * 30.0

FD = "/usr/share/fonts/opentype/inter/"
def F(w, s):
    for n in (f"Inter-{w}.otf", f"InterDisplay-{w}.otf"):
        try: return ImageFont.truetype(FD + n, s)
        except OSError: pass
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
BIG, MID, SMALL, TINY, CAP = F("Bold", 80), F("SemiBold", 56), F("Medium", 40), F("Medium", 30), F("Bold", 50)
GOLD, CYAN, WHITE, GREY, RED = (255, 196, 84), (90, 200, 240), (245, 245, 245), (150, 155, 160), (255, 90, 80)

def seg(d, y, parts, font, a=1.0):
    tw = sum(d.textlength(s, font=font) for s, _ in parts); x = (W - tw) / 2
    for s, c in parts:
        d.text((x, y), s, font=font, fill=(*c, int(255 * a)), stroke_width=max(2, font.size // 16), stroke_fill=(0, 0, 0, int(220 * a)))
        x += d.textlength(s, font=font)

def fade(t, a, b, r=0.15):
    if t < a or t > b: return 0.0
    return min(1.0, (t - a) / r if a > 0 else 1.0, (b - t) / r)

def heart(d, cx, cy, s, col):
    pts = [(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16)
           for u in np.linspace(0, 2 * math.pi, 80)]
    d.polygon(pts, fill=col)

def caption(d, t):
    if t < TA + 0.3: return
    for st, en, tx in cues:
        if st - 0.05 <= t <= en + 0.15:
            words = tx.split(); n = len(words); k = min(n - 1, int((t - st) / max(0.01, en - st) * n))
            lines, cur = [], []
            for i, w in enumerate(words):
                cur.append((i, w))
                if sum(len(x) + 1 for _, x in cur) > 26: lines.append(cur[:-1]); cur = [cur[-1]]
            lines.append(cur)
            y = 1160 - 62 * (len(lines) - 1)
            for ln in lines:
                parts = [(w + " ", GOLD if i == k else WHITE) for i, w in ln]
                seg(d, y, parts, CAP); y += 62
            return

def overlay(t):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    ts = sim_t(t)
    if t < TA + 0.3:
        a = fade(t, 0, TA + 0.3)
        seg(d, 290, [("Let go of the top.", WHITE)], MID, a)
        seg(d, 370, [("What does the ", WHITE), ("bottom", GOLD), (" do?", WHITE)], MID, a)
    elif t < TB:
        if 3.9 <= t < scr_B(TBOT): seg(d, 300, [("It just ", WHITE), ("hangs there", CYAN), ("!", WHITE)], BIG, fade(t, 3.9, scr_B(TBOT)))
        elif scr_B(TBOT) <= t < TB: seg(d, 300, [("...until the ", WHITE), ("top", GOLD), (" hits it", WHITE)], MID, fade(t, scr_B(TBOT), TB))
    else:
        if t < 10.25: seg(d, 300, [("The bottom ", WHITE), ("doesn't know", GOLD), (" yet", WHITE)], MID, fade(t, TB, 10.25))
        elif t < 12.85: seg(d, 300, [("The news travels as a ", WHITE), ("wave", CYAN)], MID, fade(t, 10.25, 12.85))
        elif t < 16.3: seg(d, 300, [("tension ", CYAN), ("=", WHITE), (" gravity", GOLD)], BIG, fade(t, 12.85, 16.3))
    if t < 17.3:
        if t >= TA:
            seg(d, 400 if t < TB else 400, [("10× slow motion" if t < TB else "30× slow motion", GREY)], TINY, 0.9)
        zb = Z[min(len(Z) - 1, int(ts * HZ)), -1]; mm = (Z[0, -1] - zb) * 1000
        d.rounded_rectangle((120, 1312, 960, 1490), 28, fill=(0, 0, 0, 150))
        if ts >= TFLOOR: txt = [("bottom coil: ", WHITE), ("landed", GOLD)]
        else: txt = [("bottom coil moved: ", WHITE), (f"{mm:.1f} mm", CYAN if mm < 0.05 else GOLD)]
        seg(d, 1330, txt, SMALL)
        seg(d, 1395, [((f"t = {ts:.3f} s after release" if t >= TA else "held at the top") + " · 50-coil model, g = 9.81, no air", GREY)], TINY)
    else:
        a = fade(t, 17.3, DUR + 1); pulse = 1 + 0.08 * math.sin((t - 17.3) * 6)
        d.rounded_rectangle((170, 300, 910, 520), 36, fill=(10, 10, 12, int(200 * a)), outline=(*GOLD, int(220 * a)), width=3)
        seg(d, 330, [("Thank you!", WHITE)], MID, a); heart(d, 770, 360, 30 * pulse, (255, 70, 90, int(255 * a)))
        seg(d, 420, [("Like + ", WHITE), ("Follow", GOLD)], MID, a)
    caption(d, t)
    seg(d, 1445, [("@campusatlaseurope", GREY)], TINY, 0.8)
    return o

def frame(i):
    t = i / FPS
    if i <= LAST:
        im = Image.open(f"{FR}/f_{i:04d}.jpg").resize((W, H), Image.LANCZOS)
    else:
        z = 1 + 0.05 * (i - LAST) / max(1, NF - LAST)
        src = Image.open(f"{FR}/f_{LAST:04d}.jpg").resize((int(W * z), int(H * z)), Image.LANCZOS)
        l, u = (src.width - W) // 2, (src.height - H) // 2; im = src.crop((l, u, l + W, u + H))
    im = im.convert("RGBA"); im.alpha_composite(overlay(t)); return im.convert("RGB")

# ---- SFX from the simulation
first = {}
for tc, gi in d["clacks"]:
    gi = int(gi)
    if gi not in first: first[gi] = float(tc)
ev = [(TA, "metal_hit", {"size": 0.25, "hardness": 1.0}, 0.45)]            # clamp jaws snap open
for gi, tc in first.items():
    if tc < 0.56: ev.append((scr_B(tc), "gear_tick", {"size": 0.25}, 0.10 + 0.25 * gi / 49))
    if 0.13 <= tc <= 0.445: ev.append((scr_C(tc), "gear_tick", {"size": 0.3}, 0.12 + 0.3 * gi / 49))
for s in (scr_B(TFLOOR), scr_C(TFLOOR)):
    ev += [(s, "thud", {"mass": 0.6}, 0.55), (s, "metal_hit", {"size": 0.5, "hardness": 0.7}, 0.45)]
ev += [(scr_B(TBOT), "metal_hit", {"size": 0.35, "hardness": 0.9}, 0.35), (scr_C(TBOT), "metal_hit", {"size": 0.35, "hardness": 0.9}, 0.35),
       (TB - 0.25, "whoosh", {"dur": 0.5}, 0.25)]
sw = sfx.track(DUR, ev, f"{WD}/sfx.wav")
from scipy.io import wavfile
_, s = wavfile.read(sw); s = s.astype(np.float32) / 32768
s = np.interp(np.arange(len(voice)) / SR, np.arange(len(s)) / sfx.SR, s)
mix = voice * 0.9 + s * 0.16
mix = np.clip(mix / np.abs(mix).max() * 0.9, -1, 1)
raw = f"{WD}/mix_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", f"{WD}/mix.wav"], check=True)

if "--stills" in sys.argv:
    for i in (0, 30, 80, 110, 150, 200, 260, 330, 400, NF - 12):
        import os
        if i > LAST or os.path.exists(f"{FR}/f_{i:04d}.jpg"): frame(min(i, NF - 1)).save(f"{WD}/still_{i:03d}.jpg", quality=85)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", f"{WD}/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(NF):
    p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print("done", OUT, NF, DUR)
