"""CAN ONE PERSON SHAKE A 40-TONNE BRIDGE? — composite for CAE-L-20261227-RESONANCE (native Cycles frames, no interpolation).
  python3 composite.py part <n>          -> ../parts/part<n>.mp4  (video only, CRF 14; frames from $FR, default /home/claude/work/fr27)
  python3 composite.py still <t1,t2,..>  -> overlay previews in /home/claude/work/ov27
  python3 composite.py audio             -> /home/claude/work/mix27.wav (voice + natural SFX, 0 % music, -14 LUFS)
  python3 composite.py final             -> /home/claude/work/CAN_ONE_PERSON_SHAKE_A_BRIDGE.mp4
Anchors first: python3 resonance.py anchors /home/claude/work/anchors27.json"""
import sys, os, json, subprocess, functools, io, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
import resonance as S
import glowkit as gk

WORK = "/home/claude/work"; FR = os.environ.get("FR", f"{WORK}/fr27")
FPS, W, H, NF, DUR = 60, 1920, 1080, 8640, 144.0
PARTS = {n: ((n - 1) * 1440, n * 1440 - 1) for n in range(1, 7)}
CY, VI, EM, WH, GR = (0, 229, 255), (190, 140, 255), (0, 245, 160), (240, 244, 248), (150, 158, 170)
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)
WD = S.W["words"]; T = S.WT
AN = json.load(open(f"{WORK}/anchors27.json")) if os.path.exists(f"{WORK}/anchors27.json") else {}
END_T = S.T_CARD
A8 = S.AINF * 1000

LABELS = [(0, 4.2, "MACRO VIEW"), (4.2, S.T_SETUP, "3/4 ORBIT VIEW"), (S.T_SETUP, S.T_PUSH - .5, "MODEL VIEW · MASS ON A SPRING"), (S.T_PUSH - .5, S.T_TAP - .5, "MACRO VIEW · SLOW PUSH"),
          (S.T_TAP - .5, S.T_TEST, "ORBIT VIEW · FREE VIBRATION"), (S.T_TEST, S.T_WHY, "HIGH VIEW · THREE STEPPING RATES"), (S.T_WHY, S.T_BUILD, "MACRO VIEW · SLOW MOTION 1/8"),
          (S.T_BUILD, 80.6, "SIDE VIEW · GROWTH OF THE SWING"), (80.6, S.T_DAMP, "3/4 VIEW · STEADY RESONANCE"), (S.T_DAMP, S.T_ASM1, "EXPLODED VIEW · VISCOUS DAMPER"), (S.T_ASM1, S.T_ON, "CUTAWAY VIEW · VISCOUS DAMPER"),
          (S.T_ON, S.T_LAT, "LOW VIEW · DAMPERS CONNECTED"), (S.T_LAT, S.T_MYTH, "TOP VIEW · SIDEWAYS SWAY"), (S.T_MYTH, S.T_CLOSE, "3/4 VIEW · FLUTTER"), (S.T_CLOSE, END_T, "ORBIT VIEW")]
X100 = "DEFLECTION EXAGGERATED ×100 · numbers true"
EXT = [(0, S.T_SETUP, X100), (S.T_PUSH - .3, S.T_TAP - .5, "DEFLECTION EXAGGERATED ×5000 · numbers true"), (S.T_TAP - .5, S.T_DAMP, X100), (S.T_DAMP, S.T_ON, "DAMPER MODEL · enlarged, not to scale"),
       (S.T_ON, S.T_LAT, X100), (S.T_LAT, S.T_MYTH, "SCHEMATIC MOTION · not calculated"), (S.T_MYTH, S.T_CLOSE, "SCHEMATIC MOTION · not calculated"), (S.T_CLOSE, END_T, X100)]
