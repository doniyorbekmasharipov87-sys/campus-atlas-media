"""Pixel tracks (1080x1920) of part labels, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}
for f in range(NF):
    t = f / FPS; update(t); sc.camera.matrix_world = Matrix.LocRotScale(sc.camera.location, sc.camera.rotation_quaternion, None); z = zd(t); ex = explode(t); c = G.centre(phi(t))
    P = {"joint": V((4.2, 0, z + 34.1 + 4.2 * ex)), "spin": V((2.3, 0, z + 42 + 9 * ex)), "guide": V((8.6, 0, 15)), "tri": V((0, 10.5, 4)), "reu": V((0, -9.5, 4)), "ctr": V((*c, 2)), "corner": V((4.75, 4.75, 0))}
    out[f] = {k: [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1)] for k, q in ((k, w2c(sc, sc.camera, p)) for k, p in P.items())}
json.dump(out, open(os.environ.get("TC", "/home/claude/tc") + "/labels.json", "w"))
for t in (6.8, 7.6, 8.6, 9.2, 12, 13.1, 13.4, 14.2, 15, 16.1, 17, 18.9, 19.5): print(t, out[int(t * 60)])
