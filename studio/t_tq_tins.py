"""TRAP QUIZ (Instagram, festive, 19 Dec 2026): three round cookie tins (Ø10 cm) tied with ribbon in a row vs in a triangle.
Ribbon = straight parts + arcs; the arcs always add up to one full circle (π·10 ≈ 31.4 cm). Row: 2×20 = 40 cm straight → 71.4 cm;
triangle: 3×10 = 30 cm → 61.4 cm. Row needs 10 cm (one tin width) more. Ideal tight ribbon, no knot allowance.
0 s: glossy tins + ribbon + falling snow + question; options/countdown; curved parts glow orange, straight parts blue; reveal."""
import math, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, ease
from tq import Words, gradient, ctext, badge, caption, options, countdown, render, INK, RED, GREEN, WHITE, GOLD

wd = sys.argv[1]
WD = Words(f"{wd}/w.json", speed=1.1, lead=0.1); at = WD.at
T = dict(tie=at("tie"), which=at("which"), B=at("b"), C=at("c"), c3=at("three", 2), c2=at("two"), c1=at("one", 2),
         curved=at("curved"), straight=at("straight"), rowx=at("row", 3), tri=at("triangle", 3), did=at("did"))
T.update(A=at("a", after=T["which"]), ans=at("a", after=T["tri"]))
DUR = WD.dur + 0.3
BGI = gradient([(255, 120, 110), (255, 170, 120), (255, 215, 140), (150, 215, 200)], seed=19)
R = 88
ROW = [(540 - 2 * R, 560), (540, 560), (540 + 2 * R, 560)]
h = math.sqrt(3) * R
TRI = [(540 - R, 935 + h / 3), (540 + R, 935 + h / 3), (540, 935 - 2 * h / 3)]
TINC = [((220, 40, 60), (255, 210, 80)), ((30, 150, 90), (255, 255, 255)), ((40, 110, 220), (255, 200, 60))]
rnd = random.Random(3); SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), rnd.uniform(40, 110)) for _ in range(70)]
ORANGE, BLUE = (255, 140, 0), (30, 90, 230)

def hull(P):
    pts = [P[0], P[-1]] if len(P) == 3 and P[0][1] == P[2][1] else P
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    segs, arcs, n = [], [], len(pts)
    normals = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; ex, ey = b[0] - a[0], b[1] - a[1]; L = math.hypot(ex, ey); nx, ny = ey / L, -ex / L
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if n == 2: nx, ny = (0, -1) if i == 0 else (0, 1)
        elif (mx + nx - cx) ** 2 + (my + ny - cy) ** 2 < (mx - cx) ** 2 + (my - cy) ** 2: nx, ny = -nx, -ny
        segs.append(((a[0] + R * nx, a[1] + R * ny), (b[0] + R * nx, b[1] + R * ny))); normals.append(math.degrees(math.atan2(ny, nx)))
    for i in range(n):
        p = pts[(i + 1) % n]; a1, a2 = normals[i] % 360, normals[(i + 1) % n] % 360
        span = (a2 - a1) % 360; mid = math.radians(a1 + span / 2)
        if (p[0] + math.cos(mid) - cx) ** 2 + (p[1] + math.sin(mid) - cy) ** 2 < (p[0] - cx) ** 2 + (p[1] - cy) ** 2: a1, a2 = a2, a1
        arcs.append((p, a1, a2))
    return segs, arcs
HROW, HTRI = hull(ROW), hull(TRI)

def tin(d, cx, cy, cols, t, k):
    body, acc = cols; wob = 3 * math.sin(t * 2.2 + k)
    cy += wob
    d.ellipse([cx - R + 6, cy - R + 14, cx + R + 6, cy + R + 14], fill=(60, 30, 40, 70))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=body)
    d.ellipse([cx - R + 12, cy - R + 12, cx + R - 12, cy + R - 12], fill=tuple(min(255, c + 35) for c in body))
    d.ellipse([cx - R + 22, cy - R + 18, cx - 10, cy - 30], fill=(255, 255, 255, 90))          # gloss
    for j in range(6):                                                                       # snowflake print
        a = math.radians(60 * j + 15 * math.sin(t)); d.line([(cx, cy), (cx + 40 * math.cos(a), cy + 40 * math.sin(a))], fill=acc, width=6)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=acc)

