"""CAN EMPTY BE STIFFER? — composite: upscale 960x540 Cycles frames (lanczos) -> 1920x1080 60 fps, overlay view labels, hook title,
formulas one at a time in a right side panel (matplotlib mathtext), karaoke captions (cyan highlight), anchored 3D labels,
live readouts and the continuous "Deformation exaggerated x20" tag. Audio mix + end card + final concat in the last run.
  python3 composite.py part <n>            -> ../parts/part<n>.mp4  (video only, CRF 14, frames from FR)
  python3 composite.py still <t1,t2,..>    -> overlay preview stills in /home/claude/work/ov
  python3 composite.py audio               -> /home/claude/work/mix.wav (voice + CTA + natural SFX, 0 % music, loudnorm -14 LUFS)
  python3 composite.py final               -> /home/claude/work/CAN_EMPTY_BE_STIFFER.mp4"""
import sys, os, json, subprocess, functools, io
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
import shaft as S                       # shared timing + load() (imports bpy, builds nothing)
import glowkit as gk

FR = os.environ.get("FR", "/home/claude/work/fr"); WORK = "/home/claude/work"
FPS, W, H, NF = 60, 1920, 1080, 9000
PARTS = {1: (0, 1499), 2: (1500, 2999), 3: (3000, 4499), 4: (4500, 5999), 5: (6000, 7499), 6: (7500, 8999)}
CY, VI, EM, WH, GR = (0, 229, 255), (157, 78, 221), (0, 245, 160), (240, 244, 248), (150, 158, 170)
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)
WD = [w for w in S.W["words"]]
AN = json.load(open(os.path.join(WORK, "anchors.json"))) if os.path.exists(os.path.join(WORK, "anchors.json")) else {}
T = S.WT
END_T = 137.0

# ------------------------------------------------------------------ view labels (mirror shaft.camera_at)
LABELS = [(0, 4.2, "MACRO VIEW"), (4.2, 8.6, "MACRO TRACKING VIEW"), (8.6, 14.0, "SIDE VIEW"), (14.0, 23.4, "360° ORBIT VIEW"),
          (23.4, S.T_CUT + 3.8, "SECTION CUT · EXPLODED VIEW"), (S.T_CUT + 3.8, 45.3, "SECTION VIEW · MAGNIFIED ×3"),
          (45.3, S.T_JS - 1.0, "EXPLODED VIEW · 3/4 ORBIT"), (S.T_JS - 1.0, 70.6, "FRONT VIEW · J COMPARISON"),
          (70.6, S.T_SOLID - 0.3, "3/4 VIEW · EQUAL TORQUE"), (S.T_SOLID - 0.3, S.T_TUBE - 0.3, "MACRO VIEW · SOLID SHAFT"),
          (S.T_TUBE - 0.3, S.T_ENL, "MACRO VIEW · HOLLOW SHAFT"), (S.T_ENL, 91.4, "3/4 VIEW · TRUE-SCALE CHECK"),
          (91.4, S.T_LIM - 0.3, "SECTION VIEW · SHEAR STRESS"), (S.T_LIM - 0.3, S.T_THIN - 0.6, "TOP VIEW · OUTER DIAMETER"),
          (S.T_THIN - 0.6, S.T_CLOSE - 0.4, "SECTION VIEW · 4 mm WALL"), (S.T_CLOSE - 0.4, END_T, "360° ORBIT VIEW")]

