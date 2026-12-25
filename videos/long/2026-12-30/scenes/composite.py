"""WHAT DOES A WING REALLY DO? — composite for CAE-L-20261230-WING (native Cycles frames at 960x540, lanczos upscale to 1920x1080, no interpolation).
  python3 composite.py part <n> [f0 f1]  -> ../parts/part<n>[_f0_f1].mp4  (video only, CRF 14; frames from $FR, default /home/claude/work/fr30)
  python3 composite.py still <t1,t2,..>  -> overlay previews in /home/claude/work/ov30
  python3 composite.py audio             -> /home/claude/work/mix30.wav (voice + natural SFX, 0 % music, -14 LUFS)   [last-part run]
  python3 composite.py final             -> /home/claude/work/WHAT_DOES_A_WING_REALLY_DO.mp4                        [last-part run]
Anchors first: python3 wing.py anchors /home/claude/work/anchors30.json <f0> <f1>
Overlay text is written for the sections that exist in wing.py (hook + setup); later runs add their sections to F / LABELS / NOTES / overlay()."""
import sys, os, json, subprocess, functools, io, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
import wing as S
import glowkit as gk

WORK = "/home/claude/work"; FR = os.environ.get("FR", f"{WORK}/fr30")
FPS, W, H, NF, DUR = 60, 1920, 1080, 8160, 136.0
PARTS = {n: ((n - 1) * 1360, n * 1360 - 1) for n in range(1, 7)}
CY, VI, EM, WH, GR = (0, 229, 255), (190, 140, 255), (0, 245, 160), (240, 244, 248), (150, 158, 170)
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)
WD = S.W["words"]; T = S.WT
AN = json.load(open(f"{WORK}/anchors30.json")) if os.path.exists(f"{WORK}/anchors30.json") else {}
END_T = 124.4

LABELS = [(a, (S.SHOTS[i + 1][0] if i + 1 < len(S.SHOTS) else END_T), l) for i, (a, l) in enumerate(S.SHOTS) if l]
EXT = [(0, S.T_SETUP, "SLOW MOTION ×1/40 · computed 2D ideal flow"), (S.T_69 + 1.1, S.T_NORMAL - 0.3, "SCALE READOUT · instrument model"),
       (S.T_NORMAL - 0.3, S.T_FLOW, "TRUE PROPORTION · 101 325 : 674"), (S.T_SIXTY - 0.3, S.T_PRESS, "SLOW MOTION ×1/40 · aircraft body hidden"),
       (S.RACE_T0 - 0.4, S.T_NEWTON, "SLOW MOTION ×1/100 · aircraft body hidden"),
       (S.T_PRESS, S.T_MYTH, "ARROWS 0.3 m per 1000 Pa · violet: below free-air pressure · green: above"),
       (S.T_NEWTON, S.T_FOR - 0.3, "ARROWS: vertical air speed, 0.3 m per 1 m/s · tracers SLOW MOTION ×1/40"),
       (S.T_FOR - 0.3, S.T_SAME, "BARS 1 m per 1000 N/m · arrows: vertical air speed"),
       (S.T_SAME, S.T_LIMITS, "ARROWS 0.3 m per 1000 Pa · BARS 1 m per 1000 N/m"),
       (S.T_SKIN, S.T_TIPS - 0.05, "2D FLOW DRAWN AT THE TIP · body hidden · SLOW MOTION ×1/40"),
       (S.T_TIPS - 0.05, S.T_REAL - 0.5, "TIP VORTICES: SCHEMATIC, NOT CALCULATED"),
       (S.T_REAL - 0.5, S.T_CLOSE, "STALL: SCHEMATIC, NOT CALCULATED · body hidden"),
       (S.T_CLOSE, S.T_DOWN - .9, "SLOW MOTION ×1/40 · computed 2D ideal flow")]
