"""Composite: upscale 540x960 Cycles frames -> 1080x1920, overlay labels/formulas/captions, encode per segment; then mix audio.
python3 composite.py seg <press|gears|impact>     -> seg_<name>.mp4 (60 fps, video only)
python3 composite.py audio                         -> mix.wav (voice + natural SFX, no music)
python3 composite.py final                         -> Campus_Atlas_Advanced_Engineering.mp4
python3 composite.py still <T>                     -> overlay preview on the nearest rendered frame"""
import sys, os, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
import glowkit as gk
from tq import Words, caption
import sfx

D = "/home/claude/ca60"
FPS, W, H = 60, 1920, 1080
SEG = {"press": (0, 1404), "gears": (1404, 954), "impact": (2358, 1242)}     # first video frame, frame count
WD = Words(f"{D}/w.json", speed=1.0, lead=0.4); at = WD.at
CY, VI, EM, WH, GR = (0, 229, 255), (157, 78, 221), (0, 245, 160), (240, 244, 248), (150, 158, 170)
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)

LABELS = [(0, 3.0, "MACRO VIEW"), (3.0, 4.3, "360° ORBIT VIEW"), (4.3, 12.4, "CUTAWAY VIEW · 360° ORBIT"), (12.4, 20.2, "MACRO VIEW · MAGNIFIED"),
          (20.2, 23.4, "SIDE VIEW"), (23.4, 27.0, "MACRO VIEW · SLOW MOTION 1/60"), (27.0, 29.8, "ORBIT VIEW · SLOW MOTION 1/60"),
          (29.8, 35.0, "SIDE VIEW · SLOW MOTION 1/60"), (35.0, 39.3, "EXPLODED VIEW · REASSEMBLY"), (39.3, 43.67, "TRACKING CAMERA · SLOW MOTION ×120"),
          (43.67, 47.3, "IMPACT · SLOW MOTION ×120"), (47.3, 54.8, "ORBIT VIEW")]
TITLES = [(3.0, 6.2, "HYDRAULIC PRESS", "FORCE AND CONTACT STRESS"), (23.4, 26.4, "PRECISION GEAR TRANSMISSION", "TORQUE, SPEED AND POWER"),
          (39.3, 42.4, "IMPACT AND FRACTURE MECHANICS", "ENERGY, MOMENTUM AND CRACKS")]


def T_(tok, n=1, after=0.0): return at(tok, n, after)


