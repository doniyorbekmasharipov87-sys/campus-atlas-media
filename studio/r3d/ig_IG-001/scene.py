"""COLD PLATE, FAST MELT? — Campus Atlas Instagram Reel IG-001. Real 3D, Blender Cycles 5.3.1. World unit = 1 m, z up, worktop z = 0.
Two discs (Ø100 mm × 15 mm) on grey felt mats: aluminium (left) and plastic/acrylic (right), both at 20 °C. A 25 mm ice cube lands on each.
Ice size, melt-water puddle and the cutaway temperature colours are driven by the heat-conduction model in calc.py (melt.json).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
import numpy as np
from kit3d import *
from motion import *
from mathutils import Vector as V, Matrix
def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
R, TH, MAT_T, SIDE0 = 0.050, 0.015, 0.004, 0.025
TOP = MAT_T + TH                                   # plate top height
CX = {"aluminium": -0.064, "acrylic": 0.064}
YAW = {"aluminium": math.radians(14), "acrylic": math.radians(-9)}
WATER_H = 0.0028                                   # puddle thickness (water on a flat plate, model)


def mat(n, h, metal, r, bump=0.0, bscale=300.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0003; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def ice_mat():
    m = rk.material("ice", (0.93, 0.97, 1.0), 0.0, 0.08, trans=1.0, ior=1.31); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 260; nz.inputs["Detail"].default_value = 6
    q = nt.nodes.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = 0.04; q.inputs["To Max"].default_value = 0.22
    nt.links.new(nz.outputs["Fac"], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.0002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def temp_mat():
    """cut-face colour = model temperature (vertex attribute 'temp', °C): 0 deep blue -> 10 mid blue -> 20 pale grey"""
    m = bpy.data.materials.new("temp"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "temp"; at.attribute_type = "GEOMETRY"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 20.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*hexcol("#132C70"), 1); e[1].position = 1.0; e[1].color = (*hexcol("#ECEAE4"), 1)
    for p, h in ((0.30, "#1F57A8"), (0.62, "#5FA8D0"), (0.85, "#B8DCE8")): el = e.new(p); el.color = (*hexcol(h), 1)
    nt.links.new(at.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0])
    nt.links.new(cr.outputs[0], b.inputs["Base Color"]); nt.links.new(cr.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.35; b.inputs["Roughness"].default_value = 0.6
    return m


def turned(name, col, rough):
    """machined aluminium: concentric turning marks round the disc's own z axis (roughness and a faint bump)"""
    m = rk.material(name, col, 1.0, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    tc, mp, ln, n1, q, bp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeVectorMath"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeBump")
    mp.inputs["Scale"].default_value = (1, 1, 0); ln.operation = "LENGTH"; n1.noise_dimensions = "1D"; n1.inputs["Scale"].default_value = 900; n1.inputs["Detail"].default_value = 3
    q.inputs["To Min"].default_value = rough - 0.08; q.inputs["To Max"].default_value = rough + 0.12
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ln.inputs[0]); nt.links.new(ln.outputs["Value"], n1.inputs["W"]); nt.links.new(n1.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Roughness"])
    bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.0001; nt.links.new(n1.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 6
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E4E2DD"), 1); bg.inputs[1].default_value = 0.10
    TABLE = mat("table", "#8F8C86", 0.0, 0.62, bump=0.12, bscale=90)
    BACK = mat("back", "#A9A7A2", 0.0, 0.75)
    FELT = mat("felt", "#55595F", 0.0, 0.85, bump=0.35, bscale=900)
    ALU = turned("alu", (0.62, 0.63, 0.65), 0.22)
    PLA = mat("plastic", "#3C6187", 0.0, 0.50, bump=0.02, bscale=500)
    ICE = ice_mat()
    WAT = rk.material("water", (0.95, 0.98, 1.0), 0.0, 0.03, trans=1.0, ior=1.33)
    TMP = temp_mat()
    STEEL = rk.material("probe", (0.78, 0.78, 0.80), 1.0, 0.30); BODY = mat("pbody", "#2E3238", 0.0, 0.55); SCR = mat("screen", "#B9C6BE", 0.0, 0.45)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); tb = bpy.context.active_object; tb.scale = (6, 6, 1); tb.data.materials.append(TABLE)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.75, 0.6), rotation=(math.pi / 2, 0, 0)); bk = bpy.context.active_object; bk.scale = (6, 2, 1); bk.data.materials.append(BACK)
    FLAG = mat("flag", "#2E3034", 0.0, 0.9)                     # dark studio flags: give the metal something to reflect (hidden from camera)
    for loc, rot, scl in (((0, -0.9, 0.55), (math.radians(60), 0, 0), (1.6, 0.6, 1)), ((-0.9, 0.2, 0.5), (0, math.radians(-60), 0), (0.6, 1.2, 1))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); fo = bpy.context.active_object; fo.scale = scl; fo.data.materials.append(FLAG); fo.visible_camera = False
    # cutter for the cutaway (removes y < 0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.25, 0.10)); cutter = bpy.context.active_object; cutter.scale = (0.6, 0.5, 0.3); cutter.hide_render = True; cutter.display_type = "WIRE"
    def cutmod(o):
        bm_ = o.modifiers.new("cut", "BOOLEAN"); bm_.operation = "DIFFERENCE"; bm_.object = cutter; bm_.solver = "EXACT"; bm_.show_render = False; return bm_
    P = {}
    for n in ("aluminium", "acrylic"):
        cx = CX[n]; d = {}
        d["mat"] = cyl(R + 0.006, MAT_T, (cx, 0, MAT_T / 2), FELT, v=128, rot=(0, 0, 0), bev=0.0012)
        d["disc"] = cyl(R, TH, (cx, 0, MAT_T + TH / 2), ALU if n == "aluminium" else PLA, v=160, rot=(0, 0, 0), bev=0.0008)
        bpy.ops.mesh.primitive_cube_add(size=1); ic = bpy.context.active_object; ic.data.materials.append(ICE); bevel(ic, 0.11, 4); bpy.ops.object.shade_smooth()
        ic.modifiers["b"].limit_method = "NONE"; d["ice"] = ic
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=24, radius=1, location=(cx, 0, TOP)); pu = bpy.context.active_object; bpy.ops.object.shade_smooth(); pu.data.materials.append(WAT); d["pud"] = pu
        for o in (d["mat"], d["disc"], ic, pu): d.setdefault("cuts", []).append(cutmod(o))
        # cut face: grid at y = -0.0001, x across the diameter, z through the plate thickness; attribute 'temp'
        nxv, nzv = 101, 16; xs = np.linspace(-R, R, nxv); zs = np.linspace(MAT_T, TOP, nzv)
        vs = [(cx + x, -0.00012, z) for z in zs for x in xs]; fs = [(j * nxv + i, j * nxv + i + 1, (j + 1) * nxv + i + 1, (j + 1) * nxv + i) for j in range(nzv - 1) for i in range(nxv - 1)]
        me = bpy.data.meshes.new("cf_" + n); me.from_pydata(vs, [], fs); me.attributes.new("temp", "FLOAT", "POINT"); me.materials.append(TMP)
        cf = link(bpy.data.objects.new("cf_" + n, me)); d["cf"] = cf; d["xs"], d["zs"] = xs, zs
        P[n] = d
    # thermometer (S1 only): steel probe + dark body + screen; group parented to an empty at the tip
    tip = empty("tip"); rod = cyl(0.0012, 0.075, (0, 0, 0.0375), STEEL, v=24, rot=(0, 0, 0)); rod.parent = tip
    bd = box((0.022, 0.011, 0.052), (0, 0, 0.075 + 0.026), BODY, bev=0.004, parent=tip)
    sr = box((0.016, 0.002, 0.018), (0, -0.0058, 0.075 + 0.034), SCR, bev=0.001, parent=tip)
    tip.rotation_euler = (math.radians(-28), 0, 0)
    # lights
    def alight(loc, energy, size, tgt, col=(1, 1, 1)):
        o = rk.area_light(sc, loc, energy, size, tgt); o.data.color = col; o.data.shape = "DISK"; return o
    alight((-0.55, -0.65, 0.85), 13, 0.9, (0, 0, 0.02), (1.0, 0.985, 0.965))
    alight((0.75, -0.45, 0.45), 4.5, 1.0, (0, 0, 0.02), (0.95, 0.97, 1.0))
    alight((0.10, 0.55, 0.60), 9, 0.7, (0, 0, 0.03))
    alight((0.0, -0.05, 0.70), 2.5, 0.5, (0, 0, 0.0))
    cam = rk.camera(sc, (0, -1, 1), (0, 0, 0), 50); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.005; cam.data.dof.use_dof = True

    def orbit(az, el, dist, tgt, lens):
        az, el = math.radians(az), math.radians(el); t = V(tgt)
        return t + V((dist * math.cos(el) * math.sin(az), -dist * math.cos(el) * math.cos(az), dist * math.sin(el))), t, lens

    def camera(t):
        k = shot(t); u = (t - shot_bounds[k]) / (shot_bounds[k + 1] - shot_bounds[k])
        if k == 0: return orbit(lerp(-8, -2, u), lerp(38, 34, u), lerp(1.02, 0.90, smooth(u)), (0, 0.004, 0.018), 50) + (5.6,)
        if k == 1: return orbit(lerp(4, -3, u), 30, lerp(0.92, 0.88, u), (0, 0.0, 0.028), 50) + (5.6,)
        if k == 2: return orbit(lerp(-6, 6, u), lerp(24, 20, u), lerp(0.86, 0.80, u), (0, 0.004, 0.020), 50) + (5.6,)
        if k == 3: return orbit(lerp(-2, 2, u), lerp(22, 20, u), lerp(0.80, 0.77, u), (0, 0.0, 0.012), 44) + (8.0,)
        if k == 4: return orbit(lerp(4, 22, u), lerp(42, 36, u), lerp(0.88, 0.84, u), (0, 0.004, 0.018), 50) + (5.6,)
        return orbit(lerp(22, 34, u), lerp(36, 33, u), 0.84, (0, 0.004, 0.018), 50) + (5.6,)

    def update(t):
        k = shot(t); tm = tmodel(t); cutaway = k == 3
        for n, d in P.items():
            for c in d["cuts"]: c.show_render = cutaway; c.show_viewport = cutaway
            d["cf"].hide_render = not cutaway
            ice = tm is not None
            d["ice"].hide_render = not ice
            f = frac(n, tm) if ice else 1.0
            s = SIDE0 * max(f, 1e-6) ** (1 / 3)
            if ice and f < 0.002: d["ice"].hide_render = True
            h = drop(t) if k == 0 else 0.0
            d["ice"].scale = (s, s, s); d["ice"].location = (CX[n], 0.0, TOP + s / 2 + h + 0.0002); d["ice"].rotation_euler = (0, 0, YAW[n])
            melted = (1 - f) * SIDE0 ** 3 * 0.917                     # water volume (m³), ice 917 kg/m³ -> water 1000
            if ice and melted > 2e-8:
                area = melted / WATER_H + (s * s if f >= 0.002 else 0.0); rp = math.sqrt(area / math.pi); hp = min(WATER_H, max(0.0006, melted / (math.pi * rp * rp) * 1.6))
                d["pud"].hide_render = False; d["pud"].scale = (rp, rp * 0.97, hp); d["pud"].location = (CX[n] + 0.001, 0.0, TOP - hp * 0.35)
            else: d["pud"].hide_render = True
            if cutaway:
                F = field(n, tm); nz_, nr_ = F.shape; rc = (np.arange(nr_) + 0.5) * 0.001; zc = MAT_T + (np.arange(nz_) + 0.5) * 0.001
                ar = np.abs(d["xs"]); vals = []
                for z in d["zs"]:
                    jz = np.clip(np.interp(z, zc, np.arange(nz_)), 0, nz_ - 1); j0 = int(np.floor(jz)); j1 = min(nz_ - 1, j0 + 1); w = jz - j0
                    row = F[j0] * (1 - w) + F[j1] * w; vals.append(np.interp(ar, rc, row))
                d["cf"].data.attributes["temp"].data.foreach_set("value", np.array(vals, np.float32).ravel()); d["cf"].data.update()
        # thermometer: S1 only. tip touches the aluminium plate 5.2-6.6 s, the plastic plate 7.8-9.6 s
        on = k == 1
        for o in (tip, rod, bd, sr): o.hide_render = not on
        if on:
            pa = V((CX["aluminium"] + 0.022, -0.020, TOP)); pb = V((CX["acrylic"] - 0.022, -0.020, TOP)); up = V((0, 0, 0.06))
            if t < 6.6: p = pa + up * (1 - seg(t, 4.4, 5.2))
            elif t < 7.8: p = pa + up * seg(t, 6.6, 7.0) + (pb - pa) * seg(t, 6.8, 7.5) - up * seg(t, 7.3, 7.8) + up * 0.0
            else: p = pb + up * seg(t, 9.6, 10.2)
            if 6.6 <= t < 7.8: p = pa.lerp(pb, seg(t, 6.75, 7.55)) + up * (seg(t, 6.6, 6.95) - seg(t, 7.4, 7.8))
            tip.location = p
        loc, tgt, fl_, Nf = camera(t); cam.location = loc; cam.data.lens = fl_
        d_ = tgt - loc; zc_ = -d_.normalized(); upv = V((0, 0, 1)); xc = upv.cross(zc_).normalized(); yc = zc_.cross(xc)
        cam.rotation_quaternion = Matrix((xc, yc, zc_)).transposed().to_quaternion(); cam.data.dof.focus_distance = d_.length; cam.data.dof.aperture_fstop = Nf
    return sc, update, P, tip


if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update, _, _ = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); sc.frame_set(int(round(float(tt) * FPS))); update(float(tt))
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); sc.frame_set(fr); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
