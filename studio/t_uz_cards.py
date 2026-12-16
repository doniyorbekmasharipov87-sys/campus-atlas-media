"""Uzbek kinetic text cards for TikTok @evropa_hayoti_2026. make(out, pal, wd, slides, title) — slides: list of (head, body, seconds)."""
import sys, math, json
from PIL import Image, ImageDraw
from studio import *

def make(out, pal, wd, slides, footer="@evropa_hayoti_2026", kicker=None, t0=0.4, tail=0.6):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    fH, fB, fK, fN = font("Bold", 74), font("Medium", 52), font("Bold", 36), font("Bold", 30)
    starts, t = [], t0
    for s in slides:
        starts.append(t); t += s[2]
    DUR = t + tail
    def frame(tt):
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        # moving background bands
        for i in range(6):
            y = (i * 380 + tt * 40) % (H + 380) - 380
            d.rectangle([0, y, W, y + 160], fill=mix(bg, cols[i % len(cols)], 0.06))
        if kicker:
            ctext(d, 300, kicker, fK, acc, bg, 1.0)
        k = max(i for i, s0 in enumerate(starts) if tt >= s0) if tt >= starts[0] else 0
        s0 = starts[k]; head, body, dur = slides[k]
        a_in = 1.0 if (k == 0 and s0 <= 0.01) else fade(tt, s0, s0 + 0.45)
        a_out = 1 - fade(tt, s0 + dur - 0.3, s0 + dur) if k < len(slides) - 1 else 1
        a = a_in * a_out
        dy = (1 - a_in) * 60
        # card
        cx0, cy0, cx1 = 70, 400 + dy, W - 70
        lines_h = wrap(d, head, fH, cx1 - cx0 - 100); lines_b = wrap(d, body, fB, cx1 - cx0 - 100) if body else []
        hgt = 100 + len(lines_h) * fH.size * 1.2 + (40 + len(lines_b) * fB.size * 1.3 if body else 0) + 60
        card = mix(bg, fg, 0.07 * a)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + hgt], radius=40, fill=card)
        d.rounded_rectangle([cx0, cy0, cx0 + 14, cy0 + hgt], radius=7, fill=mix(bg, cols[k % len(cols)], a))
        y = cy0 + 70
        for ln in lines_h:
            d.text((cx0 + 60, y), ln, font=fH, fill=mix(bg, fg if k else acc, a)); y += fH.size * 1.2
        y += 40
        for ln in lines_b:
            d.text((cx0 + 60, y), ln, font=fB, fill=mix(bg, dim, a)); y += fB.size * 1.3
        # progress dots
        n = len(slides); gap = 34; x0 = W / 2 - (n - 1) * gap / 2
        for i in range(n):
            r = 9 if i == k else 6
            d.ellipse([x0 + i * gap - r, 1440 - r, x0 + i * gap + r, 1440 + r], fill=acc if i <= k else mix(bg, dim, 0.5))
        ctext(d, 1480, footer, fN, dim, bg, 0.9)
        return im
    pings = [(s0, 392 * 2 ** ((i % 8) * 2 / 12), 0.12) for i, s0 in enumerate(starts)]
    audio = synth(DUR, pings, chord_at=starts[-1], base=110, pad_level=0.02, path=f"{wd}/uz.wav")
    encode(frame, DUR, audio, out, stills=tuple(s0 + 1.2 for s0 in starts[:2]) + (starts[-1] + 1.2,))
    return DUR

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    print(make(cfg["out"], cfg.get("pal", "forest"), cfg.get("wd", "/tmp"), cfg["slides"], kicker=cfg.get("kicker")))
