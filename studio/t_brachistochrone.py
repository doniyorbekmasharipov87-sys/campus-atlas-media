"""Brachistochrone race in 3D: frictionless beads on a straight ramp, a circular arc and a cycloid.
Times are computed from energy conservation (v = sqrt(2 g h)); the cycloid wins."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from studio import *

G = 9.81

def curve_times(xy):
    """Cumulative travel time along a polyline starting at rest at xy[0] (y up, drop = -y)."""
    seg = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    h = -xy[:, 1]
    v = np.sqrt(2 * G * np.maximum(h, 0))
    vm = (v[:-1] + v[1:]) / 2
    vm[0] = max(vm[0], 1e-6)
    return np.concatenate([[0], np.cumsum(seg / vm)])

def make(out, pal="ocean", wd="/tmp"):
    P = PALETTES[pal]; bg, fg, dim, acc, cols = P["bg"], P["fg"], P["dim"], P["acc"], P["c"]
    r, TH = 1.0, 2.4
    L, D = r * (TH - math.sin(TH)), r * (1 - math.cos(TH))
    N = 1500
    th = TH * (np.linspace(0, 1, N) ** 2)  # denser near the start where speed is ~0
    cyc = np.stack([r * (th - np.sin(th)), -r * (1 - np.cos(th))], -1)
    s = np.linspace(0, 1, N) ** 2
    line = np.stack([L * s, -D * s], -1)
    c = (L * L + D * D) / (2 * L)  # circle centred on (c, 0) through A=(0,0) and B=(L,-D)
    u = np.linspace(0, 1, N) ** 2
    a_end = math.atan2(-D, L - c) % (2 * math.pi)  # between pi and 3pi/2
    angs = math.pi + (a_end - math.pi) * u
    arc = np.stack([c + c * np.cos(angs), c * np.sin(angs)], -1)
    tracks = [("straight line", line, cols[2]), ("circle arc", arc, cols[3]), ("cycloid", cyc, cols[1])]
    times = [curve_times(xy) for _, xy, _ in tracks]
    T = [tm[-1] for tm in times]
    SLOW = 6.0
    RACE = 5.0
    FIN = [RACE + SLOW * x for x in T]
    END = max(FIN) + 0.6
    DUR = END + 7.0
    zs = [-0.75, 0.0, 0.75]
    SC, CY = 520, 980
    fB, fM, fS, fT = font("Bold", 78), font("Medium", 46), font("Medium", 36), font("Bold", 44)

    def to3(xy, z):
        return np.stack([xy[:, 0] - L / 2, xy[:, 1] + D / 2, np.full(len(xy), z)], -1)

    meshes = []
    for (name, xy, col), z in zip(tracks, zs):
        idx = np.linspace(0, N - 1, 70).astype(int)
        p = to3(xy[idx], z)
        V = np.concatenate([p + [0, 0, -0.16], p + [0, 0, 0.16]])
        n = len(p)
        Q = np.array([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
        meshes.append((V, Q, col))

    # auto-fit: centre the projected tracks over the whole camera sway and fit them in ~940 px width
    allP = np.concatenate([m[0] for m in meshes])
    xs, ys = [], []
    for tt in np.linspace(0, 40, 80):
        Rr = rot(math.radians(-14), math.radians(-28 + 6 * math.sin(tt * 0.25)))
        p2, _ = project(allP @ Rr.T, cx=0, cy=0, scale=1.0)
        xs += [p2[:, 0].min(), p2[:, 0].max()]; ys += [p2[:, 1].min(), p2[:, 1].max()]
    SC = min(940 / (max(xs) - min(xs)), 820 / (max(ys) - min(ys)))
    CX = W / 2 - SC * (max(xs) + min(xs)) / 2
    CY = 860 - SC * (max(ys) + min(ys)) / 2

    def pos_at(k, tt):
        tm, xy = times[k], tracks[k][1]
        if tt >= tm[-1]: return xy[-1]
        return np.array([np.interp(tt, tm, xy[:, 0]), np.interp(tt, tm, xy[:, 1])])

    def frame(t):
        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        R = rot(math.radians(-14), math.radians(-28 + 6 * math.sin(t * 0.25)))
        # all track quads painter-sorted together
        allV, allQ, allC = [], [], []
        off = 0
        for V, Q, col in meshes:
            allV.append(V); allQ.append(Q + off); allC += [col] * len(Q); off += len(V)
        V = np.concatenate(allV); Q = np.concatenate(allQ)
        draw_mesh(d, V, Q, R, lambda k: allC[k], cx=CX, cy=CY, scale=SC, outline=None)
        tt = max(0.0, (t - RACE) / SLOW)
        balls = []
        for k in range(3):
            p = pos_at(k, tt)
            P3 = to3(p[None], zs[k])[0] + np.array([0, 0.09, 0])
            V2 = P3 @ R.T
            p2, z = project(V2[None], cx=CX, cy=CY, scale=SC)
            balls.append((z[0], p2[0], tracks[k][2]))
        for z, p2, col in sorted(balls, key=lambda b: -b[0]):
            rr = 0.05 * SC * 6.0 / z
            d.ellipse([p2[0] - rr, p2[1] - rr, p2[0] + rr, p2[1] + rr], fill=col, outline=fg, width=3)
        ctext(d, 130, "Which bead wins?", fB, fg, bg, fade(t, 0.1, 0.5))
        ctext(d, 230, "Same start, same finish, no friction.", fM, dim, bg, fade(t, 0.4, 0.9))
        # legend / results
        y0 = 1450
        for k, (name, _, col) in enumerate(tracks):
            y = y0 + k * 72
            a = fade(t, 0.8 + 0.2 * k, 1.2 + 0.2 * k)
            if a <= 0: continue
            d.ellipse([200, y + 8, 236, y + 44], fill=mix(bg, col, a))
            d.text((260, y), name, font=fT, fill=mix(bg, fg, a))
            if t >= FIN[k]:
                place = sorted(range(3), key=lambda i: T[i]).index(k) + 1
                txt = f"{T[k]:.3f} s  #{place}"
                tw = d.textlength(txt, font=fT)
                d.text((880 - tw, y), txt, font=fT, fill=acc if place == 1 else fg)
        if RACE - 1.2 < t < RACE:
            ctext(d, 340, "Pick one!", fB, acc, bg, 1.0)
        if RACE <= t < END:
            ctext(d, 340, "slow motion ×6", fS, dim, bg, 0.9)
        a2 = fade(t, END, END + 0.6)
        ctext(d, 1690, "Shortest path ≠ fastest path.", fM, acc, bg, a2)
        ctext(d, 1750, "The cycloid drops steeply first to gain speed.", fS, fg, bg, a2)
        ctext(d, 340, "Bernoulli's brachistochrone, 1696", fS, dim, bg, fade(t, END + 2, END + 2.6))
        ctext(d, 1830, "@campusatlaseurope", font("Medium", 32), dim, bg, 0.8)
        return im

    placed, vend = voice_cues([(0.2, "Three beads. No friction. Which one wins? Pick now!"),
            (RACE + 0.1, "The straight line is the shortest path..."),
            (FIN[2] - 0.3, "but the cycloid wins!"),
            (END + 0.2, "It drops steeply first, gains speed early, and keeps it. The shortest path is not the fastest."),
            (END + 6.0, "Johann Bernoulli posed this puzzle in 1696. Did you pick right?")], wd)
    DUR = max(DUR, vend + 1.2)
    audio = synth(DUR, [(RACE, 330, .15)] + [(f, 523 + 90 * i, .2) for i, f in enumerate(sorted(FIN))],
                  chord_at=END, base=110, path=f"{wd}/br.wav")
    audio = mix_voice(audio, placed, f"{wd}/br_mix.wav")
    encode(frame, DUR, audio, out, stills=(1.0, RACE + 2.5, FIN[2] + 0.1, DUR - 1))
    return dict(
        title="The fastest path isn't the shortest #Shorts",
        caption=(f"Three frictionless beads start from rest at the same point and slide to the same finish. "
                 f"The straight line is the shortest path ({T[0]:.3f} s), the circle arc is faster ({T[1]:.3f} s), "
                 f"but the cycloid wins ({T[2]:.3f} s): it drops steeply first, gains speed early and keeps it. "
                 "Finding this curve was Johann Bernoulli's famous brachistochrone challenge of 1696.\n\n"
                 "(Times for a drop of about 1.7 m, computed from energy conservation, shown 6× slower.)\n\n"
                 "Did you pick the winner?\n\n#physics #math #brachistochrone #cycloid #science"),
        tags=["physics", "brachistochrone", "cycloid", "math", "calculus of variations"], category="SCIENCE_TECHNOLOGY", ai_voice=True)

if __name__ == "__main__":
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ocean", sys.argv[3] if len(sys.argv) > 3 else "/tmp"))