F = []
def add(t0, t1, pieces, note=None, size=40): F.append((t0, t1, pieces, note, size))
c, v, e, w = CY, VI, EM, WH
add(T("hook", "forty-tonne"), S.T_SETUP, [(r"$m_{deck} = 40\,000\ \mathrm{kg}$", w)], "steel footbridge, span 30 m")
add(T("hook", "two"), S.T_SETUP, [(r"$F_0 = 280\ \mathrm{N}$", e)], "rhythmic part of one person's steps")
add(T("setup", "mass"), 27.4, [(r"$m = 40\,\mathrm{t}\,/\,2 = $", w), (r"$20\,000\ \mathrm{kg}$", c)], "moving mass of the first bending mode", 38)
add(T("setup", "stiffness"), 27.4, [(r"$k = $", w), (r"$3.158\ \mathrm{MN/m}$", c)], "stiffness felt at midspan", 42)
add(T("setup", "sags"), 27.4, [(r"$x_{st} = \frac{F_0}{k} = $", w), (r"$0.0887\ \mathrm{mm}$", e)], "slow push = static sag", 35)
add(T("freq", "rhythm"), S.T_TEST, [(r"$f_0 = \frac{1}{2\pi}\sqrt{\frac{k}{m}}$", w)], "natural frequency", 44)
add(T("freq", "two", 2), S.T_TEST, [(r"$f_0 = $", w), (r"$2.00\ \mathrm{Hz}$", e)], "two cycles every second", 46)
add(40.2, S.T_WHY, [(r"$D(r) = \frac{1}{\sqrt{(1-r^2)^2 + (2\zeta r)^2}}$", w)], "steady response / static sag,  r = f / f₀", 34)
add(S.T_F1, S.T_F2 + 1.6, [(r"$1\ \mathrm{Hz}:\ 1.33\,x_{st} = $", w), (r"$0.118\ \mathrm{mm}$", w)], None, 38)
add(S.T_F3, S.T_WHY, [(r"$3\ \mathrm{Hz}:\ 0.80\,x_{st} = $", w), (r"$0.071\ \mathrm{mm}$", v)], None, 38)
add(S.T_F2 + 1.6, S.T_WHY, [(r"$2\ \mathrm{Hz}:\ \frac{1}{2\zeta} = $", w), (r"$100\,\times$", c)], "limit reached only after many steps", 42)
add(T("why", "force"), S.T_BUILD, [(r"$P = F\,v \geq 0$", w)], "force and velocity: same direction, all the time", 46)
add(T("why", "adds"), S.T_BUILD, [(r"$W = \pi F_0 A$", e), (r"$\mathrm{\ per\ step}$", GR)], "energy gained in one cycle", 44)
add(T("build", "damping"), T("build", "eight") - .3, [(r"$W_{loss} = 2\pi\zeta k A^2$", v)], "grows with A², the gain only with A", 42)
add(T("build", "after"), 85.5, [(r"$A(t) = A_\infty\,(1 - e^{-\zeta\omega_0 t})$", w)], "63 % after 1/(ζω₀) = 15.9 s = 32 steps", 38)
add(T("build", "eight"), S.T_DAMP, [(r"$A_\infty = \frac{F_0}{2\zeta k} = $", w), (r"$8.87\ \mathrm{mm}$", e)], "gain = loss", 34)
add(T("build", "one"), S.T_DAMP, [(r"$8.87 / 0.0887 = $", w), (r"$100$", e)], "damping ratio ζ = 0.5 % (assumed, steel)", 42)
add(T("damper", "piston"), S.T_ON, [(r"$F_d = c\,v$", w)], "ideal viscous damper: resists velocity", 46)
add(T("damper", "ten"), S.T_LAT, [(r"$\zeta:\ 0.5\,\% \rightarrow 5\,\%$", c)], "assumed value with dampers", 42)
add(T("damper", "tenth"), S.T_LAT, [(r"$A:\ 8.87 \rightarrow $", w), (r"$0.887\ \mathrm{mm}$", e)], None, 42)
add(T("damper", "millennium"), S.T_MYTH, [(r"$\mathrm{Millennium\ Bridge,\ London}$", w)], "sideways sway in 2000, reopened in 2002", 34)
add(T("damper", "thirty-seven"), S.T_MYTH, [(r"$37$", e), (r"$\mathrm{\ viscous\ dampers}$", w)], "drawn schematically, not their real positions", 42)
add(T("myth", "tacoma"), S.T_CLOSE, [(r"$\mathrm{Tacoma\ Narrows,\ 1940}$", w)], None, 38)
add(T("myth", "wind"), S.T_CLOSE, [(r"$\mathrm{twist}\ \rightarrow\ \mathrm{wind\ force}\ \rightarrow\ \mathrm{more\ twist}$", c)], "self-excited: no outside rhythm needed", 34)
add(T("myth", "flutter"), S.T_CLOSE, [(r"$\mathrm{FLUTTER}\ \neq\ \mathrm{simple\ resonance}$", e)], None, 36)

