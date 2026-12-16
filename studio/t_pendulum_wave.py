"""3D pendulum wave. 15 pendulums; pendulum n swings (K+n) times per CYCLE seconds, so all realign at t=CYCLE."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from studio import *

def make(out, pal="night", wd="/tmp"):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    Np, K, CYCLE = 15, 18, 24.0
    START = 2.0
    DUR = START + CYCLE + 3.5
    fB, fM, fS = font("Bold", 78), font("Medium", 50), font("Medium", 38)
    amp = math.radians(28)
    lengths = [((CYCLE / (K + n)) / (2 * math.pi)) ** 2 * 9.81 for n in range(Np)]
    Lmax = max(lengths)
    sph = None

    def frame(t):
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        ctext(d, 140, "15 pendulums.", fB, fg, bg, fade(t, 0.1, 0.6))
        ctext(d, 240, "Same start. Different lengths.", fM, dim, bg, fade(t, 0.5, 1.0))
        tt = max(0.0, t - START)
        cam = rot(math.radians(-18), math.radians(-16 + 10 * math.sin(t * 0.15)))
        items = []
        for n in range(Np):
            x = -1.5 + 3.0 * n / (Np - 1)
            L = 2.6 * lengths[n] / Lmax
            th = amp * math.cos(2 * math.pi * (K + n) / CYCLE * tt) if t >= START else amp
            pivot = np.array([x, 1.6, 0.0])
            bob = pivot + np.array([0.0, -L * math.cos(th), L * math.sin(th)])
            items.append((n, pivot, bob))
        # bar
        bar = np.array([[-1.65, 1.6, 0], [1.65, 1.6, 0]]) @ cam.T
        b2, _ = project(bar, cy=H / 2 + 160, scale=300)
        d.line([tuple(b2[0]), tuple(b2[1])], fill=dim, width=8)
        draw = []
        for n, pv, bb in items:
            pr = np.array([pv, bb]) @ cam.T
            p2, z = project(pr, cy=H / 2 + 160, scale=300)
            draw.append((z[1], n, p2))
        for z, n, p2 in sorted(draw, key=lambda r: -r[0]):
            d.line([tuple(p2[0]), tuple(p2[1])], fill=mix(bg, fg, 0.55), width=3)
            r = 30 * 6.0 / z
            col = cols[n % len(cols)]
            x, y = p2[1]
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
            d.ellipse([x - r * 0.45, y - r * 0.6, x - r * 0.05, y - r * 0.2], fill=mix(col, (255, 255, 255), 0.55))
        # captions
        y0 = 1560
        ctext(d, y0, "Each one swings once more per cycle", fS, dim, bg, fade(t, START + 3, START + 4) * (1 - fade(t, START + 11, START + 12)))
        ctext(d, y0, "Waves… then chaos…", fS, dim, bg, fade(t, START + 12, START + 13) * (1 - fade(t, START + 19, START + 20)))
        ctext(d, y0, "…then they line up again.", fM, acc, bg, fade(t, START + CYCLE - 2.5, START + CYCLE - 1.5))
        sec = min(tt, CYCLE)
        ctext(d, 1700, f"{sec:4.1f} s", font("Bold", 56), fg, bg, fade(t, START, START + 0.5))
        ctext(d, 1810, "@campusatlaseurope", font("Medium", 32), dim, bg, 0.8)
        return im

    pings = [(START, 392, 0.2), (START + CYCLE, 523, 0.25)]
    audio = synth(DUR, pings, chord_at=START + CYCLE, path=f"{wd}/pw.wav")
    encode(frame, DUR, audio, out, stills=(1.0, START + 6, START + 14, START + CYCLE + 0.5))
    return dict(
        title="15 pendulums, one surprising pattern #Shorts",
        caption=("15 pendulums start together, but each has a slightly different length. Shorter ones swing faster, "
                 "so they drift apart into waves, then apparent chaos… and after one full cycle every pendulum lines up again.\n\n"
                 "Which moment did you like most: the waves or the reset?\n\n#physics #pendulumwave #science #satisfying #stem"),
        tags=["physics", "pendulum wave", "science", "simple harmonic motion"], category="SCIENCE_TECHNOLOGY")

if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "night", sys.argv[3] if len(sys.argv) > 3 else "/tmp"))
