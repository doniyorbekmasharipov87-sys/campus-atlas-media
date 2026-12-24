"""Composite the freehub Reel: 540x960 Cycles RGBA frames over the beige studio (#EEE9DF) -> 1080x1920 (Lanczos UPSCALE), native 60 fps,
overlays (labels, formulas, karaoke captions inside the UI-safe area), audio = Edge voice + SFX from the simulated ratchet events, NO music,
loudnorm -14 LUFS / TP -1.5 dBTP.   python3 composite.py audio | still t,t | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/fh"); W_, H_ = 1080, 1920; BG = (238, 233, 223)
INK, GR, GRN, BLU, WHT = (30, 36, 42), (92, 98, 104), (58, 116, 92), (52, 98, 140), (255, 255, 255)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in json.load(open(f"{D}/v{i}/w.json"))["words"]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
LB = json.load(open(f"{D}/labels.json"))
_z = np.load(os.path.join(HERE, "motion_cache.npz")); GC, GE = float(_z["GC"]), float(_z["GE"])
_, PF, PS, EN, WHs, EV = simulate(GC, GE)
SNAPS = [t for t, k in EV if k == "snap"]; CATCH = [t for t, k in EV if k == "catch"]
XC = 8.7
PILLS = [(0, A_, "SLOW MOTION ×1/4 · 20 km/h"), (A_, XC, "EXPLODED VIEW · SLOW MOTION ×1/40"), (XC, D_, "CUTAWAY · SLOW MOTION ×1/40"),
         (D_, E_, "WHEEL HELD STILL · CASSETTE TURNED BY HAND"), (E_, F_, "SLOW MOTION ×1/4")]
def fade(t, a, b, q=0.18): return 0.0 if t < a or t > b else max(0.0, min(1.0, (t - a) / q, (b - t) / q))
def ctext(d, y, parts, f, a=1.0, cx=W_ * 0.425):
    if a <= 0.004: return
    x = cx - sum(d.textlength(s, font=f) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c[:3] + (int(255 * a),)); x += d.textlength(s, font=f)
def card(d, box, a, r=26, fill=WHT, alpha=225, outline=None):
    if a > 0: d.rounded_rectangle(box, r, fill=fill + (int(alpha * a),), outline=None if outline is None else outline + (int(230 * a),), width=3)
def bar(d, y, parts, ft, a, pad=26, h=None):
    if a <= 0: return
    tw = sum(d.textlength(x, font=ft) for x, _ in parts); hh = h or int(ft.size * 1.45); cx = W_ * 0.425
    d.rounded_rectangle((cx - tw / 2 - pad, y - 10, cx + tw / 2 + pad, y - 10 + hh), 24, fill=WHT + (int(225 * a),)); ctext(d, y, parts, ft, a)
def tag(d, f, key, txt, col, dx, dy, a):
    if a <= 0: return
    L_ = LB[str(min(NF - 1, f))]
    if key == "fhbody": c, cr = L_["c"], L_["cr"]; R = math.hypot(cr[0] - c[0], cr[1] - c[1]) * 11.2 / 19.0; x, y = c[0] + R * math.cos(math.radians(282)), c[1] - R * math.sin(math.radians(282))
    else: x, y = L_[key]
    x = max(30, min(900, x)); y = max(240, min(1500, y)); ft = fB(36); tw = d.textlength(txt, font=ft)
    bx = max(48, min(890 - tw, x + dx - tw / 2)); by = max(300, min(1270, y + dy)); al = int(240 * a)
    ex = min(max(x, bx), bx + tw); d.line((x, y, ex, by + (50 if dy < 0 else -8)), fill=col + (al,), width=4); d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=col + (al,), outline=WHT + (al,), width=2)
    d.rounded_rectangle((bx - 18, by - 8, bx + tw + 18, by + 52), 16, fill=WHT + (int(232 * a),), outline=col + (al,), width=3); d.text((bx, by), txt, font=ft, fill=INK + (al,))
def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
def arc_arrow(d, f, r_k, a0, a1, col, a, w=12):
    """Arc around the hub centre in screen space; angles in math degrees in the section plane (head at a1)."""
    if a <= 0: return
    c = LB[str(f)]["c"]; cr = LB[str(f)]["cr"]; R = math.hypot(cr[0] - c[0], cr[1] - c[1]) * r_k
    pts = [(c[0] + R * math.cos(math.radians(u)), c[1] - R * math.sin(math.radians(u))) for u in np.linspace(a0, a1, 40)]
    d.line(pts, fill=col + (int(235 * a),), width=w, joint="curve"); (x1, y1), (x0, y0) = pts[-1], pts[-3]; ang = math.atan2(y1 - y0, x1 - x0)
    hs = 2.6 * w; d.polygon([(x1 + hs * math.cos(ang), y1 + hs * math.sin(ang)), (x1 + hs * 0.8 * math.cos(ang + 2.2), y1 + hs * 0.8 * math.sin(ang + 2.2)), (x1 + hs * 0.8 * math.cos(ang - 2.2), y1 + hs * 0.8 * math.sin(ang - 2.2))], fill=col + (int(235 * a),))
def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); f = min(NF - 1, int(round(t * FPS))); i = int(round(t / 1200 * 1200 * 1200))
    k = min(len(PF) - 1, int(round(t * 1200)))
    lab = next((l for a, b, l in PILLS if a <= t < b), None)
    if lab: ft = fB(27); tw = d.textlength(lab, font=ft); d.rounded_rectangle([48, 236, 48 + tw + 36, 284], radius=24, fill=WHT + (205,), outline=BLU + (200,), width=2); d.text((66, 245), lab, font=ft, fill=INK)
    if t < A_:
        a = fade(t, 0, A_ - 0.05); a0 = 1.0 if t < 0.02 else a
        card(d, (48, 300, 880, 520), a0, alpha=215); ctext(d, 312, [("PEDALS STOP.", INK)], fB(88), a0); ctext(d, 418, [("Why does the wheel ", GR), ("keep spinning?", GRN)], fB(44), a0)
        tag(d, f, "pedal", "pedals stopped", BLU, -120, -170, fade(t, 1.4, A_ - 0.1))
    elif t < XC:
        tag(d, f, "cassette", "cassette slides off", BLU, 140, -230, fade(t, 5.6, 6.75)); tag(d, f, "ringx", "toothed ring · turns with the wheel", BLU, 40, -260, fade(t, 7.35, XC))
    elif t < B_:
        tag(d, f, "ring", "ring → turns with the WHEEL", BLU, 60, -330, fade(t, XC + 0.05, B_)); tag(d, f, "fhbody", "freehub → turns with the CASSETTE", GRN, 80, 170, fade(t, 9.1, B_))
    elif t < C_:
        bar(d, 312, [("COASTING: ", INK), ("wheel turns faster", BLU)], fB(44), fade(t, B_, C_))
        tag(d, f, "pawl", "pawl", GRN, -150, -200, fade(t, 11.6, 15.6)); tag(d, f, "spring", "spring pushes it out", GRN, -60, 210, fade(t, 13.3, 16.2))
        tag(d, f, "slope", "sloped tooth presses it down", BLU, -40, -240, fade(t, 16.3, 18.6))
        ns = [s for s in SNAPS if B_ <= s <= t]
        if t >= 18.6 and ns and t - ns[-1] < 0.22: ft = fB(64); x, y = LB[str(f)]["tip"]; d.text((min(820, x + 30), y + 30), "click!", font=ft, fill=GRN + (int(255 * (1 - (t - ns[-1]) / 0.22)),))
        if t >= 18.6: bar(d, 1252, [("clicks so far: ", GR), (f"{len(ns)}", GRN)], fB(44), fade(t, 18.6, C_))
    elif t < D_:
        e = t >= CATCH[0] + 0 if CATCH else False; tc = next(c for c in CATCH if C_ <= c < D_)
        bar(d, 312, ([("ENGAGED: ", INK), ("pawl drives the wheel", GRN)] if t >= tc else [("PEDALLING: ", INK), ("freehub speeds up", GRN)]), fB(44), fade(t, C_, D_))
        tag(d, f, "tip", "steep face", BLU, 120, -250, fade(t, 22.9, 25.0))
        if t >= tc: arc_arrow(d, f, 1.18, 130, 40, GRN, fade(t, tc + 0.05, D_))
        a = fade(t, 25.7, D_); bar(d, 1222, [("τ", GRN), (" = F · r", INK), ("   [N·m]", GR)], fB(64), a)
    elif t < E_:
        a = fade(t, 28.3, E_); bar(d, 312, [("N = ", INK), ("36 teeth", BLU), ("  (model)", GR)], fB(44), a)
        a = fade(t, 30.85, E_); bar(d, 402, [("θ", GRN), ("max", GRN), (" = 360° / N = ", INK), ("10°", GRN)], fB(52), a)
        if 28.0 <= t < 29.65: bar(d, 1252, [("turned back: ", GR), ("click, click", BLU)], fB(44), fade(t, 28.0, 29.65))
        if t >= 29.9:
            i0 = int(29.9 * 1200); turned = PF[k] - PF[i0]; ta = min((LB[str(f)]["tipang"] + 120 * j for j in range(-3, 4)), key=lambda u: abs(u - 90)); a0 = ta + turned; aa = fade(t, 29.9, E_)
            c = LB[str(f)]["c"]; cr = LB[str(f)]["cr"]; R = math.hypot(cr[0] - c[0], cr[1] - c[1])
            for u, col in ((a0, GR), (ta, GRN)): d.line([(c[0] + R * 0.86 * math.cos(math.radians(u)), c[1] - R * 0.86 * math.sin(math.radians(u))), (c[0] + R * 1.22 * math.cos(math.radians(u)), c[1] - R * 1.22 * math.sin(math.radians(u)))], fill=col + (int(235 * aa),), width=5)
            if turned > 0.6: arc_arrow(d, f, 1.15, a0, ta, GRN, aa, w=9)
            bar(d, 1252, [("cassette turned: ", GR), (f"{turned:.1f}°", GRN)], fB(44), aa)
    elif t < F_:
        a = fade(t, 33.55, F_); bar(d, 310, [("COAST", BLU), (" → click", GR)], fB(64), a)
        a = fade(t, 34.9, F_); bar(d, 422, [("PEDAL", GRN), (" → drive", GR)], fB(64), a)
    if t >= F_:
        a = fade(t, F_ + 0.1, DUR + 1, 0.35); pulse = 1 + 0.07 * math.sin((t - F_) * 6)
        card(d, (100, 300, 830, 590), a, r=40, alpha=235, outline=GRN); ctext(d, 318, [("Thank you!", INK)], fB(80), a); heart(d, 760, 360, 30 * pulse, (180, 70, 90, int(255 * a)))
        ctext(d, 420, [("Like + ", INK), ("Follow", GRN)], fB(70), a); ctext(d, 520, [("CAMPUS ATLAS EUROPE", BLU)], fB(34), a)
    if XC <= t < E_:
        note = "model, not measurement · simplified 36-tooth ring, 3 pawls"; ft = fI(26); tw = d.textlength(note, font=ft); d.rounded_rectangle([459 - tw / 2 - 18, 1340, 459 + tw / 2 + 18, 1382], 20, fill=WHT + (190,)); d.text((459 - tw / 2, 1345), note, font=ft, fill=GR)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); ft = fB(54); tw = d.textlength(txt, font=ft); x = 459 - tw / 2; y = 1404
            d.rounded_rectangle([x - 24, y - 10, x + tw + 24, y + 76], radius=24, fill=WHT + (232,))
            for w in ch: d.text((x, y), w["text"], font=ft, fill=GRN if w["start"] <= t <= w["end"] + 0.08 else INK); x += d.textlength(w["text"] + " ", font=ft)
            break
    return o
def frame(i, src=None):
    im = Image.open(src or f"{D}/fr/f_{i:04d}.png").convert("RGBA"); bg = Image.new("RGBA", im.size, BG + (255,)); bg.alpha_composite(im)
    out = bg.resize((W_, H_), Image.LANCZOS); out.alpha_composite(overlay(i / FPS)); return out.convert("RGB")
def audio():
    ev = []
    for s in SNAPS:
        g = 0.30 if s < A_ or s >= E_ else 0.55
        ev.append((s, "gear_tick", {"size": 0.35}, g)); ev.append((s + 0.002, "metal_hit", {"size": 0.05, "hardness": 0.6}, g * 0.25))
    for c in CATCH: ev += [(c, "metal_hit", {"size": 0.18}, 0.55), (c, "gear_tick", {"size": 0.6}, 0.5), (c + 0.004, "thud", {"mass": 0.3}, 0.25)]
    s_prev = None                                                     # chain rollers entering the cog: one soft tick per link while the cassette turns
    for n in range(0, len(PF), 2):
        t = n / 1200; sl = math.floor((PF[n]) * math.pi / 180 * 32.34 / 12.7)
        if s_prev is not None and sl != s_prev and (t < XC or t >= E_): ev.append((t, "gear_tick", {"size": 1.2}, 0.07))
        s_prev = sl
    ev += [(6.45, "whoosh", {"dur": 0.9}, 0.10), (7.3, "whoosh", {"dur": 0.8}, 0.10), (7.32, "metal_hit", {"size": 0.4}, 0.12)]
    beds = [(0, A_, "roll", {"speed": 0.45}, 0.06), (A_, D_, "roll", {"speed": 0.08}, 0.025), (E_, DUR, "roll", {"speed": 0.45}, 0.06)]
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds=beds)
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{D}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    n = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{n}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")
def video(out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "60", "-i", "-", "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print("done", out)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "audio": audio()
    elif c == "video": video(sys.argv[2])
    else:
        os.makedirs(f"{D}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            i = min(NF - 1, round(float(s) * FPS)); p = f"{D}/fr/f_{i:04d}.png"
            if not os.path.exists(p): p = f"{D}/{sys.argv[3] if len(sys.argv) > 3 else 'st'}/s_{float(s):05.2f}.png"
            frame(i, p).save(f"{D}/ov/o_{float(s):05.2f}.jpg", quality=90)
