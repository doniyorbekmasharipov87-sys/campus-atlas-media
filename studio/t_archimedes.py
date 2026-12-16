"""3D: sphere inside a cylinder. Volume and surface ratio 2/3 (Archimedes)."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from studio import *

def make(out, pal="ocean", wd="/tmp"):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    DUR = 21.0
    fB, fM, fS, fX = font("Bold", 80), font("Medium", 50), font("Medium", 40), font("Bold", 130)
    sv, sq = grid_mesh(lambda u, v: np.stack([np.cos(v) * np.sin(u), np.cos(u), np.sin(v) * np.sin(u)], -1), 18, 30, 0.001, math.pi - 0.001, 0, 2 * math.pi)
    cv, cq = grid_mesh(lambda u, v: np.stack([np.cos(v), u, np.sin(v)], -1), 2, 34, -1, 1, 0, 2 * math.pi)
    def frame(t):
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        ctext(d, 150, "A ball in a can.", fB, fg, bg, fade(t, 0.1, 0.6))
        ctext(d, 255, "Who takes more space?", fM, dim, bg, fade(t, 0.5, 1.1))
        R = rot(math.radians(-20), t * 0.5)
        cyc = H / 2 - 80
        # cylinder: back half first, sphere, then front half as outline-only rings
        open_c = fade(t, 2.0, 3.0)
        draw_mesh(d, sv * 0.999, sq, R, lambda k: cols[0], cy=cyc, scale=400)
        # cylinder wire
        if open_c > 0:
            for yv in (-1, 1):
                ang = np.linspace(0, 2 * math.pi, 60)
                ring = np.stack([np.cos(ang), np.full_like(ang, yv), np.sin(ang)], -1) @ R.T
                p2, _ = project(ring, cy=cyc, scale=400)
                d.line([tuple(p) for p in p2] + [tuple(p2[0])], fill=mix(bg, cols[1], open_c), width=6)
            for ang in np.linspace(0, 2 * math.pi, 13)[:-1]:
                seg = np.array([[math.cos(ang), -1, math.sin(ang)], [math.cos(ang), 1, math.sin(ang)]]) @ R.T
                p2, _ = project(seg, cy=cyc, scale=400)
                d.line([tuple(p2[0]), tuple(p2[1])], fill=mix(bg, cols[1], open_c * 0.6), width=3)
        y = 1500
        a1 = fade(t, 5, 5.8) * (1 - fade(t, 10.5, 11.2))
        ctext(d, y, "Volume", fS, dim, bg, a1)
        ctext(d, y + 60, "ball = 2/3 of can", fX, acc, bg, a1)
        a2 = fade(t, 11.2, 12) * (1 - fade(t, 16, 16.6))
        ctext(d, y, "Surface area", fS, dim, bg, a2)
        ctext(d, y + 60, "also 2/3", fX, acc, bg, a2)
        a3 = fade(t, 16.6, 17.3)
        ctext(d, y, "Archimedes proved this", fM, fg, bg, a3)
        ctext(d, y + 70, "over 2,200 years ago.", fM, fg, bg, a3)
        ctext(d, 1810, "@campusatlaseurope", font("Medium", 32), dim, bg, 0.8)
        return im
    placed, vend = voice_cues([(0.2, "A ball that fits perfectly inside a can. Which takes more space?"),
            (5.1, "The ball fills exactly two thirds of the can's volume."),
            (11.3, "And its surface area? Also two thirds, counting the top and bottom."),
            (16.7, "Archimedes proved this more than two thousand two hundred years ago, and was so proud of it, it was reportedly carved on his tomb."),
            (16.7 + 8.5, "Would you have guessed two thirds?")], wd)
    DUR = max(DUR, vend + 1.2)
    audio = synth(DUR, [(2.0, 330, 0.18), (5.0, 440, 0.2), (11.2, 494, 0.2)], chord_at=16.6, base=110, path=f"{wd}/ar.wav")
    audio = mix_voice(audio, placed, f"{wd}/ar_mix.wav")
    encode(frame, DUR, audio, out, stills=(1.0, 7, 13, 19))
    return dict(
        title="A ball in a can: the 2/3 rule #Shorts",
        caption=("Fit a sphere perfectly inside a cylinder. The sphere fills exactly 2/3 of the cylinder's volume, "
                 "and its surface area is also 2/3 of the cylinder's (including the top and bottom). "
                 "Archimedes was so proud of this result that it was reportedly carved on his tomb.\n\n"
                 "Would you have guessed 2/3?\n\n#math #geometry #archimedes #3d #mathvisualized"),
        tags=["math", "geometry", "archimedes", "sphere", "cylinder"], category="EDUCATION")

if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ocean", sys.argv[3] if len(sys.argv) > 3 else "/tmp"))