F = []
def add(t0, t1, pieces, note=None, size=40): F.append((t0, t1, pieces, note, size))
c, v, e, w = CY, VI, EM, WH
add(S.T_TONNE, S.T_SETUP, [(r"$m = 1100\ \mathrm{kg}$", w)], "generic light aircraft (own design)", 44)
add(S.WT("hook", "tonnes"), S.T_SETUP, [(r"$W = mg = $", w), (r"$10\,791\ \mathrm{N}$", v)], "level flight: lift L = W", 42)
add(S.T_PCT, S.T_SETUP, [(r"$\frac{\Delta p}{p_{atm}} = \frac{674}{101\,325} = $", w), (r"$0.67\,\%$", e)], "average pressure difference, bottom minus top", 34)
add(S.T_16, 27.4, [(r"$S = 10\ \mathrm{m} \times 1.6\ \mathrm{m} = $", w), (r"$16\ \mathrm{m}^2$", c)], "rectangular wing, 16 panels of 1 m²", 40)
add(S.T_69, 27.4, [(r"$\frac{1100\ \mathrm{kg}}{16\ \mathrm{m}^2} = $", w), (r"$68.75\ \mathrm{kg/m^2}$", c)], "average over the wing", 40)
add(S.T_674, 27.4, [(r"$p = \frac{W}{S} = \frac{10\,791\ \mathrm{N}}{16\ \mathrm{m}^2} = $", w), (r"$674\ \mathrm{Pa}$", e)], "1 Pa = 1 N per m²", 36)
add(S.T_NORMAL, 27.4, [(r"$p_{atm} = 101\,325\ \mathrm{Pa}$", v)], "sea-level standard atmosphere", 40)
add(S.T_150, 27.4, [(r"$\frac{101\,325}{674} = $", w), (r"$150$", e)], None, 44)

add(S.T_SIXTY, S.T_PRESS, [(r"$U = 60\ \mathrm{m/s}$", w)], "free air, sea level: ρ = 1.225 kg/m³", 44)
add(S.T_77 - 0.4, S.T_PRESS, [(r"$v_{max,\,top} = $", w), (r"$76.8\ \mathrm{m/s}$", c)], "at 12 % of the chord", 42)
add(S.T_BELOW, S.T_PRESS, [(r"$v_{max,\,bottom} = $", w), (r"$68.4\ \mathrm{m/s}$", v)], None, 42)
add(S.T_LOWER, S.T_MYTH, [(r"$p + \frac{1}{2}\rho v^2 = \mathrm{const}$", w)], "along one streamline, ideal flow", 44)
add(S.T_LOWER + 1.6, S.T_AVG - 0.2, [(r"$\frac{1}{2}\rho\,(60^2 - 76.8^2) = $", w), (r"$-1404\ \mathrm{Pa}$", v)], "lowest pressure on the top skin", 36)
add(S.T_TOP700, S.T_MYTH, [(r"$\bar p_{top} = $", w), (r"$-704\ \mathrm{Pa}$", v)], "average over the chord, relative to free air", 42)
add(S.T_BOT30, S.T_MYTH, [(r"$\bar p_{bottom} = $", w), (r"$-30\ \mathrm{Pa}$", v)], None, 42)
add(S.T_DIFF, S.T_MYTH, [(r"$704 - 30 = $", w), (r"$674\ \mathrm{Pa} = W/S$", e)], None, 42)
add(S.T_BACK - 0.6, S.T_FIRST, [(r"$t_{top} = t_{bottom}\ ?$", w)], "the 'equal transit time' idea", 46)
add(S.T_NOT, S.T_FIRST, [(r"$\mathrm{equal\ time:\ FALSE}$", v)], "NASA Glenn Beginner's Guide: equal transit is incorrect", 42)
add(S.T_FIRST, S.T_NEWTON, [(r"$t_{top} = $", w), (r"$52.3\ \mathrm{ms}$", c), (r"$\ \ t_{bottom} = $", w), (r"$55.3\ \mathrm{ms}$", v)], "from 1.6 m ahead to the trailing edge", 36)
add(S.T_3MS, S.T_NEWTON, [(r"$\Delta t = $", w), (r"$3.0\ \mathrm{ms}$", e), (r"$\ \times 60\ \mathrm{m/s} \approx 18\ \mathrm{cm}$", w)], "the top air is already 18 cm past the edge", 36)

