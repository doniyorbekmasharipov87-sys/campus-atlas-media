"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
sc, update = build((540, 960), 1); out = {}
FX = -G.XO - G.D / 2
for f in range(NF):
    t = f / FPS; update(t); bpy.context.view_layer.update(); e = pull_e(t); u = pair_u(t); sep = sep_x(t)
    j = G.NL - 9; x0 = FX + 4; z0 = G.zpath(x0, j, "A")
    P = {"springA": V((-(XH + 5 + (L0 + e) / 2), 0, G.ZC + 5)), "springB": V((XH + 5 + (L0 + e) / 2 + sep, 0, G.ZC + 3.5)), "clampA": V((-(G.XO + G.D + G.XC / 2), 0, G.ZC + 11)),
         "pageA": V((-40 - u, Y_PAIR, 0.3)), "pageB": V((40 + u, Y_PAIR, 0.6)),
         "fan": V((FX, -G.WY, G.ZC + 8)), "spine": V((-(G.XO + G.D + G.XC / 2), -G.WY, G.ZC - 11)), "alt": V((-G.XO + 12, -G.WY, G.ZC - 10)),
         "Ttip": V((x0 - 11 / math.hypot(1, G.slope(x0, j, "A")), -G.WY - 1.5, z0 + G.TS / 2 + 0.2 - 11 * G.slope(x0, j, "A") / math.hypot(1, G.slope(x0, j, "A")))), "Nbase": V((x0, -G.WY - 1.5, z0 - 1)),
         "middle": V((-G.XO + 18, -G.WY, G.ZC)), "outer": V((-G.XO + 18, -G.WY, G.ZC + 17.5)), "bookB": V((G.XO + sep, 0, G.ZC + 20))}
    out[f] = {k: [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 2)] for k, p in ((k, w2c(sc, sc.camera, v)) for k, v in P.items())}
json.dump(out, open(TCD + "/labels.json", "w")); print("labels ok", len(out))