# formula lines: (t_on, t_off, [(latex, colour)], note)
F = []
def add(t0, t1, pieces, note=None, size=40): F.append((t0, t1, pieces, note, size))
c, v, e, w = CY, VI, EM, WH
t25 = T_("twenty-five"); t80 = T_("eighty-millimeter"); tpr = T_("produces"); tbut = T_("but"); thz = T_("hertz"); treal = T_("real")
add(t25, 12.9, [(r"$P = 25\ \mathrm{MPa}$", w)])
add(t80, 12.9, [(r"$A = \pi D^2/4 = 0.005027\ \mathrm{m^2}$", w)], "D = 80 mm")
add(tpr, 12.9, [(r"$F = P\,A = $", w), (r"$125.66\ \mathrm{kN}$", e)], "≈ 12.81 tonne-force · theoretical max: no back-pressure, no friction")
add(tbut, 23.2, [(r"$Q = A\,v = 3.016\ \mathrm{L/min}$", w), (r"$P\,Q = 1.257\ \mathrm{kW}$", c)], "piston speed v = 10 mm/s", size=34)
add(thz, 23.2, [(r"$a = \left(\frac{3FR}{4E^*}\right)^{1/3} = 0.344\ \mathrm{mm}$", w)], "F = 250 N · R = 25 mm · E = 210 GPa · ν = 0.30 → E* = 115.4 GPa", size=36)
add(thz + 1.6, 23.2, [(r"$p_0 = \frac{3F}{2\pi a^2} \approx $", w), (r"$1.01\ \mathrm{GPa}$", c)], "elastic Hertz estimate at 250 N — real steel may yield; not valid at 125.66 kN")
tz = T_("twenty-tooth"); tsp = T_("speed"); t95 = T_("ninety-five"); ttq = T_("torque"); tsome = T_("some")
add(tz, 29.6, [(r"$Z_1 = 20 \rightarrow Z_2 = 60$", w)], "module m = 2 mm · pressure angle α = 20° · involute teeth", size=38)
add(tz + 1.4, 29.6, [(r"$d_1 = 40\ \mathrm{mm},\ d_2 = 120\ \mathrm{mm},\ a = 80\ \mathrm{mm}$", w)], size=34)
add(tsp, 29.6, [(r"$i = Z_2/Z_1 = 3$", w), (r"$900 \rightarrow 300\ \mathrm{rpm}$", c)])
add(t95, 39.2, [(r"$T_2 = T_1\, i\, \eta = 12 \times 3 \times 0.95 = $", w), (r"$34.2\ \mathrm{N\,m}$", e)], size=38)
add(t95 + 1.6, 39.2, [(r"$F_t = T_1/r_1 = 600\ \mathrm{N}$", e), (r"$F_r = F_t \tan 20^\circ \approx 218\ \mathrm{N}$", v)], size=34)
add(ttq, 39.2, [(r"$P_1 = T_1\omega_1 = 1.131\ \mathrm{kW} \rightarrow P_2 = 1.074\ \mathrm{kW}$", w)], "torque ×2.85, power −5 %: energy is not created", size=34)
th = T_("half"); t36 = T_("thirty-six"); tif = T_("if"); tmean = T_("mean"); tcr = T_("cracks")
add(th, 47.2, [(r"$m = 0.5\ \mathrm{kg},\ v = 12\ \mathrm{m/s}$", w)], "steel ball R ≈ 25 mm")
add(t36 - 0.4, 47.2, [(r"$E_k = \frac{1}{2}mv^2 = $", w), (r"$36\ \mathrm{J}$", c), (r"$\quad p = mv = 6\ \mathrm{kg\,m/s}$", w)], size=36)
add(tif, 47.2, [(r"$F_{avg} = \Delta p/\Delta t = 6/0.002 = $", w), (r"$3\ \mathrm{kN}$", e)], "assumes it stops in 2 ms without rebound", size=36)
add(tcr, 54.7, [(r"$K_I = Y\sigma\sqrt{\pi a} = 0.794\ \mathrm{MPa\sqrt{m}}$", w)], "assumed σ = 40 MPa, a = 0.1 mm, Y = 1.12 (not derived from the 36 J)", size=36)
add(tcr + 1.8, 54.7, [(r"$K_I \geq K_{Ic} \approx 0.75\ \mathrm{MPa\sqrt{m}}$", c)], "illustrative soda-lime glass · crack growth possible")

NOTES = [(12.9, 23.4, "Magnified view · theoretical pressure distribution"), (43.67, 57.0, "Illustrative fracture model — not FEA, not a computed failure")]


@functools.lru_cache(maxsize=64)
def formula_img(idx):
    t0, t1, pieces, note, size = F[idx]
    im = Image.new("RGBA", (1080, 130), (0, 0, 0, 0)); gk.tex_row(im, pieces, 48, size=int(size * 0.8))
    if note:
        d = ImageDraw.Draw(im); f = fI(21); tw = d.textlength(note, font=f); d.text(((1080 - tw) / 2, 92), note, font=f, fill=GR)
    return im


def overlay_key(t):
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    tit = next((i for i, (a, b, *_ ) in enumerate(TITLES) if a <= t < b), None)
    vis = tuple(i for i, f in enumerate(F) if f[0] <= t < f[1])[-3:]
    fades = tuple(min(4, int((t - F[i][0]) / 0.06)) for i in vis)
    note = next((n for a, b, n in NOTES if a <= t < b), None)
    cap = None
    for k, wd in enumerate(WD.w):
        if wd["start"] - 0.05 <= t <= wd["end"] + 0.3: cap = k
    hook = 0 if t < 3.0 else None
    end = min(6, int((t - 56.6) / 0.08)) if t >= 56.6 else None
    return (lab, tit, vis, fades, note, cap, hook, end, round(t, 1) if cap is not None else None)


