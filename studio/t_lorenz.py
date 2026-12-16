"""3D Lorenz attractor: two starts 0.00001 apart follow one path, then split (butterfly effect).
Optional AI hook clip (e.g. macro butterfly) for the first seconds."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from studio import *

def lorenz(s0, n, dt=0.005):
    def f(s):
        x, y, z = s; return np.array([10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z])
    s, out = np.array(s0, float), [np.array(s0, float)]
    for _ in range(n):
        k1 = f(s); k2 = f(s + dt / 2 * k1); k3 = f(s + dt / 2 * k2); k4 = f(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4); out.append(s)
    return np.array(out)

def make(out, pal="ember", wd="/tmp", hook=None):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    DT, SIM_END = 0.005, 36.0
    HOOK = 4.0 if hook else 0.0
    RUN0 = HOOK + (0.6 if hook else 0.3); RUN1 = RUN0 + 17.0
    DUR = RUN1 + 5.0
    clip = load_clip(hook, HOOK + 1) if hook else []
    n = int(SIM_END / DT)
    s0 = lorenz([1, 1, 1], int(1.0 / DT))[-1]  # skip the initial transient so the whole path stays on the attractor
    A, B = lorenz(s0, n), lorenz(s0 + np.array([1e-5, 0, 0]), n)
    ST_SPLIT = int(np.argmax(np.linalg.norm(A - B, axis=1) > 1.0)) * DT
    def to3(X):  # lorenz (x,y,z) -> scene (x, z-25, y) scaled
        return np.stack([X[:, 0], X[:, 2] - 25, X[:, 1]], -1) / 17.0
    A3, B3 = to3(A), to3(B)
    dist = np.linalg.norm(A - B, axis=1)
    fB, fM, fS, fN = font("Bold", 80), font("Medium", 48), font("Medium", 38), font("Bold", 56)
    TRAIL = int(7.0 / DT)
    cy = 880

    def sim_idx(t):
        u = min(max((t - RUN0) / (RUN1 - RUN0), 0), 1)
        return int(u * n)

    def draw_trail(d, P2, k, col):
        lo = max(0, k - TRAIL)
        seg = 40
        for s0 in range(lo, k, seg):
            s1 = min(k, s0 + seg + 1)
            a = 0.15 + 0.85 * (s1 - lo) / max(1, k - lo)
            d.line([tuple(p) for p in P2[s0:s1]], fill=mix(bg, col, a), width=4)

    def frame(t):
        if t < HOOK and clip:
            im = clip_frame(clip, t, darken=0.15); d = ImageDraw.Draw(im)
            shadow_text(d, 260, "Can one flap of a", fB, (255, 255, 255), fade(t, 0.1, 0.5))
            shadow_text(d, 360, "butterfly's wings", fB, (255, 255, 255), fade(t, 0.3, 0.7))
            shadow_text(d, 460, "change the weather?", fB, acc, fade(t, 0.6, 1.1))
            shadow_text(d, 1700, "AI-generated clip", fS, (220, 220, 220), 0.8)
            return im
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        if clip and t < HOOK + 0.6:  # dissolve from hook
            a = (t - HOOK) / 0.6
            im = Image.blend(clip_frame(clip, t, 0.15), im, a); d = ImageDraw.Draw(im)
        k = sim_idx(t)
        R = rot(math.radians(-12), 0.22 * t + 0.6)
        if k > 1:
            PA, _ = project(A3[:k + 1] @ R.T, cy=cy, scale=300)
            PB, _ = project(B3[:k + 1] @ R.T, cy=cy, scale=300)
            draw_trail(d, PB, k, cols[1])
            draw_trail(d, PA, k, cols[0])
            for P2, c in ((PB, cols[1]), (PA, cols[0])):
                x, y = P2[k]; r = 16
                d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=fg, width=3)
        ctext(d, 130, "Two starts,", fB, fg, bg, fade(t, HOOK, HOOK + 0.3))
        ctext(d, 230, "0.00001 apart.", fB, acc, bg, fade(t, HOOK + 0.3, HOOK + 0.8))
        st = k * DT
        yb = 1500
        if t >= RUN0:
            dd = dist[k]
            label = f"gap: {dd:.5f}" if dd < 0.01 else (f"gap: {dd:.3f}" if dd < 1 else f"gap: {dd:.1f}")
            ctext(d, yb + 150, label, fN, cols[1] if dd > 1 else dim, bg, fade(t, RUN0, RUN0 + 0.5))
        a1 = fade(t, RUN0, RUN0 + 0.5) * (1 - fade(st, ST_SPLIT - 2.0, ST_SPLIT - 1.2))
        ctext(d, yb, "Same equations. Same rules.", fM, fg, bg, a1)
        ctext(d, yb + 70, "They move as one…", fM, dim, bg, a1)
        a2 = fade(st, ST_SPLIT - 0.6, ST_SPLIT + 0.2) * (1 - fade(t, RUN1, RUN1 + 0.4))
        ctext(d, yb, "…until they don't.", fM, acc, bg, a2)
        ctext(d, yb + 70, "Tiny difference, totally new path.", fM, dim, bg, a2)
        a3 = fade(t, RUN1, RUN1 + 0.6)
        ctext(d, yb - 20, "That's chaos: fully deterministic,", fM, fg, bg, a3)
        ctext(d, yb + 50, "yet impossible to predict far ahead.", fM, fg, bg, a3)
        ctext(d, yb + 230, "Lorenz attractor · weather model, 1963", fS, dim, bg, fade(t, RUN1 + 1.0, RUN1 + 1.6))
        ctext(d, 1810, "@campusatlaseurope", font("Medium", 32), dim, bg, 0.8)
        return im

    k_split = int(np.argmax(dist > 1.0))
    t_split = RUN0 + k_split / n * (RUN1 - RUN0)
    placed, vend = voice_cues([(0.2, "Two points start just one hundred-thousandth apart."),
            (3.2, "Same equations. Same rules. For a while, they move as one."),
            (t_split - 0.3, "Then the tiny gap explodes. Completely different paths."),
            (RUN1 + 0.1, "That's chaos. Fully determined, yet impossible to predict far ahead."),
            (RUN1 + 4.2, "It's why Edward Lorenz asked if a butterfly's wings could change the weather.")], wd)
    DUR = max(DUR, vend + 1.2)
    audio = synth(DUR, [(HOOK, 330, .15), (t_split, 247, .25), (t_split + 0.25, 220, .2), (RUN1, 440, .18)],
                  chord_at=RUN1, base=82.41, path=f"{wd}/lz.wav")
    audio = mix_voice(audio, placed, f"{wd}/lz_mix.wav")
    encode(frame, DUR, audio, out, stills=(0.5, HOOK + 2, t_split - 2, t_split + 2.5, DUR - 1.5))
    return dict(
        title="0.00001 apart… then total chaos #Shorts",
        caption=("Two points start 0.00001 apart and follow the exact same equations: Edward Lorenz's 1963 model of air convection. "
                 "For a while they move as one, then the tiny gap explodes and their paths become completely different. "
                 "This sensitivity to initial conditions is why Lorenz asked if the flap of a butterfly's wings could set off a tornado, "
                 "and why weather forecasts can't reach far into the future.\n\n"
                 + ("Opening butterfly clip is AI-generated; the simulation is real maths.\n\n" if hook else "") +
                 "#chaos #butterflyeffect #lorenzattractor #math #physics #shorts"),
        tags=["chaos theory", "butterfly effect", "lorenz attractor", "math", "physics"], category="SCIENCE_TECHNOLOGY", ai_voice=True)

if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ember", sys.argv[3] if len(sys.argv) > 3 else "/tmp",
               sys.argv[4] if len(sys.argv) > 4 else None))
