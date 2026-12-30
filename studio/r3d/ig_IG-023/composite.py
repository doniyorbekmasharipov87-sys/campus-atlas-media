"""Composite IG-023 'Why don't train wheels need a differential?': NATIVE 1080x1920 Cycles PNG frames (no scaling), 60 fps.
Overlays (projected through the render camera where they mark 3D parts): hook ONE SOLID AXLE / TOGETHER / HOW, outer vs inner rail
lines on the curve + 1.5 m card, A/B/C choices, cone 1:20 line + cylinder reference in the section, contact dots, live shift
readout, radius lines 460.3 / 459.7 mm, metres per turn, NO SLIP, straight-track path (x20), flange contact, answer, follow-up,
thank-you; karaoke captions; model notes.
Audio = Edge voice (en-US-AndrewNeural, +8 %) + motion-synced SFX (steel wheel-on-rail rolling rumble whose level follows the
shot distance, soft whooshes on the hard cuts, a low metal touch when the flange meets the rail), NO music, loudnorm -14 LUFS, TP -1.5.
python3 composite.py audio | still t,t [stdir] | video OUT"""
import sys, os, json, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..")]
import glowkit as gk, sfx
from motion import *
D = os.environ.get("TC", "/home/claude/ic23"); W_, H_ = 1080, 1920
VD = os.path.join(HERE, "voice")
INK = (38, 44, 50)
WH, GR = (240, 240, 235), (196, 199, 195)
TEAL, GOLD, RED = (86, 190, 174), (216, 163, 74), (214, 104, 94)
fB = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_B, s)); fI = functools.lru_cache(None)(lambda s: gk.font(gk.INTER_IT, s))
CHUNKS = []
for i, v0 in enumerate(VOICE):
    cur = []
    for w in WJ[i]:
        cur.append(dict(text=w["text"], start=w["start"] + v0, end=w["end"] + v0))
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": CHUNKS.append(cur); cur = []
    if cur: CHUNKS.append(cur)
T_TOGETHER = wt(0, "fixed")
RO, RI = radii(Y_CURVE)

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


def tag(d, t, p3, dx, dy, parts, f, a, col=WH, ymin=320, ymax=1270):
    if a <= 0.004: return
    p = project(t, p3)
    if p is None: return
    tw = sum(d.textlength(s, font=f) for s, _ in parts); x = max(70, min(p[0] + dx, 900 - tw)); y = max(ymin, min(p[1] + dy, ymax))
    cx, cy = x + tw / 2, y + f.size / 2 + 4
    d.line([(p[0], p[1]), (cx, cy)], fill=INK + (int(170 * a),), width=7); d.line([(p[0], p[1]), (cx, cy)], fill=col + (int(240 * a),), width=3)
    d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=col + (int(255 * a),), outline=INK + (int(200 * a),), width=2)
    pill(d, x, y, parts, f, a, out=col)


