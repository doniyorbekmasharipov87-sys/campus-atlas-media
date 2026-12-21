"""Speed + quality bench on real scenes. usage: python3 scene_bench.py res|tir OUTDIR (needs bpy==5.3.1). Used 21 Dec 2026, REFERENCES.md run 5.
res = RESONANCE (27.12) 20 frames over the whole film, native 1920x1080, its own settings. tir = glass rod scene 540x960, light tree on/off/64 spp reference."""
import sys, os, time, statistics as st
which, out = sys.argv[1], os.path.abspath(sys.argv[2]); R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out, exist_ok=True)
import bpy
def run(sc, upd, frames, tag, fps):
    T = []
    for f in frames:
        upd(f / fps); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = f"{out}/{tag}_{f:04d}.png"
        t = time.time(); bpy.ops.render.render(write_still=True); T.append(time.time() - t); print(tag, f, round(T[-1], 2), flush=True)
    print("SUMMARY", tag, "n", len(T), "mean", round(st.mean(T), 2), "median", round(st.median(T), 2), "min", round(min(T), 2), "max", round(max(T), 2), flush=True)
if which == "res":
    S0 = R + "/videos/long/2026-12-27/scenes"; sys.path.insert(0, S0); os.chdir(S0)
    import resonance as r
    sc, cam, S = r.build(6); upd = r.make_update(sc, cam, S)
    print("size", sc.render.resolution_x, sc.render.resolution_y, "light_tree", sc.cycles.use_light_tree, "NF", r.NF, flush=True)
    run(sc, upd, [int((i + .5) * r.NF / 20) for i in range(20)], "res", r.FPS)
else:
    S0 = R + "/studio/r3d/tir"; sys.path.insert(0, S0); os.chdir(S0)
    import scene as s
    s.SPP = 6; s.RES = (540, 960); sc, upd = s.build()
    fr = [120, 400, 700, 950, 1200, 1500, 1750, 1950]
    for tag, lt, n in (("lton", True, 6), ("ltoff", False, 6), ("ref", True, 64)):
        sc.cycles.use_light_tree = lt; sc.cycles.samples = n; run(sc, upd, fr if n == 6 else fr[::2], tag, s.FPS)
