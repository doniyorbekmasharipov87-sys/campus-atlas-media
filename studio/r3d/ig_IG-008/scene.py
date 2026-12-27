"""RIGHT KEY, WRONG KEY — Campus Atlas Instagram Reel IG-008. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920.
A locksmith-style training cutaway of a 5-pin tumbler cylinder: front half of housing and plug milled away (y < 0), pins, springs
and keys whole. Geometry in mm (motion.py), scaled by MM = 0.1 (1 Blender unit = 1 cm). Every frame is a real render; motion blur
(180 deg shutter) comes from keyframes at frame -1 / +1 = the true states at t -/+ 1/240 s.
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


def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, aniso=False):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if bump and n == "floor":                     # micro-bump only on the table (render-time budget; invisible at this scale on metal)
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 2
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh_obj(name, verts, faces, m, smooth=False, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = smooth
    if isinstance(m, list):
        for x in m: me.materials.append(x)
    else: me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    if parent: o.parent = parent
    return o


def prism_x(name, prof, x0, x1, m, parent=None):
    """extrude a closed (y, z) profile along x from x0 to x1"""
    n = len(prof); vs = [(x0, y, z) for y, z in prof] + [(x1, y, z) for y, z in prof]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh_obj(name, vs, fs, m, parent=parent)


def prism_y(name, prof, y0, y1, m, parent=None):
    """extrude a closed (x, z) profile along y"""
    n = len(prof); vs = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]
    fs = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    o = mesh_obj(name, vs, fs, m, parent=parent)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return o


def cyl_mm(r, p0, p1, m, verts=48, name="cyl", parent=None):
    p0, p1 = V(p0), V(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(p0 + p1) / 2); o = bpy.context.active_object; o.name = name
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(m)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if parent: o.parent = parent
    return o


def boolean(o, cutter, op="DIFFERENCE"):
    md = o.modifiers.new("b", "BOOLEAN"); md.operation = op; md.object = cutter; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def box(x0, x1, y0, y1, z0, z1, m, name="box"):
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh_obj(name, vs, fs, m)


def smooth_by_angle(o, deg=35):
    for p in o.data.polygons: p.use_smooth = True
    try:
        md = o.modifiers.new("sba", "NODES")
        bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg))
        o.modifiers.remove(md)
    except Exception:
        try: o.data.set_sharp_from_angle(angle=math.radians(deg))
        except Exception: pass


def build_housing(M, parent):
    """cylinder shell: plug bore + tower with 5 chambers; cut at y = 0 (back half stays)"""
    prof = []
    yc = 5.2; zc = math.sqrt(8.6 ** 2 - yc ** 2)
    for a in np.linspace(math.atan2(zc, yc), math.atan2(zc, yc) + 2 * math.pi - 2 * math.atan2(zc, yc), 72):
        prof.append((8.6 * math.cos(a), 8.6 * math.sin(a)))
    prof = prof[::-1]
    prof = [(yc, TOWER_TOP - 0.8), (yc - 0.8, TOWER_TOP), (-yc + 0.8, TOWER_TOP), (-yc, TOWER_TOP - 0.8)] + [(y, z) for y, z in prof if True]
    # make sure the outline runs: top-right -> top -> top-left -> down the left -> round the bottom -> up the right
    pts = [(yc, TOWER_TOP - 0.8), (yc - 0.8, TOWER_TOP), (-yc + 0.8, TOWER_TOP), (-yc, TOWER_TOP - 0.8), (-yc, zc)]
    for a in np.linspace(math.pi - math.atan2(zc, yc), 2 * math.pi + math.atan2(zc, yc), 64)[1:-1]:
        pts.append((8.6 * math.cos(a), 8.6 * math.sin(a)))
    pts.append((yc, zc))
    h = prism_x("housing", pts, -0.4, PLUG_L + 1.0, M["shell"])
    h.data.materials.append(M["cut"])
    bore = cyl_mm(RP + 0.04, (-2, 0, 0), (PLUG_L + 3, 0, 0), M["shell"], 128, "bore"); boolean(h, bore)
    for xi in XP:
        c = cyl_mm(PIN_R + 0.04, (xi, 0, 0), (xi, 0, CH_TOP), M["shell"], 48, "ch"); boolean(h, c)
    cut = box(-3, PLUG_L + 4, -12, 0.0, -12, 25, M["cut"], "cutter"); boolean(h, cut)
    h.parent = parent; smooth_by_angle(h)
    # retaining screw cap on top of the tower (one per chamber in a real cylinder: here a cover strip)
    cap = box(-0.4, PLUG_L + 1.0, 0.0, 5.2, TOWER_TOP, TOWER_TOP + 0.6, M["shell_d"], "capstrip"); cap.parent = parent
    return [h, cap]


def build_plug(M, parent):
    """brass plug with keyway and pin holes, front face lip, cam at the back; cut at y = 0"""
    p = cyl_mm(RP, (-0.4, 0, 0), (PLUG_L, 0, 0), M["plug"], 160, "plug")
    p.data.materials.append(M["cut_b"])
    lip = cyl_mm(RP + 1.2, (-1.4, 0, 0), (-0.4, 0, 0), M["plug"], 160, "lip")
    boolean(p, lip, "UNION")
    kw = prism_x("kw", [(-1.08, ZB - 0.25), (1.08, ZB - 0.25), (1.08, ZTOP + 0.25), (-1.08, ZTOP + 0.25)], -3, PLUG_L - 1.5, M["plug"]); boolean(p, kw)
    for xi in XP:
        c = cyl_mm(PIN_R + 0.04, (xi, 0, 0), (xi, 0, RP + 2), M["plug"], 48, "ph"); boolean(p, c)
    cut = box(-3, PLUG_L + 4, -12, 0.0, -12, 12, M["cut_b"], "cutter"); boolean(p, cut)
    p.parent = parent; smooth_by_angle(p)
    # cam (tailpiece) behind the housing: turns with the plug -> the visible proof the lock opens
    cam = cyl_mm(5.2, (PLUG_L + 1.2, 0, 0), (PLUG_L + 3.2, 0, 0), M["cam"], 96, "cam")
    lobe = box(PLUG_L + 1.2, PLUG_L + 3.2, -2.6, 2.6, 0, 11.5, M["cam"], "lobe"); boolean(cam, lobe, "UNION")
    nub = cyl_mm(2.6, (PLUG_L + 1.2, 0, 11.5), (PLUG_L + 3.2, 0, 11.5), M["cam"], 48, "nub"); boolean(cam, nub, "UNION")
    sh = cyl_mm(3.0, (PLUG_L, 0, 0), (PLUG_L + 1.2, 0, 0), M["cam"], 48, "neck"); boolean(cam, sh, "UNION")
    cam.parent = parent; smooth_by_angle(cam)
    return [p, cam]


def build_key(M, bit, name):
    """nickel-silver key: blade with the bitting cuts, shoulder, bow with a hole, a side groove (warding)"""
    xs = np.arange(0.0, TIP_X + 1e-6, 0.04); zt = key_profile(xs, bit); zt[-1] = zt[-2]
    pts = [(x, z) for x, z in zip(xs, zt)]
    pts += [(TIP_X, ZB + 1.6), (TIP_X - 1.3, ZB), (0.0, ZB), (0.0, ZB - 1.0), (-3.0, ZB - 1.0)]
    cx, cz, ax, az = -17.5, -0.6, 14.0, 11.0                       # bow: rounded head, clockwise from lower right to upper right
    for a in np.linspace(math.radians(-50), math.radians(-310), 110):
        pts.append((cx + ax * math.cos(a), cz + az * math.sin(a)))
    pts += [(-3.0, ZTOP + 1.4), (0.0, ZTOP + 1.4)]
    k = prism_y(name, pts, -1.0, 1.0, M["key"])
    k.data.materials.append(M["key_e"])
    hole = cyl_mm(2.6, (-26.5, -3, -0.6), (-26.5, 3, -0.6), M["key"], 48, "hole"); boolean(k, hole)
    for sy in (-1, 1):                                              # stamped recess on both bow faces
        rc = [(-14.2 + 8.6 * math.cos(a), -0.6 + 7.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
        rec = prism_y("rec", rc, sy * 0.78, sy * 1.6, M["key_e"]); boolean(k, rec)
    gr = prism_x("groove", [(-1.6, -2.7), (-0.72, -2.7), (-0.72, -1.7), (-1.6, -1.7)], 0.2, TIP_X - 0.8, M["key_e"]); boolean(k, gr)
    gr2 = prism_x("groove2", [(0.72, 0.4), (1.6, 0.4), (1.6, 1.3), (0.72, 1.3)], 0.2, TIP_X - 0.8, M["key_e"]); boolean(k, gr2)
    bv = k.modifiers.new("bev", "BEVEL"); bv.width = 0.12; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40)
    try: bv.harden_normals = True
    except Exception: pass
    smooth_by_angle(k, 40)
    return k


def build_pin(r, L, m, tip, name):
    """pin along +z from 0 to L; key pins get a rounded tip at z = 0 (radius 1.6 mm), drivers small chamfers"""
    prof = []
    if tip:
        for a in np.linspace(0, math.asin(r * 0.97 / 1.6), 12): prof.append((1.6 * math.sin(a), 1.6 * (1 - math.cos(a))))
        prof.append((r, prof[-1][1] + 0.15))
    else:
        prof += [(0.0, 0.0), (r - 0.18, 0.0), (r, 0.18)]
    prof += [(r, L - 0.18), (r - 0.18, L), (0.0, L)]
    bm = bmesh.new(); segs = 40; rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; rings.append([bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)) for rr, z in prof])
    n = len(prof)
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % segs]
        for i in range(n - 1): bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


SPP = [3]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; sc.cycles.use_light_tree = False
    sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 2.0; sc.render.motion_blur_position = "CENTER"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 1.0; sc.view_settings.exposure = 0.45
    M = dict(shell=mat("shell", "#A3A9AD", 1.0, 0.50, bump=0.04, bscale=4000, bdist=0.00002),
             shell_d=mat("shell_d", "#8E959A", 1.0, 0.55),
             cut=mat("cut", "#C9CBC7", 0.85, 0.62, bump=0.10, bscale=9000, bdist=0.00002),
             plug=mat("plug", "#C59A52", 1.0, 0.48, bump=0.04, bscale=4000, bdist=0.00002),
             cut_b=mat("cut_b", "#DDBE84", 0.85, 0.62, bump=0.10, bscale=9000, bdist=0.00002),
             cam=mat("cam", "#7F868B", 1.0, 0.52),
             key=mat("key", "#A9ADA8", 1.0, 0.42, bump=0.03, bscale=5000, bdist=0.00002), key_e=mat("key_e", "#8E928D", 1.0, 0.55),
             kpin=mat("kpin", "#D8A34A", 1.0, 0.45), dpin=mat("dpin", "#34495E", 0.6, 0.50), spring=mat("spring", "#A3A9AD", 1.0, 0.45),
             shear=mat("shear", "#328F83", 0.0, 0.55), floor=mat("floor", "#D8CFBF", 0.0, 0.70, bump=0.15, bscale=40, bdist=0.0008))
    em = M["shear"].node_tree.nodes["Principled BSDF"]; em.inputs["Emission Color"].default_value = (*hexcol("#328F83"), 1); em.inputs["Emission Strength"].default_value = 0.6
    # table under the lock (soft contact shadow), and under the hook keys
    nt = M["floor"].node_tree; b = nt.nodes["Principled BSDF"]; cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = 8.0; mr.inputs[2].default_value = 40.0; nt.links.new(cd.outputs["View Distance"], mr.inputs[0])
    fm = nt.nodes.new("ShaderNodeMix"); fm.data_type = "RGBA"; fm.inputs[6].default_value = (*hexcol("#D8CFBF"), 1); fm.inputs[7].default_value = (*hexcol("#E8E8E3"), 1)
    nt.links.new(mr.outputs[0], fm.inputs[0]); nt.links.new(fm.outputs[2], b.inputs["Base Color"])
    # studio sweep (cyclorama): table top that curves up into a back wall 0.5 m behind -> no horizon line in any shot
    prof = [(-4000.0, -16.0), (300.0, -16.0)] + [(300.0 + 350 * math.sin(a), -16.0 + 350 * (1 - math.cos(a))) for a in np.linspace(0.05, math.pi / 2, 24)] + [(650.0, 4000.0)]
    vs, fs = [], []
    for x in (-4000.0, 4000.0):
        for y, z in prof: vs.append((x * MM, y * MM, z * MM))
    n = len(prof); fs = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    fl = mesh_obj("sweep", vs, fs, M["floor"], smooth=True)
    HOUSE = link(bpy.data.objects.new("HOUSE", None)); HOUSE.scale = (MM,) * 3
    PLUG = link(bpy.data.objects.new("PLUG", None)); PLUG.scale = (MM,) * 3; PLUG.rotation_mode = "XYZ"
    house = build_housing(M, HOUSE); plug = build_plug(M, PLUG)
    keys = {"wrong": build_key(M, WRONG, "key_wrong"), "right": build_key(M, RIGHT, "key_right")}
    for k in keys.values(): k.parent = PLUG
    fkeys = []
    for nm in ("wrong", "right"):
        o = link(bpy.data.objects.new("float_" + nm, keys[nm].data)); o.scale = (MM,) * 3; o.rotation_mode = "XYZ"
        for md in keys[nm].modifiers:
            m2 = o.modifiers.new(md.name, md.type)
            for a in ("width", "segments", "limit_method", "angle_limit", "harden_normals"):
                try: setattr(m2, a, getattr(md, a))
                except Exception: pass
        fkeys.append(o)
    kp = [build_pin(PIN_R, KEYPIN_L[i], M["kpin"], True, f"kp{i}") for i in range(5)]
    dp = [build_pin(PIN_R, DRV_L, M["dpin"], False, f"dp{i}") for i in range(5)]
    for o in kp: o.parent = PLUG
    for o in dp: o.parent = HOUSE
    springs = []
    for i in range(5):
        cu = bpy.data.curves.new(f"spr{i}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.17; cu.bevel_resolution = 3
        o = link(bpy.data.objects.new(f"spr{i}", cu)); o.data.materials.append(M["spring"]); o.parent = HOUSE; springs.append(o)
    # shear line marker: thin teal bar along the plug top, just in front of the cut face (only from 'this line' on)
    shear = box(-0.6, PLUG_L + 0.6, -1.75, -1.60, RP - 0.06, RP + 0.06, M["shear"], "shear"); shear.parent = HOUSE
    KEY = rk.area_light(sc, (0, -1, 1), 46, 6.0, (0, 0, 0)); FILL = rk.area_light(sc, (0, -1, 1), 16, 8.0, (0, 0, 0)); RIM = rk.area_light(sc, (0, -1, 1), 34, 5.0, (0, 0, 0))
    for o, c in ((KEY, (1.0, 0.975, 0.95)), (FILL, (0.94, 0.97, 1.0)), (RIM, (1, 1, 1))): o.data.color = c; o.data.shape = "DISK"
    camo = rk.camera(sc, (0, -2, 0.4), (0, 0, 0.3), 50); camo.rotation_mode = "QUATERNION"; camo.data.sensor_fit = "VERTICAL"; camo.data.sensor_height = 24.0
    camo.data.clip_start = 0.05; camo.data.clip_end = 500; camo.data.dof.use_dof = True
    lockset = house + plug + list(keys.values()) + kp + dp + springs + [shear]

    def place_lights(c, scale=1.0):
        c = V(c)
        for o, off in ((KEY, (-9, -12, 14)), (FILL, (13, -10, 5)), (RIM, (5, 13, 12))):
            o.location = c + V(off) * scale; rk.look_at(o, c)

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def keyit(o, f, locs=None, rots=None, scales=None):
        o.animation_data_clear()
        for j, df in enumerate((-1, 0, 1)):
            if locs: o.location = locs[j]; o.keyframe_insert("location", frame=f + df)
            if rots: o.rotation_euler = rots[j]; o.keyframe_insert("rotation_euler", frame=f + df)

    def helix(cu, z0, z1, turns=9.0, r=1.15):
        cu.splines.clear(); n = int(turns * 24) + 1; sp = cu.splines.new("POLY"); sp.points.add(n - 1 + 2)
        pts = [(r, 0, z0)]
        for j in range(n):
            u = j / (n - 1); a = 2 * math.pi * turns * u; pts.append((r * math.cos(a), r * math.sin(a), z0 + 0.17 + (z1 - z0 - 0.34) * u))
        pts.append((r, 0, z1)); arr = np.array([(*p, 1.0) for p in pts], np.float32); sp.points.foreach_set("co", arr.ravel())

    def update(t, f):
        k = shot(t); ex = 1 / 240
        for o in fkeys: o.hide_render = k != 0
        for o in lockset: o.hide_render = k == 0
        if k == 0:
            for j, o in enumerate(fkeys):
                st = [float_keys(t + dt)[j] for dt in (-ex, 0, ex)]
                keyit(o, f, [tuple(c * MM for c in s[0]) for s in st], [s[1] for s in st])
            c = KEYS_AT; place_lights((c[0] * MM, 0, c[2] * MM), 1.25)
        else:
            keyit(PLUG, f, None, [(math.radians(plug_angle(t + dt)), 0, 0) for dt in (-ex, 0, ex)])
            ks = {w: i for w, i in keys_state(t)}
            for nm, o in keys.items():
                if nm not in ks: o.hide_render = True; continue
                o.hide_render = False
                st = [dict(keys_state(t + dt)).get(nm, ks[nm]) for dt in (-ex, 0, ex)]
                keyit(o, f, [(-s, 0, 0) for s in st])
            S = [stacks(t + dt) for dt in (-ex, 0, ex)]
            for i in range(5):
                keyit(kp[i], f, [(XP[i], 0, s[i][0]) for s in S])
                keyit(dp[i], f, [(XP[i], 0, s[i][2]) for s in S])
                helix(springs[i].data, S[1][i][3], CH_TOP); springs[i].location = (XP[i], 0, 0)
            shear.hide_render = not (t >= VOICE[2] + 5.9 and t < SB[6])
            place_lights((1.2, 0, 0.5), 1.0)
        (loc, tgt), lens, Nf = cam(t)
        cst = [cam(t + dt)[0] for dt in (-ex, 0, ex)]
        camo.animation_data_clear(); camo.data.lens = lens
        for df, (l_, t_) in zip((-1, 0, 1), cst):
            l_ = tuple(c * MM for c in l_); t_ = tuple(c * MM for c in t_)
            camo.location = l_; camo.rotation_quaternion = aim(l_, t_); camo.keyframe_insert("location", frame=f + df); camo.keyframe_insert("rotation_quaternion", frame=f + df)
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
