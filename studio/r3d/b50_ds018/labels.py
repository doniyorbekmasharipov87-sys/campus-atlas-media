"""Pixel tracks (1080x1920) of label anchors, projected through the render camera -> $TC/labels.json. No rendering."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
TCD = os.environ.get("TC", "/home/claude/fh")
sc, update = build((540, 960), 1); out = {}; O = {o.name: o for o in sc.objects}
def P2(r, a_deg, y=Y_RF): a = math.radians(a_deg); return V((r * math.cos(a), y, r * math.sin(a)))
for f in range(NF):
    t = f / FPS; update(t); cam = sc.camera; cam.matrix_world = Matrix.LocRotScale(cam.location, cam.rotation_quaternion, None)
    pf, psi, en, wh = state(t); rf = pf + OFF_C; at = G.PAWL_AT[0]; al = alpha_of(psi)
    pw = O["ped"].matrix_world @ V((0, -140, 0))                    # drive-side pedal body (first 'ped' empty = drive side)
    sb, se = G.spring_base(at), G.spring_ends(al, at); sm_ = ((sb[0] + se[0]) / 2, (sb[1] + se[1]) / 2); r_s, a_s = math.hypot(*sm_), math.degrees(math.atan2(sm_[1], sm_[0]))
    fy = O["FHO"].location.y
    P = {"pedal": pw, "cassette": V((0, -50 + O["DSO"].location.y, 34)), "hub": V((0, -22, 0)),
         "ring": P2(17.6, 40), "ringx": P2(17.6, 62), "fhbody": P2(10.8, 215), "fhout": V((0, -66 + 0 * fy, -14.6)) + V((0, fy + 46, 0)) * 0,
         "pawl": P2(G.RP + 0.8, at - 7 - rf), "spring": P2(r_s, a_s - rf), "tip": P2(15.4, at - G.DELTA - rf), "slope": P2(15.3, at - G.DELTA + 5.5 - rf),
         "c": V((0, Y_RF, 0)), "cr": V((19.0, Y_RF, 0)), "crz": V((0, Y_RF, 19.0))}
    for k in (1, 2): P[f"pawl{k}"] = P2(G.RP + 0.8, G.PAWL_AT[k] - 7 - rf)
    out[f] = {k: [round(c.x * 1080, 1), round((1 - c.y) * 1920, 1)] for k, c in ((k, w2c(sc, cam, p)) for k, p in P.items())}
    out[f]["tipang"] = (at - G.DELTA - rf)
json.dump(out, open(TCD + "/labels.json", "w")); print("labels", len(out))
