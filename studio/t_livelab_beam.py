"""LIVE LAB (YouTube): same steel strip (100 mm x 0.5 mm, span 300 mm, simply supported, load at mid-span), flat vs folded
into a 4-leg zig-zag 10 mm deep (same 100 mm of material). Euler-Bernoulli: sag = F L^3 / (48 E I), E = 200 GPa.
I flat = b t^3/12 = 1.04 mm^4; I folded = 4 * t*l*(l^2 sin^2 + t^2 cos^2)/12 = 417.5 mm^4 -> ~400x stiffer.
1.4 kg: flat sag 37.1 mm (stress ~247 MPa, about the yield of mild steel), folded 0.09 mm. Sag drawn to true scale.
Free Edge neural voice (AI narration)."""
import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease, voice_cues, mix_voice

wd = sys.argv[1] if len(sys.argv) > 1 else "."
LINES = [(0.15, "Same steel sheet. Same weight. One sags, one barely moves!"),
         (3.2, "Let's add load. Half a kilo..."), (5.0, "one kilo..."), (6.2, "one point four."),
         (7.6, "The flat sheet sags almost four centimetres, and starts to bend for good."),
         (11.5, "The folded one? Less than a tenth of a millimetre."),
         (14.5, "Folding lifts the metal away from the middle, and that's what resists bending."),
         (18.5, "Here, it's about four hundred times stiffer."),
         (21.0, "That's why roof sheets and cardboard are corrugated."),
         (23.5, "Would you have picked A, or B?")]
placed, tend = voice_cues(LINES, wd, rate="+6%", gap=0.25)
S = [p[0] for p in placed]; E_ = [p[1] for p in placed]
DUR = tend + 1.4
KG = [(0, 0.5), (0.55, 0.5), (S[1] + 1.0, 0.5), (S[2] + 0.1, 1.0), (S[2] + 0.8, 1.0), (S[3] + 0.1, 1.4)]
SAG_PER_KG = 37.08 / 1.4; RATIO = 401; PXMM = 800 / 300  # true scale: 800 px = 300 mm span

INK, RED, GREEN, WHITE, BLUE, ORANGE = (25, 30, 60), (230, 40, 60), (25, 160, 90), (255, 255, 255), (40, 110, 240), (255, 125, 25)
fT, fB, fO, fC, fS = font("Bold", 84), font("Bold", 52), font("Bold", 44), font("Bold", 54), font("Medium", 30)

