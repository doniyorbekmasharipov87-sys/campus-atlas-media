"""TikTok (uz) TAX SERIES for newcomers in Finland. One template, several episodes (facts from vero.fi, checked 17 Dec 2026).
Usage: python3 t_uz_tax.py <workdir> <episode>   (episode: card | deduct | taxnum | return)
Workdir: voice.mp3 (ElevenLabs v3), w.json (Scribe words). Big glossy object in frame 0, warm teal/green page palette, karaoke captions."""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

wd, EP = sys.argv[1], sys.argv[2]
SPEED = {"card": 1.03, "deduct": 1.1, "taxnum": 1.05, "return": 1.05}[EP]; LEAD = 0.1
words = [w for w in json.load(open(f"{wd}/w.json"))["words"] if w.get("type") == "word" and w["text"] not in ("—", "-")]
for w in words:
    w["start"] = w["start"] / SPEED + LEAD; w["end"] = w["end"] / SPEED + LEAD; w["text"] = w["text"].replace("'", "‘")
def at(token, nth=1, default=None):
    k = 0
    for w in words:
        if w["text"].lower().rstrip(".,;:?!") == token.lower():
            k += 1
            if k == nth: return w["start"]
    if default is not None: return default
    raise KeyError(token)
FIX = {"Finlandiyada": "Finlyandiyada", "OmaVeroda": "OmaVero’da", "OmaVeroga": "OmaVero’ga", "OmaVeroda.": "OmaVero’da.", "Saliqni": "Soliqni", "chegirmanni": "chegirmani", "töttemisskassa": "työttömyyskassa", "kortni,": "verokortti,", "kortni": "verokortti"}
_w = []
for i, w in enumerate(words):
    if w["text"] == "Vero" and i + 1 < len(words) and words[i + 1]["text"].startswith("kortni"):
        words[i + 1]["start"] = w["start"]; continue
    w["text"] = FIX.get(w["text"], w["text"]); _w.append(w)
words = _w
DUR = words[-1]["end"] + 1.8

INK, RED, GOLD, WHITE, GREEN, ORANGE, BLUE = (20, 45, 50), (225, 40, 60), (255, 196, 40), (255, 255, 255), (20, 150, 110), (245, 140, 20), (40, 110, 230)
fT, fB, fO, fC, fS = font("Bold", 80), font("Bold", 54), font("Bold", 44), font("Bold", 56), font("Medium", 32)

def gradient(top, mid, bot):
    y = np.linspace(0, 1, H)[:, None]; top, mid, bot = map(np.array, (top, mid, bot))
    g = np.where(y < 0.5, top * (1 - 2 * y) + mid * 2 * y, mid * (2 - 2 * y) + bot * (2 * y - 1))
    im = Image.fromarray(g[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(3)
    for _ in range(70):
        x, y0, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(5, 18)
        d.ellipse([x - r, y0 - r, x + r, y0 + r], fill=(255, 255, 255, 45))
    return im.filter(ImageFilter.GaussianBlur(3))
BGI = gradient((40, 190, 170), (120, 220, 160), (255, 230, 150)) if EP in ("card", "taxnum") else gradient((60, 170, 230), (110, 215, 170), (255, 225, 140))
SNOW = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(3, 7)) for i in range(70)]

def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)
def badge(d, y, s, f, bg, fg=WHITE):
    tw = d.textlength(s, font=f)
    if tw > 900: f = font("Bold", int(f.size * 900 / tw)); tw = d.textlength(s, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 30, y - 10, (W + tw) / 2 + 30, y + f.size + 22], radius=24, fill=bg); ctext(d, y, s, f, fg)
def panel(d, y0, y1): d.rounded_rectangle([80, y0, W - 80, y1], radius=30, fill=WHITE)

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

def shadowed(im, spr, cx, cy, rot=0):
    if rot: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.getchannel("A").point(lambda a: a * 0.35))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.paste((0, 50, 40), (int(cx - spr.width / 2 + 14), int(cy - spr.height / 2 + 22)), sh)
    im.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)