# ------------------------------------------------------------------ formulas: (t_on, t_off, [(tex, colour)], note, size)
F = []
def add(t0, t1, pieces, note=None, size=40): F.append((t0, t1, pieces, note, size))
c, v, e, w = CY, VI, EM, WH
add(T("hook", "same"), 13.6, [(r"$L = 500\ \mathrm{mm}$", w), (r"$\mathrm{(both)}$", GR)], "same steel, same length")
add(T("hook", "mass"), 13.6, [(r"$m = \rho A L \approx $", w), (r"$1.776\ \mathrm{kg}$", e)], "both shafts · ρ = 7850 kg/m³")
add(T("hook", "torque"), 13.6, [(r"$T = 50\ \mathrm{N\,m}$", c), (r"$\mathrm{on\ both}$", GR)], "which end rotates less?")
add(T("setup", "clamped"), 23.4, [(r"$\theta(0) = 0$", w)], "fixed end clamped · torque at the free end")
add(T("setup", "half"), 23.4, [(r"$L = 0.5\ \mathrm{m}$", w)])
add(T("setup", "eighty"), 23.4, [(r"$G = 80\ \mathrm{GPa}$", c)], "shear modulus of steel · linear elastic")
add(T("section", "twelve"), 44.8, [(r"$r = 12\ \mathrm{mm}$", c)], "solid shaft")
add(T("section", "twenty"), 44.8, [(r"$R_o = 20\ \mathrm{mm},\ R_i = 16\ \mathrm{mm}$", (190, 140, 255))], "hollow shaft · wall 4 mm")
add(T("section", "twenty", 2), 44.8, [(r"$20^2 - 16^2 = 144 = 12^2$", w)], size=44)
add(T("section", "same"), 44.8, [(r"$A = 144\pi = 452.4\ \mathrm{mm^2}$", e)], "equal area → equal mass", size=40)
add(T("section", "weigh"), 44.8, [(r"$m = 7850 \times 452.4{\times}10^{-6} \times 0.5 = 1.776\ \mathrm{kg}$", w)], size=32)
add(T("polar", "shears"), T("polar", "solid"), [(r"$\gamma(\rho) = \rho\,\frac{d\theta}{dx}$", e)], "shear strain grows with the radius", size=40)
add(T("polar", "longer"), T("polar", "solid"), [(r"$dT = \rho\,\tau\,dA$", w)], "ρ = lever arm of each ring", size=42)
add(T("polar", "polar"), 70.6, [(r"$J = \int\,\rho^2\, dA$", w)], "polar second moment of area", size=32)
add(T("polar", "solid"), 70.6, [(r"$J_s = \frac{\pi r^4}{2} = $", w), (r"$32\,572\ \mathrm{mm^4}$", c)], size=38)
add(T("polar", "tube"), 70.6, [(r"$J_h = \frac{\pi (R_o^4 - R_i^4)}{2} = $", w), (r"$148\,384\ \mathrm{mm^4}$", (190, 140, 255))], size=36)
add(T("polar", "four", 2), 70.6, [(r"$J_h / J_s = 41/9 = $", w), (r"$4.556$", e)], size=42)
add(T("twist", "fifty"), 91.8, [(r"$T = F\,d = 500\ \mathrm{N} \times 0.1\ \mathrm{m} = 50\ \mathrm{N\,m}$", c)], "applied to both levers", size=34)
add(T("twist", "twist"), 91.8, [(r"$\theta = \frac{T\,L}{G\,J}$", w)], "elastic torsion of a circular shaft", size=48)
add(T("twist", "solid"), 91.8, [(r"$\theta_s = \frac{50 \times 0.5}{80{\times}10^9 \times 32\,572{\times}10^{-12}} = $", w), (r"$0.550^\circ$", c)], size=30)
add(T("twist", "tube"), 91.8, [(r"$\theta_h = $", w), (r"$0.121^\circ$", (190, 140, 255)), (r"$\quad (4.56\times\ \mathrm{less})$", GR)], size=38)
add(T("stress", "shear"), 104.0, [(r"$\tau(\rho) = \frac{T\,\rho}{J}$", w)], "linear from the axis to the surface", size=46)
add(T("stress", "eighteen"), 104.0, [(r"$\tau_{s,max} = $", w), (r"$18.42\ \mathrm{MPa}$", e)], size=40)
add(T("stress", "six"), 104.0, [(r"$\tau_h = 5.39 \rightarrow $", w), (r"$6.74\ \mathrm{MPa}$", e)], "inner wall → outer wall", size=40)
add(T("limits", "forty"), 118.6, [(r"$D_o:\ 24\ \mathrm{mm}\ \mathrm{vs}\ 40\ \mathrm{mm}$", w)], "the tube needs more space", size=40)
add(T("limits", "thin"), 118.6, [(r"$t = 4\ \mathrm{mm},\ D/t = 10$", w)], "check local buckling, fatigue and joints separately", size=40)
add(T("close", "torsional"), 128.6, [(r"$k = \frac{GJ}{L}:\ 91.0 \rightarrow 414.4\ \mathrm{N\,m/^\circ}$", e)], "same mass · elastic torsional stiffness", size=36)

