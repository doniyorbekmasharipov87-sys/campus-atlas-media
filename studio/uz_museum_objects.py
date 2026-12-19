"""Museum episode objects for the TikTok (uz) 5-fakt template (19 Dec 2026): glossy museum facade, 0 € ticket,
Senate Square mini-map, visitors podium, Stone Age -> taxi timeline, children's town blocks, opening-hours clock. All own drawings."""
import math
from PIL import Image, ImageDraw, ImageFilter
from studio import font
from uz_objects import INK, RED, GOLD, WHITE, GREEN, ORANGE, BLUE, ctext

PURPLE, TEAL, PINK = (140, 80, 220), (20, 170, 170), (240, 90, 150)

def museum(t=0.0):
    S = Image.new("RGBA", (760, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    for i in range(170):                                                   # warm glossy roof triangle
        c = (255, 190 - i // 3, 80 + i // 4)
        d.line([(380 - i * 2.1, 20 + i), (380 + i * 2.1, 20 + i)], fill=c)
    d.rounded_rectangle([40, 185, 720, 230], radius=10, fill=(250, 240, 220))
    d.rectangle([60, 230, 700, 520], fill=(255, 248, 235))
    cols = [RED, BLUE, GREEN, GOLD, PURPLE, ORANGE]
    for k in range(6):                                                     # colourful columns with a soft glow
        x = 95 + k * 110; c = cols[k]
        d.rounded_rectangle([x, 245, x + 54, 505], radius=14, fill=c)
        d.rectangle([x + 10, 255, x + 18, 495], fill=(255, 255, 255, 110))
    for k in range(3): d.rounded_rectangle([20 + k * 14, 520 + k * 24, 740 - k * 14, 546 + k * 24], radius=8, fill=(230 - k * 15, 225 - k * 15, 215 - k * 15))
    ctext(d, 110, "MUZEY", font("Bold", 56), INK, x=380)
    for k in range(8):                                                     # sparkles
        a = t * 2 + k; x = 380 + 330 * math.cos(a * 0.7 + k); y = 80 + 60 * math.sin(a + k * 1.3)
        r = 6 + 4 * abs(math.sin(a * 3)); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 220))
    return S

def ticket():
    S = Image.new("RGBA", (620, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    for i in range(320): d.line([(0, i), (620, i)], fill=(255, 120 + i // 6, 90 + i // 8))
    m = Image.new("L", (620, 320), 0); md = ImageDraw.Draw(m); md.rounded_rectangle([0, 0, 619, 319], radius=30, fill=255)
    for y in (0, 320): md.ellipse([410, y - 30, 470, y + 30], fill=0)
    S.putalpha(m); d = ImageDraw.Draw(S)
    for y in range(40, 290, 26): d.line([(440, y), (440, y + 12)], fill=WHITE, width=4)
    d.text((36, 34), "KIRISH", font=font("Bold", 52), fill=WHITE); d.text((36, 100), "chipta", font=font("Medium", 34), fill=(255, 240, 220))
    d.text((36, 170), "0 €", font=font("Bold", 110), fill=WHITE); ctext(d, 120, "★", font("Bold", 90), GOLD, x=530)
    return S

def senate(t):
    S = Image.new("RGBA", (860, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([0, 0, 859, 559], radius=40, fill=(230, 246, 238))
    d.rectangle([250, 200, 610, 470], fill=(250, 230, 190)); d.text((290, 420), "Senat maydoni", font=font("Bold", 34), fill=(120, 90, 50))
    d.rectangle([340, 90, 520, 200], fill=WHITE); d.ellipse([370, 20, 490, 140], fill=(110, 200, 170)); d.rectangle([370, 80, 490, 140], fill=WHITE)
    for k in range(5): d.rectangle([352 + k * 36, 120, 366 + k * 36, 200], fill=(220, 225, 230))       # cathedral (stylised)
    d.rounded_rectangle([600, 330, 820, 470], radius=16, fill=ORANGE); d.text((620, 350), "Aleksanteri-", font=font("Bold", 30), fill=WHITE)
    d.text((620, 390), "katu 16", font=font("Bold", 40), fill=WHITE)
    b = 10 * math.sin(t * 4); x, y = 640, 310
    d.ellipse([x - 44, y - 110 + b, x + 44, y - 22 + b], fill=RED); d.polygon([(x - 34, y - 46 + b), (x + 34, y - 46 + b), (x, y + b)], fill=RED)
    d.ellipse([x - 16, y - 82 + b, x + 16, y - 50 + b], fill=WHITE)
    return S

def podium(t):
    S = Image.new("RGBA", (760, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([40, 330, 260, 540], radius=16, fill=BLUE); d.rounded_rectangle([270, 230, 490, 540], radius=16, fill=GOLD)
    d.rounded_rectangle([500, 380, 720, 540], radius=16, fill=TEAL)
    for x, n, y in ((150, "2", 380), (380, "1", 280), (610, "3", 420)): ctext(d, y, n, font("Bold", 90), WHITE, x=x)
    s = 1 + 0.06 * math.sin(t * 5)                                          # people icons hop
    for k in range(9):
        x = 70 + k * 75; y = 120 + 18 * abs(math.sin(t * 4 + k)); c = [RED, BLUE, GREEN, ORANGE, PURPLE, PINK, TEAL, RED, GOLD][k]
        d.ellipse([x, y, x + 40 * s, y + 40 * s], fill=c); d.rounded_rectangle([x - 6, y + 44, x + 46, y + 110], radius=18, fill=c)
    return S

def timeline(t):
    S = Image.new("RGBA", (880, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([40, 300, 840, 330], radius=15, fill=WHITE)
    u = min(1.0, max(0.0, t)); d.rounded_rectangle([40, 300, 40 + 800 * u, 330], radius=15, fill=ORANGE)
    d.polygon([(90, 250), (150, 150), (230, 170), (250, 250)], fill=(150, 140, 130)); d.rectangle([150, 230, 175, 290], fill=(120, 80, 40))   # stone axe
    d.text((60, 360), "Tosh davri", font=font("Bold", 40), fill=INK)
    x = 560 + 30 * math.sin(t * 2)                                               # taxi
    d.rounded_rectangle([x, 170, x + 260, 260], radius=30, fill=GOLD); d.rounded_rectangle([x + 50, 115, x + 200, 185], radius=22, fill=GOLD)
    d.rectangle([x + 70, 130, x + 120, 175], fill=(170, 220, 250)); d.rectangle([x + 130, 130, x + 180, 175], fill=(170, 220, 250))
    d.rounded_rectangle([x + 100, 95, x + 160, 118], radius=6, fill=INK); d.text((x + 108, 94), "TAXI", font=font("Bold", 20), fill=GOLD)
    for wx in (x + 50, x + 190): d.ellipse([wx - 30, 230, wx + 30, 290], fill=INK); d.ellipse([wx - 12, 248, wx + 12, 272], fill=(200, 200, 200))
    d.text((560, 360), "1970 → bugun", font=font("Bold", 40), fill=INK)
    return S

def kidtown(t):
    S = Image.new("RGBA", (820, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    houses = [(40, RED, 230), (200, BLUE, 300), (360, GREEN, 200), (520, PURPLE, 280), (660, ORANGE, 240)]
    for k, (x, c, h) in enumerate(houses):
        y = 470 - h + 8 * math.sin(t * 3 + k)
        d.rounded_rectangle([x, y, x + 140, 470], radius=14, fill=c); d.polygon([(x - 10, y + 4), (x + 70, y - 70), (x + 150, y + 4)], fill=GOLD if k % 2 else PINK)
        d.rounded_rectangle([x + 45, y + 40, x + 95, y + 90], radius=8, fill=(255, 250, 220))
    d.rounded_rectangle([0, 470, 820, 520], radius=12, fill=(90, 200, 120))
    return S

def clock(t):
    S = Image.new("RGBA", (460, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.ellipse([10, 10, 450, 450], fill=BLUE); d.ellipse([40, 40, 420, 420], fill=WHITE)
    for k in range(12):
        a = k / 12 * 2 * math.pi; d.ellipse([230 + 160 * math.sin(a) - 9, 230 - 160 * math.cos(a) - 9, 230 + 160 * math.sin(a) + 9, 230 - 160 * math.cos(a) + 9], fill=INK)
    ah = (11 + t * 0.4) / 12 * 2 * math.pi; am = t * 1.2 * 2 * math.pi / 3
    d.line([(230, 230), (230 + 100 * math.sin(ah), 230 - 100 * math.cos(ah))], fill=INK, width=16)
    d.line([(230, 230), (230 + 145 * math.sin(am), 230 - 145 * math.cos(am))], fill=RED, width=9)
    d.ellipse([214, 214, 246, 246], fill=GOLD)
    return S
