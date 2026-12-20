"""Composite the gyroscope Short: 540x960 Cycles frames -> 1080x1920 60 fps, overlays (view labels, question, formulas one at a time
synced to the narration, live lap counter from the simulation, karaoke captions, model-limits line, end card), audio
(Edge voice + thank-you line + event-synced natural SFX, NO music, loudnorm -14 LUFS).
python3 composite.py audio | still t1,t2,... | video"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
import glowkit as gk
import sfx
from scipy.io import wavfile

D = "/home/claude/gy"
W, H, FPS = 1080, 1920, 60
NF = 2016; DUR = NF / FPS
CTA_T = 28.0
SIM = np.load(f"{D}/gyro_sim.npz")
REL, SLOW_END, SLOW = 2.0, 3.4, 4.0
def sim_t(t):
    if t < REL: return 0.0
    if t < SLOW_END: return (t - REL) / SLOW
    return (SLOW_END - REL) / SLOW + (t - SLOW_END)
def phi(t): return float(np.interp(sim_t(t), SIM["t"], SIM["phi"]))
def dip(t): return math.degrees(float(np.interp(sim_t(t), SIM["t"], SIM["theta"])) - math.pi / 2)

GOLD, ROSE, WH, GR, AMB = (0, 245, 160), (190, 130, 255), (242, 244, 248), (150, 154, 162), (0, 229, 255)   # emerald, light violet, white, grey, cyan
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)

# ---- words (voice lead 0.2 s, CTA at 28.0 s)
wv = json.load(open(f"{D}/w.json"))["words"]; wc = json.load(open(f"{D}/cta/w.json"))["words"]
WORDS = [dict(w, start=w["start"] + 0.2, end=w["end"] + 0.2) for w in wv] + [dict(w, start=w["start"] + CTA_T, end=w["end"] + CTA_T) for w in wc]
def at(tok, n=1):
    k = 0
    for w in WORDS:
        if w["text"].lower().strip(".,!?:") == tok.lower():
            k += 1
            if k == n: return w["start"]
    raise KeyError(tok)
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)

LABELS = [(0, 2.0, "MACRO VIEW"), (2.0, 3.4, "MACRO VIEW · SLOW MOTION ×4"), (3.4, 9.0, "360° ORBIT · REAL TIME"), (9.0, 12.8, "VECTOR VIEW · REAL TIME"),
          (12.8, 16.5, "CUTAWAY VIEW · HUB BEARINGS"), (16.5, 21.0, "SIDE VIEW · REAL TIME"), (21.0, 25.0, "EXPLODED VIEW"), (25.0, 27.8, "LOW MACRO VIEW")]
# formulas: (t_on, t_off, pieces, note)
tT, tS, tD, tO, tM, tSl = at("torque"), at("spin", 3), at("divide"), at("one", 2), at("mass"), at("spin", 4)
F = [(tT, 16.4, [(r"$\tau = m\,g\,r = $", WH), (r"$0.484\ \mathrm{N\,m}$", ROSE)], "m = 0.617 kg (steel disc R = 5 cm, 1 cm) · g = 9.81 · r = 8 cm"),
     (tS, 16.4, [(r"$L = \frac{1}{2}mR^2\omega = $", WH), (r"$0.242\ \mathrm{kg\,m^2/s}$", GOLD)], "3000 rpm → ω = 314.2 rad/s"),
     (tD, 20.9, [(r"$\Omega = \tau / L = $", WH), (r"$2.00\ \mathrm{rad/s}$", GOLD)], "fast-spin precession (Ω much smaller than ω)"),
     (tO, 20.9, [(r"$T = 2\pi/\Omega = $", WH), (r"$3.14\ \mathrm{s}$", GOLD)], "simulation: 1.996 rad/s average"),
     (tM, 24.9, [(r"$T = \frac{2\pi\cdot\frac{1}{2}mR^2\omega}{m\,g\,r} = \frac{\pi R^2\omega}{g\,r}$", WH)], "m cancels: any mass, same lap time"),
     (tSl, 27.8, [(r"$\Omega = \frac{g\,r}{\frac{1}{2}R^2\omega} \propto \frac{1}{\omega}$", GOLD)], "half the spin → twice as fast around")]

@functools.lru_cache(maxsize=None)
def formula_img(i):
    t0, t1, pieces, note = F[i]
    im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); gk.tex_row(im, pieces, 58, size=46)
    if note:
        d = ImageDraw.Draw(im); f = fI(26); tw = d.textlength(note, font=f); d.text(((W - tw) / 2, 112), note, font=f, fill=GR)
    return im

def ctext(d, y, parts, f, a=1.0, stroke=True):
    tw = sum(d.textlength(s, font=f) for s, _ in parts); x = (W - tw) / 2
    for s, c in parts:
        d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),), stroke_width=max(2, f.size // 18) if stroke else 0, stroke_fill=(0, 0, 0, int(230 * a)))
        x += d.textlength(s, font=f)

def fade(t, a, b, r=0.2): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / r if a > 0 else 1.0, (b - t) / r))

def heart(d, cx, cy, s, col):
    pts = [(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)]
    d.polygon(pts, fill=col)

def overlay(t):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    end = t >= CTA_T
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab and not end:
        f = fB(26); tw = d.textlength(lab, font=f)
        d.rounded_rectangle([60, 256, 60 + tw + 36, 302], radius=23, outline=AMB + (210,), width=2, fill=(0, 0, 0, 130)); d.text((78, 265), lab, font=f, fill=AMB)
    if t < 3.5:                                                     # hook: question from frame 0
        ctext(d, 330, [("HELD AT ONE END ONLY", WH)], fB(58))
        ctext(d, 405, [("FALL", ROSE), (" or ", WH), ("CIRCLE?", AMB)], fB(96))
    elif t < 5.2:
        ctext(d, 340, [("IT CIRCLES!", GOLD)], fB(104), fade(t, 3.5, 5.2))
    elif t < 7.0:
        ctext(d, 340, [("first it dips only ", WH), (f"{dip(t):.1f}°", GOLD)], fB(54), fade(t, 5.2, 7.0))
    elif 11.9 <= t < 16.4:
        ctext(d, 335, [("PRECESSION", GOLD)], fB(86), fade(t, 11.9, 16.4))
    elif 16.6 <= t < 20.9:                                          # live lap counter from the simulation
        laps = phi(t) / (2 * math.pi); a = fade(t, 16.6, 20.9)
        ctext(d, 330, [("lap ", WH), (f"{laps:5.2f}", GOLD)], fB(76), a)
        ctext(d, 425, [(f"t = {sim_t(t):5.2f} s after release", GR)], fI(34), a)
    elif 21.2 <= t < 24.9:
        ctext(d, 335, [("heavier wheel = ", WH), ("same speed", GOLD)], fB(62), fade(t, 21.2, 24.9))
    elif 25.1 <= t < 27.8:
        ctext(d, 335, [("slower spin → ", WH), ("faster circle", GOLD)], fB(62), fade(t, 25.1, 27.8))
    if 2.0 <= t < 3.4: ctext(d, 520, [("slow motion ×4", GR)], fI(32))
    if 9.2 <= t < tT:                                               # vector legend before the formulas
        a = fade(t, 9.2, tT)
        for j, (s, c) in enumerate((("L  spin (angular momentum)", GOLD), ("τ  gravity's twist (torque)", ROSE), ("W  weight", WH))):
            ctext(d, 1090 + 62 * j, [(s, c)], fB(42), a)
    vis = [i for i, f in enumerate(F) if f[0] <= t < f[1]][-2:]
    if vis and not end:
        top = 1035
        d.rounded_rectangle([60, top - 10, W - 60, top + 150 * len(vis) + 2], radius=28, fill=(0, 0, 0, 165), outline=AMB + (60,), width=2)
        for j, i in enumerate(vis):
            fi = formula_img(i); k = min(1.0, (t - F[i][0]) / 0.25)
            if k < 1: a = np.array(fi); a[..., 3] = (a[..., 3] * k).astype(np.uint8); fi = Image.fromarray(a)
            o.alpha_composite(fi, (0, top + 150 * j))
    if 3.4 <= t < 27.8:
        ctext(d, 1452, [("exact heavy-top equations · spin drawn 40× slower · axle mass, spin decay ignored", GR)], fI(22), 0.95, stroke=False)
    if end:
        a = min(1.0, (t - CTA_T) / 0.4); pulse = 1 + 0.08 * math.sin((t - CTA_T) * 6)
        d.rounded_rectangle((150, 300, 930, 600), 40, fill=(8, 8, 10, int(210 * a)), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 330, [("Thank you!", WH)], fB(80), a); heart(d, 845, 372, 34 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 440, [("Like + ", WH), ("Subscribe", GOLD)], fB(70), a)
        ctext(d, 530, [("CAMPUS ATLAS EUROPE", AMB)], fB(34), a)
    for ch in CHUNKS:                                              # karaoke captions
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            if tw > 940: f = fB(int(54 * 940 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 1362
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + f.size + 20], radius=24, fill=(6, 6, 8, 200))
            for w in ch:
                d.text((x, y), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.1 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    f = fI(24); s = "@campusatlaseurope"; d.text(((W - d.textlength(s, font=f)) / 2, 1488), s, font=f, fill=(110, 114, 122))
    return o

def frame(i):
    t = i / FPS
    im = Image.open(f"{D}/fr/f_{i:04d}.jpg").resize((W, H), Image.LANCZOS).convert("RGBA")
    if t >= CTA_T:                                                 # soften the background under the end card
        k = min(1.0, (t - CTA_T) / 0.5); im = Image.blend(im, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 0.35 * k)
    im.alpha_composite(overlay(t)); return im.convert("RGB")

def hum(dur):
    """Spinning wheel at 3000 rpm: 50 Hz rotation + bearing whine (9 balls) + air hiss; steady, very quiet."""
    tt = np.arange(int(sfx.SR * dur)) / sfx.SR
    s = sum(a * np.sin(2 * np.pi * f * tt + p) for f, a, p in ((100, .5, 0), (150, .35, 1), (200, .25, 2), (178, .3, .5), (356, .18, 1.3), (1250, .05, 0)))
    s = s * (1 + 0.15 * np.sin(2 * np.pi * 50 * tt)) + sfx._noise(dur, lo=800, hi=5000) * 0.25
    return s / np.abs(s).max()

def audio():
    ev = [(REL, "metal_hit", {"size": 0.2, "hardness": 0.8}, 0.35), (REL, "whoosh", {"dur": 1.0}, 0.3), (REL + 0.05, "gear_tick", {"size": 0.3}, 0.3),
          (3.4, "whoosh", {"dur": 0.8}, 0.2), (9.0, "whoosh", {"dur": 0.8}, 0.2), (12.8, "whoosh", {"dur": 0.6}, 0.2), (12.9, "metal_hit", {"size": 0.15}, 0.25),
          (16.5, "whoosh", {"dur": 0.8}, 0.2), (21.3, "whoosh", {"dur": 0.9}, 0.3), (22.2, "metal_hit", {"size": 0.2}, 0.25),
          (24.8, "metal_hit", {"size": 0.25, "hardness": 1.2}, 0.35), (24.82, "gear_tick", {"size": 0.2}, 0.3), (25.0, "whoosh", {"dur": 0.7}, 0.2), (27.8, "whoosh", {"dur": 1.2}, 0.25)]
    sw = sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    _, s = wavfile.read(sw); s = s.astype(np.float32) / 32768
    hm = hum(DUR) * 0.12; hm[: int(0.15 * sfx.SR)] *= np.linspace(0, 1, int(0.15 * sfx.SR))
    mix = s * 0.8 + hm
    wavfile.write(f"{D}/sfx.wav", sfx.SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/voice.mp3", "-i", f"{D}/cta/voice.mp3", "-i", f"{D}/sfx.wav", "-filter_complex",
                    f"[0:a]adelay=200|200,aresample=48000[v0];[1:a]adelay={int(CTA_T*1000)}|{int(CTA_T*1000)},aresample=48000[c];"
                    f"[v0][c]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={DUR}[v];[2:a]aresample=48000,volume=0.30[s];"
                    f"[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True)
    print("mix.wav")

def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{D}/mix.wav",
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "60",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    elif c == "still":
        os.makedirs(f"{D}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            i = min(NF - 1, int(float(s) * FPS))
            if os.path.exists(f"{D}/fr/f_{i:04d}.jpg"): frame(i).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
            else:
                bg = Image.new("RGBA", (W, H), (20, 20, 24, 255)); bg.alpha_composite(overlay(float(s))); bg.convert("RGB").save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