NOTES = [(0, S.T_SETUP, "One-mode model of a 30 m simply supported steel bridge · simulation, not a measurement"), (S.T_SETUP, S.T_TEST, "Same first-mode motion shown twice: bridge and equivalent mass on a spring"),
         (S.T_TEST, S.T_WHY, "Three identical bridges · curve: steady-state D(f), peak = 100"), (S.T_WHY, S.T_BUILD, "F = rhythmic part of the step force (body weight removed) · arrows on separate scales"),
         (S.T_BUILD, 80.6, "Growth time compressed (0–60 s) · bounce drawn at 2 Hz · damping value assumed"), (80.6, S.T_DAMP, "One-mode model · damping value assumed, not measured"),
         (S.T_ASM1, S.T_ON, "Oil dots follow volume conservation: narrow gap → faster flow"), (S.T_ON, S.T_LAT, "One-mode model · ζ = 5 % assumed with dampers"),
         (S.T_MYTH, S.T_CLOSE, "Illustration of the mechanism only — not a reconstruction of the 1940 event")]


# ------------------------------------------------------------------ helpers
@functools.lru_cache(None)
def tex_img(s, size, rgb): return Image.open(io.BytesIO(gk._tex_png(s, size, rgb))).convert("RGBA")


@functools.lru_cache(maxsize=64)
def formula_img(idx):
    t0, t1, pieces, note, size = F[idx]; ims = [tex_img(p, int(size * 0.82), col) for p, col in pieces]
    pw = 600; im = Image.new("RGBA", (pw, 118), (0, 0, 0, 0)); total = sum(i.width for i in ims) + 10 * (len(ims) - 1); sc = min(1.0, (pw - 30) / total); x = (pw - total * sc) / 2
    for i in ims:
        j = i.resize((max(1, int(i.width * sc)), max(1, int(i.height * sc))), Image.LANCZOS) if sc < 1 else i
        im.alpha_composite(j, (int(x), max(0, int((44 if note else 56) - j.height / 2)))); x += j.width + 10 * sc
    if note:
        d = ImageDraw.Draw(im); f = fI(20); tw = d.textlength(note, font=f); d.text(((pw - tw) / 2, 86), note, font=f, fill=(172, 180, 192))
    return im


CHUNKS = []; _cur = []
for wd in WD:
    _cur.append(wd)
    if len(_cur) >= 7 or wd["text"][-1] in ".,;:?!" or wd is WD[-1]: CHUNKS.append(_cur); _cur = []


def caption(im, t):
    for i, ch in enumerate(CHUNKS):
        nx = CHUNKS[i + 1][0]["start"] - 0.05 if i + 1 < len(CHUNKS) else 1e9
        if ch[0]["start"] - 0.05 <= t < min(ch[-1]["end"] + 0.3, nx):
            d = ImageDraw.Draw(im); f = fB(44); txt = " ".join(x["text"] for x in ch); tw = d.textlength(txt, font=f); x = (W - tw) / 2; y = 960
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + 60], radius=26, fill=(6, 8, 12, 190))
            for wd in ch:
                d.text((x, y), wd["text"], font=f, fill=CY if wd["start"] <= t <= wd["end"] + 0.1 else WH); x += d.textlength(wd["text"] + " ", font=f)
            return


def anchor(f, name):
    r = AN.get(str(f), {}).get(name)
    if not r or r[2] <= 0 or not (0.02 < r[0] < 0.98 and 0.04 < r[1] < 0.96): return None
    return r[0] * W, r[1] * H


