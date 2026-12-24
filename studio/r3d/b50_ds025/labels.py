"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json (+ model state per frame). No rendering."""
import os, sys, json, math, cmath
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}; st = {}
for f in range(NF):
    t = f / FPS; r = update(t); bpy.context.view_layer.update(); O = r["O"]; ph = r["ph"]; mf = r["mf"]
    rot = lambda x, y, z: V((O.x + x * math.cos(ph) - y * math.sin(ph), O.y + x * math.sin(ph) + y * math.cos(ph), z))
    pol = lambda a, rr, z: rot(rr * math.cos(a), rr * math.sin(a), z)
    am = cmath.phase(mf) if abs(mf) > 1e-9 else math.pi
    n = r["n"]; Lf = 190 * arrows(t) * min(1.0, (n / 600.0) ** 2)
    P = {"towel": rot(200, 0, 190), "hub": rot(0, 0, ZT_ + 46), "axis": V((0, 0, 860)), "ringtop": pol(math.pi / 2, 245, ZB + W.HC + 3),
         "far": pol(math.pi, 258, ZB + W.HC), "near": pol(0.0, 260, ZB + W.HC), "cut": V((262 * math.cos(CUT[1]), 262 * math.sin(CUT[1]), ZB + 40)),
         "cutwater": V((245 * math.cos(CUT[1]), 245 * math.sin(CUT[1]), ZB + 6)), "arT1": rot(30 + Lf, 0, 262),
         "arT2": rot(30 + 215 * arrows2(t), 0, ZB + 70), "arW2": rot((30 + 215 * arrows2(t) * abs(mf) / (W.M_U * W.R_U)) * math.cos(am), (30 + 215 * arrows2(t) * abs(mf) / (W.M_U * W.R_U)) * math.sin(am), ZB + 70),
         "spring": V((300 * math.cos(math.radians(225)) + O.x, 300 * math.sin(math.radians(225)) + O.y, -62)), "tub": V((O.x - 200, O.y - 200, 420))}
    out[f] = {k: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 2)] for k, p in ((k, w2c(sc, sc.camera, v)) for k, v in P.items())}
    st[f] = [round(n, 2), round(abs(r["Z"]), 3)]
json.dump(out, open(TCD + "/labels.json", "w")); json.dump(st, open(TCD + "/state.json", "w")); print("labels ok", len(out))