def paper():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([255, 250, 236]), np.array([255, 214, 150])
    g = top * (1 - y) + bot * y
    im = Image.fromarray(g[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for k in range(0, W, 27): d.line([(k, 0), (k, H)], fill=(120, 150, 200, 45 if k % 135 else 90), width=1)
    for k in range(0, H, 27): d.line([(0, k), (W, k)], fill=(120, 150, 200, 45 if k % 135 else 90), width=1)
    return im
BGI = paper()

def kg_at(t):
    for (t0, k0), (t1, k1) in zip(KG, KG[1:]):
        if t < t1: return k0 + (k1 - k0) * ease(max(0, (t - t0) / max(1e-6, t1 - t0)))
    return KG[-1][1]

def weight(d, cx, ytop, kg, col):
    s = 1.05 + 0.3 * kg
    d.line([(cx, ytop), (cx, ytop + 40)], fill=INK, width=4)
    r = 48 * s; cy = ytop + 40 + r
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.ellipse([cx - r * 0.65, cy - r * 0.75, cx - r * 0.05, cy - r * 0.2], fill=(255, 255, 255, 110))
    lab = f"{kg:.1f} kg"; f = font("Bold", 34); tw = d.textlength(lab, font=f)
    d.text((cx - tw / 2, cy - 18), lab, font=f, fill=WHITE)

def beam(d, y0, sag_mm, folded, t):
    x0, x1 = 140, 940; L = x1 - x0
    for xs in (x0, x1):  # supports
        d.polygon([(xs, y0 + 4), (xs - 32, y0 + 60), (xs + 32, y0 + 60)], fill=INK)
    pts = []
    for k in range(81):
        u = k / 80; uu = u if u <= 0.5 else 1 - u
        pts.append((x0 + L * u, y0 + sag_mm * PXMM * (3 * uu - 4 * uu ** 3)))
    if not folded:
        d.line(pts, fill=BLUE, width=12); d.line([(x, y - 3) for x, y in pts], fill=(150, 200, 255), width=3)
    else:
        th = 34
        for k in range(80):
            (xa, ya), (xb, yb) = pts[k], pts[k + 1]
            c = ORANGE if (k // 4) % 2 == 0 else (215, 85, 10)
            d.polygon([(xa, ya - th), (xb, yb - th), (xb, yb), (xa, ya)], fill=c)
        d.line([(x, y - th) for x, y in pts], fill=(255, 210, 150), width=3)
    return pts[40]

def section(d, x, y, folded):
    d.rounded_rectangle([x - 70, y - 40, x + 70, y + 40], radius=14, fill=WHITE)
    if not folded: d.line([(x - 50, y), (x + 50, y)], fill=BLUE, width=6)
    else: d.line([(x - 50, y + 14), (x - 25, y - 14), (x, y + 14), (x + 25, y - 14), (x + 50, y + 14)], fill=ORANGE, width=6)

def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)

CHUNKS = []
for (st, en, _), (_, text) in zip(placed, LINES):
    ws = text.split(); n = max(1, math.ceil(len(ws) / 4)); per = math.ceil(len(ws) / n)
    groups = [ws[i:i + per] for i in range(0, len(ws), per)]; tot = sum(len(" ".join(g)) for g in groups); c = st
    for g in groups:
        dt = (en - st) * len(" ".join(g)) / tot; CHUNKS.append((c, c + dt, g)); c += dt

def caption(d, t):
    for a, b, g in CHUNKS:
        if a <= t < b + 0.15:
            txt = " ".join(g); tw = d.textlength(txt, font=fC)
            f = fC if tw < 940 else font("Bold", int(54 * 940 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 1360; k = min(len(g) - 1, int((t - a) / max(1e-6, b - a) * len(g)))
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + f.size + 20], radius=24, fill=INK)
            for i, w in enumerate(g):
                d.text((x, y), w, font=f, fill=(255, 220, 60) if i == k else WHITE); x += d.textlength(w + " ", font=f)
            return

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    # title (y 250-420)
    tw1 = d.textlength("FLAT", font=fT); tw2 = d.textlength(" or ", font=fT); tw3 = d.textlength("FOLDED?", font=fT)
    x = (W - tw1 - tw2 - tw3) / 2; y = 262
    d.text((x, y), "FLAT", font=fT, fill=BLUE); d.text((x + tw1, y), " or ", font=fT, fill=INK); d.text((x + tw1 + tw2, y), "FOLDED?", font=fT, fill=ORANGE)
    ctext(d, 370, "same steel sheet · same weight", font("Bold", 40), INK)
    kg = kg_at(t); bounce = 0.6 * math.exp(-3 * t) * math.cos(t * 14) if t < 2.0 else 0
    sagA = SAG_PER_KG * kg * (1 + bounce); sagB = sagA / RATIO
    yA, yB = 600, 960
    d.text((70, yA - 92), "A", font=fB, fill=BLUE); section(d, 210, yA - 66, False)
    d.text((70, yB - 102), "B", font=fB, fill=ORANGE); section(d, 210, yB - 76, True)
    mA = beam(d, yA, sagA, False, t); weight(d, mA[0], mA[1], kg, BLUE)
    mB = beam(d, yB, sagB, True, t); weight(d, mB[0], mB[1], kg, ORANGE)
    # sag readouts
    bad = sagA > 34
    for (yy, val, col) in ((yA - 88, f"sag {sagA:4.1f} mm", RED if bad else BLUE), (yB - 98, f"sag {sagB:.2f} mm", GREEN)):
        f = font("Bold", 42); tw = d.textlength(val, font=f)
        d.rounded_rectangle([W - 90 - tw - 30, yy - 6, W - 90, yy + 56], radius=18, fill=col); d.text((W - 90 - tw - 15, yy), val, font=f, fill=WHITE)
    if t >= S[4] + 2.0 and t < S[6]:
        d.rounded_rectangle([600, yA + 130, 940, yA + 190], radius=16, fill=RED); ctext(d, yA + 137, "bends for good!", font("Bold", 38), WHITE, x=770)
    if t >= S[5] and t < S[6]:
        d.rounded_rectangle([600, yB + 150, 940, yB + 210], radius=16, fill=GREEN); ctext(d, yB + 157, "barely moves ✓".replace(" ✓", ""), font("Bold", 38), WHITE, x=770)
    # lower panel 1150-1330
    if t >= S[6]:
        y0 = 1160; d.rounded_rectangle([90, y0, W - 90, y0 + 170], radius=28, fill=WHITE)
        if t < S[8]:
            ctext(d, y0 + 14, "stiffness I (cross-section)", font("Bold", 36), (100, 100, 130))
            d.text((140, y0 + 70), "A: 1.0 mm⁴", font=fB, fill=BLUE)
            if t >= S[7]: d.text((560, y0 + 70), "B: 418 mm⁴", font=fB, fill=ORANGE)
        else:
            ctext(d, y0 + 22, "≈400× stiffer", fB, GREEN); ctext(d, y0 + 95, "roof sheets · cardboard · steel decks", fO, INK)
    caption(d, t)
    ctext(d, 1500, "@campusatlaseurope", fS, (90, 70, 40))
    return im

if __name__ == "__main__":
    out = f"{wd}/livelab_beam.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    music = synth(DUR, [(0.55, 330, 0.25), (S[3], 523, 0.25), (S[7], 784, 0.25)], base=130.81, pad_level=0.035, path=f"{wd}/music.wav")
    mix_voice(music, placed, f"{wd}/mix.wav", music_gain=0.35)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.8, S[3] + 1.0, S[4] + 2.5, S[5] + 1, S[7] + 1, S[8] + 1, S[9] + 0.5):
        frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, [round(x, 2) for x in S])
