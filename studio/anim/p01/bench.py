"""CPU benchmark scene (owner plan 25.12 CAE-REPLAN-BUDGET-5EUR step 1): native 1080x1920, 60 fps, Cycles + OIDN.
Workshop set + two characters with simple procedural motion (hop with squash, waddle walk, blinks, key turning).
python3 bench.py F0 F1 OUT [spp] [WxH]   |   python3 bench.py still t1,t2 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); R3D = os.path.join(HERE, "..", "..", "r3d")
sys.path[:0] = [HERE, os.path.join(HERE, "..", "lib"), R3D, os.path.join(R3D, "bearing")]
import bpy
from mathutils import Vector as V, Matrix
import realkit as rk
from bn_chars import make_bolt, make_nib, set_tail, set_lid, look
from bn_set import build_set
FPS = 60; G = 2000.0
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True; sc.cycles.denoising_quality = "HIGH"
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    W = build_set(sc); B = make_bolt(); N = make_nib()
    rul = W["ruler"]; px, pz = W["pivot"]; rul.location = (px, 0, pz); rul.rotation_euler = (0, math.asin(pz / 150.0), 0)
    cam = rk.camera(sc, (120, -420, 120), (120, 0, 40), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.clip_start = 1; cam.data.clip_end = 20000
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6; cam.rotation_mode = "QUATERNION"
    def blink(t, period=3.1, off=0.0):
        u = ((t + off) % period) / 0.16; return math.sin(math.pi * u) if u < 1 else 0.0
    def update(t):
        # Nib hops in place at x = 60: ballistic h = 45 mm, crouch before, squash after
        T = 1.0; ph = t % T; th = 0.25; tf = 2 * math.sqrt(2 * 45 / G)
        z = 0.0; sq = 1.0
        if ph < th: sq = 1 - 0.18 * math.sin(math.pi * ph / th)
        elif ph < th + tf: tt = ph - th; v0 = math.sqrt(2 * G * 45); z = v0 * tt - 0.5 * G * tt * tt; sq = 1.08
        else: sq = 1 - 0.15 * math.exp(-(ph - th - tf) * 18) * abs(math.cos((ph - th - tf) * 30))
        N["root"].location = (110, -10, z); N["root"].rotation_euler.z = math.radians(-20)
        N["body"].scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        for k in ("L", "R"): set_lid(N["eyes"][k][1], blink(t, 2.3)); N["ears"][k].rotation_euler.x = 0.25 * math.sin(t * 9)
        set_tail(N, t); N["arms"]["L"].rotation_euler.x = N["arms"]["R"].rotation_euler.x = -0.6 if ph > th and ph < th + tf else 0.0
        # Bolt waddles left: v = 40 mm/s, step period 0.5 s, feet planted when down
        x0 = 215 - 40 * t; per = 0.5; Bt = B["root"]; Bt.location = (x0, -5, 0); Bt.rotation_euler.z = math.radians(-70)
        for i, k in enumerate(("L", "R")):
            p = ((t / per) + 0.5 * i) % 1.0; lift = math.sin(math.pi * p / 0.5) if p < 0.5 else 0.0
            B["feet"][k].location.z = 4.0 * lift; B["feet"][k].location.y = (-10 * (p / 0.5) + 5) if p < 0.5 else (5 - 10 * (p - 0.5) / 0.5) * -1 + 0
        B["torso"].rotation_euler.y = 0.10 * math.sin(2 * math.pi * t / per); B["torso"].location.z = 17 + 1.2 * abs(math.sin(2 * math.pi * t / per))
        B["key"].rotation_euler.y = -2.2 * t
        for k in ("L", "R"): set_lid(B["eyes"][k][1], blink(t, 3.7, 1.0)); B["arms"][k].rotation_euler.x = 0.35 * math.sin(2 * math.pi * t / per + (0 if k == "L" else math.pi))
        bpy.context.view_layer.update(); look(N["eyes"], (130, -400, 60)); look(B["eyes"], (110, -10, 30))
        loc = V((150 - 10 * t, -380, 105)); tgt = V((155 - 10 * t, 0, 40)); cam.location = loc
        d = tgt - loc; zc = -d.normalized(); xc = V((0, 0, 1)).cross(zc).normalized(); yc = zc.cross(xc)
        cam.rotation_quaternion = Matrix((xc, yc, zc)).transposed().to_quaternion(); cam.data.dof.focus_distance = (V((150, -8, 35)) - loc).length
    return sc, update
if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 8; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
