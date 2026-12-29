"""Printed face of the tape blade: 2.0 m x 25 mm at 6 px/mm (12000 x 150), u = 0 at the hook end, v = 0 on the -y (viewer) edge.
Drawn as a viewer sees it (case on the left, hook on the right, numbers upright), then mirrored so that u grows from the hook.
Plain generic print (mm / cm ticks, cm numbers, a dark block every 10 cm) - no brand, no logo."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
PX = 6; LEN = 2000; W = 25
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
img = Image.new("RGB", (LEN * PX, W * PX), (226, 190, 78)); d = ImageDraw.Draw(img)
f = ImageFont.truetype(FONT, 58); fs = ImageFont.truetype(FONT, 40)
ink, red = (30, 30, 30), (178, 52, 44)
X = lambda mm: (LEN - mm) * PX            # viewer x of a distance mm from the hook
for mm in range(0, LEN + 1):
    big = mm % 10 == 0; half = mm % 5 == 0
    L = 9.5 if big else (6.0 if half else 3.5)
    for edge in (0, 1):                    # ticks on both edges
        y0, y1 = (0, L * PX) if edge == 0 else (W * PX - L * PX, W * PX)
        d.rectangle([X(mm) - 1, y0, X(mm) + 1 if big else X(mm), y1], fill=ink)
for cm in range(1, LEN // 10 + 1):
    x = X(cm * 10); s = str(cm)
    if cm % 10 == 0:
        tw = d.textlength(s, font=f); d.rectangle([x + 6, 38, x + 14 + tw + 8, 112], fill=red); d.text((x + 12, 42), s, font=f, fill=(250, 245, 230))
    else:
        tw = d.textlength(s, font=f); d.text((x + 8, 44), s, font=f, fill=red if cm % 10 == 5 else ink)
img = ImageOps.mirror(img)
img.save(sys.argv[1] if len(sys.argv) > 1 else "blade_print.png", optimize=True)
