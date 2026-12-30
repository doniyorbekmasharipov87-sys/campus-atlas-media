"""Generic phone screen textures (no brands): home screen with 4 x 6 + dock icons, and the opened app. 10 px per mm, 660 x 1420."""
import os, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from motion import ICON_X, ICON_Y, ICON_S
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex"); os.makedirs(OUT, exist_ok=True)
W, H = 660, 1420
F = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", s)
px = lambda xmm, ymm: (330 + xmm * 10, 710 - ymm * 10)
COLS = ["#328F83", "#D8A34A", "#B94B42", "#5B7DA8", "#E8E8E3", "#7C8A9A", "#C9CBC7", "#8E6FA8", "#4E9A5B", "#D8CFBF", "#34495E", "#C47A3E"]


def grad(c0, c1):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    a = tuple(int(c0[i:i + 2], 16) for i in (1, 3, 5)); b = tuple(int(c1[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(H):
        u = y / (H - 1); d.line([(0, y), (W, y)], fill=tuple(int(a[k] + (b[k] - a[k]) * u) for k in range(3)))
    return im


def glyph(d, cx, cy, s, k):
    w = (250, 250, 246); r = s * 0.28
    if k % 6 == 0: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=w, width=5)
    elif k % 6 == 1: d.rounded_rectangle([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], 6, outline=w, width=5)
    elif k % 6 == 2: d.polygon([(cx, cy - r), (cx + r, cy + r * 0.8), (cx - r, cy + r * 0.8)], outline=w, width=5)
    elif k % 6 == 3:
        for q in (-1, 0, 1): d.line([(cx - r, cy + q * r * 0.6), (cx + r, cy + q * r * 0.6)], fill=w, width=5)
    elif k % 6 == 4: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=w); d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=(52, 73, 94))
    else: d.arc([cx - r, cy - r, cx + r, cy + r], 200, 520, fill=w, width=5); d.line([(cx, cy), (cx + r * 0.6, cy - r * 0.6)], fill=w, width=5)


def home():
    im = grad("#3D566E", "#2E6F69"); d = ImageDraw.Draw(im)
    # soft wallpaper shapes
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.ellipse([-200, 700, 500, 1400], fill=(216, 163, 74, 50)); ds.ellipse([300, 200, 900, 800], fill=(232, 232, 227, 28))
    im = Image.alpha_composite(im.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(40))).convert("RGB"); d = ImageDraw.Draw(im)
    d.text((40, 22), "12:30", font=F(30), fill=(245, 245, 240))
    d.rounded_rectangle([560, 28, 612, 52], 6, outline=(245, 245, 240), width=3); d.rectangle([566, 34, 598, 46], fill=(245, 245, 240))
    k = 0
    for iy, y in enumerate(ICON_Y):
        for ix, x in enumerate(ICON_X):
            cx, cy = px(x, y); s = ICON_S * 10
            c = "#D8A34A" if (ix, iy) == (1, 2) else COLS[(k * 7) % len(COLS)]
            c = "#9AA5A0" if c == "#E8E8E3" else c
            d.rounded_rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], 26, fill=c)
            glyph(d, cx, cy, s, 3 if (ix, iy) == (1, 2) else (k * 5 + iy) % 6); k += 1
    # dock
    d.rounded_rectangle([8, 1210, 652, 1360], 46, fill=(232, 232, 227))
    for ix, x in enumerate(ICON_X):
        cx, cy = px(x, -57.5); s = ICON_S * 10
        d.rounded_rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], 26, fill=["#328F83", "#34495E", "#D8A34A", "#B94B42"][ix]); glyph(d, cx, cy, s, ix + 3)
    d.rounded_rectangle([250, 1390, 410, 1398], 4, fill=(240, 240, 236))
    im.save(f"{OUT}/home.png")


def app():
    im = Image.new("RGB", (W, H), (232, 232, 227)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 260], fill=(50, 143, 131)); d.text((40, 22), "12:30", font=F(30), fill=(245, 245, 240))
    d.text((40, 120), "Notes", font=F(64), fill=(250, 250, 246))
    for k in range(6):
        y = 300 + k * 175
        d.rounded_rectangle([34, y, 626, y + 150], 26, fill=(250, 250, 246))
        d.rounded_rectangle([60, y + 30, 60 + [380, 300, 420, 260, 340, 390][k], y + 62], 10, fill=(52, 73, 94))
        d.rounded_rectangle([60, y + 88, 60 + [480, 420, 500, 380, 460, 440][k], y + 112], 10, fill=(201, 203, 199))
    im.save(f"{OUT}/app.png")


if __name__ == "__main__":
    home(); app(); print("ok")
