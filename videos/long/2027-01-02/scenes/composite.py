"""HOW CAN 1 kWh OF ELECTRICITY GIVE 4 kWh OF HEAT? — composite for CAE-L-20270102-HEATPUMP (Cycles frames 960x540, lanczos upscale to 1920x1080, no interpolation).
  python3 composite.py part <n> [f0 f1]  -> ../parts/part<n>[_f0_f1].mp4  (video only, CRF 14; frames from $FR, default /home/claude/work/fr02)
  python3 composite.py still <t1,t2,..>  -> overlay previews in /home/claude/work/ov02
  python3 composite.py audio / final     -> last-part run (copy the pattern of ../../2026-12-30/scenes/composite.py: voice + sfx.py, 0 % music, -14 LUFS)
Anchors first: python3 heatpump.py anchors /home/claude/work/anchors02.json <f0> <f1>
Overlay text exists for the sections built in heatpump.py (hook + heater = part 1); later runs add theirs to F / EXT / NOTES / overlay()."""
import sys, os, json, subprocess, functools, io, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
import heatpump as S
import glowkit as gk

WORK = "/home/claude/work"; FR = os.environ.get("FR", f"{WORK}/fr02")
FPS, W, H, NF, DUR = 60, 1920, 1080, 8100, 135.0
PARTS = {n: ((n - 1) * 1350, n * 1350 - 1) for n in range(1, 7)}
CY, VI, EM, WH, GR = (0, 229, 255), (190, 140, 255), (0, 245, 160), (240, 244, 248), (150, 158, 170)
fB = lambda s: gk.font(gk.INTER_B, s); fI = lambda s: gk.font(gk.INTER_IT, s)
WD = S.W["words"]; T = S.WT
AN = json.load(open(f"{WORK}/anchors02.json")) if os.path.exists(f"{WORK}/anchors02.json") else {}
END_T = S.T_CARD

LABELS = [(a, (S.SHOTS[i + 1][0] if i + 1 < len(S.SHOTS) else END_T), l) for i, (a, l) in enumerate(S.SHOTS) if l]
EXT = [(0, S.T_S2, "FAN SHOWN SLOWED ×1/5 · generic model, no brand"), (S.T_S2, S.T_AIR, "1 CUBE = 1 kWh"),
       (S.T_AIR, S.T_A3, "AIR AT REAL SPEED · 1.0 m/s into the coil"), (S.T_A3, S.T_A4, "TRUE SIZE · 1664 m³ = a cube 11.85 m wide"), (S.T_A4, S.T_EVAP, "1 CUBE = 1 kWh · air at real speed"),
       (S.T_EVAP, S.T_E2, "AIR AT REAL SPEED"), (S.T_E2, S.T_COMP, "MAGNIFIED ×20 · AIR SLOWED ×1/120 · bubbles schematic"),
       (S.T_COMP, S.T_C2, "panels go back on at the end"), (S.T_C2, S.T_C4, "MAGNIFIED · SHAFT SLOWED ×1/100 · gas colour = pressure"), (S.T_C4, S.T_COND, "1 CUBE = 1 kWh"),
       (S.T_COND, S.T_D4, "RINGS MARK THE FLOW DIRECTION (schematic speed)"), (S.T_D4, S.T_VALVE, "1 CUBE = 1 kWh"),
       (S.T_VALVE, S.T_V3, "MAGNIFIED · SLOW MOTION · particles schematic"), (S.T_V3, S.T_LIMIT, "RINGS: refrigerant state · violet hot gas · pale warm liquid · cyan cold"),
       (S.T_L2, S.T_CLOSE, "BARS: 0.17 m per 1 unit of COP · glass = physics limit · green = our model"), (S.T_CLOSE + 1.4, S.T_CARD, "RINGS: refrigerant state · 1 CUBE = 1 kWh")]