add(S.T_AHEAD, S.T_FOR - 0.3, [(r"$w_{ahead} = $", w), (r"$+0.64\ \mathrm{m/s}$", c)], "3 m ahead, at wing height (air speed 60 m/s)", 42)
add(S.T_BEHIND, S.T_FOR - 0.3, [(r"$w_{behind} = $", w), (r"$-0.55\ \mathrm{m/s}$", v)], "5 m behind the leading edge", 42)
add(S.T_PUSH1, S.T_FOR - 0.3, [(r"$F_{wing\to air} = -F_{air\to wing}$", w)], "Newton's third law", 40)
add(S.T_FOR, S.T_SAME, [(r"$L' = \rho\int u\,w\,dz\,|_{ahead} - \rho\int u\,w\,dz\,|_{behind}$", w)], "vertical momentum through two tall planes", 34)
add(S.T_1079 - 0.3, S.T_SAME, [(r"$539.5 + 539.5 = $", w), (r"$1079\ \mathrm{N/m}$", e)], "per metre of span · computed over the whole height", 40)
add(S.T_PADD, S.T_LIMITS, [(r"$L' = -\sum p\,n_z\,\Delta s = $", w), (r"$1079\ \mathrm{N/m}$", e)], "pressure summed around the skin", 40)
add(S.T_NOT2, S.T_ONEF, [(r"$1079 + 1079 = 2158$", w), (r"$\ \ \times$", v)], "not two forces: never add them", 40)
add(S.T_ONEF, S.T_LIMITS, [(r"$1079\ \mathrm{N/m} \times 10\ \mathrm{m} = $", w), (r"$10\,791\ \mathrm{N} = W$", e)], "one force, counted in two ways", 38)
add(S.T_IDEAL, S.T_TIPS - 0.05, [(r"$\mu = 0\ \Rightarrow\ D' = 0$", w)], "ideal flow: no friction, no drag (d'Alembert)", 44)
add(S.T_NOFR + 0.2, S.T_TIPS - 0.05, [(r"$Re = \frac{\rho U c}{\mu} = $", w), (r"$6.5 \times 10^6$", c)], "real air, μ = 1.81·10⁻⁵ Pa·s: skin layer ≈ 1.5 cm here", 40)
add(S.T_TIPS, S.T_REAL - 0.5, [(r"$\mathrm{2D\ model:\ span} \to \infty$", w)], "real wing: tip vortices and induced drag", 42)
add(S.T_TILTS, S.T_CLOSE, [(r"$\alpha:\ 0.47^\circ \to $", w), (r"$15^\circ$", c)], "angle shown; a typical stall angle, not calculated", 44)
add(S.T_LDROP, S.T_CLOSE, [(r"$\mathrm{flow\ separates:}\ C_L\ $", w), (r"$\downarrow$", v)], "stall: lift falls (schematic)", 44)

