"""Denoiser quality test: OIDN HIGH vs BALANCED on two Short scenes, 540x960, 6 spp, light tree off. Speed + flicker on consecutive frames, PSNR/SSIM vs 64 spp on 2 frames.
usage: python3 denoise_bench.py tir|diff OUTDIR F0 N (needs bpy==5.3.1, scikit-image). REFERENCES.md run 7."""
import sys, os, time, statistics as st
import numpy as np
which, out, f0, n = sys.argv[1], os.path.abspath(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
S0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/studio/r3d/" + {"tir": "tir", "diff": "differential"}[which]; sys.path.insert(0, S0); os.chdir(S0)
import bpy, scene as s
from PIL import Image
from skimage.metrics import structural_similarity as ssim
if which == "tir": s.SPP = 6; s.RES = (540, 960); sc, upd = s.build()
else: sc, upd = s.build((540, 960), 6)
sc.render.image_settings.file_format = "PNG"; sc.cycles.use_light_tree = False
def shot(f, tag):
    upd(f / s.FPS); p = f"{out}/{which}_{tag}_{f:04d}.png"; sc.render.filepath = p
    t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t, np.asarray(Image.open(p).convert("RGB"), float)
shot(f0, "warm")
refs = [f0, f0 + n - 1]; R = {}
sc.cycles.samples = 64; sc.cycles.denoising_quality = "HIGH"
for f in refs: t, R[f] = shot(f, "ref"); print("ref", f, round(t, 1), flush=True)
sc.cycles.samples = 6
for q in ("HIGH", "BALANCED"):
    sc.cycles.denoising_quality = q; T = []; F = []; Q = []
    for f in range(f0, f0 + n):
        t, a = shot(f, q); T.append(t); F.append(a.mean(2))
        if f in R: Q.append((10 * np.log10(255**2 / ((a - R[f])**2).mean()), ssim(a, R[f], channel_axis=2, data_range=255)))
    F = np.stack(F); d = np.abs(F[:-2] - 2 * F[1:-1] + F[2:]) / 2; lit = F[1:-1] > 20
    print(which, q, "n", n, "mean s", round(st.mean(T), 2), "min", round(min(T), 2), "max", round(max(T), 2), "flicker all", round(d.mean(), 3), "lit", round(d[lit].mean(), 3), "PSNR", [round(float(x), 2) for x, _ in Q], "SSIM", [round(float(y), 4) for _, y in Q], flush=True)
