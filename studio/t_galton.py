"""Galton board: balls bounce left/right through 12 rows of pegs and stack into a bell curve, then the
binomial prediction is drawn on top."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from studio import *

def make(out, pal="sand", wd="/tmp", nballs=360, seed=7):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    ROWS, DX, DY, TOPY = 12, 72, 52, 520
    BIN0, BIN1 = TOPY + ROWS * DY + 30, 1590
    rng = np.random.default_rng(seed)
    steps = rng.integers(0, 2, (nballs, ROWS))
    final = steps.sum(1)  # 0..12
    REL0, REL1 = 2.0, 17.0
    ROWT, DROPT = 0.11, 0.45
    rel = np.linspace(REL0, REL1, nballs)
    land = rel + ROWS * ROWT + DROPT
    DUR = land.max() + 6.5
    BR = 8.0
    PERLAYER = 4
    fB, fM, fS = font("Bold", 74), font("Medium", 46), font("Medium", 36)
    binx = lambda b: W / 2 + (b - ROWS / 2) * DX

    def ball_pos(i, t):
        tt = t - rel[i]
        if tt < 0: return None
        x = W / 2
        if tt < ROWS * ROWT:
            r = int(tt // ROWT); f = (tt - r * ROWT) / ROWT
            pos = steps[i, :r].sum() - r / 2
            x0 = W / 2 + pos * DX; x1 = x0 + (DX / 2 if steps[i, r] else -DX / 2)
            y0 = TOPY + r * DY - 14
            return x0 + (x1 - x0) * f, y0 + DY * f - 22 * math.sin(math.pi * f) * 0.6
        return None

    def frame(t):
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        ctext(d, 105, "Each ball flips a coin", fB, fg, bg, fade(t, 0.1, 0.5))
        ctext(d, 192, "12 times. Left or right.", fB, acc, bg, fade(t, 0.5, 0.9))
        ctext(d, 295, "Where do they end up?", fM, dim, bg, fade(t, 1.0, 1.4))
        # funnel
        d.polygon([(W / 2 - 120, TOPY - 110), (W / 2 - 18, TOPY - 40), (W / 2 + 18, TOPY - 40), (W / 2 + 120, TOPY - 110)], outline=dim, width=4)
        for r in range(ROWS):
            for j in range(r + 1):
                x = W / 2 + (j - r / 2) * DX; y = TOPY + r * DY + 8
                d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=fg)
        for b in range(ROWS + 2):
            x = binx(b - 0.5)
            d.line([(x, BIN0), (x, BIN1)], fill=mix(bg, dim, 0.7), width=3)
        d.line([(binx(-0.5), BIN1), (binx(ROWS + 0.5), BIN1)], fill=dim, width=4)
        counts = np.zeros(ROWS + 1, int)
        for i in range(nballs):
            if t < rel[i]: break
            if t >= land[i] - DROPT and t < land[i]:
                f = (t - (land[i] - DROPT)) / DROPT
                b = final[i]; n = counts[b]
                ty = BIN1 - BR - (n // PERLAYER) * (2 * BR) - 2
                y = TOPY + ROWS * DY - 14 + (ty - (TOPY + ROWS * DY - 14)) * f ** 2
                x = binx(b)
                d.ellipse([x - BR, y - BR, x + BR, y + BR], fill=cols[i % 3])
            elif t >= land[i]:
                b = final[i]; n = counts[b]; counts[b] += 1
                x = binx(b) + ((n % PERLAYER) - (PERLAYER - 1) / 2) * (2 * BR + 0.5)
                y = BIN1 - BR - (n // PERLAYER) * (2 * BR) - 2
                d.ellipse([x - BR, y - BR, x + BR, y + BR], fill=cols[i % 3])
            else:
                p = ball_pos(i, t)
                if p: d.ellipse([p[0] - BR, p[1] - BR, p[0] + BR, p[1] + BR], fill=cols[i % 3])
        TC = land.max() + 0.5
        if t > TC:
            a = fade(t, TC, TC + 1.2)
            pts = []
            for xx in np.linspace(-0.5, ROWS + 0.5, 200):
                g = nballs * math.exp(-(xx - ROWS / 2) ** 2 / (2 * ROWS / 4)) / math.sqrt(2 * math.pi * ROWS / 4)
                pts.append((binx(xx), BIN1 - g / PERLAYER * 2 * BR))
            k = max(2, int(len(pts) * a))
            d.line(pts[:k], fill=acc, width=7)
        yb = 1665
        a1 = fade(t, 3, 3.5) * (1 - fade(t, TC, TC + 0.4))
        ctext(d, yb, "Every path is equally likely…", fM, fg, bg, a1)
        ctext(d, yb + 64, "but many more paths lead to the middle.", fS, dim, bg, a1)
        a2 = fade(t, TC + 0.4, TC + 1.0)
        ctext(d, yb - 10, "Random bounces → a bell curve.", fM, acc, bg, a2)
        ctext(d, yb + 56, "924 paths reach the centre, only 1 the edge.", fS, fg, bg, a2)
        ctext(d, 1830, "@campusatlaseurope", font("Medium", 32), dim, bg, 0.8)
        return im

    pings = [(float(land[i]), 600 + 40 * final[i], 0.05) for i in range(0, nballs, 6)]
    placed, vend = voice_cues([(0.2, "Every ball flips a coin twelve times. Left, or right."),
            (3.6, "Each single path is equally likely. But watch where they pile up."),
            (9.5, "Many paths lead to the middle. Only one path reaches each edge."),
            (float(land.max()) + 0.6, "Nine hundred and twenty-four paths reach the centre. Pure randomness builds a bell curve."),
            (float(land.max()) + 6.0, "Would you bet on the middle, or the edges?")], wd)
    DUR = max(DUR, vend + 1.2)
    audio = synth(DUR, pings, chord_at=float(land.max() + 0.5), base=146.83, path=f"{wd}/gb.wav")
    audio = mix_voice(audio, placed, f"{wd}/gb_mix.wav")
    encode(frame, DUR, audio, out, stills=(1.2, 6, 12, float(land.max() - 0.5), DUR - 1))
    return dict(
        title="12 coin flips make a bell curve #Shorts",
        caption=("A Galton board: every ball bounces left or right at 12 pegs, like flipping a coin 12 times. "
                 "Each single path is equally likely, but 924 different paths lead to the middle bin and only 1 leads to each edge. "
                 "So randomness piles up into a bell curve: the binomial distribution, close to the normal curve.\n\n"
                 "Would you bet on the middle or the edges?\n\n#math #probability #statistics #galtonboard #satisfying"),
        tags=["probability", "galton board", "bell curve", "statistics"], category="EDUCATION", ai_voice=True)

if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "sand", sys.argv[3] if len(sys.argv) > 3 else "/tmp"))
