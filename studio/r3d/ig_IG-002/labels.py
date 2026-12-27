"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
TCD = os.environ.get("TC", "/home/claude/ic2")
sc, update, D = build((540, 960), 1)
S, CEN = D["S"], D["CEN"]
out = {}
for f in range(NF):
    t = f / FPS; update(t); bpy.context.view_layer.update(); a = {}
    if shot(t) <= 1:
        k, th = fold_state(t); P = fold(S[k], k, th) if th > 0 else S[k]
        c = P.mean(0); a["stack"] = V((float(c[0]), float(c[1]), float(P[:, 2].max())))
        a["side"] = V((float(P[:, 0].min()), float(c[1]), float(P[:, 2].max()) * 0.5))
    else:
        h = height(nfold(t)); a["top"] = V((0, -LY / 2, h)); a["mug"] = V((0.20, -0.02, 0.097)); a["man"] = V((-0.75, 0.25, 1.76))
        a["house"] = V((3.0, 4.0, 12.9)); a["tower"] = V((-18.0, 22.0, 105.6)); a["mid"] = V((0, -LY / 2, h * 0.5))
    out[f] = {k_: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 3)] for k_, p in ((k_, w2c(sc, sc.camera, v)) for k_, v in a.items())}
json.dump(out, open(TCD + "/labels.json", "w")); print("labels ok", len(out))
