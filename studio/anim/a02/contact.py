"""Builds the A02 contact sheets (turnaround row + 4x2 expression grid) from the 1080x1080 stills, with captions."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]
def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default(sz)
def sheet(char, items, cols, title, out, cell=540):
    rows = (len(items) + cols - 1) // cols; W, H = cols * cell, rows * cell + 90
    im = Image.new("RGB", (W, H), (233, 226, 210)); d = ImageDraw.Draw(im); d.text((24, 22), title, fill=(40, 60, 64), font=font(40))
    for i, (fn, cap) in enumerate(items):
        t = Image.open(os.path.join(D, fn)).resize((cell, cell), Image.LANCZOS); x, y = (i % cols) * cell, 90 + (i // cols) * cell
        im.paste(t, (x, y)); d.text((x + 18, y + cell - 52), cap, fill=(40, 60, 64), font=font(30))
    im.save(os.path.join(D, out), quality=92); print(out, im.size)
T = [("turn_0", "front"), ("turn_45", "3/4"), ("turn_90", "side"), ("turn_180", "back")]
EB = ["proud", "excited", "surprised", "worried", "embarrassed", "sad", "sleepy", "determined"]
EP = ["deadpan", "curious", "alarmed", "delighted", "worried", "proud", "unimpressed", "thinking"]
for c, E, nm in (("bobo", EB, "BOBO"), ("pip", EP, "PIP")):
    sheet(c, [(f"{c}_{a}.jpg", b) for a, b in T], 4, f"TINY CAMPUS — {nm} turnaround (Blender Cycles, A02, 25.12.2026)", f"{c}_turnaround_sheet.jpg")
    sheet(c, [(f"{c}_expr_{e}.jpg", e) for e in E], 4, f"TINY CAMPUS — {nm} 8 expressions (A02, 25.12.2026)", f"{c}_expressions_sheet.jpg")