def tag(d, xy, text, col, size=26):
    x, y = xy; f = fB(size); tw = d.textlength(text, font=f); x = min(max(x, tw / 2 + 40), W - tw / 2 - 40); y = min(max(y, 160), 890)
    d.rounded_rectangle([x - tw / 2 - 16, y - 6, x + tw / 2 + 16, y + size + 12], radius=18, fill=(0, 0, 0, 165), outline=col + (200,), width=2); d.text((x - tw / 2, y), text, font=f, fill=col)


def pill(d, xy, s, col, size, fillA=190, r=None):
    ft = fB(size); tw = d.textlength(s, font=ft); x, y = xy; h = size + 18; d.rounded_rectangle([x, y, x + tw + 32, y + h], radius=h // 2, fill=(0, 0, 0, fillA), outline=col + (200,), width=2); d.text((x + 16, y + 6), s, font=ft, fill=col)


def overlay(f):
    t = f / FPS; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); end = t >= END_T
    if not end:
        lab = next((l for a, b, l in LABELS if a <= t < b), None); ex = next((l for a, b, l in EXT if a <= t < b), None)
        if lab: pill(d, (56, 48), lab, CY, 24)
        if ex: pill(d, (56, 104), ex, EM, 21)
    if 0.35 <= t < 3.7:                                        # hook title
        a = int(255 * min(1, (t - .35) / .4, (3.7 - t) / .4)); bd = np.zeros((290, W, 4), np.uint8); prof = np.sin(np.linspace(0, np.pi, 290)) ** .7; bd[..., 3] = (prof[:, None] * 175 * a / 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(bd), (0, 650)); d = ImageDraw.Draw(im)
        for s, y, sz, col in (("CAN ONE PERSON", 690, 76, WH), ("SHAKE A 40-TONNE BRIDGE?", 780, 88, CY)): ft = fB(sz); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, y), s, font=ft, fill=col + (a,))
    def tg(nm, s, col, size=26, dy=0):
        p = anchor(f, nm)
        if p: tag(d, (p[0], p[1] + dy), s, col, size)
    if 4.4 <= t < S.T_SETUP: tg("deck", f"midspan: {S.x_main(t) * 1000:+.1f} mm", EM, 28)
    if S.T_SETUP + 1.4 <= t < S.T_PUSH - .2: tg("block", "m = 20 t", CY, 28, -40)
    if S.T_STIFF <= t < S.T_PUSH - .2: tg("spring", "k = 3.158 MN/m", CY, 28)
    if S.T_PUSH + .3 <= t < 26.6: tg("push", "F₀ = 280 N", EM, 28, -40); tg("pointer", f"sag {abs(S.x_main(t)) * 1000:.4f} mm", EM, 28, 250)
    if S.T_TAP <= t < S.T_TEST:
        n = 2.0 * (t - S.T_TAP); tg("spring", f"{t - S.T_TAP:4.1f} s  ·  {int(n)} cycles", EM, 30)
    if 41.0 <= t < S.T_WHY:
        for nm, t0, s, col in (("b1", S.T_F1, "1 step/s", WH), ("b3", S.T_F3, "3 steps/s", VI), ("b2", S.T_F2, "2 steps/s", CY)):
            if t >= t0: tg(nm, s, col, 24)
        if t >= S.T_F1: tg("p1", "1 Hz", WH, 22)
        if t >= S.T_F3: tg("p3", "3 Hz", VI, 22)
        if t >= S.T_F2: tg("p2", f"2 Hz: {A8 * (1 - math.exp(-S.ZETA * S.W0 * (t - S.T_F2))):.1f} mm", CY, 24)
    if S.T_WHY + .3 <= t < S.T_BUILD:
        tg("aF", "F", EM, 30, -20); tg("aV", "v", VI, 30, -20)
        tag(d, (330, 800), f"energy added: {S.work_why(t):.1f} J", EM, 30)
    if S.T_BUILD + .8 <= t < 84.6:
        A = S.env_build(t) * 1000; ck = S.build_clock(t); gain = math.pi * S.F0_ * A / 1000; loss = 2 * math.pi * S.ZETA * S.K_ * (A / 1000) ** 2
        if t < 80.4: tg("gain", f"gain {gain:.1f} J", EM, 20, -34); tg("loss", f"loss {loss:.1f} J", VI, 20, 6)
        if t < 82: tg("head", f"{min(ck, 60):.0f} s  ·  {A:.2f} mm", CY, 26, -36)
        if S.T_63 <= t < 79.5: tg("p63", "63 % at 15.9 s", WH, 22, 34)
    if S.T_DAMP + .3 <= t < S.T_ASM0 + .3: tg("dpist", "piston with 6 gaps", VI, 26)
    if S.T_ASM1 + .3 <= t < S.T_ON: tg("doil", "oil", CY, 28); tg("drod", "rod", WH, 26, -90)
    if S.T_ON + .3 <= t < S.T_LAT: tg("vd", f"midspan: ±{A8 * (0.1 + 0.9 * math.exp(-S.ZETA_D * S.W0 * (t - S.T_ON))):.2f} mm", EM, 28)
    if S.T_MYTH + .8 <= t < S.T_CLOSE: tg("tw", "wind", CY, 26, -30)
    vis = [i for i, x in enumerate(F) if x[0] <= t < x[1]][-3:]
    if vis and not end and not t < 3.7:
        rows = len(vis); top = 470 - rows * 124 // 2; d.rounded_rectangle([1272, top - 16, 1888, top + rows * 124 + 2], radius=26, fill=(3, 5, 8, 222), outline=CY + (90,), width=2)
        for j, i in enumerate(vis):
            fi = formula_img(i); fd = min(1.0, (t - F[i][0]) / 0.3)
            if fd < 1: a = np.array(fi); a[..., 3] = (a[..., 3] * fd).astype(np.uint8); fi = Image.fromarray(a)
            im.alpha_composite(fi, (1280, top + 124 * j))
    note = next((n for a, b, n in NOTES if a <= t < b), None)
    if note and not end:
        ft = fI(20); tw = d.textlength(note, font=ft); d.rounded_rectangle([W - 70 - tw, 1036, W - 42, 1072], radius=14, fill=(0, 0, 0, 165)); d.text((W - 56 - tw, 1042), note, font=ft, fill=(172, 180, 192))
    if T("close", "right") - .2 <= t < END_T:                  # takeaway title
        t0 = T("close", "right") - .2; a = int(255 * min(1, (t - t0) / .4, (END_T - t) / .4)); bd = np.zeros((300, W, 4), np.uint8); prof = np.sin(np.linspace(0, np.pi, 300)) ** .6; bd[..., 3] = (prof[:, None] * 190 * a / 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(bd), (0, 170)); d = ImageDraw.Draw(im); s = "RIGHT RHYTHM."; ft = fB(92); d.text(((W - d.textlength(s, font=ft)) / 2, 205), s, font=ft, fill=WH + (a,))
        t1 = T("close", "very"); a2 = int(255 * max(0, min(1, (t - t1) / .4, (END_T - t) / .4))); s = "VERY LITTLE DAMPING."; ft = fB(74); d.text(((W - d.textlength(s, font=ft)) / 2, 320), s, font=ft, fill=EM + (a2,))
    if end:
        u = min(1.0, (t - END_T) / .6); a = int(255 * u); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(165 * u)))); d = ImageDraw.Draw(im); b = int(255 * min(1.0, max(0.0, (t - END_T - .8) / .8)))
        def ctr(s, y, ft, col): d.text(((W - d.textlength(s, font=ft)) / 2, y), s, font=ft, fill=col)
        ctr("SMALL PUSHES. RIGHT RHYTHM. BIG SWING.", 230, fB(66), WH + (a,)); ctr("CAMPUS ATLAS EUROPE", 330, fB(46), CY + (a,)); d.line([(W / 2 - 180, 402), (W / 2 + 180, 402)], fill=VI + (a,), width=4)
        ctr("If you enjoyed this, a like and a subscribe", 500, fB(40), WH + (b,)); ctr("help us make the next film. Thank you!", 558, fB(40), EM + (b,))
        s = "LIKE  ·  SUBSCRIBE  ·  SUPPORT"; ft = fB(38); tw = d.textlength(s, font=ft); x = (W - tw) / 2; d.rounded_rectangle([x - 44, 670, x + tw + 44, 744], radius=37, fill=(0, 229, 255, int(b * .9))); d.text((x, 684), s, font=ft, fill=(0, 0, 0, b))
        ctr("Sources: HiVoSS Footbridge Guidelines · OpenStax University Physics Vol. 1 §15.6 · Univ. of Manchester · APS News 2016", 800, fI(24), GR + (b,))
    caption(im, t)
    if not end: ft = fI(22); s = "@campusatlaseurope"; d.text((W - 56 - d.textlength(s, font=ft), 58), s, font=ft, fill=(110, 116, 126))
    return im


