"""Compositor for the realistic-3D gear-train short (frames from r3d/scene_gear_train.py, voice from Edge TTS, SFX from sfx.py).
usage: python3 t_gear_train.py FRAMEDIR VOICE.npy CUES.npy OUT.mp4"""
import sys, math, subprocess, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/claude/campus-atlas-media/studio"); sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
import sfx

FR, VO, CU, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 24
LAST = 446
voice = np.load(VO); SR = 44100; DUR = len(voice) / SR
NF = int(DUR * FPS)
FD = "/usr/share/fonts/opentype/inter/"
def F(w, s):
    for n in (f"Inter-{w}.otf", f"InterDisplay-{w}.otf"):
        try: return ImageFont.truetype(FD + n, s)
        except OSError: pass
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
BIG, MID, SMALL, TINY = F("Bold", 76), F("SemiBold", 54), F("Medium", 40), F("Medium", 30)
GOLD, ORANGE, CYAN, WHITE, GREY = (255, 196, 84), (255, 120, 40), (90, 200, 240), (245, 245, 245), (150, 155, 160)

KEYS = [(0.0, 0.25), (2.6, 0.9), (7.1, 4.0), (9.6, 5.2), (11.3, 12.0), (18.6, 12.0)]
def ease(u): return u * u * (3 - 2 * u)
def axle_at(t):
    for (t0, a0), (t1, a1) in zip(KEYS, KEYS[1:]):
        if t <= t1: return a0 + (a1 - a0) * ease((t - t0) / (t1 - t0))
    return 12.0
TURN = {0: "1 second", 1: "10 seconds", 2: "100 seconds", 3: "17 minutes", 4: "2.8 hours", 5: "28 hours", 6: "11.6 days",
        7: "116 days", 8: "3.2 years", 9: "32 years", 10: "317 years", 11: "3 169 years", 12: "31 688 years"}

def seg(d, y, parts, font, a=1.0):
    """parts: [(text, colour)] centred on one line with a soft shadow."""
    tw = sum(d.textlength(s, font=font) for s, _ in parts); x = (W - tw) / 2
    for s, c in parts:
        d.text((x + 3, y + 3), s, font=font, fill=(0, 0, 0, int(200 * a)))
        d.text((x, y), s, font=font, fill=(*c, int(255 * a))); x += d.textlength(s, font=font)

def fade(t, a, b, r=0.18):
    if t < a or t > b: return 0.0
    return min(1.0, (t - a) / r, (b - t) / r) if t > 0.05 else 1.0

def heart(d, cx, cy, s, col):
    pts = [(cx + s * 16 * math.sin(u) ** 3 / 16, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16)
           for u in np.linspace(0, 2 * math.pi, 80)]
    d.polygon(pts, fill=col)