F = []
def add(t0, t1, pieces, note=None, size=40): F.append((t0, t1, pieces, note, size))
c, v, e, w = CY, VI, EM, WH
add(S.T_ONE + 0.3, S.T_S4, [(r"$E_{el} = $", w), (r"$1\ \mathrm{kWh}$", e)], "electricity from the grid", 46)
add(S.T_FOUR + 0.3, S.T_S4, [(r"$Q_{H} = $", w), (r"$4\ \mathrm{kWh}$", v)], "heat delivered into the water", 46)
add(S.T_IS, S.T_S4, [(r"$COP = \frac{Q_H}{E_{el}} = $", w), (r"$4$", c)], "coefficient of performance (typical household value)", 40)
add(S.T_TURNS, S.T_H3, [(r"$\mathrm{heater:}\ Q = E_{el}$", w)], "resistance wire: electricity becomes heat", 44)
add(S.T_EXACT + 0.3, S.T_H3, [(r"$1\ \mathrm{kWh} \rightarrow 1\ \mathrm{kWh}:\ COP = $", w), (r"$1$", e)], None, 42)
add(S.T_ENERGY, S.T_AIR, [(r"$E_{in} = E_{out}$", w)], "energy is conserved (first law of thermodynamics)", 46)
add(S.T_THREE, S.T_AIR, [(r"$4 - 1 = $", w), (r"$3\ \mathrm{kWh}\ ?$", c)], "heat pump: where do the other three come from?", 44)
add(S.T_ZERO, S.T_EVAP, [(r"$0\ ^\circ\mathrm{C} = $", w), (r"$273\ \mathrm{K}$", c)], "far above absolute zero (−273 °C): still holds heat", 46)
add(S.T_COOL, S.T_EVAP, [(r"$Q = m\,c_p\,\Delta T$", w)], "air: c_p = 1005 J/(kg·K)", 46)
add(S.WT("air", "metres"), S.T_EVAP, [(r"$V = 1664\ \mathrm{m^3} \Rightarrow m = $", w), (r"$2149\ \mathrm{kg}$", c)], "ρ = 1.29 kg/m³ at 0 °C", 40)
add(S.T_WARM - 0.3, S.T_COMP, [(r"$\mathrm{heat:\ warm} \rightarrow \mathrm{cold}$", w)], "by itself, heat never flows the other way (second law)", 44)
add(S.T_BOILS, S.T_COMP, [(r"$\mathrm{R290\ at\ 3.69\ bar:}\ T_{boil} = $", w), (r"$-8\ ^\circ\mathrm{C}$", c)], "refrigerant propane: the pressure sets the boiling point", 38)
add(S.T_COLDER, S.T_COMP, [(r"$0\ ^\circ\mathrm{C} > -8\ ^\circ\mathrm{C}\ \Rightarrow\ $", w), (r"$Q_C\ \mathrm{flows\ in}$", c)], "air is warmer than the boiling refrigerant", 40)
add(S.T_E4, S.T_COMP, [(r"$q_C = $", w), (r"$276\ \mathrm{kJ\ per\ kg}$", c)], "1 kg boiling off (+5 K superheat) takes 276 kJ from the air", 40)
add(S.T_FROM, S.T_COND, [(r"$p:\ 3.69 \rightarrow $", w), (r"$13.69\ \mathrm{bar}$", v)], "ratio 3.71: R290 saturation at −8 °C and at 40 °C", 42)
add(S.T_HOT, S.T_COND, [(r"$T_{out} = $", w), (r"$63\ ^\circ\mathrm{C}$", v)], "discharge temperature (isentropic efficiency 0.70, assumed)", 46)
add(S.T_THIS, S.T_COND, [(r"$w = $", w), (r"$90.3\ \mathrm{kJ\ per\ kg}$", e)], "compressor work = the electricity (motor losses not shown)", 42)
add(S.T_MEETS, S.T_VALVE, [(r"$63\ ^\circ\mathrm{C\ gas} \rightarrow 40\ ^\circ\mathrm{C}:\ $", w), (r"$\mathrm{condenses}$", v)], "R290 condenses at 40 °C (13.69 bar), 5 K above the 35 °C water", 38)
add(S.T_CONDS + 0.8, S.T_VALVE, [(r"$q_H = 276 + 90 = $", w), (r"$366\ \mathrm{kJ\ per\ kg}$", v)], "heat given to the water per kg of refrigerant", 40)
add(S.T_3OUT, S.T_VALVE, [(r"$Q_H = Q_C + W = $", w), (r"$3 + 1 = 4\ \mathrm{kWh}$", v)], "energy is conserved: nothing is created (model: 3.05 + 1 = 4.05)", 40)
add(S.T_DROPS, S.T_LIMIT, [(r"$13.69 \rightarrow $", w), (r"$3.69\ \mathrm{bar}$", c)], "no work and no heat: h_in = h_out (throttling)", 44)
add(S.T_FLASH, S.T_LIMIT, [(r"$37\ ^\circ\mathrm{C} \rightarrow $", w), (r"$-8\ ^\circ\mathrm{C},\ 31\,\%\ \mathrm{vapour}$", c)], "part of the liquid boils off at once and cools the rest", 40)
add(S.T_V3 + 0.3, S.T_LIMIT, [(r"$\mathrm{loop:}\ Q_C + W = Q_H$", w)], "every kilogram goes round again and again", 44)
add(S.T_ALLOWS, S.T_CLOSE, [(r"$COP_{max} = \frac{T_H}{T_H - T_C} = \frac{308}{35} = $", w), (r"$8.8$", c)], "Carnot limit, 35 °C water, 0 °C outside (kelvin)", 34)
add(S.T_FOUR3, S.T_CLOSE, [(r"$COP_{model} = 4.05 \approx $", w), (r"$0.46 \times 8.8$", e)], "our R290 model: about half of the limit", 38)
add(S.T_LIFT, S.T_CLOSE, [(r"$\mathrm{lift:}\ 35\ \mathrm{K} \rightarrow 50\ \mathrm{K} \Rightarrow$", w), (r"$\ 6.2,\ 3.0$", c)], "at −15 °C outside: limit 6.2, model 3.0", 38)
add(S.T_COLLECT, S.T_EVAP, [(r"$2149 \cdot 1005 \cdot 5\ \mathrm{J} = 10.8\ \mathrm{MJ} = $", w), (r"$3\ \mathrm{kWh}$", c)], "1 kWh = 3.6 MJ", 36)

