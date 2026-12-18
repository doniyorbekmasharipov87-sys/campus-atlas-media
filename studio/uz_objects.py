"""Shared Uzbek-page (TikTok @evropa_hayoti_2026) objects: glossy payslip, stamps, tax card, coins, ID badge, helmet, phone card, row cards.
Extracted from t_uz_tax.py on 18 Dec 2026 so new templates can reuse them."""
import math
from PIL import Image, ImageDraw, ImageFilter
from studio import font, W, H, ease
INK, RED, GOLD, WHITE, GREEN, ORANGE, BLUE = (20, 45, 50), (225, 40, 60), (255, 196, 40), (255, 255, 255), (20, 150, 110), (245, 140, 20), (40, 110, 230)
fT, fB, fO, fC, fS = font("Bold", 80), font("Bold", 54), font("Bold", 44), font("Bold", 56), font("Medium", 32)
def ctext(d, y, s, f, fill, x=None):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2 if x is None else x - tw / 2, y), s, font=f, fill=fill)
def badge(d, y, s, f, bg, fg=WHITE):
    tw = d.textlength(s, font=f)
    if tw > 900: f = font("Bold", int(f.size * 900 / tw)); tw = d.textlength(s, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 30, y - 10, (W + tw) / 2 + 30, y + f.size + 22], radius=24, fill=bg); ctext(d, y, s, f, fg)
def panel(d, y0, y1): d.rounded_rectangle([80, y0, W - 80, y1], radius=30, fill=WHITE)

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
