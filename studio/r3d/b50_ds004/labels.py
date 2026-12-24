"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}
def rp(h, q, a): return (h, -q * math.sin(a), q * math.cos(a))
om = rp(133.4, OUT_MIC[1], OUT_MIC[2]); im = rp(98.6, IN_MIC[1], IN_MIC[2])
for f in range(NF):
    t = f / FPS; update(t); bpy.context.view_layer.update(); dz = drop(t)
    P = {"outmic": V((om[0], om[1], EZ + om[2] + dz)), "inmic": V((im[0], im[1], EZ + im[2] + dz)), "cone": V((108.0 + cone_x(t), 0, EZ + 12 + dz)),
         "coil": V((113.0 + cone_x(t), 0, EZ - 7 + dz)), "magnet": V((117.0, 0, EZ - 13 + dz)), "chip": V((115.4, 20.8, EZ + 28.5 + dz)),
         "ear": V((75.0, 0, EZ + dz)), "air": V((84.0, 0, EZ + 9 + dz)), "cup": V((133.0, -20, EZ + 30 + dz)), "outair": V((230.0, -40, EZ + 40)),
         "zc": V((75.0, 0, EZ)), "zt": V((75.0, 0, EZ + 86.0)), "zt2": V((75.0, 0, EZ + 8.6)), "l0": V((75.0, -100, EZ - 110)), "l1": V((75.0 + 1715.0, -100, EZ - 110))}
    out[f] = {k: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 2)] for k, p in ((k, w2c(sc, sc.camera, v)) for k, v in P.items())}
json.dump(out, open(TCD + "/labels.json", "w")); print("labels ok", len(out))