@functools.lru_cache(maxsize=256)
def overlay(key, t):
    lab, tit, vis, fades, note, cap, hook, end, _ = key
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if lab and end is None:
        f = fB(24); tw = d.textlength(lab, font=f)
        d.rounded_rectangle([56, 48, 56 + tw + 34, 92], radius=22, outline=CY + (200,), width=2, fill=(0, 0, 0, 120))
        d.text((73, 56), lab, font=f, fill=CY)
    if hook is not None:
        s = "ENGINEERING IN MOTION"; f = fB(84); tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 120), s, font=f, fill=WH)
        s2 = "THREE MACHINES. THE PHYSICS BEHIND THEM."; f2 = fB(34); tw = d.textlength(s2, font=f2); d.text(((W - tw) / 2, 224), s2, font=f2, fill=CY)
    if tit is not None:
        _, _, a, b = TITLES[tit]; f = fB(54); d.text((56, 120), a, font=f, fill=WH)
        d.text((56, 186), b, font=fB(28), fill=EM)
    if vis and end is None:
        rows = len(vis); top = 540 - rows * 132 // 2
        d.rounded_rectangle([1050, top - 18, 1890, top + rows * 132 + 4], radius=28, fill=(0, 0, 0, 160), outline=(0, 229, 255, 60), width=2)
        for j, (i, fd) in enumerate(zip(vis, fades)):
            fi = formula_img(i)
            if fd < 4:
                a = np.array(fi); a[..., 3] = (a[..., 3] * (fd + 1) / 5).astype(np.uint8); fi = Image.fromarray(a)
            im.alpha_composite(fi, (1470 - 540, top + 132 * j))
    if note and end is None:
        f = fI(24); tw = d.textlength(note, font=f); d.text(((W - tw) / 2, 1030), note, font=f, fill=(170, 176, 186))
    if end is not None:
        a = int(255 * min(1, (end + 1) / 6))
        d.rounded_rectangle([300, 210, W - 300, 830], radius=40, fill=(0, 0, 0, int(a * 0.78)), outline=(0, 229, 255, int(a * 0.35)), width=2)
        s = "FORCE. TORQUE. FRACTURE."; f = fB(84); tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 250), s, font=f, fill=WH[:3] + (a,))
        s = "CAMPUS ATLAS EUROPE"; f = fB(48); tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 372), s, font=f, fill=CY + (a,))
        d.line([(W / 2 - 180, 446), (W / 2 + 180, 446)], fill=VI + (a,), width=4)
        b = int(255 * min(1, max(0, (end - 2) / 4)))
        for j, (s, col) in enumerate((("If you learned something, a like and a subscribe", WH), ("means the world to us. Thank you!", EM))):
            f = fB(42); tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 560 + j * 60), s, font=f, fill=col[:3] + (b,))
        s = "LIKE  ·  SUBSCRIBE"; f = fB(40); tw = d.textlength(s, font=f); x = (W - tw) / 2
        d.rounded_rectangle([x - 44, 720, x + tw + 44, 796], radius=38, fill=(0, 229, 255, int(b * 0.9)))
        d.text((x, 734), s, font=f, fill=(0, 0, 0, b))
    if cap is not None:
        layer = Image.new("RGBA", (1080, 120), (0, 0, 0, 0)); caption(ImageDraw.Draw(layer), WD, t, y=20, ink=(8, 10, 14, 200), size=46)
        im.alpha_composite(layer, ((W - 1080) // 2, 905))
    if end is None:
        f = fI(22); s = "@campusatlaseurope"; d.text((W - 56 - d.textlength(s, font=f), 58), s, font=f, fill=(110, 116, 126))
    return im


def frame_path(k):
    for name, (k0, n) in SEG.items():
        if k0 <= k < k0 + n: return f"{D}/fr/{name}/f_{k - k0:04d}.jpg"


def compose(k):
    t = k / FPS
    img = cv2.imread(frame_path(k)); img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    key = overlay_key(t); ov = overlay(key, round(t, 1) if key[5] is not None else 0.0)
    a = np.asarray(ov)
    alpha = a[..., 3:4].astype(np.uint16)
    rgb = a[..., 2::-1].astype(np.uint16)
    img = ((img.astype(np.uint16) * (255 - alpha) + rgb * alpha) // 255).astype(np.uint8)
    return img


def seg(name):
    k0, n = SEG[name]
    out = f"{D}/seg_{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for k in range(k0, k0 + n): p.stdin.write(compose(k).tobytes())
    p.stdin.close(); p.wait(); print(out)


def audio():
    ev, beds = [], []
    # press
    ev += [(0.05, "whoosh", {"dur": 1.2}, 0.25), (4.4, "whoosh", {"dur": 0.9}, 0.3), (5.4, "metal_hit", {"size": 0.25}, 0.25),
           (13.05, "metal_hit", {"size": 0.35, "hardness": 1.3}, 0.7), (13.07, "thud", {"mass": 2.0}, 0.6), (21.0, "whoosh", {"dur": 1.5}, 0.25)]
    beds += [(0.0, 13.05, "roll", {"speed": 0.25}, 0.10), (13.05, 21.0, "roll", {"speed": 0.08}, 0.05)]
    # gears: one tick per tooth engagement (pinion 20 teeth at 0.25 rev/s on screen = 5 per second); no mesh while exploded
    t = 23.4
    while t < 39.3:
        if not (35.15 < t < 38.85): ev.append((t, "gear_tick", {"size": 0.35}, 0.22))
        t += 0.2
    ev += [(35.1, "whoosh", {"dur": 0.8}, 0.3), (38.8, "metal_hit", {"size": 0.3}, 0.45), (38.85, "gear_tick", {"size": 0.2}, 0.4)]
    beds += [(23.4, 39.3, "roll", {"speed": 0.15}, 0.05)]
    # impact
    ev += [(41.4, "whoosh", {"dur": 2.3}, 0.35), (43.67, "metal_hit", {"size": 0.5, "hardness": 1.4}, 0.6), (43.67, "glass_ping", {"size": 0.15}, 0.5),
           (43.7, "thud", {"mass": 1.0}, 0.5), (43.8, "glass_break", {"dur": 1.6}, 0.45), (47.4, "glass_ping", {"size": 0.4}, 0.12), (57.0, "metal_hit", {"size": 0.7}, 0.25)]
    for i in range(10): ev.append((44.0 + i * 0.27, "glass_ping", {"size": 0.05 + 0.03 * (i % 4)}, 0.08))
    sfx.track(60.0, ev, f"{D}/sfx.wav", beds=beds)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/voice.mp3", "-i", f"{D}/sfx.wav", "-i", f"{D}/cta/voice.mp3", "-filter_complex",
                    "[2:a]atempo=1.12,adelay=56860|56860,aresample=48000[c];"
                    "[0:a]adelay=400|400,aresample=48000[v0];[v0][c]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur=60[v];[1:a]volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,"
                    "atrim=0:60,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{D}/mix.wav"], check=True)
    print("mix.wav")


def final():
    with open(f"{D}/segs.txt", "w") as f:
        for n in SEG: f.write(f"file '{D}/seg_{n}.mp4'\n")
    out = f"{D}/Campus_Atlas_Advanced_Engineering.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{D}/segs.txt", "-i", f"{D}/mix.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "60",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "seg": seg(sys.argv[2])
    elif cmd == "audio": audio()
    elif cmd == "final": final()
    elif cmd == "still":
        for s in sys.argv[2].split(","):
            T = float(s); k = int(T * FPS)
            if not os.path.exists(frame_path(k)):
                name = [n for n, (k0, nn) in SEG.items() if k0 <= k < k0 + nn][0]
                # fall back to a test still of that scene
                img = np.zeros((H, W, 3), np.uint8)
            else:
                img = compose(k)
            if not os.path.exists(frame_path(k)):
                ov = overlay(overlay_key(T), round(T, 1)); a = np.asarray(ov); alpha = a[..., 3:4] / 255.0
                img = (img * (1 - alpha) + a[..., 2::-1] * alpha).astype(np.uint8)
            cv2.imwrite(f"{D}/st/ov_{T:05.1f}.jpg", img)
