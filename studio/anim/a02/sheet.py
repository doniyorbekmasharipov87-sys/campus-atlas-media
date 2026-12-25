"""A02 model sheets (Tiny Campus): BOBO + PIP turnaround (front, 3/4, side, back) + 8 expressions each, 1080x1080 Cycles stills.
python3 sheet.py CHAR SHOTS OUTDIR [spp]   CHAR = bobo|pip ; SHOTS = comma list of  turn:<yaw_deg>  or  expr:<name>[@yaw]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); R3D = os.path.join(HERE, "..", "..", "r3d")
sys.path[:0] = [os.path.join(HERE, "..", "lib"), R3D, os.path.join(R3D, "bearing")]
import bpy
import realkit as rk
from kit3d import mesh, PI
from bn_chars import make_bobo, make_pip, bobo_expr, pip_expr, mat, hexcol


def stage(sc, H):
    """seamless paper cyclorama (cream #E9E2D2), soft window key from the left, fill, rim; H = character height (mm)."""
    PAPER = mat("paper", "#E6DFD0", 0.0, 0.8)
    prof = [(-3000, 0)] + [(400 + 500 * math.sin(a * PI / 2 / 16), 500 - 500 * math.cos(a * PI / 2 / 16)) for a in range(17)] + [(900, 3000)]
    vs, fs = [], []
    for x in (-3000, 3000):
        for (y, z) in prof: vs.append((x, y, z))
    n = len(prof)
    for i in range(n - 1): fs.append((i, i + 1, n + i + 1, n + i))
    mesh("cyc", vs, fs, PAPER, split=80)
    k = H / 95.0
    KEY = rk.area_light(sc, (-600 * k, -520 * k, 640 * k), 1.6e7 * k * k, 700 * k, (0, 0, H * 0.5)); KEY.data.color = (1.0, 0.96, 0.90)
    FIL = rk.area_light(sc, (620 * k, -560 * k, 260 * k), 4.5e6 * k * k, 800 * k, (0, 0, H * 0.5)); FIL.data.color = (0.92, 0.95, 1.0)
    RIM = rk.area_light(sc, (260 * k, 520 * k, 520 * k), 5.5e6 * k * k, 500 * k, (0, 0, H * 0.6)); RIM.data.color = (1.0, 0.98, 0.95)
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E2E6E4"), 1); bg.inputs[1].default_value = 0.5


def main():
    char, shots, out = sys.argv[1], sys.argv[2].split(","), sys.argv[3]; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 48
    res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1080").split("x")))
    os.makedirs(out, exist_ok=True)
    sc = rk.scene(res=res, samples=spp, fps=60); sc.cycles.use_light_tree = True; sc.cycles.denoising_quality = "HIGH"
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.adaptive_threshold = 0.02
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    if char == "bobo": C = make_bobo(); H = 95.0; expr = bobo_expr; tgt = (0, 0, 52.0); dist = 360.0
    else: C = make_pip(); H = 58.0; expr = pip_expr; tgt = (0, 0, 31.0); dist = 225.0
    stage(sc, H)
    cam = rk.camera(sc, (0, -dist, tgt[2] + dist * 0.12), tgt, lens=85); cam.data.sensor_width = 36; cam.data.clip_start = 1; cam.data.clip_end = 20000
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 8.0; cam.data.dof.focus_distance = dist
    for sh in shots:
        kind, arg = sh.split(":"); yaw = 0.0
        if kind == "turn": name = "neutral"; yaw = float(arg)
        else:
            name, _, y = arg.partition("@"); yaw = float(y) if y else 20.0
        expr(C, name); C["root"].rotation_euler.z = math.radians(yaw); bpy.context.view_layer.update()
        t0 = time.time(); sc.render.filepath = f"{out}/{char}_{kind}_{name if kind == 'expr' else int(yaw)}.jpg"
        bpy.ops.render.render(write_still=True); print("still", sh, round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__": main()
