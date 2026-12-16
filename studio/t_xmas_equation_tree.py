"""Shareable greeting: a golden Christmas tree built from famous equations (rendered with matplotlib mathtext), snow, star.
Original arrangement/selection; idea inspired by the 'formula tree' genre (REFERENCES R3)."""
import io, math, random, subprocess, sys
import numpy as np, cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd = sys.argv[1] if len(sys.argv) > 1 else "."
ROWS = [[r"$\pi$"], [r"$e^{i\pi}+1=0$"], [r"$a^2+b^2=c^2$"], [r"$\varphi=\frac{1+\sqrt{5}}{2}$", r"$i^2=-1$"],
        [r"$E=mc^2$", r"$F=ma$", r"$\sin^2x+\cos^2x=1$"], [r"$\sum_{n=1}^{\infty}\frac{1}{2^n}=1$", r"$V-E+F=2$"],
        [r"$\frac{d}{dx}e^x=e^x$", r"$\int_0^1 2x\,dx=1$", r"$A=\pi r^2$"],
        [r"$x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}$", r"$\binom{n}{k}=\frac{n!}{k!(n-k)!}$"],
        [r"$\sum_{n=1}^{\infty}\frac{1}{n^2}=\frac{\pi^2}{6}$", r"$PV=nRT$", r"$\lim_{n\to\infty}(1+\frac{1}{n})^n=e$"],
        [r"$\nabla\cdot\vec{E}=\frac{\rho}{\varepsilon_0}$", r"$\Delta x\,\Delta p\geq\frac{\hbar}{2}$", r"$c=\lambda f$", r"$(a+b)^2=a^2+2ab+b^2$"]]
def render(tex, size):
    fig = plt.figure(figsize=(0.01, 0.01), dpi=100); fig.text(0, 0, tex, fontsize=size, color=(1, 0.85, 0.45))
    buf = io.BytesIO(); fig.savefig(buf, dpi=100, transparent=True, bbox_inches="tight", pad_inches=0.05); plt.close(fig)
    im = Image.open(buf).convert("RGBA"); return im
TOP, BOT = 470, 1300
SP = []
for i, row in enumerate(ROWS):
    y = TOP + (BOT - TOP) * (i + 0.5) / len(ROWS)
    width = 200 + (1000 - 200) * (i + 0.5) / len(ROWS)
    imgs = [render(t, 40 if i < 3 else 34) for t in row]
    tot = sum(im.width for im in imgs); gap = max(10, (width - tot) / max(1, len(imgs)))
    x = 540 - (tot + gap * (len(imgs) - 1)) / 2
    for im in imgs:
        s = min(1.0, (width / len(imgs) - 10) / im.width)
        im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        SP.append((i, int(x), int(y - im2.height / 2), im2)); x += im.width * s + gap
VDUR = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{wd}/voice.mp3"]))
DUR = max(16.0, VDUR + 3.0)
BUILD = (0.0, 6.0)
rnd = random.Random(11)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.2, 3.0), rnd.uniform(25, 80)) for _ in range(80)]
SPARK = []
for _ in range(420):
    v = rnd.random(); y = TOP + (BOT - TOP + 40) * v; half = 60 + 440 * v
    SPARK.append((540 + rnd.uniform(-half, half), y, rnd.choice([(255, 210, 120), (255, 90, 90), (120, 255, 150), (255, 255, 255)]), rnd.uniform(0, 6.3)))

def frame(t):
    base = np.zeros((H, W, 3), np.uint8); base[:] = (12, 8, 6)
    for x, y, c, ph in SPARK:
        a = 0.5 + 0.5 * math.sin(t * 3 + ph); r = 2 + 3 * a
        cv2.circle(base, (int(x), int(y)), int(r), (int(c[2] * a), int(c[1] * a), int(c[0] * a)), -1, cv2.LINE_AA)
    im = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB))
    nrows = len(ROWS)
    for i, x, y, spr in SP:
        appear = BUILD[0] + (BUILD[1] - BUILD[0]) * i / nrows
        if t < 0.05 or t >= appear:   # frame 0 shows the whole tree (cover)
            k = 1.0 if t < 0.05 else ease((t - appear) / 0.5)
            if k < 1: spr = Image.eval(spr, lambda p: int(p * k)) if False else spr
            a = spr.split()[3].point(lambda p: int(p * k)); s2 = spr.copy(); s2.putalpha(a)
            im.paste(s2, (x, y), s2)
    arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    # star
    rr = 46 + 6 * math.sin(4 * t); pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5; q = rr if k % 2 == 0 else rr * 0.45
        pts.append((540 + q * math.cos(ang), TOP - 60 + q * math.sin(ang)))
    cv2.fillPoly(arr, [np.array(pts, np.int32)], (80, 215, 255), cv2.LINE_AA)
    small = cv2.resize(arr, (W // 4, H // 4), interpolation=cv2.INTER_AREA); arr = cv2.add(arr, cv2.addWeighted(cv2.resize(cv2.GaussianBlur(small, (0, 0), 5), (W, H)), 1.8, arr, 0, 0))
    for x, y, r, sp in SNOW:
        yy = (y + sp * t) % H; cv2.circle(arr, (int(x + 10 * math.sin(t + y)), int(yy)), int(r), (235, 235, 245), -1, cv2.LINE_AA)
    im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    def ct(y, s, f, col):
        tw = d.textlength(s, font=f); d.text(((W - tw) / 2 + 3, y + 3), s, font=f, fill=(0, 0, 0)); d.text(((W - tw) / 2, y), s, font=f, fill=col)
    ct(250, "A tree made of famous equations", font("Bold", 56), (255, 255, 255))
    ct(318, "How many can you name?", font("Bold", 70), (255, 210, 90))
    if t >= VDUR - 3.2:
        u = ease((t - VDUR + 3.2) / 0.6)
        ct(1340, "Send it to a friend who survived maths class", font("Bold", 42), tuple(int(c * u) for c in (255, 255, 255)))
        ct(1400, "Merry Christmas! 🎄".replace(" 🎄", ""), font("Bold", 64), tuple(int(c * u) for c in (255, 90, 90)))
    tw = d.textlength("@campusatlaseurope", font=font("Medium", 30)); d.text(((W - tw) / 2, 1515), "@campusatlaseurope", font=font("Medium", 30), fill=(220, 210, 190))
    return im

if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    bells = [(BUILD[0] + (BUILD[1] - BUILD[0]) * i / len(ROWS), 523 * 2 ** (i / 12 * 2), 0.14) for i in range(len(ROWS))]
    m = synth(DUR, bells, chord_at=VDUR - 2.5, base=130.81, pad_level=0.04, path=f"{wd}/m.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice.mp3", "-i", m, "-filter_complex",
                    "[1:a]adelay=600|600[v];[2:a]volume=0.4[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", f"{wd}/eqtree.mp4"], check=True)
    for s in (0.0, 3.0, 8.0, DUR - 1):
        frame(s).save(f"{wd}/st_{int(s*10):03d}.png")
    print(DUR)
