"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
TCD = os.environ.get("TC", "/home/claude/ic")
sc, update, PP, tip = build((540, 960), 1)
out = {}
for f in range(NF):
    t = f / FPS; update(t); bpy.context.view_layer.update(); tm = tmodel(t); a = {}
    for n, key in (("aluminium", "al"), ("acrylic", "pl")):
        cx = CX[n]; fr_ = frac(n, tm) if tm is not None else 1.0; s = SIDE0 * max(fr_, 1e-6) ** (1 / 3)
        a[key + "_ice"] = V((cx, 0, TOP + s + 0.004)); a[key + "_front"] = V((cx, -R - 0.006, MAT_T * 0.5)); a[key + "_cut"] = V((cx - 0.030, 0, MAT_T + TH * 0.5))
        a[key + "_spot"] = V((cx, 0, TOP - 0.003)); a[key + "_rim"] = V((cx + 0.045, 0, TOP))
    a["probe"] = tip.matrix_world @ V((0.012, -0.006, 0.075 + 0.034))
    out[f] = {k_: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 3)] for k_, p in ((k_, w2c(sc, sc.camera, v)) for k_, v in a.items())}
json.dump(out, open(TCD + "/labels.json", "w")); print("labels ok", len(out))