def compose(f):
    img = cv2.imread(f"{FR}/f_{f:04d}.jpg")
    if img is None: img = np.zeros((H, W, 3), np.uint8)               # preview only; part() checks that every frame exists
    if img.shape[1] != W: img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    a = np.asarray(overlay(f)); al = a[..., 3:4].astype(np.uint16); rgb = a[..., 2::-1].astype(np.uint16); return ((img.astype(np.uint16) * (255 - al) + rgb * al) // 255).astype(np.uint8)


def part(n, f0=None, f1=None):
    """Whole part, or a sub-range f0..f1 -> part<n>_<f0>_<f1>.mp4 (when a run cannot finish the part)."""
    a, b = PARTS[n]; sub = f0 is not None; f0, f1 = (f0, f1) if sub else (a, b); out = f"{ROOT}/parts/part{n}{f'_{f0}_{f1}' if sub else ''}.mp4"; os.makedirs(os.path.dirname(out), exist_ok=True)
    miss = [f for f in range(f0, f1 + 1) if not os.path.exists(f"{FR}/f_{f:04d}.jpg")]
    if miss: raise SystemExit(f"missing {len(miss)} frames, first {miss[0]}")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), out], stdin=subprocess.PIPE)
    for f in range(f0, f1 + 1): p.stdin.write(compose(f).tobytes())
    p.stdin.close(); p.wait(); print(out)