def ribbon(d, H_, t, hl):
    segs, arcs = H_
    sc = BLUE if hl == "straight" else (190, 40, 70); ac = ORANGE if hl == "curved" else (190, 40, 70)
    wS = 16 if hl == "straight" else 10; wA = 16 if hl == "curved" else 10
    for (a, b) in segs: d.line([a, b], fill=sc, width=wS)
    for (p, a1, a2) in arcs: d.arc([p[0] - R - 5, p[1] - R - 5, p[0] + R + 5, p[1] + R + 5], a1, a2, fill=ac, width=wA)

def frame(t):
    im = BGI.copy().convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r, v) in SNOW:
        yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 170))
    if t < T["ans"]:
        ctext(d, 250, "Same 3 tins · Ø 10 cm", font("Bold", 46), INK); badge(d, 320, "Which needs more ribbon?", font("Bold", 64), RED)
    else:
        ctext(d, 250, "Answer: A — the row", font("Bold", 50), INK); badge(d, 320, "+10 cm = one tin width", font("Bold", 64), GREEN)
    hl = "curved" if T["curved"] <= t < T["straight"] else "straight" if T["straight"] <= t < T["did"] else None
    for k, P in enumerate(ROW): tin(d, P[0], P[1], TINC[k], t, k)
    for k, P in enumerate(TRI): tin(d, P[0], P[1], TINC[k], t, k + 3)
    ribbon(d, HROW, t, hl); ribbon(d, HTRI, t, hl)
    for lab, y in (("A", 560), ("B", 905)):
        d.ellipse([70, y - 40, 150, y + 40], fill=INK); ctext(d, y - 30, lab, font("Bold", 52), WHITE, x=110)
    if hl == "curved":
        ctext(d, 680, "arcs = 1 full circle ≈ 31.4 cm", font("Bold", 40), (150, 60, 0))
    if T["rowx"] - 0.2 <= t < T["did"] + 0.6:
        ctext(d, 665, "2 × 20 cm = 40 cm", font("Bold", 46), BLUE)
    if T["tri"] - 0.2 <= t < T["did"] + 0.6:
        ctext(d, 1085, "3 × 10 cm = 30 cm", font("Bold", 46), BLUE)
    if T["A"] <= t < T["curved"]:
        options(d, t, [("A", "the row", T["A"]), ("B", "the triangle", T["B"]), ("C", "exactly the same", T["C"])], y0=1080)
        countdown(d, t, ((3, T["c3"]), (2, T["c2"]), (1, T["c1"])), cy=1165)
    elif t >= T["ans"]:
        d.rounded_rectangle([90, 1150, W - 90, 1320], radius=30, fill=WHITE)
        ctext(d, 1165, "row 40 + 31.4 = 71.4 cm", font("Bold", 44), INK); ctext(d, 1235, "triangle 30 + 31.4 = 61.4 cm", font("Bold", 44), INK)
    caption(d, WD, t, y=1360)
    ctext(d, 1495, "@campusatlaseurope · tight ribbon, no bow", font("Medium", 30), (80, 30, 40))
    return im

if __name__ == "__main__":
    pings = [(T[k], f, 0.25) for k, f in (("A", 440), ("B", 494), ("C", 523), ("c3", 392), ("c2", 392), ("c1", 392), ("curved", 587), ("straight", 659), ("ans", 784))]
    still = (0.0, 1.0, T["C"] + 0.3, T["curved"] + 0.8, T["rowx"] + 0.4, T["tri"] + 0.4, T["ans"] + 0.5, DUR - 0.2)
    render(frame, WD, wd, "tq_tins", pings, still, base=220.0)
    print(DUR, {k: round(v, 2) for k, v in T.items()})
