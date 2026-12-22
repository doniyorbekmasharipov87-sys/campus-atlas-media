"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}
for f in range(NF):
    t = f / FPS; update(t); tt = tau(t); sc.camera.matrix_world = Matrix.LocRotScale(sc.camera.location, sc.camera.rotation_quaternion, None)
    P = {"lv0": V((TAPS[0], 0, ZP + head(TAPS[0], tt))), "lv1": V((TAPS[1], 0, ZP + head(TAPS[1], tt))), "lv2": V((TAPS[2], 0, ZP + head(TAPS[2], tt))),
         "pipe": V((-200, -R1 - WALL, ZP)), "throat": V((0, -R2 - WALL, ZP - 4)), "cone": V((-48, -15, ZP - 12)), "outlet": V((150, -R1 - WALL, ZP))}
    out[f] = {k: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)] for k, p in ((k, w2c(sc, sc.camera, v)) for k, v in P.items())}
json.dump(out, open(TCD + "/labels.json", "w"))