# ---------- objects ----------
def payslip(cut):
    S = Image.new("RGBA", (620, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([0, 0, 620, 520], radius=28, fill=WHITE)
    d.rounded_rectangle([0, 0, 620, 90], radius=28, fill=(30, 120, 200)); d.rectangle([0, 60, 620, 90], fill=(30, 120, 200))
    d.text((32, 18), "PALKKALASKELMA", font=font("Bold", 40), fill=WHITE)
    d.text((32, 120), "Brutto maosh", font=font("Medium", 36), fill=(90, 100, 110)); d.text((380, 112), "2 000 €", font=font("Bold", 48), fill=INK)
    d.text((32, 200), "Soliq", font=font("Medium", 36), fill=(90, 100, 110)); d.text((380, 192), f"−{int(1200 * cut)} €", font=font("Bold", 48), fill=RED)
    d.line([(32, 280), (588, 280)], fill=(220, 225, 230), width=4)
    d.text((32, 300), "Qo‘lga", font=font("Bold", 40), fill=INK); d.text((380, 292), f"{2000 - int(1200 * cut)} €", font=font("Bold", 56), fill=GREEN if cut < 0.5 else RED)
    d.rounded_rectangle([32, 400, 588, 450], radius=20, fill=(235, 240, 245))
    d.rounded_rectangle([32, 400, 32 + 556 * (1 - 0.6 * cut), 450], radius=20, fill=(60, 190, 120))
    return S

def stamp(text, col, size=150):
    f = font("Bold", size); tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f))
    S = Image.new("RGBA", (tw + 80, size + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([0, 0, tw + 79, size + 69], radius=30, fill=col); d.rounded_rectangle([10, 10, tw + 69, size + 59], radius=24, outline=WHITE, width=6)
    d.text((40, 20), text, font=f, fill=WHITE); return S

def taxcard():
    S = Image.new("RGBA", (560, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    for i in range(340): d.line([(0, i), (560, i)], fill=(30 + i // 6, 160 - i // 8, 120))
    m = Image.new("L", (560, 340), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 559, 339], radius=30, fill=255); S.putalpha(m); d = ImageDraw.Draw(S)
    d.text((34, 26), "VEROKORTTI", font=font("Bold", 52), fill=WHITE); d.text((34, 96), "soliq kartasi 2027", font=font("Medium", 32), fill=(220, 255, 240))
    d.ellipse([380, 150, 520, 290], fill=GOLD); ctext(d, 172, "%", font("Bold", 90), INK, x=450)
    d.text((34, 200), "Tax %  ·  limit €", font=font("Bold", 36), fill=WHITE); d.text((34, 260), "OmaVero", font=font("Medium", 32), fill=(220, 255, 240))
    return S

def coins(n_vis, t):
    S = Image.new("RGBA", (520, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    for i in range(n_vis):
        y = 470 - i * 46; x = 260 + 10 * math.sin(i * 1.7)
        d.ellipse([x - 160, y - 10, x + 160, y + 60], fill=(190, 130, 20)); d.rectangle([x - 160, y + 10, x + 160, y + 25], fill=(190, 130, 20))
        d.ellipse([x - 160, y - 25, x + 160, y + 45], fill=GOLD); d.ellipse([x - 120, y - 15, x + 120, y + 35], outline=(255, 230, 120), width=5)
    top = 470 - (n_vis - 1) * 46
    ctext(d, top - 32, "€", font("Bold", 64), (150, 100, 10), x=260 + 10 * math.sin((n_vis - 1) * 1.7))
    return S

def rows(d, y0, items, t, h=112):
    for i, (t0, num, a, b, col) in enumerate(items):
        if t < t0: continue
        u = ease(min(1, (t - t0) / 0.4)); x0 = 80 + (1 - u) * 300; y = y0 + i * (h + 18)
        d.rounded_rectangle([x0, y, W - 80, y + h], radius=24, fill=(255, 255, 255, int(255 * u)))
        d.ellipse([x0 + 18, y + h / 2 - 38, x0 + 94, y + h / 2 + 38], fill=col); ctext(d, y + h / 2 - 32, num, fB, WHITE, x=x0 + 56)
        d.text((x0 + 116, y + 10), a, font=fO, fill=INK)
        if b: d.text((x0 + 116, y + 62), b, font=font("Medium", 30), fill=(80, 100, 100))

def source(d, lines):
    panel(d, 1080, 1320); ctext(d, 1095, "Manba: vero.fi", fB, INK)
    for i, s in enumerate(lines): ctext(d, 1165 + i * 44, s, font("Medium", 32), (60, 80, 80))
    ctext(d, 1275, "Ovoz sun’iy intellekt yordamida", font("Medium", 28), (110, 120, 120))


def idbadge(hl=0.0):
    S = Image.new("RGBA", (640, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([0, 0, 639, 399], radius=30, fill=WHITE)
    d.rounded_rectangle([0, 0, 639, 86], radius=30, fill=(30, 120, 200)); d.rectangle([0, 56, 639, 86], fill=(30, 120, 200))
    d.text((30, 20), "KUVALLINEN TUNNISTE", font=font("Bold", 40), fill=WHITE)
    d.rounded_rectangle([30, 110, 200, 300], radius=20, fill=(200, 225, 245))
    d.ellipse([75, 150, 155, 230], fill=(240, 195, 160)); d.pieslice([62, 120, 168, 210], 180, 360, fill=GOLD); d.rectangle([55, 163, 175, 172], fill=(230, 170, 20))
    d.rounded_rectangle([60, 236, 170, 300], radius=26, fill=ORANGE)
    d.text((225, 112), "Ism Familiya", font=font("Bold", 40), fill=INK); d.text((225, 165), "Työnantaja Oy", font=font("Medium", 32), fill=(90, 100, 110))
    if hl > 0: d.rounded_rectangle([215, 222, 625, 300], radius=18, fill=(255, 225, 80, int(255 * hl)))
    d.text((228, 214), "Veronumero", font=font("Medium", 28), fill=(90, 100, 110)); d.text((228, 248), "1000 1234 5678", font=font("Bold", 44), fill=INK)
    d.text((30, 330), "namuna · ma’lumotlar o‘ylab topilgan", font=font("Medium", 26), fill=(140, 150, 160))
    return S

def helmet():
    S = Image.new("RGBA", (360, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([10, 170, 350, 215], radius=22, fill=(235, 170, 20))
    d.pieslice([50, 20, 310, 330], 180, 360, fill=GOLD); d.rounded_rectangle([160, 22, 200, 175], radius=16, fill=(255, 225, 90))
    d.arc([70, 40, 290, 310], 200, 250, fill=(255, 245, 190), width=10); return S

def phonecard():
    S = Image.new("RGBA", (820, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([0, 0, 819, 299], radius=36, fill=(30, 150, 110))
    d.rounded_rectangle([30, 40, 150, 260], radius=22, fill=WHITE); d.rounded_rectangle([45, 65, 135, 215], radius=10, fill=(200, 235, 220)); d.ellipse([80, 225, 100, 245], fill=(30, 150, 110))
    d.text((185, 45), "Soliq raqami xizmati", font=font("Bold", 40), fill=WHITE)
    d.text((185, 115), "029 497 070", font=font("Bold", 88), fill=GOLD); d.text((185, 225), "oddiy qo‘ng‘iroq narxi", font=font("Medium", 30), fill=(220, 255, 240))
    return S

def ep_taxnum(im, d, t):
    T = ep_taxnum.T; bob = 8 * math.sin(t * 2.2)
    if t < T["fin"]:
        ctext(d, 250, "Qurilishda ishlaysizmi?", fB, INK); badge(d, 330, "Yana 1 raqam kerak!", fT, RED)
        shadowed(im, idbadge(0.5 + 0.5 * math.sin(t * 5)), 500, 880 + bob, rot=-4 + 3 * math.sin(t * 1.7))
        shadowed(im, helmet(), 840, 580 + bob * 1.4, rot=14 + 6 * math.sin(t * 2.4))
        st = stamp("VERONUMERO", ORANGE, 70); shadowed(im, st, 330, 1130 + bob, rot=-6)
    elif t < T["suratli"]:
        ctext(d, 250, "Kimga shart?", fB, INK); badge(d, 330, "Veronumero – majburiy", fT, ORANGE)
        shadowed(im, helmet(), 800, 560 + bob, rot=10)
        d2 = ImageDraw.Draw(im, "RGBA")
        rows(d2, 700, [(T["fin"] + 0.5, "1", "Qurilish maydoni", "rakennustyömaa", BLUE), (T["montaj"], "2", "Montaj ishi", "asennustyö", GREEN),
                       (T["kema"], "3", "Kemasozlik zavodi", "telakka", ORANGE)], t, h=110)
    elif t < T["raqamingizni"]:
        ctext(d, 250, "Raqam ko‘rinib tursin:", fB, INK); badge(d, 330, "suratli ID kartada", fT, BLUE)
        shadowed(im, idbadge(ease(min(1, (t - T["suratli"]) / 0.5))), 540, 800 + bob, rot=-3)
    elif t < T["chet"]:
        ctext(d, 250, "Raqamni qayerdan topasiz?", fB, INK); badge(d, 330, "soliq kartasi · OmaVero", fT, GREEN)
        shadowed(im, taxcard(), 540, 690 + bob, rot=-4)
        d2 = ImageDraw.Draw(im, "RGBA"); panel(d2, 950, 1300)
        ctext(d2, 975, "1) Soliq kartangizda (verokortti)", fO, INK); ctext(d2, 1050, "2) OmaVero’da", fO, INK)
        ctext(d2, 1140, "OmaVero = MyTax (vero.fi)", font("Medium", 34), (80, 100, 100))
    elif t < T["yana"]:
        ctext(d, 250, "Chet ellik ishchi", fB, INK); badge(d, 330, "avval shaxsiy kod", fT, BLUE)
        d2 = ImageDraw.Draw(im, "RGBA")
        rows(d2, 480, [(T["chet"] + 0.3, "1", "Finlyandiya shaxsiy kodi", "henkilötunnus – avval shu kerak", BLUE),
                       (T["shaxsan"] - 0.6, "2", "Xizmat nuqtasiga shaxsan", "vaqtni oldindan band qiling", ORANGE),
                       (T["hujjatlar"], "3", "Odatda 1–3 ish kuni", "hujjatlar to‘liq bo‘lsa", GREEN)], t, h=118)
        if t >= T["hujjatlar"] + 0.8:
            d2 = ImageDraw.Draw(im, "RGBA"); panel(d2, 950, 1300); ctext(d2, 970, "Olib boring:", fB, INK)
            ctext(d2, 1045, "pasport · ish shartnomasi", fO, INK); ctext(d2, 1110, "yashash/ish ruxsati (kerak bo‘lsa)", fO, INK)
            ctext(d2, 1200, "qurilish uchun: forma 2 hafta oldin", font("Medium", 32), (80, 100, 100))
    elif t < T["telefoni"]:
        ctext(d, 250, "Muhim!", fB, INK); badge(d, 330, "Reyestrga o‘zi tushmaydi", fT, RED)
        k = ease(min(1, (t - T["yana"]) / 0.4)); st = stamp("AVTOMATIK EMAS", RED, int(64 + 26 * (1 - k))); shadowed(im, st, 540, 540 + bob, rot=-8)
        d2 = ImageDraw.Draw(im, "RGBA")
        rows(d2, 680, [(T["aloqa"] - 0.8, "1", "OmaVero → Aloqa bo‘limi", "Communication", BLUE),
                       (T["aloqa"] + 0.4, "2", "Soliq to‘lovchi ma’lumotlari", "Taxpayer details", GREEN),
                       (T["aloqa"] + 1.6, "3", "Soliq raqami → qo‘shish", "Tax number", ORANGE)], t, h=104)
        if t >= T["beruvchingiz"] - 0.3:
            d2 = ImageDraw.Draw(im, "RGBA"); panel(d2, 1080, 1300); ctext(d2, 1105, "yoki ish beruvchi", fB, INK); ctext(d2, 1185, "reyestrga kiritishni so‘raydi", fO, GREEN)
    elif t < T["ishga"]:
        ctext(d, 250, "Savol bo‘lsa – qo‘ng‘iroq:", fB, INK); badge(d, 330, "Soliq raqami xizmati", fT, GREEN)
        shadowed(im, phonecard(), 540, 760 + bob, rot=-3 + 2 * math.sin(t * 3))
    else:
        ctext(d, 250, "Ishga chiqishdan oldin", fB, INK); badge(d, 330, "tekshiring va yuboring!", fT, GREEN)
        shadowed(im, idbadge(1.0), 540, 720 + bob, rot=-4 + 3 * math.sin(t * 2))
        source(ImageDraw.Draw(im, "RGBA"), ["Tax number (construction site, shipyard)", "Personal identity codes for workers"])

def taxreturn():
    S = Image.new("RGBA", (560, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([0, 0, 559, 699], radius=26, fill=WHITE)
    d.rounded_rectangle([0, 0, 559, 110], radius=26, fill=(30, 120, 200)); d.rectangle([0, 80, 559, 110], fill=(30, 120, 200))
    d.text((30, 14), "VEROEHDOTUS", font=font("Bold", 50), fill=WHITE); d.text((30, 72), "deklaratsiya · 2026", font=font("Medium", 28), fill=(210, 230, 255))
    rows_ = [("Ish haqi", "25 000 €"), ("Ushlangan soliq", "5 200 €"), ("Chegirmalar", "?"), ("Natija", "")]
    for i, (a, b) in enumerate(rows_):
        y = 150 + i * 110; d.text((30, y), a, font=font("Medium", 34), fill=(90, 100, 110)); d.text((330, y - 6), b, font=font("Bold", 44), fill=RED if b == "?" else INK)
        d.line([(30, y + 70), (530, y + 70)], fill=(225, 230, 235), width=3)
    return S

def coin(txt, col=GOLD):
    S = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.ellipse([0, 10, 250, 260], fill=(190, 130, 20)); d.ellipse([0, 0, 250, 250], fill=col); d.ellipse([22, 22, 228, 228], outline=(255, 235, 140), width=8)
    ctext(d, 70, txt, font("Bold", 92), (130, 80, 0), x=125); return S

def bankcard():
    S = Image.new("RGBA", (600, 370), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    for i in range(370): d.line([(0, i), (600, i)], fill=(40 + i // 5, 60 + i // 8, 200 - i // 6))
    m = Image.new("L", (600, 370), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 599, 369], radius=32, fill=255); S.putalpha(m); d = ImageDraw.Draw(S)
    d.rounded_rectangle([40, 110, 140, 185], radius=12, fill=GOLD); d.text((40, 30), "IBAN", font=font("Bold", 48), fill=WHITE)
    d.text((40, 230), "FI00 0000 0000 0000 00", font=font("Bold", 40), fill=WHITE); d.text((40, 295), "OmaVero → bank hisob raqami", font=font("Medium", 28), fill=(220, 230, 255))
    return S

def ep_return(im, d, t):
    T = ep_return.T; bob = 8 * math.sin(t * 2.2)
    if t < T["har"]:
        ctext(d, 250, "Soliq deklaratsiyasi", fB, INK); badge(d, 330, "To‘ldirmaysiz – TEKSHIRASIZ!", fT, RED)
        shadowed(im, taxreturn(), 470, 870 + bob, rot=-4 + 2 * math.sin(t * 1.5))
        k = 1 + 0.07 * math.sin(t * 7); c = coin("+€"); c = c.resize((int(260 * k), int(260 * k))); shadowed(im, c, 820, 600 + bob * 1.5, rot=10 * math.sin(t * 2))
    elif t < T["hammasi"]:
        ctext(d, 250, "Har bahor, mart oxirigacha", fB, INK); badge(d, 330, "OmaVero + pochta", fT, BLUE)
        if t < T["unda"]: shadowed(im, taxreturn(), 540, 860 + bob, rot=-3)
        else: tr = taxreturn().resize((392, 490)); shadowed(im, tr, 760, 680 + bob, rot=5)
        d2 = ImageDraw.Draw(im, "RGBA")
        rows(d2, 960, [(T["unda"], "1", "Ish beruvchilar", "", BLUE), (T["unda"] + 0.8, "2", "Bank", "", GREEN), (T["unda"] + 1.6, "3", "Soliq kartangiz", "", ORANGE)], t, h=96)
    elif t < T["bu"]:
        ctext(d, 250, "Hammasi to‘g‘rimi?", fB, INK); badge(d, 330, "Hech narsa qilmaysiz", fT, GREEN)
        shadowed(im, taxreturn().resize((420, 525)), 540, 760 + bob, rot=-3)
        if t >= T["lekin"]:
            k = ease(min(1, (t - T["lekin"]) / 0.4)); st = stamp("XATO? TUZATING!", RED, int(70 + 30 * (1 - k))); shadowed(im, st, 540, 1150 + bob, rot=-6)
    elif t < T["keyin"]:
        ctext(d, 250, "Tuzatish muddati (2026 bahor)", fB, INK); badge(d, 330, "Sanangiz deklaratsiyada", fT, ORANGE)
        d2 = ImageDraw.Draw(im, "RGBA")
        for i, day in enumerate(("1", "14", "21", "28")):
            x = 120 + i * 220; u = ease(min(1, max(0, (t - T["bu"] - 1.0 - 0.6 * i) / 0.4)))
            if u <= 0: continue
            y = 520 + (1 - u) * 80
            d2.rounded_rectangle([x, y, x + 180, y + 210], radius=24, fill=WHITE); d2.rounded_rectangle([x, y, x + 180, y + 56], radius=24, fill=RED); d2.rectangle([x, y + 30, x + 180, y + 56], fill=RED)
            ctext(d2, y + 8, "APREL", font("Bold", 34), WHITE, x=x + 90); ctext(d2, y + 70, day, font("Bold", 100), INK, x=x + 90)
        if T["bu"] + 3.5 <= t < T["muddat"] - 0.3:
            panel(d2, 880, 1300); ctext(d2, 920, "Sizning sanangiz:", fB, INK); ctext(d2, 1005, "deklaratsiyangizda", fB, ORANGE)
            ctext(d2, 1090, "va OmaVero’da yozilgan", fO, INK); ctext(d2, 1170, "(2027 sanalari bahorda chiqadi)", font("Medium", 32), (80, 100, 100))
        if t >= T["muddat"] - 0.3:
            panel(d2, 880, 1300); ctext(d2, 905, "OmaVero’da:", fB, INK); ctext(d2, 990, "muddat kuni 23:59 gacha", fB, GREEN)
            ctext(d2, 1080, "qog‘ozda: 16:15 gacha yetib borsin", fO, (80, 100, 100))
            ctext(d2, 1170, "o‘zgartirsangiz → yangi qaror", fO, INK)
    elif t < T["bank"]:
        ctext(d, 250, "Keyin: soliq qarori", fB, INK)
        if t < T["kam"]:
            badge(d, 330, "Ortiqcha to‘ladingizmi? QAYTIM!", fT, GREEN)
            k = ease(min(1, max(0, (t - T["ortiqcha"]) / 0.5))); c = coin("+€"); c = c.resize((int(230 + 90 * k), int(230 + 90 * k))); shadowed(im, c, 540, 700 + bob, rot=8 * math.sin(t * 3))
            if t >= T["iyuldan"] - 0.3:
                d2 = ImageDraw.Draw(im, "RGBA"); panel(d2, 950, 1300); ctext(d2, 975, "iyul → dekabr", fB, GREEN); ctext(d2, 1060, "har kimga o‘z sanasida", fO, INK)
                ctext(d2, 1140, "sana: soliq qarorida yoziladi", font("Medium", 32), (80, 100, 100))
        else:
            badge(d, 330, "Kam to‘ladingizmi?", fT, RED)
            shadowed(im, coin("−€", (245, 120, 90)), 540, 700 + bob)
            d2 = ImageDraw.Draw(im, "RGBA"); panel(d2, 950, 1300); ctext(d2, 990, "qo‘shimcha soliq", fB, RED); ctext(d2, 1075, "(jäännösvero)", fO, INK)
    else:
        ctext(d, 250, "Pul qaytishi uchun:", fB, INK); badge(d, 330, "Bank raqamini kiriting", fT, GREEN)
        shadowed(im, bankcard(), 540, 690 + bob, rot=-4 + 3 * math.sin(t * 2))
        source(ImageDraw.Draw(im, "RGBA"), ["Pre-completed tax return", "Tax refund amount and dates of payment"])

# ---------- episodes ----------
def ep_card(im, d, t):
    T = ep_card.T
    if t < T["fin"]:
        ctext(d, 250, "Maoshdan 60% soliq?!", fB, INK); badge(d, 330, "Soliq kartangiz bormi?", fT, RED)
    elif t < T["yechim"]:
        ctext(d, 250, "Soliq kartasi (verokortti) yo‘q bo‘lsa", fO, INK); badge(d, 330, "60% ushlanadi", fT, RED)
    elif t < T["sorayotganda"]:
        ctext(d, 250, "Yechim: OmaVero", fB, INK); badge(d, 330, "Soliq kartasini so‘rang", fT, GREEN)
    elif t < T["daromad"]:
        ctext(d, 250, "Yillik daromadni taxmin qiling", fB, INK); badge(d, 330, "oylik × 12,5", fT, ORANGE)
    elif t < T["kartani"]:
        ctext(d, 250, "Daromad o‘zgardimi?", fB, INK); badge(d, 330, "Yangi karta – istalgancha", fT, GREEN)
    else:
        ctext(d, 250, "Kartani ish beruvchiga yuboring", fO, INK); badge(d, 330, "Saqlang va yuboring", fT, GREEN)
    bob = 8 * math.sin(t * 2.2)
    if t < T["yechim"]:
        cut = ease(min(1, max(0, (t - T["ushlanadi"] + 0.6) / 1.0))) if t >= T["fin"] else 0
        ps = payslip(cut); ps = ps.resize((int(ps.width * 0.88), int(ps.height * 0.88)), Image.LANCZOS); shadowed(im, ps, 520, 850 + bob, rot=3 * math.sin(t * 1.3))
        k = 1 + 0.08 * math.sin(t * 7)
        st = stamp("60%", RED, int(130 * k)); shadowed(im, st, 850, 545 + bob, rot=-12)
        if t >= T["vero"] - 0.2: d2 = ImageDraw.Draw(im, "RGBA"); panel(d2, 1100, 1300); ctext(d2, 1120, "Soliq kartasi yo‘q → 60%", fB, RED); ctext(d2, 1200, "2 000 € dan qo‘lga atigi 800 €", fO, INK)
    elif t < T["sorayotganda"]:
        shadowed(im, taxcard(), 540, 650 + bob, rot=-4)
        d2 = ImageDraw.Draw(im, "RGBA")
        rows(d2, 880, [(T["yechim"] + 0.8, "1", "OmaVero’ga kiring", "bank kodlari yoki mobil sertifikat", BLUE),
                       (T["karta"], "2", "Soliq kartasini so‘rang", "ko‘pincha darhol tayyor", GREEN),
                       (T["bazan"], "3", "Ba’zan 1–3 ish kuni", "soliq xodimi ko‘rib chiqsa", ORANGE)], t, h=104)
    elif t < T["kartani"]:
        shadowed(im, taxcard(), 540, 600 + bob, rot=-4)
        d2 = ImageDraw.Draw(im, "RGBA")
        panel(d2, 820, 1300)
        ctext(d2, 845, "Oylik maosh:", fO, INK)
        ctext(d2, 905, "2 000 € × 12,5 = 25 000 €" if t >= T["masalan"] else "oylik × 12,5 = yillik", fB, GREEN)
        ctext(d2, 990, "(12,5 = 12 oy + yarim oylik ta’til puli)", font("Medium", 30), (90, 100, 110))
        if t >= T["soatbay"]:
            ctext(d2, 1050, "Soatbay:", fO, INK); ctext(d2, 1105, "15 € × 60 soat × 12 = 10 800 €", font("Bold", 46), BLUE)
        if t >= T["daromad"]: ctext(d2, 1200, "Daromad o‘zgarsa → yangi karta", fO, RED)
    else:
        shadowed(im, taxcard(), 540, 640 + bob, rot=-4 + 4 * math.sin(t * 3))
        source(ImageDraw.Draw(im, "RGBA"), ["Tax card for wages (Wages)", "60% – kartasiz ish haqi"])

def ep_deduct(im, d, t):
    T = ep_deduct.T
    if t < T["birinchi"]:
        ctext(d, 250, "Soliqni QONUNIY kamaytirish", fB, INK); badge(d, 330, "3 ta chegirma", fT, GREEN)
    elif t < T["ikkinchi"]:
        ctext(d, 250, "1. Ishga borish xarajatlari", fB, INK); badge(d, 330, "eng arzon transport", fT, BLUE)
    elif t < T["uchinchi"]:
        ctext(d, 250, "2. Työttömyyskassa badali", fB, INK); badge(d, 330, "chegiriladi ✓".replace("✓", ""), fT, GREEN)
    elif t < T["qaysi"]:
        ctext(d, 250, "3. Ish uchun xarajatlar", fB, INK); badge(d, 330, "750 € avtomatik", fT, ORANGE)
    else:
        ctext(d, 250, "Qaysi birini bilmagan edingiz?", fB, INK); badge(d, 330, "Izohda yozing!", fT, GREEN)
    bob = 8 * math.sin(t * 2.2)
    if t < T["birinchi"]:
        n = 4 + int(min(5, t * 2.5)); c = coins(n, t); c = c.resize((int(c.width * 1.45), int(c.height * 1.45)), Image.LANCZOS)
        shadowed(im, c, 500, 860 + bob)
        st = stamp("−€", GREEN, 150); shadowed(im, st, 830, 560 + bob, rot=-10)
    elif t < T["ikkinchi"]:
        shadowed(im, coins(5, t), 900, 560 + bob)
        d2 = ImageDraw.Draw(im, "RGBA")
        rows(d2, 700, [(T["birinchi"] + 0.5, "🚌".replace("🚌", "1"), "Odatda: jamoat transporti", "eng arzon chipta narxi", BLUE),
                       (T["mashina"], "2", "Mashina – faqat agar:", "transport yo‘q · bekat ≥ 3 km uzoq", ORANGE),
                       (T["kutish"], "3", "kutish ≥ 2 soat jami", "yoki 00:00–05:00 da yo‘lga chiqish", ORANGE),
                       (T["avval"], "4", "Avval o‘z ulushingiz ayriladi", "aniq summa: vero.fi", RED)], t, h=104)
    elif t < T["uchinchi"]:
        shadowed(im, coins(7, t), 540, 700 + bob)
        d2 = ImageDraw.Draw(im, "RGBA")
        panel(d2, 1000, 1310); ctext(d2, 1015, "Työttömyyskassa → chegiriladi", fO, GREEN)
        ctext(d2, 1070, "(ishsizlik kassasi a’zolik badali)", font("Medium", 32), (80, 100, 100))
        if t >= T["diqqat"]:
            ctext(d2, 1145, "Kasaba uyushmasi badali", fO, INK); ctext(d2, 1210, "2026-yildan → chegirilmaydi", fB, RED)
            k = ease(min(1, (t - T["diqqat"]) / 0.4)); st = stamp("2026", RED, int(90 + 40 * (1 - k))); shadowed(im, st, 850, 520 + bob, rot=-12)
    elif t < T["qaysi"]:
        shadowed(im, coins(6, t), 540, 640 + bob)
        d2 = ImageDraw.Draw(im, "RGBA")
        rows(d2, 880, [(T["uchinchi"] + 0.4, "1", "Ish asboblari va boshqalar", "ish uchun sotib olingan", BLUE),
                       (T["yetti"], "2", "750 € avtomatik", "ish haqi bo‘lsa, o‘zi beriladi", GREEN),
                       (T["xarajatingiz"], "3", "Ko‘p bo‘lsa – to‘liq summa", "o‘zingiz kiritasiz · chekni saqlang", ORANGE)], t, h=104)
    else:
        shadowed(im, coins(8, t), 540, 700 + bob)
        source(ImageDraw.Draw(im, "RGBA"), ["What will change in taxation in 2026", "Commuting expenses · Production of income"])

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r in SNOW:
        yy = (y + t * 50 * r / 5) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 140))
    EPF[EP](im, d, t)
    d = ImageDraw.Draw(im, "RGBA"); caption(d, t)
    ctext(d, 1500, "@evropa_hayoti_2026", fS, (30, 80, 70))
    return im

if EP == "card":
    ep_card.T = dict(fin=at("finlyandiyada"), ushlanadi=at("ushlanadi"), vero=at("bu"), yechim=at("yechim"), karta=at("ko‘pincha"),
                     bazan=at("ba’zan", 1, at("ba‘zan", 1, at("ko‘pincha") + 2)), sorayotganda=at("so‘rayotganda"), masalan=at("masalan"),
                     soatbay=at("soatbay"), daromad=at("daromad"), kartani=at("kartani"))
if EP == "deduct":
    ep_deduct.T = dict(birinchi=at("birinchi"), mashina=at("mashina"), kutish=at("kutish"), avval=at("avval"), ikkinchi=at("ikkinchi"),
                       diqqat=at("diqqat"), uchinchi=at("uchinchi"), yetti=at("750"), xarajatingiz=at("xarajatingiz"), qaysi=at("qaysi"))
if EP == "taxnum":
    ep_taxnum.T = dict(fin=at("finlyandiyada"), montaj=at("montaj"), kema=at("kemasozlik"), suratli=at("suratli"), raqamingizni=at("raqamingizni"),
                       chet=at("chet"), shaxsan=at("shaxsan"), hujjatlar=at("hujjatlar"), yana=at("yana", 2), aloqa=at("aloqa"),
                       beruvchingiz=at("beruvchingiz"), telefoni=at("telefoni"), ishga=at("ishga"))
if EP == "return":
    ep_return.T = dict(har=at("har"), unda=at("unda"), hammasi=at("hammasi"), lekin=at("lekin", 2), bu=at("bu"), muddat=at("muddat"),
                       keyin=at("keyin"), ortiqcha=at("ortiqcha"), iyuldan=at("iyuldan"), kam=at("kam"), bank=at("bank", 2))
EPF = {"card": ep_card, "deduct": ep_deduct, "taxnum": ep_taxnum, "return": ep_return}

if __name__ == "__main__":
    out = f"{wd}/uz_tax_{EP}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.mp3", "-af", f"atempo={SPEED}", f"{wd}/voice_fast.wav"], check=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    TT = EPF[EP].T; pings = [(v, 440 + 60 * (i % 5), 0.22) for i, v in enumerate(sorted(TT.values()))]
    music = synth(DUR, pings, base=164.81, pad_level=0.03, path=f"{wd}/music.wav")
    L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice_fast.wav", "-i", music, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.28[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in [0.0, 0.6] + [v + 1.2 for v in sorted(TT.values())][::2] + [DUR - 1]:
        frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, {k: round(v, 2) for k, v in TT.items()})
