"""THE LIGHTER WEIGHT WINS THE SEE-SAW — WHY? Campus Atlas Instagram Reel IG-027. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920, 60 fps
(every frame rendered). An oak lever beam (800 x 40 x 18 mm, 1 cm scale) on a steel axle in a fork stand on a workbench; two OIML-style brass
hook weights (200 g at 10 cm left, 100 g at 30 cm right) hang from steel stirrups whose pins run in a slot on the axle line; a brass lock pin
holds the beam level until it is pulled; rubber stops at +-16 cm catch the beam at 10 degrees.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, alpha=1.0, emit=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*hexcol(h), 1); b.inputs["Emission Strength"].default_value = emit
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood(n, c1, c2, r, scale=9.0, axis="Z", ring=False, bdir="X", dist=6.0):
    """wood: two tones mixed by a distorted band texture along the grain + fine bump"""
    m = mat(n, c1, 0.0, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 1) if axis == "Z" else ((1, 1, 1))
    if axis == "X": mp.inputs["Rotation"].default_value = (0, math.pi / 2, 0)
    if axis == "Y": mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS" if ring else "BANDS"; wv.bands_direction = bdir
    wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = dist; wv.inputs["Detail"].default_value = 3.0; wv.inputs["Detail Scale"].default_value = 1.5
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*hexcol(c1), 1); ramp.color_ramp.elements[1].color = (*hexcol(c2), 1)
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.95
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.0002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def box(name, sx, sy, sz, m, loc=(0, 0, 0), bev=0.002, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: b = o.modifiers.new("bv", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"
    o.data.materials.append(m); return o


def cyl(name, r, d, m, loc=(0, 0, 0), rot=(0, 0, 0), v=48, bev=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=v, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if bev: b = o.modifiers.new("bv", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"
    return o


def lathe(name, prof, m, segs=64, loc=(0, 0, 0)):
    """revolve a (r, z) profile about local z"""
    bm = bmesh.new(); ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), zz)) for r, zz in prof])
    for k in range(segs):
        A, B = ring[k], ring[(k + 1) % segs]
        for i in range(len(prof) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = link(bpy.data.objects.new(name, me)); o.location = loc; return o


def torus(name, R, r, m, loc, rot):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=12, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def parent_keep(o, p): o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); return o


def text3d(name, s, size, m, loc):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0)); o = bpy.context.active_object; o.name = name
    o.data.body = s; o.data.size = size; o.data.extrude = 0.00015; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"; o.data.materials.append(m); return o


def hook_weight(key, mass_kg, M):
    """stirrup + hook + OIML-style brass hook weight; returns an empty at the stirrup pin (origin), everything hangs below it"""
    e = link(bpy.data.objects.new("hw" + key, None)); objs = []
    yA = BT / 2 + 0.0045
    for s in (-1, 1):
        objs.append(cyl(f"arm{key}{s}", 0.0021, 0.040, M["steel"], (0, s * yA, -0.020), v=16))
        objs.append(cyl(f"pinend{key}{s}", 0.0034, 0.005, M["steel"], (0, s * (yA + 0.0008), 0), (math.pi / 2, 0, 0), v=24, bev=0.0008))
    objs.append(cyl(f"bar{key}", 0.0024, 2 * yA + 0.0045, M["steel"], (0, 0, -0.0400), (math.pi / 2, 0, 0), v=16))
    o = torus(f"eye{key}", 0.0058, 0.0018, M["steel"], (0, 0, -0.0476), (0, 0, 0)); o.rotation_euler = (math.pi / 2, 0, 0); objs.append(o)
    objs.append(torus(f"hook{key}", 0.0068, 0.0020, M["brass_w"], (0, 0, -0.0584), (0, math.pi / 2, 0)))
    objs.append(cyl(f"rod{key}", 0.0022, 0.008, M["brass_w"], (0, 0, -0.0682), v=16))
    R, Hb = (0.031, 0.080) if mass_kg == 2 else (0.025, 0.064)
    z0 = -0.0715
    prof = [(0.0, z0 + 0.0008), (0.0062, z0 + 0.0008), (0.0072, z0 - 0.0016), (0.0062, z0 - 0.0046), (0.0066, z0 - 0.0068),
            (R * 0.80, z0 - 0.0090), (R - 0.0018, z0 - 0.0108), (R, z0 - 0.0130), (R, z0 - Hb + 0.0030), (R - 0.0014, z0 - Hb + 0.0006), (R - 0.0035, z0 - Hb), (0.0, z0 - Hb)]
    objs.append(lathe(f"wt{key}", prof, M["brass_w"], 96))
    for o in objs: parent_keep(o, e)
    return e


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = os.environ.get("DNQ", "BALANCED"); sc.cycles.denoising_prefilter = os.environ.get("DNP", "FAST")
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.30
    M = dict(wall=mat("wall", "#D8CFBF", 0.0, 0.70, bump=0.25, bscale=90, bdist=0.0008),
             bench=wood("bench", "#C9B08B", "#C2A782", 0.60, scale=2.2, bdir="Y", dist=9.0),
             oak=wood("oak", "#DDBF8E", "#CCA875", 0.55, scale=45.0, bdir="Z", dist=3.0),
             oakb=wood("oakb", "#B98E5E", "#AA8152", 0.58, scale=30.0, bdir="Y", dist=3.5),
             steel=mat("steel", "#A3A9AD", 1.0, 0.45, bump=0.04, bscale=600), dsteel=mat("dsteel", "#8E959A", 1.0, 0.5),
             brass_w=mat("brass", "#C9A050", 1.0, 0.42, bump=0.02, bscale=800), brass_p=mat("brassp", "#C29440", 1.0, 0.45),
             ink=mat("ink", "#262C32", 0.0, 0.6), slot=mat("slot", "#3A3530", 0.0, 0.8), rubber=mat("rubber", "#34495E", 0.0, 0.68))
    # room: bench top (z = 0), back wall
    box("benchtop", 3.0, 3.2, 0.045, M["bench"], (0, -0.20, -0.0225), bev=0.004, seg=3)
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 1.40, 2.0), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(M["wall"])
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, -0.9)); bpy.context.active_object.data.materials.append(M["wall"])
    # stand: oak base, steel upright rod, U-fork with axle + nuts, stop bar with rubber pads at x = +-XSTOP inside/under the fork
    box("base", 0.30, 0.16, 0.025, M["oakb"], (0, 0, 0.0125), bev=0.003, seg=3)
    cyl("flange", 0.026, 0.008, M["dsteel"], (0, 0, 0.029), v=48, bev=0.0015)
    for k in range(4):
        a_ = k * math.pi / 2 + math.pi / 4; cyl(f"fscrew{k}", 0.0035, 0.003, M["steel"], (0.019 * math.cos(a_), 0.019 * math.sin(a_), 0.0345), v=16, bev=0.0006)
    zf = ZA - 0.066
    cyl("upright", 0.0110, zf - 0.033, M["steel"], (0, 0, 0.033 + (zf - 0.033) / 2), v=48)
    yP = BT / 2 + 0.0065
    box("fork", 0.052, 2 * yP + 0.006, 0.014, M["steel"], (0, 0, zf + 0.007), bev=0.0015)
    for s in (-1, 1):
        box(f"plate{s}", 0.052, 0.006, ZA + 0.030 - zf, M["steel"], (0, s * yP, zf + (ZA + 0.030 - zf) / 2), bev=0.0015)
        cyl(f"nut{s}", 0.0085, 0.006, M["dsteel"], (0, s * (yP + 0.006), ZA), (math.pi / 2, 0, 0), v=6, bev=0.0008)
        cyl(f"axcap{s}", 0.0050, 0.009, M["steel"], (0, s * (yP + 0.008), ZA), (math.pi / 2, 0, 0), v=32, bev=0.0008)
    zc = ZA - BH / 2 / math.cos(TH_STOP) - XSTOP * math.tan(TH_STOP)        # pad top = beam underside at 10 deg, at x = +-XSTOP
    box("stopbar", 2 * XSTOP + 0.018, 0.014, 0.010, M["dsteel"], (0, 0, zc - 0.008 - 0.005), bev=0.0015)
    for s in (-1, 1): box(f"pad{s}", 0.014, 0.016, 0.008, M["rubber"], (s * XSTOP, 0, zc - 0.004), bev=0.002, seg=2)
    # beam (empty at the axle, rotates about y)
    be = link(bpy.data.objects.new("beam", None)); be.location = (0, 0, ZA); objs = []
    objs.append(box("beamw", BL, BT, BH, M["oak"], (0, 0, ZA), bev=0.0025, seg=3))
    for s in (-1, 1):                                   # stirrup slots on both faces (axle line), 4 mm wide
        for yy in (-BT / 2 - 0.0001, BT / 2 + 0.0001):
            objs.append(box(f"slot{s}{yy:+.3f}", 0.33, 0.0004, 0.0042, M["slot"], (s * (0.05 + 0.165), yy, ZA), bev=0.0))
        for k in range(5, 39):                          # ticks every 1 cm on the front face, numbers at 10/20/30
            hgt = 0.0075 if k % 10 == 0 else (0.0050 if k % 5 == 0 else 0.0030)
            objs.append(box(f"tk{s}{k}", 0.0007, 0.0004, hgt, M["ink"], (s * k / 100, -BT / 2 - 0.0002, ZA + BH / 2 - 0.0015 - hgt / 2), bev=0.0))
            if k % 10 == 0: objs.append(text3d(f"n{s}{k}", str(k), 0.0072, M["ink"], (s * k / 100, -BT / 2 - 0.0002, ZA + 0.0078)))
    objs.append(cyl("axhub", 0.0068, BT + 0.002, M["steel"], (0, 0, ZA), (math.pi / 2, 0, 0), v=32, bev=0.0005))
    for o in objs: parent_keep(o, be)
    # lock pin (brass, through both plates and the beam at x = 22 mm), ring pull at the front
    lp = link(bpy.data.objects.new("lockpin", None)); lp.location = (0.022, 0, ZA)
    for o in (cyl("lpin", 0.0030, 0.050, M["brass_p"], (0.022, -0.004, ZA), (math.pi / 2, 0, 0), v=24, bev=0.0006),
              cyl("lphead", 0.0050, 0.004, M["brass_p"], (0.022, -0.031, ZA), (math.pi / 2, 0, 0), v=32, bev=0.0008),
              torus("lpring", 0.0090, 0.0015, M["steel"], (0.022, -0.035, ZA - 0.009), (math.pi / 2, 0, 0))): parent_keep(o, lp)
    wH = hook_weight("H", 2, M); wL = hook_weight("L", 1, M)
    # soft 3-point light
    def alight(energy, size, col, off, tgt):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.location = V(off); rk.look_at(o, tgt); o.visible_camera = False; o.visible_glossy = True; return o
    alight(160, 1.6, (1.0, 0.97, 0.93), (-1.3, -1.5, 1.6), (0, 0, 0.25)); alight(60, 2.0, (0.93, 0.96, 1.0), (1.6, -1.2, 0.8), (0, 0, 0.25))
    alight(70, 1.2, (1.0, 1.0, 1.0), (0.3, 0.70, 1.2), (0, 0, 0.3))
    cam = rk.camera(sc, (0, -2, 0.4), (0, 0, 0.25), 35); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 30; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def update(t, f):
        th = theta(t); be.rotation_euler = (0, th, 0)
        lp.location = (0.022, -pin_out(t), ZA); lp.matrix_world  # moves children
        for e, x, sw in ((wH, XH, swing_h(t)), (wL, xl(t), swing_l(t))):
            e.location = beam_pt(x, 0.0, t); e.rotation_euler = (0, sw, 0)
        loc, tgt, lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = fs
        sc.frame_set(f)
    return sc, update, dict(cam=cam)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update, _ = build(res, spp)
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
