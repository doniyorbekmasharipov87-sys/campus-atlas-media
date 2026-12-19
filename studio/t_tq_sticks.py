"""TRAP QUIZ (Instagram, festive, 19 Dec 2026): six equal candy sticks -> how many equilateral triangles (each side one whole stick)?
Flat you get stuck; lift the three outer sticks so their tips meet above the centre -> regular tetrahedron: 4 faces × 3 edges / 2 = 6 edges.
3D (numpy projection, slow orbit). Frame 0: colourful candy-stripe 'star' on a festive gradient with falling snow + question.
Sticks fold up at "lift" (from flat-outward 180° to the apex direction 54.74°); faces light up 1-4; folds back flat at the end -> loop."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.1, lead=0.1); at = WD.at
T = dict(A=at("a"), B=at("b"), C=at("c"), flat=at("flat"), lift=at("lift"), floor=at("floor"), standing=at("standing"),
         ans=at("c", 2), tetra=at("tetrahedron"), did=at("did"))
T["c3"] = at("three", after=T["C"])
T.update(c2=at("two", after=T["c3"]), c1=at("one", after=T["c3"]))
DUR = WD.dur + 0.3
BGI = gradient([(120, 60, 200), (220, 80, 160), (255, 140, 110), (255, 210, 120)], seed=31)
r0 = 1 / math.sqrt(3); HA = math.sqrt(2 / 3); AMAX = math.degrees(math.atan2(HA, r0))
V = [np.array([r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a)), 0.0]) for a in (90, 210, 330)]
APEX = np.array([0, 0, HA])
STRIPE = [(235, 40, 60), (40, 170, 90), (40, 120, 235)]
FACE = [(255, 200, 40), (255, 90, 120), (80, 200, 255), (120, 230, 120)]
rnd = random.Random(7); SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), rnd.uniform(40, 110)) for _ in range(60)]

def fold(t):
    if t > DUR - 0.7: return 1 - ease((t - (DUR - 0.7)) / 0.6)
    return ease((t - T["lift"]) / 1.8) if t >= T["lift"] else 0.0

def proj(P, t):
    yaw = math.radians(20 * t); pitch = math.radians(30)
    x, y, z = P
    x, y = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)
    y2 = y * math.cos(pitch) - z * math.sin(pitch); z2 = y * math.sin(pitch) + z * math.cos(pitch)
    s = 320 / (1 + 0.10 * y2)
    return (540 + s * x, 880 - s * z2), y2

def stick(d, A, B, t, col, w=32):
    (a, _), (b, _) = proj(A, t), proj(B, t)
    d.line([(a[0] + 6, a[1] + 10), (b[0] + 6, b[1] + 10)], fill=(40, 20, 60, 80), width=w)       # shadow
    d.line([a, b], fill=(255, 255, 255), width=w)
    n = 8
    for k in range(n):
        if k % 2: continue
        p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); q = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
        d.line([p, q], fill=col, width=w)
    for c in (a, b): d.ellipse([c[0] - w / 2, c[1] - w / 2, c[0] + w / 2, c[1] + w / 2], fill=(255, 235, 140))

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r, v) in SNOW:
        yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 160))
    if t < T["ans"]:
        ctext(d, 250, "6 candy sticks · all the same", font("Bold", 46), WHITE); badge(d, 320, "How many triangles?", font("Bold", 70), RED)
    else:
        ctext(d, 250, "Answer: C — FOUR", font("Bold", 50), WHITE); badge(d, 320, "Go up: a tetrahedron!", font("Bold", 66), GREEN)
    u = fold(t); a = math.radians(180 + (AMAX - 180) * u)
    ends = []
    for Vi in V:
        c = -Vi / np.linalg.norm(Vi[:2]); dirv = math.cos(a) * np.array([c[0], c[1], 0]) + math.sin(a) * np.array([0, 0, 1.0])
        ends.append(Vi + dirv)
    # table shadow disc
    # faces (after the fold): base first, then the 3 side faces, lit one by one
    faces = []
    if t >= T["floor"] - 0.2 and u > 0.95 and t < DUR - 0.7:
        tf = [T["floor"], T["standing"] - 0.4, T["standing"], T["standing"] + 0.4]
        tri = [(V[0], V[1], V[2])] + [(V[i], V[(i + 1) % 3], APEX) for i in range(3)]
        for k, f in enumerate(tri):
            if t >= tf[k]:
                pts = [proj(p, t) for p in f]; depth = sum(p[1] for p in pts) / 3
                faces.append((depth, [p[0] for p in pts], k))
    for depth, pts, k in sorted(faces, key=lambda x: -x[0]):
        d.polygon(pts, fill=FACE[k] + (120,))
        cx = sum(p[0] for p in pts) / 3; cy = sum(p[1] for p in pts) / 3
        d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=WHITE); ctext(d, cy - 24, str(k + 1), font("Bold", 42), INK, x=cx)
    sticks = [(V[i], V[(i + 1) % 3], STRIPE[0]) for i in range(3)] + [(V[i], ends[i], STRIPE[1 + i % 2]) for i in range(3)]
    sticks.sort(key=lambda s: -(proj(s[0], t)[1] + proj(s[1], t)[1]))
    for A_, B_, col in sticks: stick(d, A_, B_, t, col)
    if T["flat"] <= t < T["lift"]:
        badge(d, 1180, "flat: stuck at 2?", font("Bold", 52), (120, 60, 200))
    if T["A"] <= t < T["flat"]:
        options(d, t, [("A", "two", T["A"]), ("B", "three", T["B"]), ("C", "four", T["C"])], y0=1125)
        countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])), cy=1210)
    if t >= T["tetra"] - 0.2 and t < DUR - 0.7:
        d.rounded_rectangle([140, 1160, W - 140, 1340], radius=30, fill=WHITE)
        ctext(d, 1175, "6 edges · 4 faces", font("Bold", 52), INK); ctext(d, 1252, "4 × 3 sides ÷ 2 = 6 sticks", font("Bold", 42), GREEN)
    caption(d, WD, t, y=1405)
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("lift", 587), ("ans", 784))]
    still = (0.0, 1.0, T["C"] + 0.3, T["flat"] + 0.5, T["lift"] + 1.0, T["standing"] + 0.6, T["ans"] + 0.4, T["tetra"] + 0.8, DUR - 0.1)
    render(frame, WD, wd, "tq_sticks", pings, still, base=196.0)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