NOTES = [(S.T_CLOSE, END_T, "Tracers SLOW MOTION ×1/40 · level flight: lift = weight = 10 791 N · one force, counted two ways"),
         (S.T_LIMITS, S.T_CLOSE, "Honest limits: the numbers come from 2D ideal flow · tip vortices and stall are schematics, not calculated"),
         (0, S.T_SETUP, "Streamlines and tracers: computed 2D ideal flow (no friction, no wing tips) · U = 60 m/s, sea level"),
         (S.T_SETUP, S.T_FLOW, "Lift = weight in steady level flight · per-m² values are averages over the wing"),
         (S.T_MYTH, S.T_NEWTON, "Two tracers start 1 cm above / below the dividing streamline · computed 2D ideal flow, no friction"),
         (S.T_NEWTON, S.T_FOR - 0.3, "Vertical air speed from the computed 2D ideal flow · arrows near the wing left out (|w| > 1.7 m/s)"),
         (S.T_FOR - 0.3, S.T_SAME, "Planes reach far above and below: only 141 of the 540 N/m crosses the part drawn (computed)"),
         (S.T_SAME, S.T_LIMITS, "Both counts from the same computed 2D ideal flow · per metre of span"),
         (S.T_FLOW, S.T_MYTH, "2D ideal flow around the Joukowski section (11.3 % thick, α = 0.47°) · no friction, no wing tips")]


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
        d = ImageDraw.Draw(im); f = fI(20); tw = d.textlength(note, font=f); d.text(((pw - tw) / 2, 90), note, font=f, fill=(172, 180, 192))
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
    x, y = xy; f = fB(size); tw = d.textlength(text, font=f); x = min(max(x, tw / 2 + 40), 1240 - tw / 2); y = min(max(y, 170), 880)
    d.rounded_rectangle([x - tw / 2 - 16, y - 6, x + tw / 2 + 16, y + size + 12], radius=18, fill=(0, 0, 0, 165), outline=col + (200,), width=2); d.text((x - tw / 2, y), text, font=f, fill=col)


