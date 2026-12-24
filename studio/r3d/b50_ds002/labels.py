"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}
ex1, exL, exR = (bpy.data.objects[n] for n in ("ex1", "exL", "exR"))
for f in range(NF):
    t = f / FPS; update(t); bpy.context.view_layer.update(); y = ys(t); sc.camera.matrix_world = Matrix.LocRotScale(sc.camera.location, sc.camera.rotation_quaternion, None)
    # tooth just above the throat on the left row (the one being fanned / engaging)
    sL = min((s for sd, k, s in Z.teeth(y) if sd < 0 and s > y - Y0), default=y)
    (x, yy), u, v, th = Z.frame(sL, y, -1); tipL = V((x + 4.6 * u[0], yy + 4.6 * u[1], 0.0))
    P = {"throat": V((0, y, PZ1)), "wedge": V((0, y + 4.5, PZ1)), "tipL": tipL, "chan": V((-6.5, y + 6, PZ1)),
         "exbump": ex1.matrix_world @ V((Z.UB, Z.VB + Z.RBUMP, 0)), "exhol": ex1.matrix_world @ V((Z.UH, Z.VH + Z.RHOL, 0)),
         "pairbump": exL.matrix_world @ V((Z.UB, Z.VB, 0)), "closed": V((0, max(8.0, y - 30), ZT)), "tape": V((-11, max(8.0, y - 22), 0.3))}
    out[f] = {k: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 2)] for k, p in ((k, w2c(sc, sc.camera, v)) for k, v in P.items())}
json.dump(out, open(TCD + "/labels.json", "w")); print("labels ok", len(out))
