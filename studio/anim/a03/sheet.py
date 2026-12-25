"""A03 model sheet (Frosty Box): FLI turnaround (front, 3/4, side, back) + 8 expressions, 1080x1080 Cycles stills.
python3 sheet.py SHOTS OUTDIR [spp] [WxH]     SHOTS = comma list of  turn:<yaw_deg>  or  expr:<name>[@yaw]
Stage: seamless frosty-blue paper cyc (Frosty Box window palette #CFE0EA, lighter so cranberry wool reads clearly),
soft cool window key from the left, warm radiator-coloured fill from the right, rim from behind."""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); R3D = os.path.join(HERE, "..", "..", "r3d")
sys.path[:0] = [os.path.join(HERE, "..", "lib"), R3D, os.path.join(R3D, "bearing")]
import bpy
import realkit as rk
from kit3d import mesh, PI
from bn_chars import mat, hexcol
from fb_chars import make_fli, fli_expr


def stage(sc, H):
    PAPER = mat("paper", "#D5E2E8", 0.0, 0.8)
    prof = [(-3000, 0)] + [(400 + 500 * math.sin(a * PI / 2 / 16), 500 - 500 * math.cos(a * PI / 2 / 16)) for a in range(17)] + [(900, 3000)]
    vs, fs = [], []
    for x in (-3000, 3000):
        for (y, z) in prof: vs.append((x, y, z))
    n = len(prof)
    for i in range(n - 1): fs.append((i, i + 1, n + i + 1, n + i))
    mesh("cyc", vs, fs, PAPER, split=80)
    k = H / 95.0
    KEY = rk.area_light(sc, (-600 * k, -520 * k, 640 * k), 1.5e7 * k * k, 700 * k, (0, 0, H * 0.5)); KEY.data.color = (0.95, 0.97, 1.0)
    FIL = rk.area_light(sc, (620 * k, -560 * k, 240 * k), 4.8e6 * k * k, 800 * k, (0, 0, H * 0.5)); FIL.data.color = (1.0, 0.93, 0.84)
    RIM = rk.area_light(sc, (260 * k, 520 * k, 520 * k), 6.0e6 * k * k, 500 * k, (0, 0, H * 0.6)); RIM.data.color = (0.96, 0.98, 1.0)
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#DDE7EC"), 1); bg.inputs[1].default_value = 0.5


def main():
    shots, out = sys.argv[1].split(","), sys.argv[2]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 48
    res = tuple(map(int, (sys.argv[4] if len(sys.argv) > 4 else "1080x1080").split("x")))
    os.makedirs(out, exist_ok=True)
    sc = rk.scene(res=res, samples=spp, fps=60); sc.cycles.use_light_tree = True; sc.cycles.denoising_quality = "HIGH"
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.adaptive_threshold = 0.02
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.4
    F = make_fli(); H = 70.0; tgt = (-6.0, -14.0, 36.0); dist = 300.0
    stage(sc, H)
    cam = rk.camera(sc, (tgt[0], tgt[1] - dist, tgt[2] + dist * 0.12), tgt, lens=85); cam.data.sensor_width = 36
    cam.data.clip_start = 1; cam.data.clip_end = 20000
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 8.0; cam.data.dof.focus_distance = dist
    for sh in shots:
        kind, arg = sh.split(":")
        if kind == "turn": name = "neutral"; yaw = float(arg)
        else:
            name, _, y = arg.partition("@"); yaw = float(y) if y else 20.0
        F["root"].rotation_euler.z = math.radians(yaw); fli_expr(F, name); bpy.context.view_layer.update()
        t0 = time.time(); sc.render.filepath = f"{out}/fli_{kind}_{name if kind == 'expr' else int(yaw)}.jpg"
        bpy.ops.render.render(write_still=True); print("still", sh, round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__": main()
