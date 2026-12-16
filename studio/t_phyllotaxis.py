"""Phyllotaxis: place seeds one by one, each turned by a fixed angle. 90° and 135° make spokes with gaps;
the golden angle 137.5° packs them perfectly. Optional AI hook clip (sunflower macro)."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from studio import *

PHI = (1 + 5 ** 0.5) / 2
GOLD = 360 / PHI ** 2  # 137.5077...

def make(out, pal="forest", wd="/tmp", hook=None):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    HOOK = 3.8 if hook else 0.0
    clip = load_clip(hook, HOOK + 1) if hook else []
    PH = [(90.0, "90°", "4 straight spokes. Huge gaps."), (135.0, "135°", "8 spokes. Still wasted space."),
          (GOLD, "137.5°", "No spokes, no gaps. Perfect packing.")]
    T0 = HOOK + (1.6 if hook else 0.5)
    PLEN = [7.0, 5.2, 8.8]
    starts = [T0, T0 + PLEN[0], T0 + PLEN[0] + PLEN[1]]
    END = starts[2] + PLEN[2]
    DUR = END + 5.5
    NMAX, RAD, CX, CY = 720, 400, W / 2, 1000
    c = RAD / math.sqrt(NMAX)
    fB, fM, fS, fA = font("Bold", 76), font("Medium", 46), font("Medium", 36), font("Bold", 120)

    def phase(t):
        for i in (2, 1, 0):
            if t >= starts[i]: return i
        return -1

    def frame(t):
        if t < HOOK and clip:
            im = clip_frame(clip, t, 0.1); d = ImageDraw.Draw(im)
            shadow_text(d, 250, "Why do sunflowers", fB, (255, 255, 255), fade(t, 0.1, 0.5))
            shadow_text(d, 345, "turn every seed", fB, (255, 255, 255), fade(t, 0.3, 0.7))
            shadow_text(d, 440, "by 137.5°?", fB, acc, fade(t, 0.6, 1.0))
            shadow_text(d, 1720, "AI-generated clip", fS, (230, 230, 230), 0.8)
            return im
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        if clip and t < HOOK + 0.5:
            im = Image.blend(clip_frame(clip, t, 0.1), im, (t - HOOK) / 0.5); d = ImageDraw.Draw(im)
        ctext(d, 120, "One rule:", fM, dim, bg, fade(t, HOOK, HOOK + 0.4))
        ctext(d, 185, "each new seed turns by", fB, fg, bg, fade(t, HOOK + 0.2, HOOK + 0.6))
        ctext(d, 280, "the same angle.", fB, fg, bg, fade(t, HOOK + 0.4, HOOK + 0.8))
        i = phase(t)
        if i < 0: return im
        ang, lab, note = PH[i]
        u = (t - starts[i]) / (PLEN[i] - 0.8)
        nseed = int(NMAX * min(1, max(0, u)) ** 1.6) + 1
        d.ellipse([CX - RAD - 40, CY - RAD - 40, CX + RAD + 40, CY + RAD + 40], outline=mix(bg, dim, 0.35), width=3)
        for k in range(nseed):
            r = c * math.sqrt(k + 0.5); th = math.radians(k * ang)
            x, y = CX + r * math.cos(th), CY - r * math.sin(th)
            col = mix(cols[0], cols[2], (k % 13) / 12) if i == 2 else mix(cols[1], cols[0], k / NMAX)
            s = 10.5
            d.ellipse([x - s, y - s, x + s, y + s], fill=col)
        # newest seed highlighted with its turn arm
        k = nseed - 1; r = c * math.sqrt(k + 0.5); th = math.radians(k * ang)
        if u < 1:
            d.line([(CX, CY), (CX + (r + 30) * math.cos(th), CY - (r + 30) * math.sin(th))], fill=fg, width=3)
        a = fade(t, starts[i], starts[i] + 0.3)
        ctext(d, 1470, lab, fA, acc if i == 2 else fg, bg, a)
        ctext(d, 1620, note, fM, acc if i == 2 else dim, bg, a)
        if t > END:
            ov = fade(t, END, END + 0.6)
            box = Image.new("RGB", (W, 470), bg); im.paste(Image.blend(im.crop((0, 1430, W, 1900)), box, ov), (0, 1430)); d = ImageDraw.Draw(im)
            ctext(d, 1460, "137.5° = 360° ÷ φ²", fB, acc, bg, ov)
            ctext(d, 1570, "the golden angle, the 'most irrational' turn,", fS, fg, bg, ov)
            ctext(d, 1620, "so no two seeds ever line up into a spoke.", fS, fg, bg, ov)
            ctext(d, 1700, "Count the spirals: often 34 and 55. Fibonacci!", fS, dim, bg, fade(t, END + 1.5, END + 2.1))
        ctext(d, 1830, "@campusatlaseurope", font("Medium", 32), dim, bg, 0.8)
        return im

    placed, vend = voice_cues([(0.1, "One rule. Each new seed turns by the same angle."),
            (starts[0] + 3.4, "Ninety degrees? Four spokes, huge gaps."),
            (starts[1] + 0.2, "A hundred and thirty-five? Eight spokes. Still wasted space."),
            (starts[2] + 0.1, "Now, one hundred thirty-seven point five degrees."),
            (starts[2] + 3.6, "No spokes. No gaps. Perfect packing, just like a sunflower."),
            (END + 0.2, "That's the golden angle: three sixty divided by phi squared. Count the spirals, and you'll often find Fibonacci numbers.")], wd)
    DUR = max(DUR, vend + 1.2)
    audio = synth(DUR, [(starts[0], 392, .15), (starts[1], 440, .15), (starts[2], 523, .2), (END, 659, .2)],
                  chord_at=END, base=110, path=f"{wd}/ph.wav")
    audio = mix_voice(audio, placed, f"{wd}/ph_mix.wav")
    encode(frame, DUR, audio, out, stills=(0.8, starts[0] + 3.4, starts[1] + 3.4, starts[2] + 5.5, DUR - 1))
    return dict(
        title="Why sunflowers use 137.5° #Shorts",
        caption=("Place seeds one by one, turning by the same angle each time. 90° gives 4 spokes, 135° gives 8, and both waste space. "
                 "Turn by the golden angle, 137.5° (360° divided by φ squared), and the seeds never line up: they pack the disk evenly, "
                 "the pattern you see in sunflower heads, with spiral counts that are often Fibonacci numbers.\n\n"
                 + ("Opening sunflower clip is AI-generated; the seed animation is real maths.\n\n" if hook else "") +
                 "Which angle surprised you most?\n\n#math #goldenratio #fibonacci #nature #mathvisualized"),
        tags=["golden angle", "fibonacci", "phyllotaxis", "math"], category="EDUCATION", ai_voice=True)

if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "forest", sys.argv[3] if len(sys.argv) > 3 else "/tmp",
               sys.argv[4] if len(sys.argv) > 4 else None))
