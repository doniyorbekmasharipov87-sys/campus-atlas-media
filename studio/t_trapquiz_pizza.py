"""TRAP QUIZ format demo: one 18-inch pizza vs two 12-inch pizzas. Bright, cheerful, karaoke captions.
Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (word timestamps of the ORIGINAL speed). SPEED speeds up voice."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

SPEED, LEAD = 1.3, 0.15
wd = sys.argv[1] if len(sys.argv) > 1 else "."
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word"]
for w in words:
    w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD
def at(token, nth=1):
    k = 0
    for w in words:
        if w["text"].lower().strip(".,;:?!") == token.lower():
            k += 1
            if k == nth: return w["start"]
    raise KeyError(token)
T = dict(trap=at("trap"), q=at("one"), A=at("a,"[:-1]) if False else words[[i for i, w in enumerate(words) if w["text"].startswith("A,")][0]]["start"],
         B=at("b"), C=at("c"), comment=at("comment"), c3=at("three"), c2=at("two", 4), c1=at("one", 3),
         expl=at("circle"), n254=at("254"), n226=at("226"), ans=at("answer"))
DUR = words[-1]["end"] + 1.6

# ---------- static art ----------
def gradient():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([255, 214, 150]), np.array([255, 150, 120])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    return Image.fromarray(g.astype(np.uint8))
BGI = gradient()

def pizza_sprite(d, seed):
    s = 2; D = int(d * s); im = Image.new("RGBA", (D + 40, D + 40), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    o = 20
    dr.ellipse([o, o + 14, o + D, o + D + 14], fill=(120, 60, 30, 90))
    dr.ellipse([o, o, o + D, o + D], fill=(214, 140, 60, 255))
    m = D * 0.07; dr.ellipse([o + m, o + m, o + D - m, o + D - m], fill=(255, 200, 80, 255))
    rnd = random.Random(seed); R = D / 2 - m
    for _ in range(int(9 * (d / 300) ** 2) + 5):
        a = rnd.uniform(0, 2 * math.pi); r = R * math.sqrt(rnd.uniform(0.02, 0.75)); pr = D * 0.065
        cx, cy = o + D / 2 + r * math.cos(a), o + D / 2 + r * math.sin(a)
        dr.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=(200, 40, 40, 255))
        dr.ellipse([cx - pr * 0.5, cy - pr * 0.6, cx - pr * 0.1, cy - pr * 0.2], fill=(235, 90, 80, 255))
    for _ in range(int(6 * (d / 300) ** 2) + 3):
        a = rnd.uniform(0, 2 * math.pi); r = R * math.sqrt(rnd.uniform(0.05, 0.8)); pr = D * 0.025
        cx, cy = o + D / 2 + r * math.cos(a), o + D / 2 + r * math.sin(a)
        dr.ellipse([cx - pr * 1.6, cy - pr, cx + pr * 1.6, cy + pr], fill=(60, 150, 60, 255))
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)
BIG, SM1, SM2 = pizza_sprite(400, 1), pizza_sprite(267, 2), pizza_sprite(267, 3)
POS = {"big": (290, 735), "s1": (800, 600), "s2": (800, 880)}

fT, fB, fO, fC, fS = font("Bold", 84), font("Bold", 56), font("Bold", 50), font("Bold", 58), font("Medium", 32)
INK = (40, 20, 30)

def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)

def caption(d, t):
    # chunk of up to 4 words; current word highlighted
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,;?!": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ch in chunks:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            f = fC if tw < 960 else font("Bold", int(58 * 960 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 1350
            d.rounded_rectangle([x - 28, y - 14, x + tw + 28, y + f.size + 22], radius=26, fill=(40, 20, 30))
            for w in ch:
                ww = d.textlength(w["text"] + " ", font=f)
                d.text((x, y), w["text"], font=f, fill=(255, 220, 60) if w["start"] <= t <= w["end"] + 0.1 else (255, 255, 255))
                x += ww
            return

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im)
    # title / badges (visible from frame 0)
    if t < T["q"]:
        ctext(d, 230, "Most people pick", fT, INK); ctext(d, 330, "the 2 small pizzas", fT, (200, 40, 60))
        if t >= T["trap"]:
            s = 1 + 0.15 * max(0, 1 - (t - T["trap"]) / 0.3)
            fx = font("Bold", int(72 * s)); txt = "IT'S A TRAP!"; tw = d.textlength(txt, font=fx)
            d.rounded_rectangle([(W - tw) / 2 - 30, 440 - 10, (W + tw) / 2 + 30, 440 + fx.size + 20], radius=24, fill=(230, 40, 60))
            ctext(d, 440, txt, fx, (255, 255, 255))
    else:
        ctext(d, 240, "1 × 18-inch  or  2 × 12-inch?", fB, INK); ctext(d, 320, "Which is MORE pizza?", fT, (200, 40, 60))
    # pizzas with a gentle bob
    for key, spr in (("big", BIG), ("s1", SM1), ("s2", SM2)):
        cx, cy = POS[key]; bob = 6 * math.sin(t * 2.2 + (0 if key == "big" else 1.5))
        im.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2 + bob)), spr)
    if t >= T["q"]:
        ctext(d, 960, "18 in", fB, INK, x=290)
        for yy in (POS["s1"][1], POS["s2"][1]): ctext(d, yy - 20, "12 in", font("Bold", 34), INK, x=1010)
    # explanation: area bars
    if t >= T["expl"]:
        y0 = 1060; d.rounded_rectangle([90, y0 - 20, W - 90, y0 + 230], radius=30, fill=(255, 255, 255))
        ctext(d, y0, "area grows with size²", fB, INK)
        full = 760
        for i, (lab, val, t0, col) in enumerate((("1 × 18 in", 254, T["n254"], (60, 170, 90)), ("2 × 12 in", 226, T["n226"], (230, 90, 60)))):
            if t >= t0:
                u = ease((t - t0) / 0.8); y = y0 + 80 + i * 70
                d.rounded_rectangle([140, y, 140 + full * val / 254 * u, y + 50], radius=20, fill=col)
                d.text((160, y + 4), f"{lab}: {int(val * u)} in²", font=font("Bold", 38), fill=(255, 255, 255))
    elif t >= T["A"]:
        # options
        opts = [("A", "the two 12s", T["A"]), ("B", "the one 18", T["B"]), ("C", "exactly the same", T["C"])]
        for i, (L, txt, t0) in enumerate(opts):
            if t < t0: continue
            y = 1050 + i * 92; win = t >= T["ans"]
            col = (255, 255, 255)
            d.rounded_rectangle([110, y, W - 290, y + 78], radius=22, fill=col)
            d.ellipse([130, y + 12, 184, y + 66], fill=(200, 40, 60)); d.text((143, y + 13), L, font=fO, fill=(255, 255, 255))
            d.text((210, y + 12), txt, font=fO, fill=INK)
        if t >= T["comment"]:
            ctext(d, 1335 - 40, "", fS, INK)
        # countdown ring
        for n, t0 in ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])):
            if t0 <= t < t0 + 1.1:
                u = (t - t0) / 1.0; cx, cy = 880, 1145
                d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(255, 255, 255))
                d.arc([cx - 70, cy - 70, cx + 70, cy + 70], -90, -90 + 360 * (1 - u), fill=(200, 40, 60), width=14)
                ctext(d, cy - 50, str(n), font("Bold", 90), INK, x=cx)
    if t >= T["ans"]:
        u = ease((t - T["ans"]) / 0.4)
        d.rounded_rectangle([90, 1040, W - 90, 1300], radius=30, fill=(60, 170, 90))
        ctext(d, 1070, "B — the ONE big pizza ✓".replace("✓", ""), font("Bold", 70), (255, 255, 255))
        ctext(d, 1170, "2 pizzas, LESS pizza (226 < 254 in²)", font("Bold", 44), (255, 255, 255))
        cx, cy = POS["big"]; r = 230 + 10 * math.sin(t * 6)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 170, 90), width=int(12 * u) + 1)
    caption(d, t)
    ctext(d, 1495, "@campusatlaseurope", fS, (110, 60, 60))
    return im

if __name__ == "__main__":
    out = f"{wd}/trapquiz_pizza.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/voice_fast.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    pings = [(T[k], f, 0.25) for k, f in (("trap", 660), ("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("ans", 784))]
    music = synth(DUR, pings, base=146.83, pad_level=0.035, path=f"{wd}/music.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice_fast.wav", "-i", music, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 3.6, T["B"] + 0.5, T["c2"] + 0.3, T["n226"] + 1, T["ans"] + 1):
        frame(s).save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, T)
