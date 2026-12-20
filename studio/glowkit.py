"""glowkit — "night glow" design kit for Campus Atlas IG/YT (PLAYBOOK "Reference lesson #1" + "Glow 3D" test).

Look (measured from the owner's reference recording, 20 Dec 2026): pure black #000 background, thin cyan curves,
glossy cubes with a pink→purple→blue→teal→green gradient, soft bloom on the active element, a faint mirror reflection
under the floor line, tiny italic beat chip at the top (one coloured keyword), the formula in LaTeX-style serif at the
bottom building step by step. Everything inside the safe zone (y 250–1500, 60 px sides). Our own code, our own scenes.
"""
import io
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
BG = (0, 0, 0)
CYAN = (86, 196, 230)
GOLD = (255, 196, 64)
RED = (255, 72, 64)
WHITE = (240, 244, 248)
GRADIENT = [(255, 92, 140), (170, 110, 255), (80, 130, 255), (60, 200, 210), (110, 215, 110)]
INTER_IT = "/usr/share/fonts/opentype/inter/InterDisplay-MediumItalic.otf"
INTER_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


@lru_cache(None)
def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def grad(u):
    """Colour along the brand gradient, u in 0..1."""
    u = min(max(u, 0.0), 1.0) * (len(GRADIENT) - 1)
    i = min(int(u), len(GRADIENT) - 2)
    a = u - i
    c0, c1 = GRADIENT[i], GRADIENT[i + 1]
    return tuple(int(c0[k] + (c1[k] - c0[k]) * a) for k in range(3))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def canvas():
    return Image.new("RGB", (W, H), BG)


def glow_layer():
    return Image.new("RGB", (W, H), (0, 0, 0))


def add_glow(img, layer, radius=28, strength=1.0):
    """Bloom: blur the glow layer and add it (screen-like) onto img."""
    b = np.asarray(layer.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) * strength
    s = np.asarray(layer, dtype=np.float32)
    base = np.asarray(img, dtype=np.float32)
    out = 255 - (255 - base) * (255 - np.clip(b + s * 0.0, 0, 255)) / 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def glow_spot(layer, x, y, r, col):
    d = ImageDraw.Draw(layer)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def floor(d, y, x0=-50, x1=W + 50, tilt=0.03, col=(120, 124, 130)):
    d.line([(x0, y + (x0 - W / 2) * tilt * -1), (x1, y + (x1 - W / 2) * tilt * -1)], fill=col, width=2)


def perspective_grid(d, horizon=520, floor_y=1500, col=(28, 34, 38), n=14):
    """Faint perspective grid floor (like a lab table)."""
    cx = W / 2
    for i in range(-n, n + 1):
        d.line([(cx + i * 22, horizon), (cx + i * 260, floor_y + 400)], fill=col, width=1)
    for k in range(1, 18):
        t = (k / 18) ** 2
        y = horizon + (floor_y + 400 - horizon) * t
        d.line([(0, y), (W, y)], fill=col, width=1)


def cube(d, x, y, s, col, depth=0.35):
    """Glossy cube: front face at (x,y) top-left, size s; top + right faces lighter/darker."""
    dx, dy = s * depth, -s * depth * 0.55
    front = [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]
    top = [(x, y), (x + dx, y + dy), (x + s + dx, y + dy), (x + s, y)]
    side = [(x + s, y), (x + s + dx, y + dy), (x + s + dx, y + s + dy), (x + s, y + s)]
    d.polygon(side, fill=shade(col, 0.55))
    d.polygon(top, fill=shade(col, 1.25))
    d.polygon(front, fill=col)
    d.line([(x + 3, y + 3), (x + s * 0.45, y + 3)], fill=shade(col, 1.45), width=2)  # specular edge


def reflection(img, y_floor, height=260, alpha=0.28):
    """Faint mirror of everything above the floor line."""
    top = img.crop((0, max(0, y_floor - height), W, y_floor)).transpose(Image.FLIP_TOP_BOTTOM)
    a = np.asarray(top, dtype=np.float32)
    fade = np.linspace(alpha, 0, a.shape[0])[:, None, None]
    base = np.asarray(img.crop((0, y_floor, W, y_floor + a.shape[0])), dtype=np.float32)
    out = np.maximum(base, a * fade)
    img.paste(Image.fromarray(out.astype(np.uint8)), (0, y_floor))


def chip(d, text, keyword=None, kcol=CYAN, y=290, size=46):
    """Tiny italic beat caption at the top; `keyword` (substring) drawn in kcol."""
    f = font(INTER_IT, size)
    parts = [(text, WHITE)]
    if keyword and keyword in text:
        a, b = text.split(keyword, 1)
        parts = [(a, WHITE), (keyword, kcol), (b, WHITE)]
    total = sum(d.textlength(p, font=f) for p, _ in parts)
    x = (W - total) / 2
    for p, c in parts:
        d.text((x, y), p, font=f, fill=c)
        x += d.textlength(p, font=f)


@lru_cache(None)
def _tex_png(tex, size, rgb):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams["mathtext.fontset"] = "cm"
    fig = plt.figure(figsize=(0.01, 0.01), dpi=100)
    fig.text(0, 0, tex, fontsize=size, color=tuple(v / 255 for v in rgb))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True, bbox_inches="tight", pad_inches=0.04, dpi=100)
    plt.close(fig)
    return buf.getvalue()


def tex(img, s, cx, cy, size=64, col=WHITE):
    """LaTeX-looking formula (matplotlib mathtext, Computer Modern) centred at (cx, cy)."""
    im = Image.open(io.BytesIO(_tex_png(s, size, col))).convert("RGBA")
    img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)
    return im.size


def tex_row(img, pieces, cy, size=64, gap=10):
    """Several coloured formula pieces in one centred row: [(tex, colour), ...]."""
    ims = [Image.open(io.BytesIO(_tex_png(s, size, c))).convert("RGBA") for s, c in pieces]
    total = sum(i.width for i in ims) + gap * (len(ims) - 1)
    x = (W - total) / 2
    for i in ims:
        img.paste(i, (int(x), int(cy - i.height / 2)), i)
        x += i.width + gap


def handle(d, y=1420, text="@campusatlaseurope"):
    f = font(INTER_IT, 26)
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=(90, 96, 104))