NOTES = [(0, S.T_HEATER, "Generic air-to-water heat pump, simplified split layout · COP 4 = typical value (IEA); our R290 cycle model: 4.05"),
         (S.T_HEATER, S.T_H3, "Electric resistance heater: all electrical energy becomes heat, never more"),
         (S.T_H3, S.T_AIR, "Energy cubes: 1 cube = 1 kWh · emerald = electricity · violet = heat delivered · cyan = still unknown"),
         (S.T_AIR, S.T_A4, "3 kWh in one hour: 0.46 m³/s through a 0.45 m² coil → 1.0 m/s (our model)"),
         (S.T_A4, S.T_EVAP, "Heat taken from the outside air: 3 kWh per 1 kWh of electricity (R290 model: 3.05)"),
         (S.T_EVAP, S.T_COMP, "Evaporating at −8 °C, 8 K below the air (typical design) · boiling two-phase flow drawn schematically"),
         (S.T_COMP, S.T_COND, "Rotary (rolling-piston) compressor, simplified · pressures and 63 °C from our R290 cycle model (cycle.py)"),
         (S.T_COND, S.T_VALVE, "Simplified layout: condenser coil inside the hot-water tank · violet water = warmed to 35 °C"),
         (S.T_VALVE, S.T_LIMIT, "Expansion valve: pressure 13.69 → 3.69 bar, 37 °C liquid → −8 °C, vapour mass fraction 30.7 % (cycle.py)"),
         (S.T_LIMIT, S.T_CLOSE, "Model COP from cycle.py (R290, water 35 °C, evaporating 8 K below the air) · compressor work only, no fan/defrost losses"),
         (S.T_CLOSE, S.T_CARD, "Typical household COP ≈ 4 (IEA) · real values depend on the machine, the weather and the water temperature")]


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
    ttl = S.T_S4 <= t < S.T_HEATER - .2
    if not end:
        lab = next((l for a, b, l in LABELS if a <= t < b), None); ex = next((l for a, b, l in EXT if a <= t < b), None)
        if lab: pill(d, (56, 48), lab, CY, 24)
        if ex: pill(d, (56, 104), ex, EM, 21)
    def tg(nm, s, col, size=26, dy=0):
        p = anchor(f, nm)
        if p: tag(d, (p[0], p[1] + dy), s, col, size)
    # --- hook
    if S.T_ONE + 1.2 <= t < S.T_IN + .4: tg("eIn", "1 kWh electricity", EM, 26, -50)
    if S.T_IN + .4 <= t < S.T_S4 - .1: tg("eStay", "1 kWh in", EM, 26, -50)
    if S.T_FOUR + 1.2 <= t < S.T_S4 - .1: tg("stack", "4 kWh heat out", VI, 26, -50)
    if S.T_S2 + .4 <= t < S.T_S4 - .1: tg("outside", "OUTSIDE · 0 °C", CY, 24, 0); tg("inside", "INSIDE", WH, 24, 0)
    big_title(im, t, S.T_S4, S.T_HEATER - .2, [("1 kWh IN.", 92, EM), ("4 kWh OUT?", 104, VI)], 150)
    d = ImageDraw.Draw(im)
    # --- heater
    if S.T_HEATER + .5 <= t < S.T_TURNS + 1.0: tg("heater", "electric heater", WH, 26, -110)
    if S.T_TURNS - .1 <= t < S.T_TURNS + 1.0: tg("hE", "1 kWh in", EM, 26, -50)
    if S.T_EXACT + .3 <= t < S.T_H3: tg("hV", "1 kWh heat", VI, 26, -50)
    if S.T_H3 + .4 <= t < S.T_THREE: tg("eStay", "1 kWh in", EM, 24, -45); tg("stack", "4 kWh out", VI, 24, -45)
    if S.T_THREE + .5 <= t < S.T_AIR: tg("ghost", "3 kWh: from where?", CY, 28, -60)
    # --- air (part 2)
    if S.T_AIR + .6 <= t < S.T_A3: tg("airIn", "air in: 0 °C", WH, 26, -40)
    if S.T_ZERO <= t < S.T_A3 and t < S.T_A2: tg("airOut", "air out: −5 °C", CY, 26, -40)
    if S.T_A2 + .3 <= t < S.T_A3: tg("fins", "aluminium fins · refrigerant tubes", WH, 24, -60)
    if S.T_COOL + .1 <= t < S.T_A4:
        vv = 1664.0 * S.vol_scale(t) ** 3; tg("vol", f"{vv:,.0f} m³ of air" + ("  ·  cooled by 5 K" if t >= S.T_FIVE + .3 else ""), CY, 30, -60)
    if S.T_COLLECT + .5 <= t < S.T_EVAP: tg("intoCoil", "3 kWh into the coil", CY, 28, -70)
    # --- evaporator
    if S.T_EVAP + .4 <= t < S.T_E2: tg("tubes", "refrigerant tubes", WH, 26, -60)
    if S.T_E2 + .5 <= t < S.T_E3: tg("tAir", "air 0 °C", WH, 26, -40)
    if S.T_BOILS <= t < S.T_E3: tg("liq", "liquid R290  −8 °C", CY, 26, 40)
    if S.T_BOILS + .6 <= t < S.T_COMP and t >= S.T_E3: tg("bubs", "boiling", CY, 28, -60)
    if S.T_COLDER + .5 <= t < S.T_E4: tg("wall", "heat flows in", CY, 26, 60)
    # --- compressor
    if S.T_COMP + 1.3 <= t < S.T_C2: tg("comp", "compressor", WH, 28, -60)
    if S.T_C2 + .3 <= t < S.T_C4:
        pp = S.comp_state(t)[3]; tg("chC", f"{pp:5.2f} bar", CY if pp < 8 else VI, 28, -50)
    if S.T_HOT <= t < S.T_C4: tg("dport", "gas out: 63 °C, 13.7 bar", VI, 26, -50)
    if S.T_THIS + .2 <= t < S.T_SPENT + .1: tg("cube", "1 kWh", EM, 26, -45)
    # --- condenser
    if S.T_COND + .4 <= t < S.T_D2: tg("gasline", "hot gas 63 °C", VI, 26, -50)
    if S.T_MEETS + .3 <= t < S.T_D3: tg("water", "water 35 °C", VI, 26, -50)
    if S.T_D3 + .3 <= t < S.T_D4: tg("ccoil", "gas condenses: heat into the water", VI, 26, -60)
    if S.T_3OUT + .4 <= t < S.T_FOUR2: tg("bal3", "3 from outside", CY, 26, 0)
    if S.T_PLUS + .4 <= t < S.T_FOUR2: tg("bal1", "+1 electricity", EM, 26, 0)
    if S.T_FOUR2 <= t < S.T_VALVE: tg("stack2", "4 kWh of heat", VI, 28, -50)
    # --- valve + loop
    if S.T_VALVE + .3 <= t < S.T_V2: tg("vin", "warm liquid 37 °C · 13.7 bar", VI, 24, -40); tg("vout", "3.7 bar", CY, 24, -40)
    if S.T_NARROW + .3 <= t < S.T_V2: tg("vhole", "narrow opening", WH, 24, -90)
    if S.T_FLASH + .2 <= t < S.T_V3: tg("vout", "flashes: −8 °C, 31 % vapour", CY, 26, -40)
    if S.T_V3 + .5 <= t < S.T_LIMIT:
        tg("lEvap", "evaporator", CY, 24, -40); tg("lComp", "compressor", EM, 24, 20); tg("lCond", "condenser", VI, 24, -40); tg("lValve", "valve", CY, 24, 30)
    # --- limit
    if S.T_L2 <= t < S.T_CLOSE:
        if S.WT("limit", "zero") + .1 <= t < S.T_L4: tg("c0", "0 °C outside · water 35 °C", WH, 24, 10)
        if t >= S.T_EIGHT + .3: tg("carn0", "limit 8.8", CY, 26, -50)
        if t >= S.T_FOUR3 + .3: tg("mod0", "model 4.05", EM, 26, -50)
        if t >= S.T_HALF + .2 and t < S.T_L4: tg("half0", "half of 8.8", VI, 24, -10)
        if t >= S.T_L4: tg("c7", "7 °C", WH, 22, 10); tg("c0", "0 °C", WH, 22, 10); tg("c-7", "−7 °C", WH, 22, 10); tg("c-15", "−15 °C outside", WH, 22, 10)
        if t >= S.T_FALLS: tg("mod-15", "3.0", EM, 24, -45); tg("carn-15", "6.2", CY, 24, -45); tg("mod7", "4.8", EM, 24, -45); tg("carn7", "11.0", CY, 24, -45)
    # --- close + end card
    if S.T_CLOSE + .1 <= t < END_T:
        a1 = int(255 * max(0, min(1, (t - S.T_CLOSE - .1) / .4, (END_T - t) / .4))); a2 = int(255 * max(0, min(1, (t - S.T_UPHILL + 1.2) / .4, (END_T - t) / .4)))
        bd = np.zeros((250, W, 4), np.uint8); prof = np.sin(np.linspace(0, np.pi, 250)) ** .6; bd[..., 3] = (prof[:, None] * 185 * a1 / 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(bd), (0, 70)); d = ImageDraw.Draw(im)
        for txt, y, col, a_ in (("IT DOESN'T MAKE HEAT.", 105, WH, a1), ("IT MOVES IT — UPHILL.", 200, VI, a2)):
            ft = fB(72); d.text(((W - d.textlength(txt, font=ft)) / 2, y), txt, font=ft, fill=col + (a_,))
    if end:
        u = min(1.0, (t - END_T) / .6); a = int(255 * u); im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(170 * u)))); d = ImageDraw.Draw(im); b = int(255 * min(1.0, max(0.0, (t - END_T - .8) / .8)))
        def ctr(s_, y, ft, col): d.text(((W - d.textlength(s_, font=ft)) / 2, y), s_, font=ft, fill=col)
        ctr("1 kWh IN · 3 kWh MOVED · 4 kWh OF HEAT", 220, fB(62), WH + (a,)); ctr("CAMPUS ATLAS EUROPE", 320, fB(46), CY + (a,)); d.line([(W / 2 - 180, 392), (W / 2 + 180, 392)], fill=VI + (a,), width=4)
        ctr("If you learned something new, a like and a subscribe", 480, fB(40), WH + (b,)); ctr("really help our small channel. Thank you for watching!", 538, fB(40), EM + (b,))
        s_ = "LIKE  ·  SUBSCRIBE  ·  SUPPORT"; ft = fB(38); tw = d.textlength(s_, font=ft); x = (W - tw) / 2; d.rounded_rectangle([x - 44, 640, x + tw + 44, 714], radius=37, fill=(0, 229, 255, int(b * .9))); d.text((x, 654), s_, font=ft, fill=(0, 0, 0, b))
        ctr("Sources: IEA — The Future of Heat Pumps · OpenLearn — Energy in buildings · CoolProp (R290 properties) · own cycle model (cycle.py)", 790, fI(23), GR + (b,))
        ctr("Which machine should we open up next? Tell us in the comments.", 850, fI(28), CY + (b,))
    vis = [i for i, x in enumerate(F) if x[0] <= t < x[1]][-3:]
    if vis and not end and not ttl:
        rows = len(vis); top = 470 - rows * 124 // 2; d.rounded_rectangle([1272, top - 16, 1888, top + rows * 124 + 2], radius=26, fill=(3, 5, 8, 222), outline=CY + (90,), width=2)
        for j, i in enumerate(vis):
            fi = formula_img(i); fd = min(1.0, (t - F[i][0]) / 0.3)
            if fd < 1: a = np.array(fi); a[..., 3] = (a[..., 3] * fd).astype(np.uint8); fi = Image.fromarray(a)
            im.alpha_composite(fi, (1280, top + 124 * j))
    note = next((n for a, b, n in NOTES if a <= t < b), None)
    if note and not end and not ttl:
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
    """Voice + natural event-synced SFX (studio/sfx.py), 0 % music, loudnorm -14 LUFS -> WORK/mix02.wav."""
    import sfx
    ev, beds = [], []; E_ = lambda t, n, k, g: ev.append((t, n, k, g))
    for x in [a_ for a_, l in S.SHOTS if l and a_ > 0.5]: E_(x, "whoosh", {"dur": 0.9}, .10)            # soft air whoosh on each camera cut
    beds.append((0.0, S.T_HEATER, "roll", {"speed": .35}, .030)); beds.append((S.T_AIR, S.T_COMP, "roll", {"speed": .35}, .035))   # fan hum (outdoor shots)
    beds.append((S.T_CLOSE + 1.4, DUR, "roll", {"speed": .35}, .025))
    E_(S.T_ONE + 1.3, "gear_tick", {"size": .3}, .12); E_(S.T_IN + .35, "metal_hit", {"size": .3, "hardness": .5}, .14)
    for k in range(4): E_(S.T_FOUR + .05 + .30 * k + .5, "glass_ping", {"size": .25}, .10)          # heat cubes stack
    E_(S.T_TURNS + 1.1, "metal_hit", {"size": .3, "hardness": .5}, .12); E_(S.T_EXACT + .5, "glass_ping", {"size": .3}, .10)
    for k in range(3): E_(S.T_THREE + .1 + .2 * k, "glass_ping", {"size": .2}, .07)
    E_(S.T_COOL + .2, "whoosh", {"dur": 2.0}, .12); E_(S.T_FIVE, "glass_ping", {"size": .4}, .09)
    for k in range(3): E_(S.T_COLLECT + 1.3 + .35 * k, "thud", {"mass": .4}, .10)
    beds.append((S.T_BOILS - .3, S.T_COMP, "water", {}, .05))                                          # boiling refrigerant
    E_(S.T_COMP + .2, "metal_hit", {"size": .5, "hardness": .6}, .16); E_(S.T_COMP + .5, "whoosh", {"dur": .9}, .10)
    beds.append((S.T_C2, S.T_C4, "roll", {"speed": 1.2}, .045))                                        # compressor running
    E_(S.T_SPENT, "metal_hit", {"size": .3, "hardness": .6}, .12)
    beds.append((S.T_COND, S.T_VALVE, "water", {}, .035))
    for k in range(3): E_(S.T_3OUT + .15 * k + .6, "glass_ping", {"size": .25}, .08)
    E_(S.T_PLUS + .7, "glass_ping", {"size": .3}, .09); E_(S.T_FOUR2, "metal_hit", {"size": .5, "hardness": .7}, .16)
    E_(S.T_DROPS, "whoosh", {"dur": 1.4}, .14); beds.append((S.T_FLASH - .2, S.T_V3, "water", {}, .05))
    E_(S.T_EIGHT, "glass_ping", {"size": .5}, .12); E_(S.T_FOUR3, "metal_hit", {"size": .4, "hardness": .6}, .14)
    for k in range(3): E_(S.T_COLDER2 + .25 * (k + 1), "gear_tick", {"size": .35}, .08)
    E_(S.T_CLOSE + 1.3, "metal_hit", {"size": .5, "hardness": .6}, .18); E_(S.T_UPHILL, "glass_ping", {"size": .4}, .10); E_(END_T, "metal_hit", {"size": .7, "hardness": .8}, .22)
    sfx.track(DUR, ev, f"{WORK}/sfx02.wav", beds=beds)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ROOT}/voice/voice.mp3", "-i", f"{WORK}/sfx02.wav", "-filter_complex",
                    f"[0:a]aresample=48000[v];[1:a]aresample=48000,volume=0.30[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", f"{WORK}/mix02.wav"], check=True); print("mix02.wav")


def final():
    out = f"{WORK}/HOW_CAN_1_KWH_GIVE_4_KWH_OF_HEAT.mp4"
    with open(f"{WORK}/parts02.txt", "w") as fh:
        for n in PARTS: fh.write("".join(f"file '{x}'\n" for x in pieces(n)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/parts02.txt", "-i", f"{WORK}/mix02.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), out], check=True); print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "part": part(int(sys.argv[2]), *[int(x) for x in sys.argv[3:5]])
    elif cmd == "audio": audio()
    elif cmd == "final": final()
    elif cmd == "still":
        os.makedirs(f"{WORK}/ov02", exist_ok=True)
        for s in sys.argv[2].split(","): f = int(round(float(s) * FPS)); cv2.imwrite(f"{WORK}/ov02/ov_{f:04d}.jpg", compose(f))
