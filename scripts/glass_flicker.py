"""Flicker test in a glass scene (TIR rod, 540x960, 6 spp + OIDN), consecutive frames, light tree on/off. usage: python3 glass_flicker.py OUTDIR F0 N (needs bpy==5.3.1). REFERENCES.md run 6."""
import sys, os, time, statistics as st
import numpy as np
out, f0, n = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True)
S0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/studio/r3d/tir"; sys.path.insert(0, S0); os.chdir(S0)
import bpy, scene as s
from PIL import Image
s.SPP = 6; s.RES = (540, 960); sc, upd = s.build(); sc.render.image_settings.file_format = "PNG"; res = {}
for tag, lt in (("lton", True), ("ltoff", False)):
    sc.cycles.use_light_tree = lt; T = []; F = []
    for f in range(f0, f0 + n):
        upd(f / s.FPS); p = f"{out}/{tag}_{f:04d}.png"; sc.render.filepath = p
        t = time.time(); bpy.ops.render.render(write_still=True); T.append(time.time() - t)
        F.append(np.asarray(Image.open(p).convert("L"), float))
    F = np.stack(F); d = np.abs(F[:-2] - 2 * F[1:-1] + F[2:]) / 2
    lit = F[1:-1] > 20  # lit pixels only
    print(tag, "n", n, "mean s", round(st.mean(T), 2), "min", round(min(T), 2), "max", round(max(T), 2), "flicker all", round(d.mean(), 3), "lit", round(d[lit].mean(), 3), "p99", round(float(np.percentile(d, 99)), 2), flush=True)
