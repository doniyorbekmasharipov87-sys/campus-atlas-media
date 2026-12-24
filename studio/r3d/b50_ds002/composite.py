"""Composite the zipper Short (CAE-B50-DS002): 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps, overlays,
audio = voice segments + motion-synced SFX (one soft click per tooth that locks/unlocks at the throat), NO music, loudnorm -14 LUFS.
python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/zp"); W_, H_ = 1080, 1920
BL, MI, WH, GR, INK = (122, 178, 230), (120, 226, 190), (246, 247, 248), (190, 194, 200), (14, 18, 22)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json"))
def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, cx=540):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(215 * a),), outline=(out + (int(200 * a),)) if out else None, width=3)
def tag(d, i, key, txt, col, dx, dy, a):
    x, y, z = LB[str(min(NF - 1, i))][key]
    if z <= 0: return
    x = max(40, min(1040, x)); f = fB(34); tw = d.textlength(txt, font=f); bx = max(76, min(1004 - tw, x + dx - tw / 2)); by = max(330, min(1226, y + dy)); al = int(240 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (48 if by < y else -6)), fill=INK + (al,), width=4); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=INK + (int(215 * a),), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (200,)); d.text((78, 259), lab, font=f, fill=MI)
    f = fI(24); s = "@campusatlaseurope"
    if t < CTA: tw = d.textlength(s, font=f); d.rounded_rectangle([W_ - 78 - tw, 252, W_ - 46, 294], radius=20, fill=INK + (150,)); d.text((W_ - 62 - tw, 259), s, font=f, fill=GR)
    if t < 2.4:                                                       # hook
        a = 1.0 if t < 0.02 else fade(t, 0, 2.4)
        panel(d, (60, 316, 1020, 560), a); ctext(d, 330, [("WHY DOES IT", WH)], fB(84), a); ctext(d, 436, [("LOCK?", MI)], fB(100), a)
    elif t < 7.3:
        a = fade(t, 2.6, 7.3); panel(d, (60, 316, 1020, 430), a); ctext(d, 330, [("one tooth · ", WH), ("bump", BL), (" + ", WH), ("hollow", MI)], fB(60), a)
        a = fade(t, 3.6, 7.3)
        if a > 0: tag(d, i, "exbump", "bump", BL, 170, 160, a)
        a = fade(t, 5.2, 7.3)
        if a > 0: tag(d, i, "exhol", "hollow", MI, -170, 200, a)
    elif t < 12.3:
        a = fade(t, 7.6, 12.3); panel(d, (60, 316, 1020, 520), a); ctext(d, 330, [("Y-SHAPED CHANNEL", WH)], fB(70), a)
        ctext(d, 424, [("two rows in  →  one chain out", GR)], fB(44), fade(t, 8.6, 12.3))
        a = fade(t, 9.0, 12.3)
        if a > 0: tag(d, i, "chan", "rows meet at an angle", MI, -40, 170, a)
    elif t < 18.0:
        a = fade(t, 12.4, 18.0); panel(d, (60, 316, 1020, 610), a, MI)
        ctext(d, 330, [("Δg = p·h / R", WH)], fB(80), a)
        ctext(d, 432, [("5 mm × 4 mm / 16 mm = ", GR), ("1.25 mm", MI)], fB(46), fade(t, 14.2, 18.0))
        ctext(d, 506, [("bump sticks out 0.45 mm  →  ", GR), ("it fits", MI)], fB(40), fade(t, 15.6, 18.0))
        a = fade(t, 13.4, 18.0)
        if a > 0: tag(d, i, "tipL", "tips fan open", BL, -170, 210, a)
    elif t < 25.0:
        a = fade(t, 18.1, 25.0); panel(d, (60, 316, 1020, 610), a, BL)
        ctext(d, 330, [("one lock every ", WH), ("p/2", MI)], fB(66), a)
        ctext(d, 420, [("5 mm / 2 = ", GR), ("2.5 mm", MI)], fB(54), fade(t, 21.6, 25.0))
        ctext(d, 500, [("30 mm/s → ", GR), ("12 locks per second", MI)], fB(44), fade(t, 22.6, 25.0))
        a = fade(t, 20.9, 25.0)
        if a > 0: tag(d, i, "pairbump", "bump trapped in the hollow", MI, 40, 230, a)
    elif t < 29.4:
        a = fade(t, 25.2, 29.4); panel(d, (60, 316, 1020, 430), a); ctext(d, 330, [("CENTRE WEDGE", WH), (" splits the rows", GR)], fB(52), a)
        a = fade(t, 26.0, 29.4)
        if a > 0: tag(d, i, "wedge", "wedge tilts each tooth off", BL, 60, -220, a)
    elif t < CTA:
        a = fade(t, 29.6, CTA); panel(d, (60, 316, 1020, 520), a)
        ctext(d, 330, [("No glue. ", WH), ("No magnet.", WH)], fB(64), fade(t, 29.7, CTA)); ctext(d, 420, [("Just geometry.", MI)], fB(70), fade(t, 31.6, CTA))
    if 12.3 <= t < 33.4:                                               # live counter of locked elements
        n = locked(t); s = f"locked elements: {n}"; f = fB(34); tw = d.textlength(s, font=f); a = fade(t, 12.3, 33.4)
        d.rounded_rectangle([60, 1316, 60 + tw + 36, 1368], 22, fill=INK + (int(205 * a),)); d.text((78, 1322), s, font=f, fill=WH + (int(255 * a),))
    if t >= CTA:
        a = fade(t, CTA, DUR - .05, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((150, 300, 930, 560), 40, fill=INK + (int(225 * a),), outline=MI + (int(220 * a),), width=3)
        ctext(d, 318, [("Thank you!", WH)], fB(76), a); heart(d, 852, 366, 32 * pulse, (157, 78, 221, int(255 * a)))
        ctext(d, 412, [("Like + ", WH), ("Subscribe", MI)], fB(68), a); ctext(d, 502, [("CAMPUS ATLAS EUROPE", BL)], fB(32), a)
    note = ("simplified model of a metal zipper · 5 mm pitch per row · not to scale" if t < 12.3 or t >= 25.0 else
            "model: rigid teeth on a bending tape · slider wall radius R = 16 mm" if t < 18.0 else "exploded view: real relative motion of one tooth pair, enlarged ×1.6")
    if t < CTA: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([540 - tw / 2 - 18, 1502, 540 + tw / 2 + 18, 1540], radius=18, fill=INK + (175,)); ctext(d, 1506, [(note, GR)], fI(24), 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(56); tw = d.textlength(txt, font=f); x = (W_ - tw) / 2; y = 1404
            d.rounded_rectangle([x - 26, y - 10, x + tw + 26, y + 78], radius=24, fill=INK + (215,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=MI if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def audio():
    ev = [(c - 0.12, "whoosh", {"dur": 0.45}, 0.12) for c in CUTS]
    prev = locked(0.0)                                                # one soft click per element crossing the throat
    for n in range(1, int(DUR * 600)):
        t = n / 600; c = locked(t)
        if c != prev:
            g = 0.16 if 12.3 <= t < 18.0 else 0.09
            ev.append((t, "gear_tick", {"size": 0.9 if 12.3 <= t < 18.0 else 0.6}, g))
        prev = c
    ev += [(6.9, "metal_hit", {"size": 0.15, "hardness": 0.5}, 0.08), (30.5, "metal_hit", {"size": 0.15, "hardness": 0.5}, 0.10), (21.9, "gear_tick", {"size": 1.4}, 0.22)]
    beds = []
    for k in range(int(DUR / 0.25)):                                  # fabric/slider friction, louder with the real slider speed
        t0 = k * 0.25; v = abs(vel(t0 + 0.125))
        if v > 1.0: beds.append((t0, t0 + 0.3, "roll", {"speed": 0.6}, min(0.16, 0.004 * v)))
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds=beds)
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.34[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.jpg"
            if not os.path.exists(p): p = f"{D}/st/s_{float(s):05.2f}.jpg"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
