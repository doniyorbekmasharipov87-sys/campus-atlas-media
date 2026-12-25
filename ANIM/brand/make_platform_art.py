"""Per-platform channel art: YouTube = BOBO & PIP (workbench world), Instagram = FLI & MUGO (winter windowsill).
Source: the approved Runway character portraits ANIM/ref/runway/{bobo_1,pip_1,fli_1,mugo_1}.png (A00, 25 Dec).
Characters are cut out locally (rembg isnet-general-use) and placed on drawn backgrounds; no new AI generation, 0 credits.
Run: python3 make_platform_art.py   (pip install "rembg[cpu]" once)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = f"{HERE}/platform"; os.makedirs(OUT, exist_ok=True)
CUT = f"{HERE}/cutouts"; os.makedirs(CUT, exist_ok=True)
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
TEAL, PINK, CREAM, OAK, SAGE = (62, 140, 153), (232, 161, 168), (233, 226, 210), (185, 138, 94), (157, 184, 176)
CRAN, PINE, FROST, SNOW, NAVY = (178, 58, 72), (63, 107, 78), (207, 224, 234), (244, 246, 247), (30, 52, 70)


def font(px): return ImageFont.truetype(FONT, px)


def cutout(name, erode=0):
    p = f"{CUT}/{name}.png"
    if not os.path.exists(p):
        from rembg import remove, new_session
        im = Image.open(f"{ROOT}/ANIM/ref/runway/{name}.png").convert("RGB")
        remove(im, session=new_session("isnet-general-use")).save(p)
    im = Image.open(p).convert("RGBA")
    r, g, b, a = im.split(); a = a.point(lambda v: 0 if v < 60 else v); im = Image.merge("RGBA", (r, g, b, a))   # drop the faint floor shadow left by the cut
    if erode:
        r, g, b, a = im.split(); a = a.filter(ImageFilter.MinFilter(erode)).filter(ImageFilter.GaussianBlur(1)); im = Image.merge("RGBA", (r, g, b, a))
    return im.crop(im.getbbox())


def place(bg, ch, h, cx, base_y, shadow=True):
    """Scale character to height h, bottom-centre at (cx, base_y), with a soft contact shadow."""
    ch = ch.resize((int(ch.width * h / ch.height), h), Image.LANCZOS); x = int(cx - ch.width / 2); y = int(base_y - h)
    if shadow:
        sh = Image.new("L", bg.size, 0); d = ImageDraw.Draw(sh); w = ch.width * 0.42
        d.ellipse([cx - w, base_y - h * 0.025, cx + w, base_y + h * 0.025], fill=120); sh = sh.filter(ImageFilter.GaussianBlur(h * 0.02))
        bg.paste(Image.new("RGB", bg.size, (60, 40, 25)), (0, 0), sh)
    bg.paste(ch, (x, y), ch); return bg


def vgrad(W, H, top, bot, p=1.0):
    g = np.linspace(0, 1, H)[:, None, None] ** p; a = np.array(top) * (1 - g) + np.array(bot) * g
    return Image.fromarray(np.repeat(a, W, 1).astype(np.uint8))


def text(d, xy, s, px, fill, stroke, anchor="ma", sw=None):
    ft = font(px); sw = sw or max(3, px // 11); x, y = xy
    d.text((x + sw * .5, y + sw * .8), s, font=ft, fill=(0, 0, 0, 70), anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0, 70))
    d.text(xy, s, font=ft, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)


# ---------- worlds ----------
def workbench(W, H, bench_y):
    """Tiny Campus: sage pegboard wall + warm oak bench top."""
    bg = vgrad(W, H, (196, 214, 206), SAGE, 1.2); d = ImageDraw.Draw(bg, "RGBA")
    step = max(28, W // 60)
    for yy in range(step // 2, bench_y - 10, step):                 # pegboard holes
        for xx in range(step // 2 + (yy // step % 2) * 0, W, step):
            r = step * 0.11; d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(90, 115, 108, 120))
    bench = vgrad(W, H - bench_y, (205, 160, 112), (150, 105, 66), 1.0); bg.paste(bench, (0, bench_y))
    rng = np.random.default_rng(3)                                  # wood grain
    for _ in range(int(W / 18)):
        y0 = bench_y + rng.uniform(8, H - bench_y); d.line([(rng.uniform(-200, W), y0), (rng.uniform(0, W + 200), y0 + rng.uniform(-6, 6))], fill=(120, 80, 45, 45), width=2)
    d.rectangle([0, bench_y - 3, W, bench_y + 3], fill=(120, 82, 50, 160))
    return bg.filter(ImageFilter.GaussianBlur(1.2))


def windowsill(W, H, sill_y, seed=1):
    """Frosty Box: frosty window with falling snow + white windowsill."""
    bg = vgrad(W, sill_y, (170, 198, 222), FROST, 0.8).resize((W, sill_y)); full = Image.new("RGB", (W, H)); full.paste(bg, (0, 0))
    d = ImageDraw.Draw(full, "RGBA"); rng = np.random.default_rng(seed)
    for _ in range(int(W * sill_y / 9000)):                          # snowflakes
        x, y, r = rng.uniform(0, W), rng.uniform(0, sill_y), rng.choice([2, 3, 4, 6, 9]) * W / 1080
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.uniform(120, 230))))
    for k in range(3):                                               # frost at the window corners
        fr = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(fr); R = W * (0.22 + 0.05 * k)
        fd.ellipse([-R, -R, R, R], fill=60); fd.ellipse([W - R, -R, W + R, R], fill=60)
        full.paste(Image.new("RGB", (W, H), SNOW), (0, 0), fr.filter(ImageFilter.GaussianBlur(W / 25)))
    sill = vgrad(W, H - sill_y, (250, 249, 246), (212, 210, 204), 1.0); full.paste(sill, (0, sill_y))
    d.rectangle([0, sill_y - 2, W, sill_y + 4], fill=(180, 178, 172, 200))
    lights = [(int(W * (0.06 + 0.11 * i)), int(sill_y * 0.08 + 14 * np.sin(i * 1.3) * W / 1080)) for i in range(9)]   # soft holiday lights
    d.line(lights, fill=(70, 80, 70, 160), width=max(2, W // 700))
    for i, (x, y) in enumerate(lights):
        c = [CRAN, PINE, (240, 230, 190)][i % 3]; r = W / 120
        glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([x - 3 * r, y + r - 3 * r, x + 3 * r, y + r + 3 * r], fill=90)
        full.paste(Image.new("RGB", (W, H), c), (0, 0), glow.filter(ImageFilter.GaussianBlur(r * 1.5)))
        d.ellipse([x - r * .7, y + r * .3, x + r * .7, y + r * 1.9], fill=c + (255,))
    return full


def circle_preview(sq, name):
    m = Image.new("L", sq.size, 0); ImageDraw.Draw(m).ellipse([0, 0, sq.width - 1, sq.height - 1], fill=255)
    pv = Image.new("RGB", sq.size, (255, 255, 255)); pv.paste(sq, (0, 0), m); pv.save(f"{OUT}/preview_round_{name}")


# ---------- YouTube: BOBO & PIP ----------
def youtube():
    bobo, pip_ = cutout("bobo_1"), cutout("pip_1")
    W, H = 2560, 1440; bench = 990
    bg = workbench(W, H, bench)
    place(bg, bobo, 820, 1520, bench + 160); place(bg, pip_, 600, 1870, bench + 168)
    d = ImageDraw.Draw(bg, "RGBA")
    text(d, (930, 545), "BOBO", 150, TEAL, CREAM); text(d, (930, 690), "& PIP", 150, PINK, NAVY)
    text(d, (930, 868), "@campusatlaseurope", 34, (255, 255, 255), NAVY)
    bg.save(f"{OUT}/youtube_banner_2560x1440.png", optimize=True)
    pv = bg.resize((1280, 720)); dp = ImageDraw.Draw(pv)
    for (w, h), col in (((2560, 423), (255, 255, 0)), ((1855, 423), (0, 255, 0)), ((1546, 423), (255, 0, 0))):
        dp.rectangle([(1280 - w / 2) / 2, (1440 - h) / 4, (1280 + w / 2) / 2 - 1, (1440 + h) / 4], outline=col, width=3)
    pv.save(f"{OUT}/preview_youtube_banner_safe_areas.png"); bg.crop((507, 508, 2053, 931)).save(f"{OUT}/preview_youtube_banner_phone.png")
    # profile 800x800: both characters big, heads inside the circle
    S = 800; pr = workbench(S, S, 610); place(pr, bobo, 760, 280, 860); place(pr, pip_, 560, 575, 866)
    pr.save(f"{OUT}/youtube_profile_800x800.png", optimize=True); circle_preview(pr, "youtube_profile_800x800.png")


# ---------- Instagram: FLI & MUGO ----------
def instagram():
    fli, mugo = cutout("fli_1", erode=11), cutout("mugo_1")
    S = 1080; pr = windowsill(S, S, 800); place(pr, fli, 700, 350, 960); place(pr, mugo, 780, 735, 966)
    pr.save(f"{OUT}/instagram_profile_1080x1080.png", optimize=True); circle_preview(pr, "instagram_profile_1080x1080.png")
    # story / highlight / Reel cover 1080x1920
    st = windowsill(1080, 1920, 1420, 2); place(st, fli, 720, 330, 1530); place(st, mugo, 800, 750, 1536)
    d = ImageDraw.Draw(st, "RGBA"); text(d, (540, 260), "FLI", 170, CRAN, SNOW); text(d, (540, 430), "& MUGO", 150, PINE, SNOW)
    text(d, (540, 1760), "@campusatlaseurope", 40, NAVY, SNOW)
    st.save(f"{OUT}/instagram_story_cover_1080x1920.png", optimize=True)
    # feed post 1080x1350 (4:5) — "meet the characters"
    po = windowsill(1080, 1350, 1000, 3); place(po, fli, 600, 340, 1110); place(po, mugo, 680, 740, 1116)
    d = ImageDraw.Draw(po, "RGBA"); text(d, (540, 70), "MEET FLI & MUGO", 92, CRAN, SNOW)
    text(d, (540, 1225), "new winter episodes soon", 46, NAVY, SNOW)
    po.save(f"{OUT}/instagram_post_1080x1350.png", optimize=True)


if __name__ == "__main__":
    youtube(); instagram(); print("done")
