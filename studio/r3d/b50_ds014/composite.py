"""Composite the focal-plane shutter Reel (CAE-B50-DS014): 540x960 Cycles frames -> 1080x1920 (Lanczos UPSCALE), native 60 fps,
overlays (formulas one at a time, labels, live row-timing chart, karaoke captions), audio = Edge voice + motion-synced procedural SFX
(shutter click, curtain launch/stop ticks, re-cock ratchet, soft fan air), NO music, loudnorm -14 LUFS.  python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/sh"); W_, H_ = 1080, 1920
C1, C2, LI, WH, GR, INK = (150, 182, 204), (186, 178, 214), (176, 204, 132), (246, 247, 248), (190, 196, 200), (18, 21, 25)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CTA = VOICE[-1]; CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json")) if os.path.exists(f"{D}/labels.json") else None
B = shot_bounds
def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q if a > 0 else 1.0, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, cx=480):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def panel(d, box, a, out=None):
    if a > 0: d.rounded_rectangle(box, 28, fill=INK + (int(215 * a),), outline=(out + (int(200 * a),)) if out else None, width=3)
def P(i, key): return LB[str(min(NF - 1, i))][key] if LB else None
def tag(d, i, key, txt, col, dx, dy, a):
    p = P(i, key)
    if not p or p[2] <= 0 or a <= 0: return
    x, y, _ = p; x = max(40, min(1040, x)); f = fB(34); tw = d.textlength(txt, font=f); bx = max(70, min(900 - tw, x + dx - tw / 2)); by = max(330, min(1300, y + dy)); al = int(240 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (48 if by < y else -6)), fill=INK + (al,), width=4); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (al,), outline=INK + (al,), width=3)
    d.rounded_rectangle((bx - 16, by - 6, bx + tw + 16, by + 48), 14, fill=INK + (int(215 * a),), outline=col + (al,), width=2); d.text((bx, by), txt, font=f, fill=WH + (al,))
def line(d, y, parts, f, a):
    if a <= 0.004: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); d.rounded_rectangle([480 - tw / 2 - 22, y - 8, 480 + tw / 2 + 22, y + f.size + 18], radius=20, fill=INK + (int(205 * a),)); ctext(d, y, parts, f, a)
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def chart(d, box, t, a):
    """row timing at 1/1000 s (model): each sensor row (24 bands, top to bottom) is open from tF to tF + 1 ms; cursor = real time since the firing."""
    if a <= 0.004: return
    ts, ex, sl = FIRES[2]; now = (t - ts) / sl * 1000.0                      # real ms
    x0, y0, x1, y1 = box; panel(d, box, a, LI); al = int(255 * a); f = fB(28)
    gx0, gx1, gy0, gy1 = x0 + 120, x1 - 80, y0 + 100, y1 - 100; sx = (gx1 - gx0) / 5.2
    d.text((x0 + 28, y0 + 14), "light on each sensor row (1/1000 s)", font=fB(32), fill=WH + (al,))
    for k in range(6):
        xx = gx0 + k * sx; d.line((xx, gy0, xx, gy1), fill=GR + (int(70 * a),), width=2); d.text((xx - 10, gy1 + 8), f"{k}", font=f, fill=GR + (al,))
    d.text((gx1 + 24, gy1 + 8), "ms", font=f, fill=GR + (al,)); d.text((x0 + 22, gy0 - 6), "top row", font=fB(24), fill=GR + (al,)); d.text((x0 + 22, gy1 - 26), "bottom", font=fB(24), fill=GR + (al,))
    rh = (gy1 - gy0) / 24
    for r in range(24):
        z = 11.5 - r; tF = (E_TOP - z) / V_MM_PER_MS; tR = tF + ex
        if now <= tF: continue
        xa, xb = gx0 + tF * sx, gx0 + min(now, tR) * sx; yy = gy0 + r * rh
        d.rectangle((xa, yy + 1, max(xa + 2, xb), yy + rh - 1), fill=LI + (al,))
    if 0 <= now <= 5.3: xc = gx0 + now * sx; d.line((xc, gy0 - 8, xc, gy1 + 4), fill=WH + (al,), width=3)
    a2 = fade(t, 28.45, B[6]) * a                                            # "1 ms per row" bracket on the top row
    if a2 > 0:
        yy = gy0 - 2; xa, xb = gx0 + (E_TOP - 11.5) / 6 * sx, gx0 + ((E_TOP - 11.5) / 6 + 1) * sx
        d.line((xa, yy - 10, xb, yy - 10), fill=WH + (int(255 * a2),), width=3); d.text((xb + 10, yy - 30), "1 ms each", font=f, fill=WH + (int(255 * a2),))
    a3 = fade(t, 30.0, B[6]) * a
    if a3 > 0:
        yy = gy1 + 66; xa, xb = gx0, gx0 + 5.0 * sx; c = LI + (int(255 * a3),)
        d.line((xa, yy, xb, yy), fill=c, width=4); d.line((xa, yy - 10, xa, yy + 10), fill=c, width=4); d.line((xb, yy - 10, xb, yy + 10), fill=c, width=4)
        tx = "whole frame: 4 ms + 1 ms = 5 ms"; tw = d.textlength(tx, font=fB(30)); d.rounded_rectangle(((xa + xb) / 2 - tw / 2 - 12, yy - 20, (xa + xb) / 2 + tw / 2 + 12, yy + 22), 12, fill=INK + (int(240 * a3),))
        d.text(((xa + xb) / 2 - tw / 2, yy - 18), tx, font=fB(30), fill=WH + (int(255 * a3),))
NOTES = [(0.0, B[1], "illustrative 3D model · fan drawn slowed ×40 (story: 20 turns/s)"),
         (B[1], B[2], "generic camera model · exploded view"),
         (B[2], B[4], "model, not measurement · slowed ×500 · uniform travel simplified"),
         (B[4], B[6], "model · slowed ×1000 · real shutters: about 3–4 ms per crossing"),
         (B[6], CTA, "photo simulated from the 3D fan: each row timed by this model")]
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); i = int(round(t * FPS))
    lab = next((l for a, b, l in SHOTS if a <= t < b), None)
    if lab and t < CTA:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (200,)); d.text((78, 259), lab, font=f, fill=C1)
    ef, er, k = edges(t)
    if t < B[1]:                                                                   # hook
        a = 1.0 if t < 0.02 else fade(t, 0, B[1]); panel(d, (60, 316, 900, 540), a)
        ctext(d, 330, [("ONE PHOTO.", WH)], fB(80), a); ctext(d, 430, [("WHEN?", LI)], fB(86), fade(t, 0.9, B[1]))
        tag(d, i, "lcd", "the photo it just took", C1, 60, 330, fade(t, 1.6, B[1]))
    elif t < B[2]:
        a = fade(t, B[1] + 0.1, B[2]); panel(d, (60, 316, 900, 440), a); ctext(d, 334, [("FOCAL-PLANE SHUTTER", WH)], fB(56), a)
        tag(d, i, "lens", "lens", WH, 140, 160, fade(t, 5.0, B[2]))
        tag(d, i, "shutter", "2 curtains", C1, -60, -220, fade(t, 6.85, B[2]))
        tag(d, i, "sensor", "sensor 36 × 24 mm", LI, 120, -200, fade(t, 7.9, B[2]))
    elif t < B[3]:
        a = fade(t, B[2] + 0.1, B[3]); panel(d, (60, 316, 900, 520), a)
        ctext(d, 330, [("SLOW: 1/125 s = 8 ms", WH)], fB(58), a)
        ctext(d, 420, [("frame fully open for 8 − 4 = 4 ms", LI)], fB(40), fade(t, 12.3, 14.25))
        ctext(d, 420, [("1st curtain uncovers the frame", C1)], fB(40), fade(t, 10.2, 12.25))
        ctext(d, 420, [("then the 2nd curtain closes", C2)], fB(40), fade(t, 14.25, 15.85))
        if t >= 15.9: ctext(d, 420, [("t = 24 mm ÷ 6 m/s = ", WH), ("4 ms", LI)], fB(44), fade(t, 15.9, B[3]))
        tag(d, i, "front", "1st curtain", C1, 220, 330, fade(t, 10.25, 12.3))
        tag(d, i, "rear", "2nd curtain", C2, 220, -300, fade(t, 14.2, 16.25))
    elif t < B[4]:
        a = fade(t, B[3] + 0.05, B[4]); panel(d, (60, 316, 900, 520), a)
        ctext(d, 330, [("t = 24 mm ÷ 6 m/s", WH)], fB(58), a); ctext(d, 420, [("= 4 ms per crossing", LI)], fB(48), a)
        tag(d, i, "lever", "levers keep every blade level", C1, 180, 360, fade(t, 16.8, B[4]))
        line(d, 552, [("RE-COCKING", GR)], fB(40), fade(t, 16.7, 18.2))
    elif t < B[5]:
        a = fade(t, B[4] + 0.1, B[5]); panel(d, (60, 316, 900, 520), a, LI)
        ctext(d, 330, [("FAST: 1/1000 s = 1 ms", WH)], fB(58), a)
        ctext(d, 420, [("2nd curtain starts 1 ms later", C2)], fB(40), fade(t, 22.0, 24.3))
        ctext(d, 420, [("w = v·t = 6 m/s × 1 ms = ", WH), ("6 mm", LI)], fB(44), fade(t, 24.3, B[5]))
        tag(d, i, "slit", "MOVING SLIT", LI, 120, 300, fade(t, 23.0, 25.7))
        tag(d, i, "front", "1st curtain", C1, 200, 340, fade(t, 21.6, 23.0))
    elif t < B[6]:
        chart(d, (60, 316, 900, 900), t, fade(t, B[5] + 0.1, B[6]))
        tag(d, i, "slit", "slit: 6 mm", LI, 140, 220, fade(t, 28.2, 31.5) if er < 11.0 and ef > -11.0 else 0.0)
    elif t < CTA:
        a = fade(t, B[6] + 0.1, CTA); panel(d, (60, 316, 900, 540), a)
        ctext(d, 330, [("Δθ = 360° × 20 /s × 0.005 s", WH)], fB(50), fade(t, 35.0, CTA)); ctext(d, 420, [("= 36° during one photo", LI)], fB(52), fade(t, 35.6, CTA))
        ctext(d, 360, [("fan: 20 turns per second", GR)], fB(48), fade(t, B[6] + 0.1, 35.0))
        tag(d, i, "lcd", "each row saw a different moment", C1, 0, 420, fade(t, 37.3, CTA))
    if t >= CTA:
        a = fade(t, CTA, DUR - .05, 0.3); pulse = 1 + 0.08 * math.sin((t - CTA) * 6)
        d.rounded_rectangle((90, 300, 900, 790), 40, fill=INK + (int(225 * a),), outline=LI + (int(220 * a),), width=3)
        ctext(d, 320, [("Would a faster", WH)], fB(58), a, 495); ctext(d, 392, [("shutter speed", WH)], fB(58), fade(t, CTA + 0.2, DUR - .05, 0.3), 495)
        ctext(d, 464, [("straighten them?", LI)], fB(58), fade(t, CTA + 0.4, DUR - .05, 0.3), 495)
        ctext(d, 552, [("Thank you!", WH)], fB(62), fade(t, CTA + 2.3, DUR - .05, 0.3), 470); ah = fade(t, CTA + 2.3, DUR - .05, 0.3)
        if ah > 0.01: heart(d, 755, 590, 28 * pulse, (196, 92, 120, int(255 * ah)))
        ctext(d, 636, [("Like + ", WH), ("Follow", LI)], fB(58), fade(t, CTA + 3.1, DUR - .05, 0.3), 495); ctext(d, 730, [("CAMPUS ATLAS EUROPE", GR)], fB(30), a, 495)
    note = next((n for a_, b_, n in NOTES if a_ <= t < b_), None)
    if note and t < CTA: tw = d.textlength(note, font=fI(24)); d.rounded_rectangle([480 - tw / 2 - 18, 1490, 480 + tw / 2 + 18, 1528], radius=18, fill=INK + (175,)); ctext(d, 1494, [(note, GR)], fI(24), 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; y = 1392
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=INK + (215,))
            for w in ch: d.text((x, y), w["text"], font=f, fill=LI if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.jpg").resize((W_, H_), Image.LANCZOS).convert("RGBA"); im.alpha_composite(overlay(i / FPS)); return im.convert("RGB")
def fan_air(dur):
    """soft fan air: band-passed noise + faint 60 Hz blade-pass (3 blades x 20 rev/s), only while the fan is on screen"""
    sr = sfx.SR; n = int(sr * dur); t = np.arange(n) / sr; rng = np.random.default_rng(3)
    x = rng.normal(0, 1, n); F = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / sr); F[(fr < 80) | (fr > 1600)] = 0; F /= np.maximum(1, fr / 300); air = np.fft.irfft(F, n); air /= np.max(np.abs(air))
    air += 0.25 * np.sin(2 * np.pi * 60 * t) + 0.10 * np.sin(2 * np.pi * 120 * t)
    on = np.array([1.0 if (x_ < B[1] or x_ >= B[6]) else 0.0 for x_ in t[::480]]); on = np.convolve(on, np.ones(30) / 30, "same"); on = np.repeat(on, 480)[:n]
    return air * on / np.max(np.abs(air))
def audio():
    ev = [(c - 0.10, "whoosh", {"dur": 0.35}, 0.04) for c in CUTS]
    ev += [(0.50, "metal_hit", {"size": 0.12, "hardness": 1.4}, 0.30), (0.505, "gear_tick", {"size": 0.2}, 0.30), (0.62, "gear_tick", {"size": 0.15}, 0.18)]   # one real-time shutter click
    ev += [(4.6, "whoosh", {"dur": 1.2}, 0.05), (5.6, "whoosh", {"dur": 1.4}, 0.05), (7.0, "whoosh", {"dur": 1.0}, 0.04)]
    for ts, ex, sl in FIRES:                                                  # slowed-down curtain launch + brake for both curtains
        trav = 25.1 / V_MM_PER_MS / 1000 * sl
        for st in (ts, ts + ex / 1000 * sl): ev += [(st, "gear_tick", {"size": 0.35}, 0.16), (st + trav, "metal_hit", {"size": 0.25, "hardness": 0.8}, 0.14)]
    for c0, c1 in COCKS:
        n = int((c1 - c0) / 0.11)
        ev += [(c0 + j * (c1 - c0) / n, "gear_tick", {"size": 0.25}, 0.07) for j in range(n)]
    sfx.track(DUR, ev, f"{D}/sfx_ev.wav")
    from scipy.io import wavfile
    sr, base = wavfile.read(f"{D}/sfx_ev.wav"); buf = base.astype(np.float64) / 32767 * 0.40
    buf += fan_air(DUR) * 0.10 * np.repeat([1.0 if x < CTA + 1 else max(0.0, 1 - (x - CTA - 1) / 2.0) for x in np.arange(len(buf) // 480 + 1) / 100.0], 480)[:len(buf)]
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8; wavfile.write(f"{D}/sfx.wav", sr, (buf * 32767).astype(np.int16))
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-13.6:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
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
            if not os.path.exists(p): p = sorted(__import__("glob").glob(f"{D}/st*/s_{float(s):05.2f}.jpg"))[0]
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=88)
