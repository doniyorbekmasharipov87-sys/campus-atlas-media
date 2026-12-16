"""3D Möbius strip: a dot walks along the middle and comes back on the 'other side' after one lap, home after two."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from studio import *

def mob(u, v):
    return np.stack([(1 + v / 2 * np.cos(u / 2)) * np.cos(u), v / 2 * np.sin(u / 2), (1 + v / 2 * np.cos(u / 2)) * np.sin(u)], -1)

def make(out, pal="neon", wd="/tmp"):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    DUR = 22.0
    fB, fM, fS = font("Bold", 80), font("Medium", 50), font("Medium", 40)
    V, Q = grid_mesh(mob, 90, 6, 0, 2 * math.pi, -0.9, 0.9)
    nv = 6
    def colfn(k):
        i = k // (nv - 1)
        a = i / 89
        return mix(cols[0], cols[1], 0.5 - 0.5 * math.cos(2 * math.pi * a))
    WALK0, WALK1 = 3.0, 17.0
    def frame(t):
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        ctext(d, 150, "This paper loop", fB, fg, bg, fade(t, 0.1, 0.6))
        ctext(d, 250, "has only ONE side.", fB, acc, bg, fade(t, 0.6, 1.2))
        R = rot(math.radians(-35), 0.35 * t)
        cyc = H / 2 - 20
        draw_mesh(d, V * 1.0, Q, R, colfn, cy=cyc, scale=360)
        # walker: centreline v=0 slightly offset along the normal to show the face it is on
        s = min(max((t - WALK0) / (WALK1 - WALK0), 0), 1) * 4 * math.pi
        if t > WALK0 - 0.5:
            trail = np.linspace(0, s, max(2, int(s * 20)))
            pts = []
            for u in trail:
                c = mob(np.array(u), np.array(0.0)) * 1.0
                du = (mob(np.array(u + 1e-3), np.array(0.0)) - mob(np.array(u), np.array(0.0)))
                dv = (mob(np.array(u), np.array(1e-3)) - mob(np.array(u), np.array(0.0)))
                n = np.cross(du, dv); n /= np.linalg.norm(n)
                pts.append(c + 0.05 * n)
            pts = np.array(pts) @ R.T
            p2, z = project(pts, cy=cyc, scale=360)
            if len(p2) > 1:
                d.line([tuple(p) for p in p2], fill=fg, width=7)
            x, y = p2[-1]; r = 20
            d.ellipse([x - r, y - r, x + r, y + r], fill=fg, outline=bg, width=4)
        yb = 1480
        lap = s / (2 * math.pi)
        a1 = fade(t, WALK0, WALK0 + 0.6) * (1 - fade(t, 9.4, 10))
        ctext(d, yb, "Draw a line down the middle…", fM, fg, bg, a1)
        a2 = fade(t, 10, 10.6) * (1 - fade(t, WALK1, WALK1 + 0.5))
        ctext(d, yb, "after 1 lap you're on the back", fM, fg, bg, a2)
        a3 = fade(t, WALK1, WALK1 + 0.6)
        ctext(d, yb, "2 laps: back home.", fM, acc, bg, a3)
        ctext(d, yb + 80, "No 'other side' was ever skipped.", fS, dim, bg, a3)
        if WALK0 < t:
            ctext(d, 1680, f"lap {min(lap, 2.0):.2f}", font("Bold", 52), dim, bg, fade(t, WALK0, WALK0 + .5))
        ctext(d, 1810, "@campusatlaseurope", font("Medium", 32), dim, bg, 0.8)
        return im
    placed, vend = voice_cues([(0.2, "This paper loop has only one side."),
            (WALK0 + 0.1, "Draw a line down the middle, and keep going."),
            (10.0, "After one lap, you're on the back of the strip, without crossing any edge."),
            (WALK1 + 0.1, "Two laps, and you're home. One side, one edge: a Möbius strip."),
            (WALK1 + 4.6, "Try it with paper, then cut along the line. What do you get?")], wd)
    DUR = max(DUR, vend + 1.2)
    audio = synth(DUR, [(WALK0, 392, .18), ((WALK0 + WALK1) / 2, 494, .2), (WALK1, 587, .22)], chord_at=WALK1, base=98, path=f"{wd}/mb.wav")
    audio = mix_voice(audio, placed, f"{wd}/mb_mix.wav")
    encode(frame, DUR, audio, out, stills=(1.0, 8, 13, 20))
    return dict(
        title="The loop with only one side #Shorts",
        caption=("Take a strip of paper, give it a half twist and tape the ends: that's a Möbius strip. "
                 "Trace a line down the middle and after one lap you're on the 'back'. Keep going and after two laps you're home, "
                 "having covered both 'sides' without ever crossing an edge. It has one side and one edge.\n\n"
                 "Try it with paper and scissors: what happens if you cut along that line?\n\n#math #topology #mobiusstrip #3d #mathvisualized"),
        tags=["math", "topology", "mobius strip", "3d"], category="EDUCATION", ai_voice=True)

if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "neon", sys.argv[3] if len(sys.argv) > 3 else "/tmp"))
