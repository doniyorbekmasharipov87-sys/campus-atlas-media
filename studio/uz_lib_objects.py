"""Library episode objects for the TikTok (uz) 5-fakt template (19 Dec 2026): glossy library card, colourful book stack,
4-city map pins, borrowable things (guitar, ball, drill), phone with e-book + headphones, sewing machine. All own drawings."""
import math
from PIL import Image, ImageDraw
from studio import font
from uz_objects import INK, RED, GOLD, WHITE, GREEN, ORANGE, BLUE, ctext

PURPLE, TEAL, PINK = (140, 80, 220), (20, 170, 170), (240, 90, 150)

def libcard():
    S = Image.new("RGBA", (600, 370), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    for i in range(370): d.line([(0, i), (600, i)], fill=(40 + i // 5, 90 + i // 8, 230 - i // 6))
    m = Image.new("L", (600, 370), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 599, 369], radius=32, fill=255); S.putalpha(m); d = ImageDraw.Draw(S)
    d.text((36, 28), "KIRJASTOKORTTI", font=font("Bold", 48), fill=WHITE); d.text((36, 92), "kutubxona kartasi", font=font("Medium", 32), fill=(220, 235, 255))
    for k, c in enumerate([RED, GOLD, GREEN, ORANGE, PINK]):            # mini book spines
        d.rounded_rectangle([40 + k * 52, 180 - (k % 2) * 20, 82 + k * 52, 300], radius=8, fill=c)
    d.ellipse([420, 170, 560, 310], fill=GOLD); ctext(d, 196, "0 €", font("Bold", 62), INK, x=490)
    d.text((36, 318), "namuna", font=font("Medium", 24), fill=(220, 235, 255))
    return S

def books(n=7, t=0.0):
    S = Image.new("RGBA", (560, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    cols = [RED, BLUE, GOLD, GREEN, ORANGE, PURPLE, TEAL, PINK]
    for i in range(n):
        h = 62 + 10 * (i % 3); w = 400 - 18 * (i % 4); y = 600 - sum(62 + 10 * (k % 3) + 6 for k in range(i + 1))
        x = 280 + 20 * math.sin(i * 2.1 + 0.4 * math.sin(t * 2)) - w / 2; c = cols[i % len(cols)]
        d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=c)
        d.rectangle([x + w - 40, y + 8, x + w - 6, y + h - 8], fill=(250, 245, 230))      # pages
        d.rectangle([x + 30, y + h / 2 - 6, x + w - 70, y + h / 2 + 6], fill=(255, 255, 255, 120))
    return S

def map4(t, hl=4):
    S = Image.new("RGBA", (860, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([0, 0, 859, 559], radius=40, fill=(225, 245, 235))
    d.polygon([(0, 420), (200, 380), (420, 450), (640, 400), (860, 440), (860, 559), (0, 559)], fill=(120, 190, 240))   # sea
    d.text((640, 480), "dengiz", font=font("Medium", 30), fill=(40, 90, 150))
    pins = [("Kauniainen", 140, 170, ORANGE), ("Espoo", 210, 300, GREEN), ("Helsinki", 470, 300, RED), ("Vantaa", 560, 140, BLUE)]
    for k, (nm, x, y, c) in enumerate(pins):
        if k >= hl: continue
        b = 8 * math.sin(t * 4 + k)
        d.ellipse([x - 34, y - 80 + b, x + 34, y - 12 + b], fill=c); d.polygon([(x - 26, y - 34 + b), (x + 26, y - 34 + b), (x, y + b)], fill=c)
        d.ellipse([x - 13, y - 59 + b, x + 13, y - 33 + b], fill=WHITE)
        d.text((x + 42, y - 60), nm, font=font("Bold", 40), fill=INK)
    return S

def things(t):
    S = Image.new("RGBA", (820, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    # guitar
    d.ellipse([40, 250, 260, 470], fill=ORANGE); d.ellipse([70, 170, 230, 330], fill=ORANGE); d.ellipse([120, 300, 180, 360], fill=(90, 50, 20))
    d.rounded_rectangle([138, 20, 162, 300], radius=8, fill=(110, 70, 30)); d.rounded_rectangle([125, 0, 175, 50], radius=10, fill=(80, 50, 20))
    # ball
    b = 20 * abs(math.sin(t * 3)); d.ellipse([330, 300 - b, 500, 470 - b], fill=WHITE, outline=INK, width=4)
    d.polygon([(415, 350 - b), (445, 372 - b), (434, 405 - b), (396, 405 - b), (385, 372 - b)], fill=INK)
    # drill
    d.rounded_rectangle([560, 250, 760, 330], radius=24, fill=GREEN); d.rounded_rectangle([600, 320, 660, 460], radius=18, fill=(30, 60, 60))
    d.rectangle([760, 280, 810, 300], fill=(190, 190, 200)); d.rounded_rectangle([580, 440, 690, 480], radius=12, fill=GOLD)
    return S

def ephone(t):
    S = Image.new("RGBA", (620, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([170, 20, 450, 600], radius=44, fill=INK); d.rounded_rectangle([188, 60, 432, 560], radius=24, fill=WHITE)
    d.rounded_rectangle([210, 90, 410, 330], radius=14, fill=PURPLE); ctext(d, 170, "e-kitob", font("Bold", 46), WHITE, x=310)
    for k in range(5):
        h = 30 + 40 * abs(math.sin(t * 5 + k)); d.rounded_rectangle([225 + k * 38, 470 - h, 251 + k * 38, 470], radius=8, fill=TEAL)
    d.text((222, 490), "audiokitob", font=font("Bold", 34), fill=INK)
    d.arc([0, 120, 210, 330], 100, 260, fill=RED, width=26); d.rounded_rectangle([0, 200, 50, 290], radius=14, fill=RED)    # headphones
    d.rounded_rectangle([470, 140, 610, 320], radius=16, fill=GOLD); d.text((484, 160), "60", font=font("Bold", 64), fill=INK); d.text((484, 240), "til", font=font("Bold", 46), fill=INK)
    return S

def sewing():
    S = Image.new("RGBA", (520, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle([20, 280, 500, 340], radius=18, fill=PINK); d.rounded_rectangle([40, 60, 140, 290], radius=26, fill=PINK)
    d.rounded_rectangle([40, 40, 440, 130], radius=36, fill=PINK); d.rectangle([390, 120, 410, 250], fill=(180, 180, 190))
    d.ellipse([200, 60, 290, 110], fill=WHITE); d.ellipse([450, 30, 500, 140], fill=GOLD)
    return S
