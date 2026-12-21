"""Pixel tracks (1080x1920) of part labels, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); q = lambda x, y, z: V((x * DS_, y * DS_, ZA + z * DS_)); out = {}
P = {"ring": q(3.4, -4, 11.2), "pinion": q(0, 15.5, 1.5), "side": q(-3.3, -3.4, 0), "sideR": q(3.3, -3.4, 0), "spider": q(0, -1.6, 4.6), "spider2": q(0, -1.6, -4.6), "cage": q(-5, -5.6, -3.2), "wL": V((-25, 0, ZA + 14)), "wR": V((25, 0, ZA + 14)), "aL": V((-30, 0, ZA + 14)), "aR": V((30, 0, ZA + 14))}
for f in range(NF):
    update(f / FPS); sc.camera.matrix_world = Matrix.LocRotScale(sc.camera.location, sc.camera.rotation_quaternion, None); out[f] = {k: [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)] for k, c in ((k, w2c(sc, sc.camera, p)) for k, p in P.items())}
json.dump(out, open(os.environ.get("TC", "/home/claude/tc") + "/labels.json", "w"))