def heart(d, cx, cy, s, col):
    d.polygon([(cx + s * math.sin(u) ** 3, cy - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)


NOTES = [(T1 + 3.0, T2, "ideal: curve R = 1 000 m, contacts 1.5 m apart → 1 000 m × 1.5 / 1 000 = 1.5 m"),
         (T_CONE, T4, "real wheels: profiled treads, about 1:20 to 1:40 near the rolling line"),
         (T4, T5, "ideal cones, pure rolling: y = r·b / (cone·R) = 0.46 × 0.75 / (0.05 × 1 000) = 6.9 mm"),
         (T5, T6, "true sideways motion is only millimetres · path drawn ×20"),
         (T6, T7, "model: tighter curves need more shift than the cone allows → flange + slip")]


def stamp(d, t, t0, text, y=1150, col=RED):
    a = fade(t, t0 - 0.02, 1e9, 0.08)
    if a <= 0: return
    sc_ = 1.0 + 0.25 * max(0.0, 1 - (t - t0) / 0.18)
    pill(d, 480, y, [(text, col)], fB(int(72 * sc_)), a, out=col, center=True)


def pts_line(d, pts, col, a, w=6):
    P = [p for p in pts if p is not None]
    if len(P) > 1 and a > 0.004:
        d.line(P, fill=INK + (int(150 * a),), width=w + 6, joint="curve"); d.line(P, fill=col + (int(240 * a),), width=w, joint="curve")


def dot(d, p, col, a, r=11):
    if p is None or a <= 0.004: return
    d.ellipse([p[0] - r - 3, p[1] - r - 3, p[0] + r + 3, p[1] + r + 3], fill=INK + (int(200 * a),)); d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col + (int(255 * a),))


def dashed(d, p, q, col, a, n=14, w=4):
    if p is None or q is None or a <= 0.004: return
    for k in range(n):
        if k % 2: continue
        u0, u1 = k / n, (k + 1) / n
        d.line([(p[0] + (q[0] - p[0]) * u0, p[1] + (q[1] - p[1]) * u0), (p[0] + (q[0] - p[0]) * u1, p[1] + (q[1] - p[1]) * u1)], fill=col + (int(235 * a),), width=w)


def ws_point(t, lx, ly, lz):
    """point in the wheelset's own frame (moves with the shift and roll; z from the axle centre)"""
    p, T, N, roll, sp, y = pose(t)
    yy = ly * math.cos(roll) - lz * math.sin(roll); zz = ly * math.sin(roll) + lz * math.cos(roll)
    return (p[0] + T[0] * lx + N[0] * yy, p[1] + T[1] * lx + N[1] * yy, p[2] + zz)


def tread_pt(t, w, side=-1):
    """point on the bottom generator of a wheel tread (side -1 right/outer), w outward from the taping line"""
    return ws_point(t, 0.0, side * (B + w), -tread_r(w))


def overlay(t):
    o = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(o); y = y_of(t)
    lab = label(t)
    if lab:
        f = fB(26); tw = d.textlength(lab, font=f); d.rounded_rectangle([60, 250, 60 + tw + 36, 296], radius=23, fill=INK + (205,)); d.text((78, 259), lab, font=f, fill=TEAL)
    if t < T1:
        a = 1.0 if t < 0.3 else fade(t, 0.0, T1 + 0.1)
        panel(d, (90, 330, 870, 605), a)
        ctext(d, 344, [("ONE ", WH), ("SOLID AXLE", GOLD)], fB(60), a)
        ctext(d, 426, [("both wheels turn ", WH), ("TOGETHER", TEAL)], fB(50), a)
        ctext(d, 508, [("HOW DO THEY ", WH), ("CURVE?", GOLD)], fB(int(58 * (1 + 0.08 * max(0.0, 1 - (t - T_HOW) / 0.3))) if t >= T_HOW else 58), a)
        tag(d, t, ws_point(t, 0.0, 0.0, 0.0), 40, -260, [("solid ", WH), ("AXLE", GOLD)], fB(42), fade(t, T_AXLE - 0.2, T1), GOLD, ymin=660, ymax=1200)
    elif t < T2:
        s0 = s_of(t); ss_ = np.linspace(s0, s0 + 230, 60); kL = fade(t, T_OUTER1 - 0.3, T2 + 0.05)
        for side, col in ((-1, TEAL), (1, GOLD)):
            pts = []
            for s in ss_:
                c, T_, N_ = track(s); pts.append(project(t, (c[0] + N_[0] * side * B, c[1] + N_[1] * side * B, 0.0)))
            pts_line(d, pts, col, kL, 5)
        c, T_, N_ = track(s0 + 120)
        tag(d, t, (c[0] - N_[0] * B, c[1] - N_[1] * B, 0.0), 120, 60, [("OUTER rail", TEAL)], fB(40), kL, TEAL, ymin=330, ymax=900)
        tag(d, t, (c[0] + N_[0] * B, c[1] + N_[1] * B, 0.0), -330, -120, [("INNER rail", GOLD)], fB(40), kL, GOLD, ymin=330, ymax=900)
        aL = fade(t, T_LONGER - 0.5, T2 + 0.05); panel(d, (90, 890, 870, 1040), aL, TEAL)
        ctext(d, 902, [("1 km of curve:", GR)], fB(40), aL); ctext(d, 956, [("outer rail ", WH), ("+1.5 m", TEAL), (" longer", WH)], fB(52), aL)
        # A/B/C replace the 1.5 m card's lower half once asked
        for k, (tt, txt) in enumerate(((T_A, "the wheels slip"), (T_B, "the flanges push"), (T_C, "the wheel shape"))):
            pill(d, 480, 1066 + k * 80, [("ABC"[k] + " · ", GOLD), (txt, WH)], fB(42), fade(t, tt - 0.1, T2 + 0.05), center=True)
    elif t < T3:
        if t < T_CLIP0:
            pill(d, 480, 380, [("Look at the ", WH), ("TREAD", GOLD)], fB(48), fade(t, T2 + 0.05, T_CLIP0 + 0.1), out=GOLD, center=True)
        else:
            ka = fade(t, T_CONE - 0.25, T3 + 0.05)
            p0, p1 = project(t, tread_pt(t, -0.026)), project(t, tread_pt(t, 0.056))
            ref = project(t, ws_point(t, 0.0, -(B + 0.056), -tread_r(-0.026)))
            dashed(d, p0, ref, WH, fade(t, T_CYL - 0.2, T3 + 0.05)); pts_line(d, [p0, p1], GOLD, ka, 5)
            pill(d, 480, 360, [("not a ", WH), ("cylinder", GR), (" → a ", WH), ("CONE", GOLD)], fB(46), fade(t, T_CYL - 0.15, T3 + 0.05), out=GOLD, center=True)
            pill(d, 480, 445, [("slope ", WH), ("1 : 20", GOLD)], fB(46), fade(t, T_ONE2 - 0.15, T3 + 0.05), center=True)
            if p0: pill(d, max(90, p0[0] - 120), p0[1] + 150, [("FATTER", GOLD), (" near the flange", WH)], fB(36), fade(t, T_FAT - 0.15, T3 + 0.05), out=GOLD)
            dot(d, project(t, contact_world(t, -1)), TEAL, fade(t, T_CLIP1, T3 + 0.05))
    elif t < T4:
        cw = project(t, contact_world(t, -1)); tl = project(t, tread_pt(t, 0.0))
        p0, p1 = project(t, tread_pt(t, -0.026)), project(t, tread_pt(t, 0.056)); pts_line(d, [p0, p1], GOLD, 0.85, 4)
        if tl: d.line([(tl[0], tl[1] - 26), (tl[0], tl[1] + 4)], fill=WH + (235,), width=5)
        dot(d, cw, TEAL, 1.0)
        pill(d, 480, 360, [("axle drifts OUT ", WH), (f"{y * 1000:.1f} mm", TEAL)], fB(48), fade(t, T3 + 0.05, T4 + 0.05), out=TEAL, center=True)
        pill(d, 480, 445, [("rolling radius ", GR), (f"{tread_r(-y) * 1000:.1f} mm", GOLD)], fB(42), fade(t, T_DRIFT - 0.1, T4 + 0.05), center=True)
        if tl and cw and y > 0.001: pill(d, 480, cw[1] + 150, [("contact moved ", WH), ("→ fatter part", GOLD)], fB(34), fade(t, T_SEVEN, T4 + 0.05), center=True)
    elif t < T5:
        for side, col, r_, tt, dx in ((-1, TEAL, RO, T_OUT4, 40), (1, GOLD, RI, T_INNER4, -380)):
            a = fade(t, tt - 0.2, T5 + 0.05); cen = project(t, ws_point(t, 0.0, side * (B + 0.03), 0.0)); con = project(t, contact_world(t, side))
            pts_line(d, [cen, con], col, a, 6); dot(d, con, col, a, 10); dot(d, cen, col, a, 8)
            if cen and con: pill(d, (con[0] + cen[0]) / 2 + dx, (cen[1] + con[1]) / 2 - 30, [("OUTER " if side < 0 else "INNER ", WH), (f"{r_ * 1000:.1f} mm", col)], fB(38), a, out=col)
        aP = fade(t, T_INNER4 + 1.2, T5 + 0.05); panel(d, (90, 450, 870, 610), aP)
        ctext(d, 462, [("per turn: ", GR), (f"{2 * math.pi * RO:.4f} m", TEAL)], fB(44), aP); ctext(d, 530, [("vs ", GR), (f"{2 * math.pi * RI:.4f} m", GOLD), ("  = 1.5 m per km", GR)], fB(40), aP)
        if t >= T_NOSLIP: stamp(d, t, T_NOSLIP, "NO SLIP ✓", 360, TEAL)
    elif t < T6:
        tr = []
        for tt in np.arange(T5, t + 1e-6, 1 / 30):
            s = s_of(tt); c, T_, N_ = track(s); yy = y_of(tt) * 20
            tr.append(project(t, (c[0] - N_[0] * yy, c[1] - N_[1] * yy, 0.46)))
        c0, _, _ = track(s_of(T5) - 3); c1, _, _ = track(s_of(t) + 12)
        dashed(d, project(t, (c0[0], c0[1], 0.0)), project(t, (c1[0], c1[1], 0.0)), WH, fade(t, T5 + 0.05, T6 + 0.05), 24, 3)
        pts_line(d, tr, TEAL, fade(t, T5 + 0.05, T6 + 0.05), 6)
        pill(d, 480, 360, [("cones steer it back to the ", WH), ("CENTRE", TEAL)], fB(42), fade(t, T_STEER - 0.2, T6 + 0.05), out=TEAL, center=True)
        pill(d, 480, 445, [("straight track", GR)], fB(40), fade(t, T5 + 0.05, T6 + 0.05), center=True)
    elif t < T7:
        pill(d, 480, 360, [("TIGHT", RED), (" curve: out of cone", WH)], fB(46), fade(t, T_TIGHT - 0.2, T7 + 0.05), out=RED, center=True)
        pill(d, 480, 445, [("shift ", GR), (f"{y * 1000:.1f} mm", RED if y >= FLANGE_Y - 1e-4 else WH)], fB(42), fade(t, T6 + 0.05, T7 + 0.05), center=True)
        if y >= FLANGE_Y - 2e-4:
            u, z = cant_rot(-0.0352, -0.0110); gp = project(t, to_world(t, (0.0, -B - u, z)))
            dot(d, gp, RED, 1.0, 12)
            if gp: pill(d, max(90, gp[0] - 330), gp[1] - 110, [("FLANGE", RED), (" + a little slip", WH)], fB(36), 1.0, out=RED)
    elif t < T8:
        a = fade(t, T_ANS - 0.15, T8); panel(d, (60, 320, 900, 510), a, GOLD)
        ctext(d, 332, [("C · ", GOLD), ("THE WHEEL SHAPE ", WH), ("✓", TEAL)], fB(58), a)
        ctext(d, 418, [("coned treads steer the axle", GR)], fB(40), a)
        fq = fade(t, T_SO - 0.15, T8 + 0.2)
        if fq > 0: pill(d, 480, 1090, [("Cones the ", WH), ("OTHER WAY", GOLD), (" round?", WH)], fB(46), fq, center=True)
    if t >= T8:
        a = fade(t, T8, DUR + 1, 0.3)
        d.rounded_rectangle((70, 320, 890, 770), 40, fill=INK + (int(228 * a),), outline=GOLD + (int(220 * a),), width=3)
        ctext(d, 344, [("Your turn: cones the ", GR), ("OTHER WAY", GOLD)], fB(42), a)
        ctext(d, 408, [("— would it still steer?", WH)], fB(44), a)
        ah = fade(t, T_THANK - 0.05, DUR + 1, 0.3)
        ctext(d, 494, [("Thank you for watching!", WH)], fB(48), ah)
        if ah > 0.01: heart(d, 480, 610, 30 * (1 + 0.08 * math.sin((t - T8) * 6)), (196, 92, 120, int(255 * ah)))
        ctext(d, 670, [("Like & follow for more puzzles", GR)], fB(34), fade(t, T_LIKE - 0.05, DUR + 1, 0.3))
    note = next((n for a_, b_, n in NOTES[::-1] if a_ <= t < b_), None)
    if note:
        f = fI(28); tw = d.textlength(note, font=f)
        while tw > 830: f = fI(f.size - 1); tw = d.textlength(note, font=f)
        d.rounded_rectangle([480 - tw / 2 - 18, 1448, 480 + tw / 2 + 18, 1494], radius=18, fill=INK + (180,)); ctext(d, 1456, [(note, GR)], f, 0.95)
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.12:
            txt = " ".join(w["text"] for w in ch); f = fB(54); tw = d.textlength(txt, font=f)
            while tw > 820: f = fB(f.size - 2); tw = d.textlength(txt, font=f)
            x = 480 - tw / 2; yq = 1330
            d.rounded_rectangle([x - 24, yq - 10, x + tw + 24, yq + 76], radius=24, fill=INK + (218,))
            for w in ch: d.text((x, yq), w["text"], font=f, fill=GOLD if w["start"] <= t <= w["end"] + 0.08 else WH); x += d.textlength(w["text"] + " ", font=f)
            break
    return o


def audio():
    sr = 48000
    ev = [(c - 0.06, "whoosh", {"dur": 0.3}, 0.025) for c in HARD]
    # wheel-on-rail rolling rumble per shot; level follows how close the camera is to the wheels (crane shot fades out)
    beds = []
    segs = [(0.0, T1, 0.30), (T1, T1 + 3.2, 0.16), (T1 + 3.2, T2, 0.05), (T2, T3, 0.38), (T3, T4, 0.38), (T4, T5, 0.24), (T5, T6, 0.20), (T6, T7, 0.38), (T7, DUR, 0.30)]
    for a, b, g in segs: beds.append((a, b, "roll", {"speed": 0.45}, g))
    # rail-head micro-ticks: the wheel passes a sleeper every 0.6 m at 3 m/s -> 5 per second, very soft
    for k in range(int(DUR * 5)):
        tt = k / 5 + 0.07
        if not (T1 + 3.2 <= tt < T2): ev.append((tt, "gear_tick", {"size": 0.6}, 0.018))
    tf = next((tt for tt in np.arange(T6, T7, 1 / 60) if y_of(tt) >= FLANGE_Y - 2e-4), None)
    if tf: ev += [(tf, "metal_hit", {"size": 0.35, "hardness": 0.5}, 0.22), (tf + 0.01, "thud", {"mass": 0.3}, 0.10)]
    sfx.track(DUR, ev, f"{D}/sfx.wav", beds)
    inp, fl, mix = [], "", ""
    for i, v0 in enumerate(VOICE): inp += ["-i", f"{VD}/v{i}/voice.mp3"]; ms = int(v0 * 1000); fl += f"[{i}:a]aresample=48000,adelay={ms}|{ms}[a{i}];"; mix += f"[a{i}]"
    k = len(VOICE)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-i", f"{D}/sfx.wav", "-filter_complex", fl + f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR}[v];"
        f"[{k}:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True); print("mix ok")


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
