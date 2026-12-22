"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}
for f in range(NF):
    t = f / FPS; update(t); sc.camera.matrix_world = Matrix.LocRotScale(sc.camera.location, sc.camera.rotation_quaternion, None)
    q = seg(t, A_ + .15, A_ + 1.05) * (1 - seg(t, 5.55, 6.35)) if t < B_ else 0.0
    c, _ = parts(hero_psi(t) if A_ <= t < C_ else 0.0); j = min(range(NB), key=lambda j: abs(math.remainder(c + 2 * PI * j / NB, 2 * PI))); a = c + 2 * PI * j / NB
    a2 = c + 2 * PI * 1 / NB
    P = {"baseL": V((XL, -40, 0)), "baseR": V((XR, -40, 0)), "outer": H + V((-16.6, 0, 16.6)), "cage": H + V((0, -20 * q - 5, -15.6)),
         "ball": H + V((DM / 2 * math.sin(a2), -20 * q, DM / 2 * math.cos(a2))), "inner": H + V((-9, -40 * q - 7, -9)), "topball": H + V((DM / 2 * math.sin(a), 0, DM / 2 * math.cos(a) + 3)),
         "slide": V((XL, -12.3, ZS - 0.1 - 11.8)), "roll": V((XR, -7, ZS - 16.75))}
    out[f] = {k: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)] for k, p in ((k, w2c(sc, sc.camera, v)) for k, v in P.items())}
json.dump(out, open(TCD + "/labels.json", "w"))
