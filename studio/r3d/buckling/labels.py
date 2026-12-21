"""Pixel tracks (1080x1920) of label anchors -> $TC/labels.json. No rendering."""
import json
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}
for f in range(NF):
    t = f / FPS; update(t); sc.camera.matrix_world = Matrix.LocRotScale(sc.camera.location, sc.camera.rotation_quaternion, None); s = state(t); x = s["aL"] * 100
    P = {"arrow": (x / 2, 0, 65), "mid": (x, 0, 65), "p1": (0, 0, 112), "p2": (56, 0, 62), "ring": (0, 0, 66)}
    out[f] = {k: [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)] for k, c in ((k, w2c(sc, sc.camera, V(p))) for k, p in P.items())}
json.dump(out, open(os.environ.get("TC", "/home/claude/bk") + "/labels.json", "w"))