NOTES = [(14.0, 23.4, "Ideal linear-elastic torsion · equal T, L, G for both shafts"),
         (S.T_CUT + 3.8, S.T_BAL, "Cross-sections magnified ×3 for readability (true proportions)"),
         (S.T_BAL, 45.3, "Equal-arm balance · slices of equal thickness, same steel → settles level"),
         (45.3, 70.6, "Ring brightness ~ ρ²: the weight of each ring in J"),
         (91.8, S.T_LIM - 0.3, "Arrow length proportional to τ on one common scale (18.42 MPa = longest)"),
         (S.T_LIM - 0.3, S.T_THIN - 0.6, "Stiffness comparison only — not a strength or safety rating"),
         (S.T_THIN - 0.6, S.T_CLOSE - 0.4, "Schematic: oval wall shape as a buckling example — not calculated for this tube")]


# ------------------------------------------------------------------ helpers
@functools.lru_cache(None)
def tex_img(s, size, rgb): return Image.open(io.BytesIO(gk._tex_png(s, size, rgb))).convert("RGBA")


@functools.lru_cache(maxsize=64)
def formula_img(idx):
    t0, t1, pieces, note, size = F[idx]
    ims = [tex_img(p, int(size * 0.82), col) for p, col in pieces]
    pw = 600; im = Image.new("RGBA", (pw, 118), (0, 0, 0, 0))
    total = sum(i.width for i in ims) + 10 * (len(ims) - 1); sc = min(1.0, (pw - 30) / total)
    x = (pw - total * sc) / 2
    for i in ims:
        j = i.resize((max(1, int(i.width * sc)), max(1, int(i.height * sc))), Image.LANCZOS) if sc < 1 else i
        im.alpha_composite(j, (int(x), int(44 - j.height / 2))); x += j.width + 10 * sc
    if note:
        d = ImageDraw.Draw(im); f = fI(20); tw = d.textlength(note, font=f); d.text(((pw - tw) / 2, 84), note, font=f, fill=GR)
    return im


CHUNKS = []
_cur = []
for wd in WD:
    _cur.append(wd)
    if len(_cur) >= 7 or wd["text"][-1] in ".,;:?!" or wd is WD[-1]: CHUNKS.append(_cur); _cur = []


def caption(im, t):
    for ch in CHUNKS:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            d = ImageDraw.Draw(im); f = fB(44); txt = " ".join(x["text"] for x in ch); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 968
            d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + 60], radius=26, fill=(6, 8, 12, 190))
            for wd in ch:
                d.text((x, y), wd["text"], font=f, fill=CY if wd["start"] <= t <= wd["end"] + 0.1 else WH)
                x += d.textlength(wd["text"] + " ", font=f)
            return


def anchor(f, name):
    r = AN.get(str(f), {}).get(name)
    if not r or r[2] <= 0 or not (0.03 < r[0] < 0.97 and 0.05 < r[1] < 0.95): return None
    return r[0] * W, r[1] * H


def tag(d, xy, text, col, size=26):
    x, y = xy; f = fB(size); tw = d.textlength(text, font=f)
    x = min(max(x, tw / 2 + 40), W - tw / 2 - 40)        # keep the pill inside the frame
    d.rounded_rectangle([x - tw / 2 - 16, y - 6, x + tw / 2 + 16, y + size + 12], radius=18, fill=(0, 0, 0, 150), outline=col + (200,), width=2)
    d.text((x - tw / 2, y), text, font=f, fill=col)