def audio():
    import sfx
    ev, beds = [], []; E_ = lambda t, n, k, g: ev.append((t, n, k, g))
    def steps(t0, t1, rate, g, first=None):
        x = t0 if first is None else first
        while x < t1: E_(x, "thud", {"mass": 0.25}, g); x += 1 / rate
    steps(0.0, S.T_SETUP - .2, 2, .20, .5)
    E_(4.2, "whoosh", {"dur": 1.2}, .14); E_(S.T_SETUP, "whoosh", {"dur": 1.5}, .22); E_(S.T_SETUP + 1.5, "metal_hit", {"size": .7, "hardness": .6}, .3)
    for x in (S.T_MASS, S.T_STIFF): E_(x, "glass_ping", {"size": .12}, .1)
    for k in range(9): E_(S.T_PUSH + .26 * k, "gear_tick", {"size": .15}, .08)
    E_(S.T_TAP, "metal_hit", {"size": .8, "hardness": .8}, .5)
    for k in range(20): E_(S.T_TAP + .25 + .5 * k, "gear_tick", {"size": .45}, .13 * math.exp(-.5 * k / 15.9))
    E_(S.T_TEST, "whoosh", {"dur": 1.6}, .24); steps(0, S.T_WHY - .2, 1, .16, S.T_F1); steps(0, S.T_F2 + .4, 3, .10, S.T_F3); steps(0, S.T_WHY - .2, 2, .22, S.T_F2)
    E_(S.T_WHY, "whoosh", {"dur": 1.4}, .2); x = math.ceil(2 * S.why_tau(S.T_WHY)) / 2
    while S.T_WHY + (x - S.why_tau(S.T_WHY)) * S.SLOW < S.T_BUILD: E_(S.T_WHY + (x - S.why_tau(S.T_WHY)) * S.SLOW, "thud", {"mass": 1.0}, .3); x += .5
    E_(S.T_BUILD, "whoosh", {"dur": 1.4}, .22); steps(0, 88.0, 2, .15, S.T_BUILD + .5); E_(S.T_63, "glass_ping", {"size": .2}, .14); E_(S.T_END_A, "metal_hit", {"size": .4}, .28); E_(80.6, "whoosh", {"dur": 2.0}, .16)
    E_(S.T_DAMP, "whoosh", {"dur": 1.4}, .24)
    for k in range(5): E_(S.T_ASM0 + .22 * k, "gear_tick", {"size": .3}, .14)
    E_(S.T_ASM1 - .02, "metal_hit", {"size": .5}, .42); beds.append((S.T_ASM1, S.T_ON, "roll", {"speed": .35}, .07))
    E_(S.T_ON, "metal_hit", {"size": .7, "hardness": .8}, .42); steps(0, S.T_LAT, 2, .12, S.T_ON + .5); E_(S.T_LAT, "whoosh", {"dur": 1.4}, .2)
    for i in range(37): E_(S.T_37 + .03 * i, "gear_tick", {"size": .2}, .07)
    E_(S.T_STOP, "metal_hit", {"size": .4}, .25); E_(S.T_MYTH, "whoosh", {"dur": 2.2}, .28); x = S.T_MYTH + 1.6
    while x < S.T_CLOSE - 1: E_(x, "whoosh", {"dur": 2.0}, .10 + .10 * (x - S.T_MYTH) / 15); x += 1.19
    E_(S.T_CLOSE, "whoosh", {"dur": 1.6}, .2); steps(0, S.T_CARD, 2, .16, S.T_CLOSE + .3); E_(T("close", "right") - .2, "metal_hit", {"size": .6, "hardness": 1.1}, .35); E_(S.T_CARD, "metal_hit", {"size": .7, "hardness": .8}, .36); E_(S.T_CARD, "whoosh", {"dur": 1.4}, .2)
    sfx.track(DUR, ev, f"{WORK}/sfx27.wav", beds=beds)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ROOT}/voice/voice.mp3", "-i", f"{WORK}/sfx27.wav", "-filter_complex",
                    f"[0:a]aresample=48000[v];[1:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{WORK}/mix27.wav"], check=True); print("mix27.wav")