def pill(d, xy, s, col, size, fillA=190):
    ft = fB(size); tw = d.textlength(s, font=ft); x, y = xy; h = size + 18; d.rounded_rectangle([x, y, x + tw + 32, y + h], radius=h // 2, fill=(0, 0, 0, fillA), outline=col + (200,), width=2); d.text((x + 16, y + 6), s, font=ft, fill=col)


def big_title(im, t, t0, t1, lines, y0):
    a = int(255 * max(0, min(1, (t - t0) / .4, (t1 - t) / .4)))
    if a <= 0: return
    hgt = 110 * len(lines) + 120; bd = np.zeros((hgt, W, 4), np.uint8); prof = np.sin(np.linspace(0, np.pi, hgt)) ** .6; bd[..., 3] = (prof[:, None] * 185 * a / 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(bd), (0, y0 - 60)); d = ImageDraw.Draw(im); y = y0
    for s, sz, col in lines:
        ft = fB(sz); d.text(((W - d.textlength(s, font=ft)) / 2, y), s, font=ft, fill=col + (a,)); y += sz + 22


def overlay(f):
    t = f / FPS; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); end = t >= END_T
    if not end:
        lab = next((l for a, b, l in LABELS if a <= t < b), None); ex = next((l for a, b, l in EXT if a <= t < b), None)
        if lab: pill(d, (56, 48), lab, CY, 24)
        if ex: pill(d, (56, 104), ex, EM, 21)
    def tg(nm, s, col, size=26, dy=0):
        p = anchor(f, nm)
        if p: tag(d, (p[0], p[1] + dy), s, col, size)
    # --- hook
    if t < 2.6: tg("le", "air: 60 m/s", CY, 28, -70)
    ttl = S.T_WHAT - .35 <= t < S.T_SETUP - .25
    if S.T_TONNE + .4 <= t < S.T_SETUP - .3 and not ttl: tg("aW", "weight 10.8 kN", VI, 26, 10)
    if S.T_HOLDS + .4 <= t < S.T_SETUP - .3 and not ttl: tg("aL", "lift 10.8 kN", EM, 26, -50)
    big_title(im, t, S.T_WHAT - .35, S.T_SETUP - .25, [("WHAT DOES A WING", 84, WH), ("REALLY DO?", 96, CY)], 150)
    d = ImageDraw.Draw(im)
    # --- setup
    if S.T_16 <= t < S.T_EACH - .3:
        n = min(16, max(0, int((t - (S.T_16 - .25)) / 0.075) + 1)); tag(d, (960, 820), f"{n} × 1 m²  =  {n} m²", CY, 34)
    if S.T_69 + 1.1 <= t < S.T_NORMAL - .3: tg("screen", f"{S.scale_reading(t):6.2f} kg", CY, 30, -60)
    if S.T_674 + .8 <= t < S.T_NORMAL - .3: tg("pa", "air pushes up: 674 N on 1 m²", EM, 26, 30)
    if S.T_NORMAL + .6 <= t < S.T_FLOW: tg("colhi", "air pressure 101 325 Pa", VI, 28, -40)
    if S.T_674 + .3 <= t < S.T_FLOW and t >= S.T_NORMAL + .9: tg("collo", "lift needs 674 Pa", EM, 28, 10)
    if S.T_150 <= t < S.T_FLOW: tg("colmid", "× 150", WH, 44, 0)
    # --- flow + pressure sections
    if S.T_SIXTY <= t < S.T_ABOVE - .2: tg("free", "60 m/s", WH, 28, -40)
    if S.T_77 - .4 <= t < S.T_PRESS: tg("pup", "76.8 m/s", CY, 28, -60)
    if S.T_BELOW <= t < S.T_PRESS: tg("plo", "68.4 m/s", VI, 28, 30)
    if S.T_LOWER + .8 <= t < S.T_AVG - .3: tg("stag", "+2205 Pa", EM, 24, 20)
    if S.T_TOP700 + .3 <= t < S.T_MYTH: tg("avgT", "top: −704 Pa", VI, 28, -50)
    if S.T_BOT30 + .3 <= t < S.T_MYTH: tg("avgB", "bottom: −30 Pa", VI, 28, 20)
    if S.RACE_T0 <= t < min(S.T_NEWTON, S.T_PULL):            # racers leave the view / hide at the path end (2.6 m)
        tau = (t - S.RACE_T0) * S.RACE_SLOW
        for k, nm, col, dy, lab in ((0, "r0", CY, -50, "top"), (1, "r1", VI, 20, "bottom")):
            ms = min(tau, S.T_ARR[k]) * 1000; tg(nm, f"{lab} {ms:4.1f} ms" + (" ✓ edge" if tau >= S.T_ARR[k] else ""), col, 24, dy)
    # --- newton + same
    if S.T_AHEAD + .3 <= t < S.T_PUSH1 - .45: tg("ahead", "ahead: air rises", CY, 28, -40)
    if S.T_BEHIND + .3 <= t < S.T_PUSH1 - .45: tg("behind", "behind: air moves down", VI, 28, 20)
    if S.T_PUSH1 + .3 <= t < S.T_FOR - .3: tg("aDn", "wing pushes air down", VI, 26, 20)
    if S.T_PUSH2 + .3 <= t < S.T_FOR - .3: tg("aUp", "air pushes wing up", EM, 26, -40)
    if S.T_FOR + .9 <= t < S.T_STACK: tg("plF", "up-momentum in: 540 N/m", CY, 24, -50); tg("plR", "down-momentum out: 540 N/m", VI, 24, -50)
    if S.T_STACK + 1.8 <= t < S.T_NOT2 - .1: tg("mb", "momentum: 1079 N/m", EM, 26, -40)
    if S.T_AGAIN + .5 <= t < S.T_NOT2 - .1: tg("pb", "pressure: 1079 N/m", EM, 26, -40)
    if S.T_NOT2 + .8 <= t < S.T_ONEF - .3: tg("mb", "2158?  No: not two forces", VI, 28, -40)
    if S.T_ONEF + 1.3 <= t < S.T_LIMITS: tg("mb", "one lift: 1079 N/m", EM, 28, -40)
    # --- limits
    if S.T_IDEAL + .4 <= t < S.T_NOFR + .15: tg("ep", "ideal flow: full speed at the skin", CY, 26, -70)
    if S.T_NOFR + .45 <= t < S.T_TIPS - .05: tg("ep", "real air: speed → 0 at the skin (schematic, layer ×8)", CY, 24, -70)
    if S.T_TIPS + .6 <= t < S.T_REAL - .5: tg("vt", "real wing: tip vortex (schematic)", CY, 26, -50)
    if S.T_REAL + .3 <= t < S.T_LDROP + .4: tg("aL2", "lift (schematic)", EM, 26, -40)
    if S.T_LDROP + .5 <= t < S.T_CLOSE: tg("aL2", "lift drops", EM, 28, -40)
    if S.T_TILTS + 1.0 <= t < S.T_BREAKS + .3: tg("tipLE", "angle of attack 15° (shown)", WH, 26, -60)
    if S.T_BREAKS + .5 <= t < S.T_STALL - .1: tg("eddy", "flow breaks away", VI, 28, -50)
    if S.T_STALL - .1 <= t < S.T_CLOSE: tg("eddy", "STALL", VI, 44, -70)
    # --- close (part 6)
    if S.T_DOWN + .3 <= t < S.T_SURP - .4: tg("aW", "weight 10.8 kN", VI, 26, 10)
    if S.T_HOLDS2 + .3 <= t < S.T_SURP - .4: tg("aL", "lift 10.8 kN", EM, 26, 120)
    if S.T_DOWN - .9 <= t < END_T:
        a1 = int(255 * max(0, min(1, (t - S.T_DOWN + .9) / .4, (END_T - t) / .4))); a2 = int(255 * max(0, min(1, (t - S.T_HOLDS2 + .5) / .4, (END_T - t) / .4)))
        bd = np.zeros((250, W, 4), np.uint8); prof = np.sin(np.linspace(0, np.pi, 250)) ** .6; bd[..., 3] = (prof[:, None] * 185 * a1 / 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(bd), (0, 70)); d = ImageDraw.Draw(im)
        for txt, y, col, a_ in (("IT BENDS THE AIR DOWN.", 105, WH, a1), ("THE AIR HOLDS IT UP.", 200, EM, a2)):
            ft = fB(72); d.text(((W - d.textlength(txt, font=ft)) / 2, y), txt, font=ft, fill=col + (a_,))
    if S.T_SURP - .4 <= t < END_T:
        a3 = int(255 * max(0, min(1, (t - S.T_SURP + .4) / .4, (END_T - t) / .4))); txt = "Which part surprised you?  Tell us in the comments."; ft = fB(34); tw = d.textlength(txt, font=ft); x = (W - tw) / 2
        d.rounded_rectangle([x - 30, 840, x + tw + 30, 900], radius=30, fill=(0, 0, 0, int(a3 * .72)), outline=CY + (int(a3 * .8),), width=2); d.text((x, 850), txt, font=ft, fill=CY + (a3,))
    if end:
        u = min(1.0, (t - END_T) / .6); a = int(255 * u); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(170 * u)))); d = ImageDraw.Draw(im); b = int(255 * min(1.0, max(0.0, (t - END_T - .8) / .8)))
        def ctr(s_, y, ft, col): d.text(((W - d.textlength(s_, font=ft)) / 2, y), s_, font=ft, fill=col)
        ctr("IT BENDS THE AIR DOWN. THE AIR HOLDS IT UP.", 220, fB(62), WH + (a,)); ctr("CAMPUS ATLAS EUROPE", 320, fB(46), CY + (a,)); d.line([(W / 2 - 180, 392), (W / 2 + 180, 392)], fill=VI + (a,), width=4)
        ctr("If you learned something new, a like and a subscribe", 480, fB(40), WH + (b,)); ctr("help us make the next film. Thank you!", 538, fB(40), EM + (b,))
        s_ = "LIKE  ·  SUBSCRIBE  ·  SUPPORT"; ft = fB(38); tw = d.textlength(s_, font=ft); x = (W - tw) / 2; d.rounded_rectangle([x - 44, 640, x + tw + 44, 714], radius=37, fill=(0, 229, 255, int(b * .9))); d.text((x, 654), s_, font=ft, fill=(0, 0, 0, b))
        ctr("Sources: NASA Glenn Beginner's Guide to Aeronautics (Bernoulli and Newton · Equal Transit Theory) · own 2D ideal-flow calculation (Joukowski aerofoil)", 790, fI(23), GR + (b,))
    vis = [i for i, x in enumerate(F) if x[0] <= t < x[1]][-3:]
    if vis and not end and not (S.T_WHAT - .35 <= t < S.T_SETUP - .25):
        rows = len(vis); top = 470 - rows * 124 // 2; d.rounded_rectangle([1272, top - 16, 1888, top + rows * 124 + 2], radius=26, fill=(3, 5, 8, 222), outline=CY + (90,), width=2)
        for j, i in enumerate(vis):
            fi = formula_img(i); fd = min(1.0, (t - F[i][0]) / 0.3)
            if fd < 1: a = np.array(fi); a[..., 3] = (a[..., 3] * fd).astype(np.uint8); fi = Image.fromarray(a)
            im.alpha_composite(fi, (1280, top + 124 * j))
    note = next((n for a, b, n in NOTES if a <= t < b), None)
    if note and not end:
        ft = fI(20); tw = d.textlength(note, font=ft); d.rounded_rectangle([W - 70 - tw, 1036, W - 42, 1072], radius=14, fill=(0, 0, 0, 165)); d.text((W - 56 - tw, 1042), note, font=ft, fill=(172, 180, 192))
    caption(im, t)
    if not end: ft = fI(22); s = "@campusatlaseurope · AI narration"; d.text((W - 56 - d.textlength(s, font=ft), 58), s, font=ft, fill=(110, 116, 126))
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


