"""IG-004 numbers: wagon-wheel effect of a 5-spoke car wheel filmed at 60 fps (and 30 fps). Tyre 205/55 R16 (nominal, no slip)."""
import math
D = 16 * 25.4 + 2 * 0.55 * 205          # mm, rim 406.4 + 2 sidewalls 112.75
C = math.pi * D / 1000                   # m
print(f"tyre 205/55 R16: D = {D:.1f} mm, circumference = {C:.4f} m, {1000 / C:.0f} turns per km")
def app(v_kmh, fps=60, n=5):
    f = v_kmh / 3.6 / C; step = 360 * f / fps; per = 360 / n
    a = (step + per / 2) % per - per / 2           # nearest-spoke apparent step per frame (deg)
    return f, step, a, a * fps / 360
for v in (20, 44, 60, 80, 83, 86, 92, 100):
    for fps in (60, 30):
        f, s, a, r = app(v, fps); print(f"{v:5.0f} km/h {fps} fps: {f:6.3f} turns/s, true step {s:7.2f} deg/frame, looks like {a:+6.2f} deg/frame = {r:+.3f} turns/s")
vf = 60 / 5 * C * 3.6; print(f"freeze (5 spokes, 60 fps): 12 turns/s x {C:.4f} m = {vf:.2f} km/h; also frozen at 30 fps (2 spokes per frame)")
v6 = 60 / 6 * C * 3.6; print(f"6 spokes: 10 turns/s -> {v6:.2f} km/h (pinned answer)")
print("first freeze at 30 fps only (6 turns/s):", round(6 * C * 3.6, 1), "km/h")
