"""TikTok (uz): employer Christmas gift tax-free up to 100 EUR/year (Vero, Henkilökuntaedut verotuksessa 3.4.2).
Big glossy gift box that pops open, warm teal/green page palette, karaoke captions, source card at the end.
Inputs in workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe words)."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

SPEED, LEAD = 1.0, 0.1
wd = sys.argv[1] if len(sys.argv) > 1 else "."
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word" and w["text"] != "—"]
for w in words:
    w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD
    w["text"] = w["text"].replace("'", "‘")
def at(token, nth=1):
    k = 0
    for w in words:
        if w["text"].lower().rstrip(".,;:?!") == token.lower():
            k += 1
            if k == nth: return w["start"]
    raise KeyError(token)
T = dict(bil=at("bilasizmi"), vero=at("finlyandiya"), n100=at("100"), lekin=at("lekin"), b1=at("birinchi"), b2=at("ikkinchi"),
         b3=at("uchinchi"), pul=at("pul", 2), ishhaqi=at("ish", 2), siz=at("siz"), manba=at("manba"), video=at("videoni"))
DUR = words[-1]["end"] + 1.8

INK, RED, GOLD, WHITE, GREEN = (20, 45, 50), (225, 40, 60), (255, 200, 40), (255, 255, 255), (20, 150, 110)
fT, fB, fO, fC, fS = font("Bold", 84), font("Bold", 54), font("Bold", 44), font("Bold", 56), font("Medium", 32)

def gradient():
    y = np.linspace(0, 1, H)[:, None]
    top, mid, bot = np.array([40, 190, 170]), np.array([120, 220, 160]), np.array([255, 230, 150])
    g = np.where(y < 0.5, top * (1 - 2 * y) + mid * 2 * y, mid * (2 - 2 * y) + bot * (2 * y - 1))
    im = Image.fromarray(g[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(11)
    for _ in range(70):
        x, y0, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(5, 18)
        d.ellipse([x - r, y0 - r, x + r, y0 + r], fill=(255, 255, 255, 45))
    return im.filter(ImageFilter.GaussianBlur(3))
BGI = gradient()
SNOW = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(3, 8)) for i in range(90)]

def gift(open_u, t):
    """Glossy gift box sprite (420 wide). open_u 0..1 lifts and tilts the lid."""
    S = Image.new("RGBA", (760, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(S, "RGBA")
    bx0, by0, bx1, by1 = 140, 330, 560, 680
    d.ellipse([110, 650, 590, 715], fill=(0, 60, 50, 70))                          # shadow
    # body with vertical shading
    for i in range(bx1 - bx0):
        s = 0.75 + 0.35 * math.sin(math.pi * i / (bx1 - bx0))
        d.line([(bx0 + i, by0), (bx0 + i, by1)], fill=(int(225 * s), int(40 * s), int(60 * s)))
    d.rectangle([330, by0, 370, by1], fill=GOLD); d.rectangle([336, by0, 346, by1], fill=(255, 240, 150))
    # light glow out of the box when open
    if open_u > 0:
        for k in range(14, 0, -1):
            a = int(16 * open_u * (15 - k) / 14)
            d.polygon([(bx0 + 20, by0), (bx1 - 20, by0), (bx1 + k * 14, by0 - 260 - k * 10), (bx0 - k * 14, by0 - 260 - k * 10)], fill=(255, 245, 170, a))
        rnd = random.Random(int(t * 12))
        for _ in range(int(30 * open_u)):
            x, y = rnd.uniform(bx0, bx1), by0 - rnd.uniform(0, 300); r = rnd.uniform(3, 9)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 200, 230))
    # lid
    lid = Image.new("RGBA", (480, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lid)
    ld.rounded_rectangle([0, 40, 480, 130], radius=14, fill=(240, 60, 80)); ld.rectangle([220, 40, 260, 130], fill=GOLD)
    for sx in (-1, 1):  # bow loops
        ld.ellipse([240 + sx * 15 - (110 if sx > 0 else 0) - (0 if sx > 0 else 0), 0, 240 + sx * 15 + (110 if sx < 0 else 0), 60] if False else
                   ([250, 0, 360, 58] if sx > 0 else [120, 0, 230, 58]), outline=GOLD, width=16)
    ld.ellipse([222, 22, 258, 58], fill=(255, 220, 80))
    ang = 18 * open_u; lid = lid.rotate(ang, resample=Image.BICUBIC, expand=True)
    S.alpha_composite(lid, (int(110 + 60 * open_u), int(by0 - 120 - 170 * open_u)))
    # 100 € tag on a string
    d.line([(bx1 - 30, by0 + 40), (bx1 + 40, by0 + 150)], fill=GOLD, width=5)
    sw = 8 * math.sin(t * 2.4)
    tag = Image.new("RGBA", (200, 90), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
    td.rounded_rectangle([0, 0, 200, 90], radius=16, fill=WHITE); td.ellipse([12, 36, 28, 52], fill=(200, 200, 200))
    td.text((36, 14), "100 €", font=font("Bold", 46), fill=RED)
    tag = tag.rotate(-15 + sw, resample=Image.BICUBIC, expand=True); S.alpha_composite(tag, (bx1 + 5, by0 + 140))
    return S

def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)
def badge(d, y, s, f, bg, fg=WHITE):
    tw = d.textlength(s, font=f); d.rounded_rectangle([(W - tw) / 2 - 30, y - 10, (W + tw) / 2 + 30, y + f.size + 22], radius=24, fill=bg)
    ctext(d, y, s, f, fg)

def caption(d, t):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ch in chunks:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            f = fC if tw < 920 else font("Bold", int(56 * 920 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 1360
            d.rounded_rectangle([x - 28, y - 14, x + tw + 28, y + f.size + 22], radius=26, fill=INK)
            for w in ch:
                d.text((x, y), w["text"], font=f, fill=(255, 220, 60) if w["start"] <= t <= w["end"] + 0.1 else WHITE)
                x += d.textlength(w["text"] + " ", font=f)
            return

def card(d, y, num, title, sub, col, u):
    x0 = 90 + (1 - u) * 300
    d.rounded_rectangle([x0, y, W - 90, y + 116], radius=24, fill=(255, 255, 255, int(255 * u)))
    d.ellipse([x0 + 18, y + 20, x0 + 94, y + 96], fill=col); ctext(d, y + 26, num, fB, WHITE, x=x0 + 56)
    d.text((x0 + 118, y + 12), title, font=fO, fill=INK); d.text((x0 + 118, y + 66), sub, font=font("Medium", 30), fill=(80, 100, 100))

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r in SNOW:  # falling snow
        yy = (y + t * 60 * r / 5) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 150))
    # title
    if t < T["vero"]:
        ctext(d, 250, "Ishxonadan SOVG‘A oldingizmi?", fB, INK); badge(d, 330, "Soliqsizmi?", fT, RED)
    elif t < T["lekin"]:
        ctext(d, 250, "Vero qoidasi (Finlyandiya)", fB, INK); badge(d, 330, "yiliga jami 100 € gacha", fT, GREEN)
    elif t < T["pul"]:
        ctext(d, 250, "100 € gacha soliqsiz, agar…", fB, INK); badge(d, 330, "3 ta shart", fT, RED)
    elif t < T["siz"]:
        ctext(d, 250, "Naqd pul berilsa-chi?", fB, INK); badge(d, 330, "= ish haqi → soliq", fT, RED)
    elif t < T["manba"]:
        ctext(d, 250, "Sizga nima sovg‘a qilishdi?", fB, INK); badge(d, 330, "Izohda yozing!", fT, GREEN)
    else:
        ctext(d, 250, "Saqlab qo‘ying", fB, INK); badge(d, 330, "Do‘stingizga yuboring", fT, GREEN)
    # gift (big until the conditions, then smaller at the top-right)
    open_u = ease(min(1, max(0, (t - T["bil"]) / 0.7)))
    g = gift(open_u, t)
    small = ease(min(1, max(0, (t - T["lekin"]) / 0.6)))
    sc = 0.95 - 0.5 * small; bob = 8 * math.sin(t * 2.2)
    if t < T["bil"]:
        sc *= 1 + 0.04 * math.sin(t * 9)  # little wiggle before it opens
    gs = g.resize((int(g.width * sc), int(g.height * sc)), Image.LANCZOS)
    cx = 540 + 330 * small; cy = 820 - 300 * small + bob
    if T["pul"] <= t < T["siz"]:
        gs = g.resize((int(g.width * 0.7), int(g.height * 0.7)), Image.LANCZOS); cx, cy = 540, 740 + bob
    elif t >= T["siz"]:
        k = 0.62 + 0.25 * ease(min(1, (t - T["siz"]) / 0.6)) if t < T["manba"] else 0.72
        gs = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS); cx, cy = 560, 800 + bob
    im.alpha_composite(gs, (int(cx - gs.width / 2), int(cy - gs.height / 2))) if im.mode == "RGBA" else im.paste(gs, (int(cx - gs.width / 2), int(cy - gs.height / 2)), gs)
    d = ImageDraw.Draw(im, "RGBA")
    if T["vero"] <= t < T["lekin"]:
        d.rounded_rectangle([140, 1140, W - 140, 1300], radius=30, fill=WHITE)
        ctext(d, 1160, "butun jamoaga kichik sovg‘a", fO, INK)
        u = ease(min(1, max(0, (t - T["n100"]) / 0.5)))
        ctext(d, 1220, f"≤ {int(100 * u)} € / yil", font("Bold", 56), GREEN)
    if T["b1"] <= t < T["pul"]:
        items = [(T["b1"], "1", "Naqd pul EMAS", "pul yoki pulga teng narsa – ish haqi", RED),
                 (T["b2"], "2", "Karta: shaxsiy va aniq", "aniq narsa/xizmat, pulga almashmaydi", (240, 140, 20)),
                 (T["b3"], "3", "Butun xodimlarga", "faqat bittasiga emas – hammaga", GREEN)]
        for i, (t0, n, a, b, col) in enumerate(items):
            if t >= t0: card(d, 700 + i * 140, n, a, b, col, ease(min(1, (t - t0) / 0.4)))
    if T["pul"] <= t < T["siz"]:
        u = ease(min(1, max(0, (t - T["ishhaqi"]) / 0.4)))
        if u > 0:
            st = Image.new("RGBA", (620, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([0, 0, 620, 170], radius=26, outline=RED, width=12, fill=(255, 255, 255, 230))
            sd.text((40, 30), "ISH HAQI", font=font("Bold", 96), fill=RED)
            st = st.rotate(-8, expand=True, resample=Image.BICUBIC); k = 1.4 - 0.4 * u
            st = st.resize((int(st.width * k), int(st.height * k)))
            im.paste(st, (int(540 - st.width / 2), int(1180 - st.height / 2)), st); d = ImageDraw.Draw(im, "RGBA")
    if t >= T["manba"]:
        d.rounded_rectangle([90, 1110, W - 90, 1320], radius=30, fill=WHITE)
        ctext(d, 1125, "Manba: vero.fi", fB, INK)
        ctext(d, 1195, "“Henkilökuntaedut verotuksessa”, 3.4.2", font("Medium", 34), (60, 80, 80))
        ctext(d, 1245, "Ovoz sun’iy intellekt yordamida", font("Medium", 30), (100, 110, 110))
    caption(d, t)
    ctext(d, 1500, "@evropa_hayoti_2026", fS, (30, 80, 70))
    return im

if __name__ == "__main__":
    out = f"{wd}/uz_gift.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    pings = [(T[k], f, 0.25) for k, f in (("bil", 784), ("n100", 660), ("b1", 440), ("b2", 494), ("b3", 523), ("ishhaqi", 330), ("siz", 660))]
    music = synth(DUR, pings, base=174.61, pad_level=0.035, path=f"{wd}/music.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice.mp3", "-i", music, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.3[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.6, T["bil"] + 1, T["n100"] + 1, T["b2"] + 1, T["b3"] + 1, T["ishhaqi"] + 1, T["siz"] + 1, T["manba"] + 2, T["video"] + 1):
        frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, {k: round(v, 2) for k, v in T.items()})
