"""Channel art for Miko & Lili (YouTube + Instagram) from the approved ML01 keyframe K5.
Local only (Pillow + numpy), no new generation. Run: python3 make_channel_art.py
Outputs in ANIM/brand/:
  yt_banner_2560x1440.png   YouTube banner (all key content inside the 1546x423 safe area)
  yt_profile_800x800.png    YouTube profile picture (faces inside the round crop)
  ig_profile_1080x1080.png  Instagram profile picture (round crop)
  ig_story_cover_1080x1920.png  Instagram story / highlight / Reel cover (9:16)
  preview_*.png             how the round crops and the banner look on TV / desktop / phone
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
K5 = Image.open(f"{ROOT}/studio/anim/ml01/keyframes/K5.png").convert("RGB")   # 1530 x 2720
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
PINK, YEL, WHITE, NAVY = (255, 105, 180), (255, 214, 64), (255, 255, 255), (8, 40, 90)


def font(px): return ImageFont.truetype(FONT, px)


def outlined(d, xy, s, ft, fill, stroke=NAVY, sw=None, anchor="la"):
    sw = sw if sw is not None else max(3, ft.size // 12)
    x, y = xy
    d.text((x + sw * 0.6, y + sw * 0.9), s, font=ft, fill=(0, 20, 50, 120), anchor=anchor, stroke_width=sw, stroke_fill=(0, 20, 50, 120))   # soft drop shadow
    d.text(xy, s, font=ft, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)


def feather(size, edge):
    """Alpha mask with soft edges (edge px)."""
    w, h = size; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.minimum.reduce([x / edge, (w - 1 - x) / edge, y / edge, (h - 1 - y) / edge]).clip(0, 1)
    m = m * m * (3 - 2 * m)
    return Image.fromarray((m * 255).astype(np.uint8))


def title_block(d, cx, top, scale=1.0, sub=True):
    t1 = font(int(150 * scale)); t2 = font(int(54 * scale)); t3 = font(int(40 * scale))
    outlined(d, (cx, top), "MIKO", t1, YEL, anchor="ma")
    w = d.textlength("MIKO", font=t1)
    outlined(d, (cx, top + int(128 * scale)), "& LILI", t1, PINK, stroke=WHITE, anchor="ma")
    if sub:
        outlined(d, (cx, top + int(300 * scale)), "ADVENTURES", t2, WHITE, anchor="ma")


def banner():
    W, H = 2560, 1440
    # background: the open water at the top of K5, widened and softly blurred (no new content invented)
    bg = K5.crop((150, 0, 1380, 520)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
    g = np.linspace(0, 1, H)[:, None, None] ** 1.6                      # deeper blue towards the bottom
    bg = Image.fromarray((np.asarray(bg) * (1 - 0.45 * g) + np.array([8, 60, 120]) * 0.45 * g).astype(np.uint8))
    # heroes: K5 y 560..2320, scaled 0.62 so both faces sit inside the 423 px safe band (y 508..931)
    s = 0.62; crop = K5.crop((0, 560, 1530, 2320)); crop = crop.resize((int(crop.width * s), int(crop.height * s)), Image.LANCZOS)
    x0 = 2053 - crop.width + 40; y0 = 508 + 12 - int((1000 - 560) * s)
    bg.paste(crop, (x0, y0), feather(crop.size, 190))
    d = ImageDraw.Draw(bg, "RGBA")
    title_block(d, 960, 515, 0.85)
    d.text((960, 872), "@campusatlaseurope", font=font(34), fill=(255, 255, 255, 235), anchor="ma", stroke_width=3, stroke_fill=NAVY)
    bg.save(f"{HERE}/yt_banner_2560x1440.png", optimize=True)
    # preview: TV (full), desktop (2560x423), tablet (1855x423), phone (1546x423)
    pv = bg.resize((1280, 720)); dp = ImageDraw.Draw(pv)
    for (w, h), col in (((2560, 423), (255, 255, 0)), ((1855, 423), (0, 255, 0)), ((1546, 423), (255, 0, 0))):
        dp.rectangle([(1280 - w / 2) / 2, (1440 - h) / 4, (1280 + w / 2) / 2 - 1, (1440 + h) / 4], outline=col, width=3)
    pv.save(f"{HERE}/preview_banner_safe_areas.png")
    bg.crop((507, 508, 2053, 931)).save(f"{HERE}/preview_banner_phone_1546x423.png")
    return bg


def profile(size, name):
    sq = K5.crop((150, 700, 1450, 2000)).resize((size, size), Image.LANCZOS)
    sq.save(f"{HERE}/{name}", optimize=True)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255)
    pv = Image.new("RGB", (size, size), (255, 255, 255)); pv.paste(sq, (0, 0), m); pv.save(f"{HERE}/preview_round_{name}")


def story():
    st = K5.resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(st, "RGBA")
    title_block(d, 540, 150, 0.95)
    st.save(f"{HERE}/ig_story_cover_1080x1920.png", optimize=True)


if __name__ == "__main__":
    banner(); profile(800, "yt_profile_800x800.png"); profile(1080, "ig_profile_1080x1080.png"); story()
    print("done")
