"""Pixel tracks (1080x1920) of part labels, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}; O = {o.name: o for o in sc.objects}
for f in range(NF):
    t = f / FPS; update(t); sc.camera.matrix_world = Matrix.LocRotScale(sc.camera.location, sc.camera.rotation_quaternion, None); th = math.radians(-theta(t)); gy, ly, dy = O["GW"].location.y, O["LK"].location.y, O["DR"].location.y
    wa = math.radians(wheel_angle(theta(t))); P = {"pin": V((G.R * math.sin(th), dy - 2, ZD + G.R * math.cos(th))), "lock": V((-4.5, ly - 1, ZD - 3.5)), "lockc": V((0, ly - 1, ZW - G.RW + 2.45)), "motor": V((-19.5, -5, 6.5)), "wheel": V((0, gy - 1, ZW + 3)),
         "gate": V((RS, YM, ZG + 4.4)), "s1": V((XS, 0, 30.6 + 12)), "s2": V((XS, 0, 2.6 + 12))}
    for k in range(4): a = wa + math.radians(45 + 90 * k); P[f"slot{k}"] = V((6.5 * math.sin(a), gy - 1, ZW + 6.5 * math.cos(a)))
    out[f] = {k: [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)] for k, c in ((k, w2c(sc, sc.camera, p)) for k, p in P.items())}
json.dump(out, open(TCD + "/labels.json", "w"))
