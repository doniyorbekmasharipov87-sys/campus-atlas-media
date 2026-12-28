"""WHAT HOLDS A SUCTION CUP? — Campus Atlas Instagram Reel IG-009. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920.
Sets: (1) window: 6 mm glass pane + 6 cm rubber suction cup + stainless J-hook + 200 g brass weight; (2) the same cup as a
cutaway section (x < 0 half removed) with air molecules (dots, not to scale); (3) a vacuum bell jar on a steel base with a gauge.
Geometry in mm (motion.py), scaled by MM = 0.1. Motion blur from keyframes at frame -1/+1 = true states at t -/+ 1/240 s.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix

MM = 0.1


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def link(o, coll=None): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 2
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def glass_mat(n, tint="#EEF5F3", refl=0.0, rough=0.25, rmax=0.25, edge="#B9C6C3"):
    """thin-glass look without refraction bounces: Transparent BSDF whose tint darkens toward grazing angles (visible edges),
    plus a weak, blurred Fresnel glossy layer (strong sharp reflections between the walls showed up as streaks)"""
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); lw = nt.nodes.new("ShaderNodeLayerWeight"); mr = nt.nodes.new("ShaderNodeMapRange")
    cm = nt.nodes.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = (*hexcol(tint), 1); cm.inputs[7].default_value = (*hexcol(edge), 1)
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
    lw.inputs["Blend"].default_value = 0.5; nt.links.new(lw.outputs["Facing"], pw.inputs[0]); nt.links.new(pw.outputs[0], cm.inputs[0]); nt.links.new(cm.outputs[2], tr.inputs["Color"])
    gl.inputs["Roughness"].default_value = rough; gl.inputs["Color"].default_value = (0.9, 0.93, 0.92, 1)
    mr.inputs[3].default_value = refl; mr.inputs[4].default_value = rmax
    nt.links.new(lw.outputs["Fresnel"], mr.inputs[0]); nt.links.new(mr.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    if rmax <= 0: nt.links.new(tr.outputs[0], out.inputs[0])            # pure Transparent BSDF: denoiser passes look through it
    return m


def mesh_obj(name, verts, faces, m, smooth=False, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = smooth
    for x in (m if isinstance(m, list) else [m]): me.materials.append(x)
    o = link(bpy.data.objects.new(name, me))
    if parent: o.parent = parent
    return o


def box(x0, x1, y0, y1, z0, z1, m, name="box", parent=None):
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh_obj(name, vs, fs, m, parent=parent)


def bevel(o, w=0.6, seg=2, ang=40):
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = w; bv.segments = seg; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(ang)


def cyl_mm(r, p0, p1, m, verts=48, name="cyl", parent=None):
    p0, p1 = V(p0), V(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(p0 + p1) / 2); o = bpy.context.active_object; o.name = name
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(m)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if parent: o.parent = parent
    return o


def torus_y(R, r, centre, m, name, parent=None):
    """torus whose axis is the y axis (ring lies in the x-z plane)"""
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=20, location=centre, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if parent: o.parent = parent
    return o


def revolve(prof, nseg=96, half=False):
    """revolve a closed (r, d) outline about the cup axis (-y); half=True keeps x >= 0 and caps the cut at x = 0.
    returns verts, faces, material index per face (0 surface, 1 cut cap)"""
    n = len(prof)
    if half: angs = np.linspace(-math.pi / 2, math.pi / 2, nseg // 2 + 1)
    else: angs = np.linspace(0, 2 * math.pi, nseg, endpoint=False)
    vs = []
    for a in angs:
        ca, sa = math.cos(a), math.sin(a)
        for r, d in prof: vs.append((r * ca, -d, r * sa))
    na = len(angs); fs, mi = [], []
    rng = range(na - 1) if half else range(na)
    for k in rng:
        k2 = (k + 1) % na
        for i in range(n):
            i2 = (i + 1) % n
            q = (k * n + i, k * n + i2, k2 * n + i2, k2 * n + i)
            fs.append(q); mi.append(0)
    if half:
        fs.append(tuple(range(n))); mi.append(1)
        fs.append(tuple((na - 1) * n + i for i in range(n))[::-1]); mi.append(1)
    return vs, fs, mi


def set_mesh(o, vs, fs, mi, smooth_deg=38):
    me = o.data; bm = bmesh.new()
    vv = [bm.verts.new(v) for v in vs]; bm.verts.ensure_lookup_table()
    for f, m in zip(fs, mi):
        try:
            face = bm.faces.new([vv[i] for i in f]); face.material_index = m
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = f.material_index == 0
    bm.to_mesh(me); bm.free()
    try: me.set_sharp_from_angle(angle=math.radians(smooth_deg))
    except Exception: pass
    me.update()


SPP = [3]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False
    sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 2.0; sc.render.motion_blur_position = "CENTER"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 1.0; sc.view_settings.exposure = 0.55
    M = dict(rubber=mat("rubber", "#6F9A97", 0.0, 0.52, bump=0.08, bscale=600, bdist=0.00002), rubcut=mat("rubcut", "#D3E3E0", 0.0, 0.66),
             steel=mat("steel", "#A3A9AD", 1.0, 0.45), brass=mat("brass", "#C59A52", 1.0, 0.50, bump=0.03, bscale=2000, bdist=0.00002),
             dot=mat("dot", "#34495E", 0.0, 0.55), floor=mat("floor", "#D8CFBF", 0.0, 0.70, bump=0.15, bscale=40, bdist=0.0008),
             base=mat("base", "#8E959A", 1.0, 0.55), gasket=mat("gasket", "#6B7277", 0.0, 0.62), foam=mat("foam", "#C9CBC7", 0.0, 0.70, bump=0.3, bscale=900, bdist=0.0001),
             gbody=mat("gbody", "#34495E", 0.3, 0.50), gface=mat("gface", "#F1F1EC", 0.0, 0.60), needle=mat("needle", "#B94B42", 0.0, 0.50),
             tick=mat("tick", "#262C32", 0.0, 0.6), hose=mat("hose", "#C9CBC7", 0.0, 0.55), frame=mat("frame", "#C9CBC7", 0.6, 0.50),
             glcut=mat("glcut", "#B7CEC9", 0.0, 0.35))
    M["glass"] = glass_mat("glass", "#EAF2EF", 0.0, 0.08, 0.10, "#A9BBB7"); M["jar"] = glass_mat("jar", "#FBFCFC", 0.0, 0.2, 0.0, "#9EADAA"); M["glass_j"] = glass_mat("glass_j", "#F3F7F6", 0.0, 0.2, 0.0)
    # studio sweep: table top curving up into a back wall -> no horizon line
    nt = M["floor"].node_tree; b = nt.nodes["Principled BSDF"]; cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = 20.0; mr.inputs[2].default_value = 120.0; nt.links.new(cd.outputs["View Distance"], mr.inputs[0])
    fm = nt.nodes.new("ShaderNodeMix"); fm.data_type = "RGBA"; fm.inputs[6].default_value = (*hexcol("#D8CFBF"), 1); fm.inputs[7].default_value = (*hexcol("#E8E8E3"), 1)
    nt.links.new(mr.outputs[0], fm.inputs[0]); nt.links.new(fm.outputs[2], b.inputs["Base Color"])
    ZF = JZ - (J_DROP + J_RAD) - 1.75 - RING_R - RING_T - 4.0 - W_H - FALL_H - 10.0 - 18.0
    prof = [(-6000.0, ZF), (700.0, ZF)] + [(700.0 + 600 * math.sin(a), ZF + 600 * (1 - math.cos(a))) for a in np.linspace(0.05, math.pi / 2, 24)] + [(1300.0, 6000.0)]
    vs = []
    for x in (-3000.0, 4000.0):
        for y, z in prof: vs.append((x * MM, y * MM, z * MM))
    n = len(prof); fs = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    sweep = mesh_obj("sweep", vs, fs, M["floor"], smooth=True)

    def empty(name, parent=None, loc=(0, 0, 0)):
        e = link(bpy.data.objects.new(name, None)); e.location = loc; e.rotation_mode = "XYZ"
        if parent: e.parent = parent
        return e

    def cup_obj(name, parent):
        me = bpy.data.meshes.new(name); me.materials.append(M["rubber"]); me.materials.append(M["rubcut"])
        o = link(bpy.data.objects.new(name, me)); o.parent = parent; return o

    def hook_objs(parent):
        cu = bpy.data.curves.new("hook", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = WIRE; cu.bevel_resolution = 4; cu.use_fill_caps = True
        sp = cu.splines.new("POLY"); P = hook_path(); sp.points.add(len(P) - 1)
        for i, (x, d, z) in enumerate(P): sp.points[i].co = (x, -d, z, 1)
        h = link(bpy.data.objects.new("hook", cu)); h.data.materials.append(M["steel"]); h.parent = parent
        ring = torus_y(NECK_R + WIRE + 0.15, WIRE, (0, -neck_d(H_STUCK), 0), M["steel"], "neckring", parent)
        return [h, ring]

    def weight_objs(parent):
        r = torus_y(RING_R, RING_T, (0, 0, -1.75), M["brass"], "wring", parent)
        nk = cyl_mm(2.4, (0, 0, -1.75 - RING_R - RING_T + 0.6), (0, 0, -10.3), M["brass"], 32, "wneck", parent)
        body = cyl_mm(W_R, (0, 0, -10.3), (0, 0, -10.3 - W_H), M["brass"], 96, "wbody", parent); bevel(body, 1.2, 3)
        for o in (nk, body):
            for p in o.data.polygons: p.use_smooth = True
            try: o.data.set_sharp_from_angle(angle=math.radians(40))
            except Exception: pass
        return [r, nk, body]

    # ---- window set ----
    WIN = empty("WIN"); WIN.scale = (MM,) * 3
    PX, PZ0, PZ1 = 62.0, -150.0, 78.0
    pane = box(-PX, PX, 0, 6, PZ0, PZ1, M["glass"], "pane", WIN)
    for nm, b_ in (("wfoot_l", (-PX - 9, -PX + 1, -3, 9, PZ0 - 9, PZ1 + 9)), ("wfoot_r", (PX - 1, PX + 9, -3, 9, PZ0 - 9, PZ1 + 9)),
                   ("wfoot_t", (-PX + 1.2, PX - 1.2, -3, 9, PZ1 - 1, PZ1 + 9)), ("wfoot_b", (-PX + 1.2, PX - 1.2, -3, 9, PZ0 - 9, PZ0 + 1))):
        f_ = box(*b_, M["frame"], nm, WIN); bevel(f_, 1.2)
    pane_h = mesh_obj("pane_h", [], [], [M["glass"], M["glcut"]], parent=WIN)
    vs = [(x, y, z) for x in (0, PX) for y in (0, 6) for z in (PZ0, PZ1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    pane_h.data.from_pydata(vs, [], fs); pane_h.data.update(); pane_h.data.polygons[0].material_index = 1
    cupW = cup_obj("cupW", WIN); set_mesh(cupW, *revolve(profile(H_STUCK)))
    cupS = cup_obj("cupS", WIN)
    hookW = hook_objs(WIN)
    WTW = empty("WTW", WIN, (0, -pivot()[1], pivot()[2])); wW = weight_objs(WTW)
    dme = bpy.data.meshes.new("dots"); dme.materials.append(M["dot"]); dots_o = link(bpy.data.objects.new("dots", dme)); dots_o.parent = WIN
    ico = bmesh.new(); bmesh.ops.create_icosphere(ico, subdivisions=2, radius=DOT); ICO = [tuple(v.co) for v in ico.verts]; ICOF = [tuple(v.index for v in f.verts) for f in ico.faces]; ico.free()

    # ---- jar set ----
    JAR = empty("JAR", None, (JX * MM, 0, JZ * MM)); JAR.scale = (MM,) * 3
    ZB = -(J_DROP + J_RAD) - 1.75 - RING_R - RING_T - 4.0 - W_H - FALL_H - 10.0      # base-plate top (pad 10 mm below the drop)
    pane_j = box(-58, 58, 0, 6, ZB, 70, M["glass_j"], "pane_j", JAR)
    for sx in (-48, 48): f_ = box(sx - 8, sx + 8, -14, 20, ZB, ZB + 9, M["frame"], "foot", JAR); bevel(f_, 1.0)
    pad = box(-34, 34, -58, -4, ZB, ZB + 10, M["foam"], "pad", JAR); bevel(pad, 2.0, 3)
    plate = cyl_mm(125, (0, -15, ZB - 18), (0, -15, ZB), M["base"], 128, "plate", JAR); bevel(plate, 1.5)
    gsk = cyl_mm(99, (0, -15, ZB), (0, -15, ZB + 3), M["gasket"], 128, "gasket", JAR); hole = cyl_mm(93, (0, -15, ZB - 1), (0, -15, ZB + 5), M["gasket"], 128, "gh")
    bo = gsk.modifiers.new("b", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = hole; bo.solver = "EXACT"; bpy.context.view_layer.objects.active = gsk; bpy.ops.object.modifier_apply(modifier=bo.name); bpy.data.objects.remove(hole)
    # bell jar: open cylinder + shallow dome, 3 mm wall (thin shell, both faces)
    JR, JH, DH = 96.0, 238.0, 48.0
    outl = [(JR, ZB + 3)] + [(JR, ZB + 3 + JH)] + [(JR * math.cos(a), ZB + 3 + JH + DH * math.sin(a)) for a in np.linspace(0, math.pi / 2, 16)[1:]]
    jp = outl                                                         # single thin surface (a 2-surface shell rendered with streaks)
    vs, fs = [], []; na = 128
    for k in range(na):
        a = 2 * math.pi * k / na
        for r, z in jp: vs.append((r * math.cos(a), -15 + r * math.sin(a), z))
    n = len(jp)
    for k in range(na):
        for i in range(n - 1): fs.append((k * n + i, k * n + i + 1, ((k + 1) % na) * n + i + 1, ((k + 1) % na) * n + i))
    jar = mesh_obj("jar", vs, fs, M["jar"], smooth=True, parent=JAR)
    bm = bmesh.new(); bm.from_mesh(jar.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f_ in bm.faces: f_.smooth = True
    bm.to_mesh(jar.data); bm.free(); jar.data.update()
    knob = cyl_mm(14, (0, -15, ZB + 3 + JH + DH - 1), (0, -15, ZB + 3 + JH + DH + 16), M["jar"], 48, "knob", JAR)
    # gauge on a post at the front right of the plate, connected by a thin pipe; hose to the pump leaves at the back
    GX, GY, GZ = 74.0, -118.0, ZB + 46.0
    post = cyl_mm(5, (GX, GY + 14, ZB), (GX, GY + 14, GZ - 10), M["steel"], 32, "gpost", JAR)
    gb = cyl_mm(26, (GX, GY + 10, GZ), (GX, GY - 4, GZ), M["gbody"], 96, "gbody", JAR); bevel(gb, 1.5, 3)
    gf = cyl_mm(22.5, (GX, GY - 4, GZ), (GX, GY - 4.6, GZ), M["gface"], 96, "gface", JAR)
    for k in range(11):                                              # 0..100 kPa over 270 deg
        a = math.radians(225 - 27 * k); L = 5.0 if k % 5 == 0 else 3.0
        c = (GX + (20 - L / 2) * math.cos(a), GY - 4.8, GZ + (20 - L / 2) * math.sin(a))
        tk = box(-0.6, 0.6, -0.15, 0.15, -L / 2, L / 2, M["tick"], "tick", JAR); tk.location = c; tk.rotation_euler = (0, -(a - math.pi / 2), 0)
    ndl = box(-0.9, 0.9, -0.3, 0.3, -3.0, 16.0, M["needle"], "needle", JAR); ndl.location = (GX, GY - 5.2, GZ); ndl.rotation_mode = "XYZ"
    cap = cyl_mm(2.2, (GX, GY - 4.6, GZ), (GX, GY - 6.2, GZ), M["tick"], 24, "gcap", JAR)
    glass_cov = cyl_mm(23, (GX, GY - 6.5, GZ), (GX, GY - 7.0, GZ), M["jar"], 96, "gglass", JAR)
    cu = bpy.data.curves.new("hose", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 5.5; cu.bevel_resolution = 4
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
    for bp, p in zip(sp.bezier_points, [(-60, 95, ZB - 9), (-160, 190, ZB - 30), (-320, 260, ZB - 80)]):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    hose = link(bpy.data.objects.new("hose", cu)); hose.data.materials.append(M["hose"]); hose.parent = JAR
    FALL = empty("FALL", JAR, (0, 0, RO)); OFF = empty("OFF", FALL, (0, 0, -RO))
    cupJ = cup_obj("cupJ", OFF); hookJ = hook_objs(OFF)
    WTJ = empty("WTJ", OFF, (0, -pivot()[1], pivot()[2])); wJ = weight_objs(WTJ)

    KEY = rk.area_light(sc, (0, -1, 1), 60, 6.0, (0, 0, 0)); FILL = rk.area_light(sc, (0, -1, 1), 20, 8.0, (0, 0, 0)); RIM = rk.area_light(sc, (0, -1, 1), 44, 5.0, (0, 0, 0))
    for o, c in ((KEY, (1.0, 0.975, 0.95)), (FILL, (0.94, 0.97, 1.0)), (RIM, (1, 1, 1))): o.data.color = c; o.data.shape = "DISK"
    camo = rk.camera(sc, (0, -2, 0.4), (0, 0, 0.3), 50); camo.rotation_mode = "QUATERNION"; camo.data.sensor_fit = "VERTICAL"; camo.data.sensor_height = 24.0
    camo.data.clip_start = 0.05; camo.data.clip_end = 800; camo.data.dof.use_dof = True
    for o in (jar, knob, glass_cov, pane_j): o.visible_shadow = False         # thin glass: no streaky transparent shadows
    WINSET = [pane, cupW] + hookW + wW + [o for o in WIN.children if o.name.startswith("wfoot")]
    SECSET = [pane_h, cupS, dots_o]
    JARSET = [pane_j, pad, plate, gsk, jar, knob, post, gb, gf, ndl, cap, glass_cov, hose, cupJ] + hookJ + wJ + [o for o in JAR.children if o.name.startswith(("tick", "foot"))]

    def place_lights(c, scale=1.0):
        c = V(c)
        for o, off in ((KEY, (-9, -12, 14)), (FILL, (13, -10, 5)), (RIM, (5, 13, 12))):
            o.location = c + V(off) * scale; rk.look_at(o, c)
        for o, e in ((KEY, 60), (FILL, 20), (RIM, 44)): o.data.energy = e * max(1.0, scale / 2.2) ** 2

    def aim(loc, tgt, up=(0, 0, 1)):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V(up).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def keyit(o, f, locs=None, rots=None):
        o.animation_data_clear()
        for j, df in enumerate((-1, 0, 1)):
            if locs: o.location = locs[j]; o.keyframe_insert("location", frame=f + df)
            if rots: o.rotation_euler = rots[j]; o.keyframe_insert("rotation_euler", frame=f + df)

    def set_dots(t):
        P = dots(t, 2.2 if shot(t) == 2 else 1.0); vs, fs = [], []
        for k, (z, d) in enumerate(P):
            b = len(vs); vs += [(X_DOT + x, -d + y, z + zz) for x, y, zz in ICO]; fs += [tuple(b + i for i in f) for f in ICOF]
        me = dots_o.data; me.clear_geometry(); me.from_pydata(vs, [], fs)
        for p in me.polygons: p.use_smooth = True
        me.update()

    def update(t, f):
        k = shot(t); ex = 1 / 240
        win = k in (0, 3, 5); sec = k in (1, 2); jr = k == 4
        for o in WINSET: o.hide_render = not win
        for o in SECSET: o.hide_render = not sec
        for o in JARSET: o.hide_render = not jr
        sweep.hide_render = not jr
        if win:
            keyit(WTW, f, None, [(0, math.radians(swing(t + dt)), 0) for dt in (-ex, 0, ex)])
            place_lights((0, -10 * MM, -38 * MM), 2.2)
        if sec:
            h, g, off = sec_state(t); set_mesh(cupS, *revolve(profile(h, g, off), 96, True)); set_dots(t)
            place_lights((0, -10 * MM, 0), 1.3)
        if jr:
            st = [jar_fall(t + dt) for dt in (-ex, 0, ex)]
            keyit(FALL, f, [(0, -s[2], RO - s[0]) for s in st], [(-math.radians(s[1]), 0, 0) for s in st])
            keyit(WTJ, f, None, [(math.radians(s[1]), 0, 0) for s in st])
            h = st[1][3]; set_mesh(cupJ, *revolve(profile(h)))
            dh = neck_d(h) - neck_d(H_STUCK)
            for o in hookJ: o.location = (0, -dh, 0)
            WTJ.location = (0, -pivot()[1] - dh, pivot()[2])
            keyit(ndl, f, None, [(0, -math.radians(225 - 2.7 * p_out(t + dt)) + math.pi / 2, 0) for dt in (-ex, 0, ex)])
            ndl.location = (GX, GY - 5.2, GZ)
            place_lights(((JX + 10) * MM, -20 * MM, (JZ - 40) * MM), 4.5)
        (loc, tgt), lens, Nf = cam(t)
        cst = [cam(t + dt)[0] for dt in (-ex, 0, ex)]; up = cam_up(t)
        camo.animation_data_clear(); camo.data.lens = lens
        for df, (l_, t_) in zip((-1, 0, 1), cst):
            l_ = tuple(c * MM for c in l_); t_ = tuple(c * MM for c in t_)
            camo.location = l_; camo.rotation_quaternion = aim(l_, t_, up); camo.keyframe_insert("location", frame=f + df); camo.keyframe_insert("rotation_quaternion", frame=f + df)
        camo.data.dof.focus_distance = (V(tgt) - V(loc)).length * MM; camo.data.dof.aperture_fstop = Nf
        sc.cycles.samples = SPP[0]
        sc.frame_set(f)
    return sc, update, dict(cam=camo)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 8; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update, _ = build(res, spp)
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
