"""Builds the A03 contact sheets (FLI turnaround row + 4x2 expression grid) from the 1080x1080 stills, with captions."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]
def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default(sz)
def sheet(items, cols, title, out, cell=540):
    rows = (len(items) + cols - 1) // cols; W, H = cols * cell, rows * cell + 90
    im = Image.new("RGB", (W, H), (207, 224, 234)); d = ImageDraw.Draw(im); d.text((24, 22), title, fill=(90, 28, 38), font=font(40))
    for i, (fn, cap) in enumerate(items):
        t = Image.open(os.path.join(D, fn)).resize((cell, cell), Image.LANCZOS); x, y = (i % cols) * cell, 90 + (i // cols) * cell
        im.paste(t, (x, y)); d.text((x + 18, y + cell - 52), cap, fill=(90, 28, 38), font=font(30))
    im.save(os.path.join(D, out), quality=92); print(out, im.size)
T = [("turn_0", "front"), ("turn_45", "3/4"), ("turn_90", "side"), ("turn_180", "back")]
E = ["cold", "hopeful", "overjoyed", "hurt", "stubborn", "cosy", "surprised", "loving"]
sheet([(f"fli_{a}.jpg", b) for a, b in T], 4, "FROSTY BOX — FLI turnaround (Blender Cycles, A03, 26.12.2026)", "fli_turnaround_sheet.jpg")
sheet([(f"fli_expr_{e}.jpg", e) for e in E], 4, "FROSTY BOX — FLI 8 expressions (A03, 26.12.2026)", "fli_expressions_sheet.jpg")
