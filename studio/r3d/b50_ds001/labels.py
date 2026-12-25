"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1)
import scene as S
out = {}
for f in range(NF):
    t = f / FPS; update(t); bpy.context.view_layer.update(); D = pulled(t); X = beads(D); path, cum, lam = flight_path(D)
    j = int(np.searchsorted(cum, 0.03))
    P_ = {"apex": V((B, 0, H + H2)), "P0": V((0, 0, H)), "rim": V((0.03, 0, RIM_Z)), "h1top": V((W + 0.10, 0, H)), "h1bot": V((W + 0.10, 0, 0.0)),
          "h2top": V((B + 0.035, 0, H + H2)), "h2bot": V((B + 0.035, 0, H)), "hl": V(tuple(X[HL + 1])), "takeoff": V(tuple(path[0])), "tarrow": V(tuple(path[j])),
          "floor": V((W, -0.02, 0.03)), "fall": V((B + A * math.acosh((H + C - 0.55) / A), 0, 0.55)), "cup": V((-0.03, -0.05, RIM_Z - 0.05))}
    u = max(0.0, t - 15.0); a_ = 0.003; th_f = min(1.1, 0.5 * (3 * a_ / LB) * u * u); cf = M4 + V((0.0, 0, 0.068 + 0.5 * a_ * u * u))
    P_["freefar"] = cf - V((math.cos(th_f), 0, math.sin(th_f))) * (LB / 2); P_["pilefar"] = M4 + V((-LB / 2, -0.011, 0.004 + 0.0070))
    out[f] = {k_: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 3)] for k_, p in ((k_, w2c(sc, sc.camera, v)) for k_, v in P_.items())}
json.dump(out, open(TCD + "/labels.json", "w")); print("labels ok", len(out))