def pieces(n):
    """Files that make up part n: part<n>.mp4, or the committed sub-ranges part<n>_<f0>_<f1>.mp4 (must tile the part without gap or overlap)."""
    import glob
    full = f"{ROOT}/parts/part{n}.mp4"
    if os.path.exists(full): return [full]
    r = sorted((int(q[:-4].split("_")[-2]), int(q[:-4].split("_")[-1]), q) for q in glob.glob(f"{ROOT}/parts/part{n}_*_*.mp4")); out, f = [], PARTS[n][0]
    while f <= PARTS[n][1]:
        c_ = [x for x in r if x[0] == f]
        if not c_: raise SystemExit(f"part {n}: no piece starts at frame {f}")
        out.append(c_[-1][2]); f = c_[-1][1] + 1
    return out


def audio():
    """Voice + natural event-synced SFX (studio/sfx.py), 0 % music, loudnorm -14 LUFS -> WORK/mix30.wav."""
    import sfx
    ev, beds = [], []; E_ = lambda t, n, k, g: ev.append((t, n, k, g))
    cuts = [a_ for a_, l in S.SHOTS if l and a_ > 0.5]
    for x in cuts: E_(x, "whoosh", {"dur": 0.9}, .12)                          # soft air whoosh on each camera cut
    beds.append((0.0, S.T_SETUP, "roll", {"speed": .25}, .035)); beds.append((S.T_CLOSE, 136.0, "roll", {"speed": .25}, .035))   # low engine/air bed (flight shots only)
    E_(S.T_TONNE, "thud", {"mass": 1.2}, .22); E_(S.T_HOLDS, "glass_ping", {"size": .2}, .10)
    for i in range(16): E_(S.T_16 - .25 + i * .075, "gear_tick", {"size": .2}, .07)  # panel count-up
    E_(S.T_EACH + .9, "whoosh", {"dur": .8}, .12); E_(S.T_69 + 1.2, "metal_hit", {"size": .5, "hardness": .7}, .32)   # panel lands on the scale
    E_(S.T_674 + .6, "whoosh", {"dur": 1.2}, .10); E_(S.T_NORMAL + .2, "glass_ping", {"size": .45}, .12)
    E_(S.T_FLOW + 1.4, "metal_hit", {"size": .4, "hardness": .6}, .22)
    for k in range(3): E_(S.T_CUT + .3 + .45 * k, "gear_tick", {"size": .35}, .10)   # section panels slide out
    E_(S.T_77, "glass_ping", {"size": .15}, .08); E_(S.T_BELOW + .2, "glass_ping", {"size": .25}, .07)
    E_(S.T_LOWER + .4, "whoosh", {"dur": 1.0}, .09); E_(S.T_DIFF, "glass_ping", {"size": .2}, .10)
    E_(S.RACE_T0, "gear_tick", {"size": .3}, .10); E_(S.T_FIRST + .04, "glass_ping", {"size": .12}, .14); E_(S.T_FIRST + .04 + (S.T_ARR[1] - S.T_ARR[0]) / S.RACE_SLOW, "glass_ping", {"size": .18}, .11)
    E_(S.T_PUSH1, "thud", {"mass": .8}, .14); E_(S.T_PUSH2, "thud", {"mass": .6}, .14)
    for k in range(2): E_(S.T_FOR - .2 + .15 * k, "gear_tick", {"size": .4}, .10)
    E_(S.T_STACK + 1.5, "metal_hit", {"size": .45, "hardness": .7}, .22); E_(S.T_STACK + 1.65, "metal_hit", {"size": .45, "hardness": .7}, .22)
    E_(S.T_AGAIN + .8, "metal_hit", {"size": .5, "hardness": .6}, .2); E_(S.T_NOT2 + .7, "glass_ping", {"size": .3}, .1); E_(S.T_ONEF + 1.2, "metal_hit", {"size": .7, "hardness": .8}, .3)
    for k in range(3): E_(S.T_LIMITS + .3 + .4 * k, "gear_tick", {"size": .35}, .10)   # panels slide back
    E_(S.T_LIMITS + 1.5, "metal_hit", {"size": .4, "hardness": .6}, .2)
    E_(S.T_TIPS, "whoosh", {"dur": 1.6}, .16); E_(S.T_TILTS, "whoosh", {"dur": 1.4}, .12)
    beds.append((S.T_BREAKS, S.T_CLOSE, "roll", {"speed": 1.4}, .05)); E_(S.T_BREAKS, "whoosh", {"dur": 1.8}, .2); E_(S.T_LDROP + .1, "thud", {"mass": 1.0}, .16)
    E_(S.T_DOWN, "whoosh", {"dur": 1.0}, .12); E_(S.T_HOLDS2, "metal_hit", {"size": .6, "hardness": .9}, .26); E_(END_T, "metal_hit", {"size": .7, "hardness": .8}, .3)
    ev = [e_ for e_ in ev if e_ is not None]
    sfx.track(DUR, ev, f"{WORK}/sfx30.wav", beds=beds)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ROOT}/voice/voice.mp3", "-i", f"{WORK}/sfx30.wav", "-filter_complex",
                    f"[0:a]aresample=48000[v];[1:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{WORK}/mix30.wav"], check=True); print("mix30.wav")


def final():
    out = f"{WORK}/WHAT_DOES_A_WING_REALLY_DO.mp4"
    with open(f"{WORK}/parts30.txt", "w") as fh:
        for n in PARTS: fh.write("".join(f"file '{x}'\n" for x in pieces(n)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/parts30.txt", "-i", f"{WORK}/mix30.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), out], check=True); print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "part": part(int(sys.argv[2]), *[int(x) for x in sys.argv[3:5]])
    elif cmd == "still":
        os.makedirs(f"{WORK}/ov30", exist_ok=True)
        for s in sys.argv[2].split(","): f = int(round(float(s) * FPS)); cv2.imwrite(f"{WORK}/ov30/ov_{f:04d}.jpg", compose(f))
    elif cmd == "audio": audio()
    elif cmd == "final": final()
