"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1)
F0, F1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, NF - 1)     # optional range: merge into the existing file
out = {int(k): v for k, v in json.load(open(TCD + '/labels.json')).items()} if len(sys.argv) > 2 else {}
for f in range(F0, F1 + 1):
    t = f / FPS; update(t); bpy.context.view_layer.update(); ef, er, k = edges(t); hx = halves_x(t)
    thf = front_edge_theta(ef); thr = rear_edge_theta(er)
    P = {"lcd": V((16.0 + hx, -41.5, 8.0)), "lens": V((0, 60.0 + lens_y(t), 32.0)), "shutter": V((30.0, SH_Y + 1.0, 26.0)),
         "sensor": V((22.0, SEN_Y + sensor_y(t) - 4.0, 27.0)), "front": V((6.0, SH_Y + 5.2, ef)), "rear": V((6.0, SH_Y + 11.0, er)),
         "slit": V((14.0, SH_Y, (ef + er) / 2)), "lever": V((XP + 14.0 * math.cos(thf), SH_Y + 0.5, ZF + 14.0 * math.sin(thf))),
         "lever_r": V((XP + 14.0 * math.cos(thr), SH_Y + 6.5, ZR - 14.0 * math.sin(thr))), "fan": V((0, FAN_Y - 12.0, 0)),
         "rowtop": V((18.0, SEN_Y, 11.5)), "rowbot": V((18.0, SEN_Y, -11.5)), "apL": V((-18.0, SH_Y, 0.0))}
    out[f] = {k_: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 2)] for k_, p in ((k_, w2c(sc, sc.camera, v)) for k_, v in P.items())}
json.dump(out, open(TCD + "/labels.json", "w")); print("labels ok", len(out))