def overlay(f):
    t = f / FPS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    end = t >= END_T
    lab = next((l for a, b, l in LABELS if a <= t < b), None)
    if lab and not end:
        ft = fB(24); tw = d.textlength(lab, font=ft)
        d.rounded_rectangle([56, 48, 56 + tw + 34, 92], radius=22, outline=CY + (200,), width=2, fill=(0, 0, 0, 185)); d.text((73, 56), lab, font=ft, fill=CY)
    ld = S.load(t)
    if ld > 0.02 and not end:   # continuous whenever the twist is enlarged
        ex = S.exag(t); s = "DEFORMATION EXAGGERATED ×20 · numbers true" if ex > 19.9 else "DEFORMATION ×1 · TRUE SCALE" if ex < 1.05 else f"DEFORMATION EXAGGERATED ×{ex:.1f}"; ft = fB(22); tw = d.textlength(s, font=ft)
        d.rounded_rectangle([56, 104, 56 + tw + 30, 142], radius=19, fill=(0, 0, 0, 190), outline=EM + (190,), width=2); d.text((71, 110), s, font=ft, fill=EM)
    if 0.5 <= t < 6.0:          # hook title
        a = int(255 * min(1, (t - 0.5) / 0.4, (6.0 - t) / 0.5))
        band = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); bd = np.zeros((260, W, 4), np.uint8)
        prof = np.sin(np.linspace(0, np.pi, 260)) ** 0.8; bd[..., 3] = (prof[:, None] * 150 * a / 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(bd), (0, 100)); d = ImageDraw.Draw(im)
        s = "CAN EMPTY BE STIFFER?"; ft = fB(92); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, 150), s, font=ft, fill=WH + (a,))
        s2 = "SOLID vs HOLLOW SHAFT · SAME STEEL · SAME MASS"; f2 = fB(34); tw = d.textlength(s2, font=f2); d.text(((W - tw) / 2, 262), s2, font=f2, fill=CY + (a,))
    # anchored shaft tags (bench shots)
    if 8.6 <= t < 23.4 or 70.6 <= t < S.T_SOLID - 0.3:
        for nm, txt, col in (("mid_s", "SOLID · r = 12 mm", CY), ("mid_h", "HOLLOW · 20 / 16 mm", (190, 140, 255))):
            p = anchor(f, nm if t < 24 else nm.replace("mid", "fr"))
            if p: tag(d, p, txt, col)
    if S.T_SOLID - 0.3 <= t < 91.2:          # live twist readouts (true values)
        for nm, th, col, name, a_, b_ in (("dig_s", 0.549703, CY, "θ solid", 0, S.T_TUBE - 0.3), ("dig_h", 0.120666, (190, 140, 255), "θ hollow", S.T_TUBE - 0.3, S.T_ENL), ("dig_s", 0.549703, CY, "θ solid", S.T_ENL, 999), ("dig_h", 0.120666, (190, 140, 255), "θ hollow", S.T_ENL, 999)):
            p = anchor(f, nm) if a_ <= t < b_ else None
            if p: tag(d, (p[0], p[1]), f"{name} = {th * ld:.3f}°", col, 30)
    if S.T_CUT + 3.8 <= t < 45.3:
        for nm, txt, col, t0 in (("r_s", "r = 12 mm", WH, T("section", "twelve")), ("ro_h", "Ro = 20 mm", WH, T("section", "twenty")), ("ri_h", "Ri = 16 mm", WH, T("section", "sixteen"))):
            p = anchor(f, nm)
            if p and t >= t0 and t < T("section", "same"): tag(d, p, txt, col, 24)
        if t >= S.T_SW0:                                   # live swept area (same angle -> same area)
            full = t >= S.T_SW1; txt = "A = 144π mm²" if full else f"A = {452.389 * S.sweep(t):5.1f} mm²"
            for nm in ("slice_s", "hole_h"):
                p = anchor(f, nm)
                if p: tag(d, p, txt, EM, 28)
    if S.T_JS - 0.3 <= t < 70.6:
        for nm, txt, col, t0 in (("bar_s", "Jₛ = 32 572 mm⁴", CY, S.T_JS), ("bar_h", "Jₕ = 148 384 mm⁴ (×4.556)", (190, 140, 255), S.T_JH)):
            p = anchor(f, nm)
            if p and t >= t0: tag(d, (p[0] - (90 if nm == "bar_h" else 0), p[1] - 52), txt, col, 26)
    if 91.8 <= t < S.T_LIM - 0.3:
        for nm, txt, col, t0 in (("slice_s", "τmax = 18.42 MPa", EM, S.T_STRESS + 0.8), ("hole_h", "τ = 5.39 → 6.74 MPa", EM, S.T_ST_TUBE - 0.6)):
            p = anchor(f, nm)
            if p and t >= t0: tag(d, p, txt, col, 28)
    if S.T_LIM - 0.3 <= t < S.T_THIN - 0.6:
        for nm, txt, col, t0 in (("end_s", "Ø 24 mm", CY, T("limits", "twenty-four") - 0.3), ("end_h", "Ø 40 mm", (190, 140, 255), T("limits", "forty") - 0.3)):
            p = anchor(f, nm)                              # each tag appears together with its diameter arrow, not during the camera move
            if p and t >= t0: tag(d, p, txt, col, 30)
    if S.T_THIN + 0.2 <= t < 118.0:
        p = anchor(f, "wall_h")
        if p: tag(d, p, "wall t = 4 mm", EM, 28)
    # formulas: newest three, side panel on the right
    vis = [i for i, x in enumerate(F) if x[0] <= t < x[1]][-3:]
    if vis and not end:
        rows = len(vis); top = 470 - rows * 124 // 2
        d.rounded_rectangle([1272, top - 16, 1888, top + rows * 124 + 2], radius=26, fill=(0, 0, 0, 165), outline=CY + (60,), width=2)
        for j, i in enumerate(vis):
            fi = formula_img(i); fd = min(1.0, (t - F[i][0]) / 0.3)
            if fd < 1:
                a = np.array(fi); a[..., 3] = (a[..., 3] * fd).astype(np.uint8); fi = Image.fromarray(a)
            im.alpha_composite(fi, (1280, top + 124 * j))
    note = next((n for a, b, n in NOTES if a <= t < b), None)
    if note and not end:
        ft = fI(22); tw = d.textlength(note, font=ft); d.rounded_rectangle([W - 70 - tw, 1032, W - 42, 1072], radius=14, fill=(0, 0, 0, 165)); d.text((W - 56 - tw, 1040), note, font=ft, fill=(160, 166, 176))
    if 128.6 <= t < END_T:     # takeaway title
        a = int(255 * min(1, (t - 128.6) / 0.5, (END_T - t) / 0.4))
        bd = np.zeros((300, W, 4), np.uint8); prof = np.sin(np.linspace(0, np.pi, 300)) ** 0.6; bd[..., 3] = (prof[:, None] * 205 * a / 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(bd), (0, 262)); d = ImageDraw.Draw(im)
        s = "SAME MASS."; ft = fB(96); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, 292), s, font=ft, fill=WH + (a,))
        s = "4.56× TORSIONAL STIFFNESS."; ft = fB(70); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, 414), s, font=ft, fill=EM + (a,))
    if end:
        u = min(1.0, (t - END_T) / 0.6); a = int(255 * u)
        dim = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * u))); im.alpha_composite(dim); d = ImageDraw.Draw(im)
        s = "CAN EMPTY BE STIFFER? YES — IN TORSION."; ft = fB(66); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, 250), s, font=ft, fill=WH + (a,))
        s = "CAMPUS ATLAS EUROPE"; ft = fB(46); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, 350), s, font=ft, fill=CY + (a,))
        d.line([(W / 2 - 180, 422), (W / 2 + 180, 422)], fill=VI + (a,), width=4)
        b = int(255 * min(1.0, max(0.0, (t - END_T - 0.8) / 0.8)))
        for j, (s, col) in enumerate((("If you learned something, a like and a subscribe", WH), ("help us make the next engineering film. Thank you!", EM))):
            ft = fB(40); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, 520 + j * 58), s, font=ft, fill=col + (b,))
        s = "LIKE  ·  SUBSCRIBE  ·  SUPPORT"; ft = fB(38); tw = d.textlength(s, font=ft); x = (W - tw) / 2
        d.rounded_rectangle([x - 44, 690, x + tw + 44, 764], radius=37, fill=(0, 229, 255, int(b * 0.9))); d.text((x, 704), s, font=ft, fill=(0, 0, 0, b))
        s = "Source: MIT 3.11 Mechanics of Materials — Torsion notes"; ft = fI(24); tw = d.textlength(s, font=ft); d.text(((W - tw) / 2, 820), s, font=ft, fill=GR + (b,))
    caption(im, t)
    if not end:
        ft = fI(22); s = "@campusatlaseurope"; d.text((W - 56 - d.textlength(s, font=ft), 58), s, font=ft, fill=(110, 116, 126))
    return im