def pieces(n):
    """Files that make up part n: part<n>.mp4, or the committed sub-ranges part<n>_<f0>_<f1>.mp4 (must tile the part without gap or overlap)."""
    import glob
    full = f"{ROOT}/parts/part{n}.mp4"
    if os.path.exists(full): return [full]
    r = sorted((int(q[:-4].split("_")[-2]), int(q[:-4].split("_")[-1]), q) for q in glob.glob(f"{ROOT}/parts/part{n}_*_*.mp4")); out, f = [], PARTS[n][0]
    while f <= PARTS[n][1]:
        c = [x for x in r if x[0] == f]
        if not c: raise SystemExit(f"part {n}: no piece starts at frame {f}")
        out.append(c[-1][2]); f = c[-1][1] + 1
    return out


def final():
    out = f"{WORK}/CAN_ONE_PERSON_SHAKE_A_BRIDGE.mp4"
    with open(f"{WORK}/parts27.txt", "w") as fh:
        for n in PARTS: fh.write("".join(f"file '{x}'\n" for x in pieces(n)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/parts27.txt", "-i", f"{WORK}/mix27.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), out], check=True); print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "part": part(int(sys.argv[2]), *[int(x) for x in sys.argv[3:5]])
    elif cmd == "audio": audio()
    elif cmd == "final": final()
    elif cmd == "still":
        os.makedirs(f"{WORK}/ov27", exist_ok=True)
        for s in sys.argv[2].split(","): f = int(round(float(s) * FPS)); cv2.imwrite(f"{WORK}/ov27/ov_{f:04d}.jpg", compose(f))