def overlay(t):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    if t < 2.75:                                   # hook, visible from frame 0
        a = fade(t, 0, 2.75)
        seg(d, 300, [("12 gears.", WHITE)], BIG, a); seg(d, 395, [("When does the ", WHITE), ("last", GOLD), (" one turn?", WHITE)], MID, a)
    elif t < 7.3:
        a = fade(t, 2.75, 7.3)
        seg(d, 310, [("10 teeth", GOLD), (" drive ", WHITE), ("100 teeth", CYAN)], MID, a); seg(d, 385, [("= 10× slower, every step", WHITE)], SMALL, a)
    elif t < 9.7:
        seg(d, 320, [("gear 5: ", WHITE), ("looks frozen", CYAN)], MID, fade(t, 7.3, 9.7))
    elif t < 11.35:
        seg(d, 310, [("gear 12", GOLD), ("?", WHITE)], BIG, fade(t, 9.7, 11.35))
    elif t < 18.5:
        a = fade(t, 11.35, 18.5)
        seg(d, 290, [("1 turn =", WHITE)], MID, a); seg(d, 365, [("31 688 years", GOLD)], BIG, a)
        if t > 15.1: seg(d, 470, [("1 year → just 0.011°", CYAN)], SMALL, fade(t, 15.1, 18.5))
    else:                                          # outro card inside the safe zone
        a = fade(t, 18.5, DUR + 1); pulse = 1 + 0.08 * math.sin((t - 18.5) * 6)
        d.rounded_rectangle((170, 300, 910, 520), 36, fill=(10, 10, 12, int(200 * a)), outline=(*GOLD, int(220 * a)), width=3)
        seg(d, 330, [("Thank you!", WHITE)], MID, a); heart(d, 760, 360, 30 * pulse, (255, 70, 90, int(255 * a)))
        seg(d, 420, [("Like + ", WHITE), ("Subscribe", GOLD)], MID, a)
    if t < 18.5:                                   # live counter for the gear in focus
        k = int(round(axle_at(t))); k = min(12, max(0, k))
        name = "motor gear" if k == 0 else f"gear {k}"
        d.rounded_rectangle((110, 1312, 970, 1490), 28, fill=(0, 0, 0, 150))
        seg(d, 1330, [(name + " · 1 turn = ", WHITE), (TURN[k], GOLD if k >= 8 else CYAN)], SMALL)
        seg(d, 1395, [("ideal gears · 10 : 1 per step · 12 steps = 10¹² : 1", GREY)], TINY)
    seg(d, 1445, [("@campusatlaseurope", GREY)], TINY, 0.8)
    return o

def frame(i):
    t = i / FPS
    if i <= LAST:
        im = Image.open(f"{FR}/f_{i:04d}.jpg").resize((W, H), Image.LANCZOS)
    else:                                          # outro: slow 2D push-in on the last rendered frame
        z = 1 + 0.05 * (i - LAST) / max(1, NF - LAST)
        src = Image.open(f"{FR}/f_{LAST:04d}.jpg").resize((int(W * z), int(H * z)), Image.LANCZOS)
        l, u = (src.width - W) // 2, (src.height - H) // 2; im = src.crop((l, u, l + W, u + H))
    im = im.convert("RGBA"); im.alpha_composite(overlay(t)); return im.convert("RGB")

# ---- audio: event-synced SFX (tooth engagements computed from the kinematics) + voice, no music
ev = []
for n in range(int(DUR * 10)):                    # motor pinion: 10 teeth x 1 rev/s -> a tick every 0.1 s
    t = n / 10; g = 0.55 / (1 + 1.2 * axle_at(t)); ev.append((t, "gear_tick", {"size": 0.3}, g))
for n in range(int(DUR) + 1):                     # pinion 1: 1 tooth per second
    t = n * 1.0; g = 0.6 / (1 + 0.8 * abs(axle_at(t) - 1)); ev.append((t, "gear_tick", {"size": 0.9}, g))
ev += [(9.75, "whoosh", {"dur": 1.5}, 0.35), (11.35, "metal_hit", {"size": 1.4, "hardness": 0.5}, 0.5)]
sw = sfx.track(DUR, ev, "/tmp/claude-0/gt/sfx.wav")
from scipy.io import wavfile
_, s = wavfile.read(sw); s = s.astype(np.float32) / 32768
s = np.interp(np.arange(len(voice)) / SR, np.arange(len(s)) / sfx.SR, s)
mix = voice * 0.9 + s * 0.13
mix = np.clip(mix / np.abs(mix).max() * 0.9, -1, 1)
raw = "/tmp/claude-0/gt/mix_raw.wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "/tmp/claude-0/gt/mix.wav"], check=True)

p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", "/tmp/claude-0/gt/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(NF):
    im = frame(i); p.stdin.write(im.tobytes())
    if i in (0, 60, 200, 300, 420, NF - 10): im.save(f"/tmp/claude-0/gt/still_{i:03d}.jpg", quality=85)
p.stdin.close(); p.wait(); print("done", OUT, NF, DUR)