def compose(f):
    img = cv2.imread(f"{FR}/f_{f:04d}.jpg")
    if img is None: img = np.zeros((540, 960, 3), np.uint8)          # preview only; part() checks that every frame exists
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    a = np.asarray(overlay(f)); alpha = a[..., 3:4].astype(np.uint16); rgb = a[..., 2::-1].astype(np.uint16)
    return ((img.astype(np.uint16) * (255 - alpha) + rgb * alpha) // 255).astype(np.uint8)


def part(n):
    f0, f1 = PARTS[n]; out = f"{ROOT}/parts/part{n}.mp4"; os.makedirs(os.path.dirname(out), exist_ok=True)
    miss = [f for f in range(f0, f1 + 1) if not os.path.exists(f"{FR}/f_{f:04d}.jpg")]
    if miss: raise SystemExit(f"missing {len(miss)} frames, first {miss[0]}")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), out], stdin=subprocess.PIPE)
    for f in range(f0, f1 + 1): p.stdin.write(compose(f).tobytes())
    p.stdin.close(); p.wait(); print(out)


def audio():
    """Natural event-synced SFX (studio/sfx.py) under the assembled voice (voice/voice.mp3 incl. CTA). 0 % music."""
    import sfx
    ev, beds = [], []
    def ticks(t0, t1, step=0.22, size=0.22, g=0.16):
        x = t0
        while x < t1: ev.append((x, "gear_tick", {"size": size}, g)); x += step
    # hook: load ramp (ratchet), full load clunk, release
    ev += [(0.05, "whoosh", {"dur": 1.4}, 0.22), (S.T_LOAD_ON1, "metal_hit", {"size": 0.25}, 0.30)]
    ticks(S.T_LOAD_ON1, S.T_LOAD_FULL1); ev.append((S.T_LOAD_FULL1, "metal_hit", {"size": 0.35, "hardness": 1.2}, 0.45))
    ev += [(4.2, "whoosh", {"dur": 0.9}, 0.18), (8.6, "whoosh", {"dur": 0.9}, 0.18)]
    ticks(S.T_LOAD_OFF1, S.T_LOAD_ZERO1, 0.3, 0.18, 0.12); ev.append((S.T_LOAD_ZERO1, "metal_hit", {"size": 0.25}, 0.25))
    ev.append((14.2, "whoosh", {"dur": 2.5}, 0.14)); beds.append((14.0, 23.4, "roll", {"speed": 0.12}, 0.04))
    # section cut + flight to the stage
    ev += [(S.T_CUT + 0.3, "metal_hit", {"size": 0.3, "hardness": 1.4}, 0.45), (S.T_CUT + 0.35, "whoosh", {"dur": 2.6}, 0.30), (S.T_CUT + 3.3, "thud", {"mass": 0.6}, 0.35)]
    for t0 in (T("section", "twelve"), T("section", "twenty"), T("section", "sixteen"), T("section", "same")):
        ev.append((t0, "glass_ping", {"size": 0.12}, 0.10))
    # area sweep (soft ratchet), balance (contact, damped swing creaks), balance leaves
    ticks(S.T_SW0, S.T_SW1, 0.18, 0.12, 0.08); ev += [(S.T_SW1, "glass_ping", {"size": 0.2}, 0.12), (S.T_BAL - 1.2, "whoosh", {"dur": 1.2}, 0.2), (S.T_BAL, "metal_hit", {"size": 0.35}, 0.35)]
    for k in range(4): ev.append((S.T_BAL + 0.4 + 0.806 * k, "gear_tick", {"size": 0.35}, 0.16 * 0.6 ** k))
    ev.append((44.7, "whoosh", {"dur": 1.2}, 0.16))
    for k in range(6): ev.append((T("polar", "shears") - 0.6 + 0.1 * k, "gear_tick", {"size": 0.15}, 0.08))
    # true-scale check: twist display runs x20 -> x1 -> x20
    ticks(87.0, 88.2, 0.12, 0.15, 0.1); ticks(90.1, 91.3, 0.12, 0.15, 0.1); ev.append((88.2, "metal_hit", {"size": 0.2}, 0.18))
    # outer diameters, wall ovalisation
    ev += [(T("limits", "forty") - 0.2, "glass_ping", {"size": 0.15}, 0.12), (T("limits", "twenty-four") - 0.2, "glass_ping", {"size": 0.15}, 0.12), (T("limits", "buckle"), "metal_hit", {"size": 0.7, "hardness": 0.6}, 0.22), (116.8, "metal_hit", {"size": 0.5, "hardness": 0.6}, 0.16)]
    # exploded rings, J bars, reassembly, return
    ev.append((S.T_EXPL0, "whoosh", {"dur": 1.6}, 0.26))
    for k in range(7): ev.append((S.T_EXPL0 + 0.25 * k, "gear_tick", {"size": 0.3}, 0.14))
    ev += [(S.T_JS - 0.3, "whoosh", {"dur": 1.4}, 0.18), (S.T_JH - 0.3, "whoosh", {"dur": 1.4}, 0.2), (S.T_REASM1, "metal_hit", {"size": 0.4}, 0.4), (70.0, "whoosh", {"dur": 1.4}, 0.25)]
    beds += [(S.T_JS - 0.3, S.T_JS + 1.2, "roll", {"speed": 0.3}, 0.06), (S.T_JH - 0.3, S.T_JH + 1.2, "roll", {"speed": 0.3}, 0.06)]
    # equal-torque test
    ev.append((S.T_LOAD_ON2, "metal_hit", {"size": 0.25}, 0.3)); ticks(S.T_LOAD_ON2, S.T_LOAD_FULL2, 0.22, 0.24, 0.18)
    ev += [(S.T_LOAD_FULL2, "metal_hit", {"size": 0.4, "hardness": 1.2}, 0.5), (S.T_SOLID - 0.3, "whoosh", {"dur": 1.0}, 0.16), (S.T_TUBE - 0.3, "whoosh", {"dur": 1.0}, 0.16), (S.T_ENL, "whoosh", {"dur": 1.4}, 0.2)]
    # stress: slices out again, arrows grow
    ev += [(91.2, "whoosh", {"dur": 2.0}, 0.26), (93.4, "thud", {"mass": 0.5}, 0.3), (S.T_STRESS + 0.8, "glass_ping", {"size": 0.15}, 0.12), (S.T_ST_TUBE - 0.6, "glass_ping", {"size": 0.15}, 0.12)]
    # limits + close + end card
    ev += [(S.T_LIM - 0.3, "whoosh", {"dur": 1.6}, 0.24), (S.T_THIN - 0.6, "whoosh", {"dur": 1.2}, 0.18), (S.T_CLOSE - 0.4, "whoosh", {"dur": 2.2}, 0.2),
           (128.6, "metal_hit", {"size": 0.6, "hardness": 1.1}, 0.45), (128.62, "thud", {"mass": 1.2}, 0.35), (END_T, "whoosh", {"dur": 1.2}, 0.2), (END_T + 0.8, "metal_hit", {"size": 0.5}, 0.22)]
    beds.append((S.T_CLOSE, END_T, "roll", {"speed": 0.1}, 0.035))
    sfx.track(150.0, ev, f"{WORK}/sfx.wav", beds=beds)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ROOT}/voice/voice.mp3", "-i", f"{WORK}/sfx.wav", "-filter_complex",
                    "[0:a]aresample=48000[v];[1:a]aresample=48000,volume=0.32[s];[v][s]amix=inputs=2:duration=first:normalize=0,atrim=0:150,"
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{WORK}/mix.wav"], check=True)
    print("mix.wav")


def final():
    out = f"{WORK}/CAN_EMPTY_BE_STIFFER.mp4"
    with open(f"{WORK}/parts.txt", "w") as fh:
        for n in PARTS: fh.write(f"file '{ROOT}/parts/part{n}.mp4'\n")
    src = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/parts.txt"]
    v = ["-c:v", "libx264", "-preset", "slow", "-b:v", "4850k", "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-r", "60", "-passlogfile", f"{WORK}/x264"]   # two-pass, file < 95 MB (GitHub limit 100 MB)
    subprocess.run(src + ["-map", "0:v", *v, "-pass", "1", "-an", "-f", "null", "/dev/null"], check=True)
    subprocess.run(src + ["-i", f"{WORK}/mix.wav", "-map", "0:v", "-map", "1:a", *v, "-pass", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", "150", out], check=True)
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "part": part(int(sys.argv[2]))
    elif cmd == "audio": audio()
    elif cmd == "final": final()
    elif cmd == "still":
        os.makedirs(f"{WORK}/ov", exist_ok=True)
        for s in sys.argv[2].split(","):
            f = int(round(float(s) * FPS)); cv2.imwrite(f"{WORK}/ov/ov_{float(s):06.2f}.jpg", compose(f))
