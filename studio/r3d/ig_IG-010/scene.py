"""WHY IS THERE A BEND UNDER EVERY SINK? Campus Atlas Instagram Reel IG-010. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920, 60 fps.
Bathroom sink in a full cutaway on the plane y = 0 (camera on the -y side): ceramic basin in a stone counter, chrome faucet (not cut, behind),
chrome drain + tailpiece + 1 1/2-inch P-trap (40 mm OD, 35 mm ID) with slip nuts, horizontal arm into a grey PVC stack with a tee;
cut faces of the pipe walls in #D8A34A. Water = boolean of the pipe interior with level boxes driven by motion.py (two legs, slosh),
a flowing layer in the arm, a falling stream in the tailpiece and from the faucet, a swirling layer in the basin. A gold ring is dropped and
ends in the bottom of the U. Straight-pipe comparison = the same sink with the trap swapped for a straight drain.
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


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, coat=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.4
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def water_mat(name, flow=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    b.inputs["Base Color"].default_value = (*hexcol("#7FB0D6"), 1); b.inputs["Roughness"].default_value = 0.12; b.inputs["IOR"].default_value = 1.33
    b.inputs["Transmission Weight"].default_value = 0.55; b.inputs["Coat Weight"].default_value = 0.0
    b.inputs["Subsurface Weight"].default_value = 0.0
    if flow:   # streaks that move with the water (mapping offset animated per frame)
        tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90; nz.inputs["Detail"].default_value = 4
        mp.inputs["Scale"].default_value = (1.0, 1.0, 0.18); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = (*hexcol("#7FB0D6"), 1); cr.color_ramp.elements[1].color = (*hexcol("#E6F0F6"), 1)
        nt.links.new(nz.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
        bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        m["mapping"] = mp.name
    return m


def cutbox():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.5, 0.5)); c = bpy.context.active_object; c.scale = (6, 1, 6); c.hide_render = True; c.hide_viewport = True; c.name = "CUT"; return c


def apply_mods(o):
    bpy.ops.object.select_all(action="DESELECT"); o.hide_viewport = False; o.select_set(True); bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)


def cut(o, CUT, cutmat=None, keep=False):
    """remove the y<0 half; faces lying on the cut plane get cutmat"""
    b = o.modifiers.new("cut", "BOOLEAN"); b.object = CUT; b.operation = "DIFFERENCE"; b.solver = "EXACT"
    if keep: return o
    apply_mods(o)
    if cutmat is not None:
        o.data.materials.append(cutmat); k = len(o.data.materials) - 1
        for p in o.data.polygons:
            if abs(p.center.y) < 2e-4 and p.normal.y < -0.9: p.material_index = k
    return o


def curve_tube(name, pts, r, caps=False, res=24):
    """pts = list of (x, z) at y = 0 -> tube mesh (bevelled poly curve)"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res // 4; cu.use_fill_caps = caps
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts): sp.points[i].co = (x, 0, z, 1)
    o = link(bpy.data.objects.new(name, cu)); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH"); o = bpy.context.active_object
    for p in o.data.polygons: p.use_smooth = True
    return o


def pipe(name, pts, ro, ri, m, CUT, cm):
    o = curve_tube(name, pts, ro); o.data.materials.append(m)
    s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = ro - ri; s.offset = -1; s.use_even_offset = True
    apply_mods(o); return cut(o, CUT, cm)


def ring_at(name, x, z, ro, h, m, CUT, cm, axis="z"):
    """slip nut / coupling: short thick ring around a pipe (axis z or x)"""
    bpy.ops.mesh.primitive_cylinder_add(radius=ro, depth=h, vertices=64, location=(x, 0, z)); o = bpy.context.active_object; o.name = name
    if axis == "x": o.rotation_euler = (0, math.pi / 2, 0)
    bpy.ops.mesh.primitive_cylinder_add(radius=RO - 0.0005, depth=h * 1.2, vertices=64, location=(x, 0, z)); h_ = bpy.context.active_object
    if axis == "x": h_.rotation_euler = (0, math.pi / 2, 0)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.0015; bv.segments = 2
    b = o.modifiers.new("h", "BOOLEAN"); b.object = h_; b.operation = "DIFFERENCE"; apply_mods(o); bpy.data.objects.remove(h_)
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return cut(o, CUT, cm)


def lathe(name, prof, segs, m, sy=1.0):
    bm = bmesh.new(); ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.cos(a), sy * r * math.sin(a), z)) for r, z in prof])
    n = len(prof)
    for k in range(segs):
        A, B = ring[k], ring[(k + 1) % segs]
        for i in range(n - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); return link(bpy.data.objects.new(name, me))


def bowl_z(r): return ZDRAIN + 0.135 * (max(r, 0.018) / 0.21) ** 2.2


def build_trap_paths():
    tp = [(0.0, 0.668), (0.0, ZB)] + [(XL + RB + RB * math.cos(a), ZB + RB * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 48)][1:]
    tp += [(XR, ZC2)] + [(XC2 + RB2 * math.cos(a), ZC2 + RB2 * math.sin(a)) for a in np.linspace(math.pi, math.pi / 2, 24)][1:] + [(XSTK - 0.026, ZARM)]
    sp = [(0.0, 0.668), (0.0, ZARM + 0.04)] + [(0.04 + 0.04 * math.cos(a), ZARM + 0.04 + 0.04 * math.sin(a)) for a in np.linspace(math.pi, 1.5 * math.pi, 20)][1:] + [(XSTK - 0.026, ZARM)]
    return tp, sp


SPP = [2]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 3; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.85
    M = dict(chrome=mat("chrome", "#A3A9AD", 1.0, 0.45, bump=0.02, bscale=1500, coat=0.25), cutm=mat("cut", "#D8A34A", 0.0, 0.55),
             ceramic=mat("ceramic", "#EDEDE8", 0.0, 0.45, coat=0.3), stone=mat("stone", "#C9CBC7", 0.0, 0.62, bump=0.15, bscale=120), stonecut=mat("stonecut", "#B8BBB6", 0.0, 0.65),
             pvc=mat("pvc", "#C9CBC7", 0.0, 0.55), pvccut=mat("pvccut", "#D8A34A", 0.0, 0.6), wall=mat("wall", "#D8CFBF", 0.0, 0.70), tile=mat("tile", "#E8E8E3", 0.0, 0.55),
             gold=mat("gold", "#D8A34A", 1.0, 0.32), dark=mat("dark", "#34495E", 0.0, 0.6), nut=mat("nut", "#8E959A", 1.0, 0.5), nutcut=mat("nutcut", "#6E767C", 0.3, 0.6))
    WF = water_mat("waterflow", True); WS = water_mat("water", False); SWM = water_mat("swirlflow", True)
    SWM.node_tree.nodes[SWM["mapping"]].inputs["Scale"].default_value = (1.0, 0.15, 1.0)
    CUT = cutbox()
    trap_pts, str_pts = build_trap_paths()
    # ---- trap version
    trap = [pipe("trap", trap_pts, RO, RI, M["chrome"], CUT, M["cutm"])]
    trap += [ring_at("nutA", 0.0, 0.662, 0.0255, 0.022, M["nut"], CUT, M["nutcut"]), ring_at("nutB", XR, ZC2 - 0.005, 0.0255, 0.022, M["nut"], CUT, M["nutcut"]),
             ring_at("nutC", XC2 + 0.03, ZARM, 0.0255, 0.022, M["nut"], CUT, M["nutcut"], "x")]
    # ---- straight version (comparison)
    strv = [pipe("straight", str_pts, RO, RI, M["chrome"], CUT, M["cutm"]), ring_at("nutS1", 0.0, 0.662, 0.0255, 0.022, M["nut"], CUT, M["nutcut"]),
            ring_at("nutS2", 0.10, ZARM, 0.0255, 0.022, M["nut"], CUT, M["nutcut"], "x")]
    # ---- drain body + flange (both versions)
    drain = pipe("drainbody", [(0.0, ZDRAIN + 0.003), (0.0, 0.655)], 0.0215, 0.0185, M["chrome"], CUT, M["cutm"])
    fl = lathe("flange", [(0.0185, ZDRAIN + 0.006), (0.030, ZDRAIN + 0.004), (0.034, ZDRAIN + 0.0005), (0.0185, ZDRAIN - 0.001)], 96, M["chrome"]); cut(fl, CUT, M["cutm"])
    # ---- stack (PVC 2-inch, tee at the arm)
    stack = pipe("stack", [(XSTK, 0.10), (XSTK, 1.30)], 0.030, 0.0265, M["pvc"], CUT, M["pvccut"])
    teeo = pipe("tee", [(XSTK - 0.052, ZARM), (XSTK - 0.024, ZARM)], 0.0245, RO + 0.0005, M["pvc"], CUT, M["pvccut"])
    hub = pipe("hub", [(XSTK, ZARM - 0.04), (XSTK, ZARM + 0.04)], 0.0335, 0.0300, M["pvc"], CUT, M["pvccut"])
    # ---- basin (elliptic, cut), counter, faucet
    prof = [(0.0185, bowl_z(0.0185))] + [(r, bowl_z(r)) for r in np.linspace(0.03, 0.21, 22)] + [(0.222, 0.866), (0.245, 0.868), (0.252, 0.862)]
    outer = [(r + 0.012, z - 0.012) for r, z in prof[::-1][3:]]
    bp = prof + [(0.252, 0.855)] + outer + [(0.0185 + 0.004, ZDRAIN - 0.012)]
    basin = lathe("basin", bp + [bp[0]], 160, M["ceramic"], sy=0.78); cut(basin, CUT, M["stonecut"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.05, 0.20, 0.845)); ctr = bpy.context.active_object; ctr.scale = (1.4, 0.80, 0.03)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.232, depth=0.2, vertices=128, location=(0, 0, 0.85)); hole = bpy.context.active_object; hole.scale = (1, 0.78, 1)
    b = ctr.modifiers.new("h", "BOOLEAN"); b.object = hole; b.operation = "DIFFERENCE"; bv = ctr.modifiers.new("bv", "BEVEL"); bv.width = 0.004; bv.segments = 3
    ctr.data.materials.append(M["stone"]); apply_mods(ctr); bpy.data.objects.remove(hole); cut(ctr, CUT, M["stonecut"])
    fau = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.027, depth=0.02, vertices=64, location=(0, 0.175, 0.870)); fau.append(bpy.context.active_object)
    fau.append(curve_tube("col", [(0, 0.86), (0, 0.985)], 0.017)); fau[-1].location = (0, 0.175, 0)
    sp = [(0.175 - 0.135 * (1 - math.cos(a)) / 1 * 0.0 - 0.135 * math.sin(a) * 0 , 0) for a in [0]]
    # spout: arc in the y-z plane from the column top towards the front, ending pointing down at y = 0.04
    cu = bpy.data.curves.new("spout", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0115; cu.bevel_resolution = 6; cu.use_fill_caps = True
    s = cu.splines.new("POLY"); pts = [(0, 0.175, 0.975)] + [(0, 0.115 - 0.06 * math.cos(a) + 0.0, 0.975 + 0.035 * math.sin(a) * 1.0) for a in np.linspace(0, math.pi * 0.62, 18)]
    pts = [(0, 0.175, 0.975)] + [(0, 0.175 - 0.07 * math.sin(a), 0.975 + 0.06 * math.sin(a) - 0.0) for a in np.linspace(0.15, math.pi / 2, 8)]
    pts += [(0, 0.105 - 0.065 * math.sin(a), 1.035 - 0.065 * (1 - math.cos(a))) for a in np.linspace(0.15, math.pi / 2, 10)]
    s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    so = link(bpy.data.objects.new("spout", cu)); bpy.ops.object.select_all(action="DESELECT"); so.select_set(True); bpy.context.view_layer.objects.active = so; bpy.ops.object.convert(target="MESH"); fau.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0125, depth=0.012, vertices=48, location=(0, 0.040, 0.972)); fau.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.205, 1.005)); lev = bpy.context.active_object; lev.scale = (0.012, 0.075, 0.008); lev.rotation_euler = (math.radians(-8), 0, 0); fau.append(lev)
    for o in fau:
        o.data.materials.clear(); o.data.materials.append(M["chrome"])
        for p in o.data.polygons: p.use_smooth = True
    SPOUT = V((0, 0.040, 0.962))
    # ---- room: back wall (tile above counter, cabinet back below), cabinet floor + side, floor of the room
    def box(loc, scl, m):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.scale = scl; o.data.materials.append(m); return o
    box((0.05, 0.62, 1.20), (1.6, 0.02, 0.68), M["tile"]); box((0.05, 0.40, 0.48), (1.4, 0.02, 0.72), M["wall"])
    box((0.05, 0.21, 0.11), (1.4, 0.40, 0.02), M["wall"]); box((-0.62, 0.21, 0.48), (0.02, 0.40, 0.72), M["wall"])
    # grout lines on the tile wall
    for zz in np.arange(0.90, 1.55, 0.15): box((0.05, 0.609, zz), (1.6, 0.002, 0.003), M["stonecut"])
    # ---- water objects
    def wtube(name, r): o = curve_tube(name, trap_pts, r, caps=True, res=24); return o
    WL = []
    for nm in ("wL", "wR", "wA"):
        o = wtube(nm, RI - 0.0006); o.data.materials.append(WF if nm == "wA" else WS)
        bpy.ops.mesh.primitive_cube_add(size=1); bx = bpy.context.active_object; bx.name = "B" + nm; bx.hide_render = True; bx.display_type = "WIRE"
        b = o.modifiers.new("lev", "BOOLEAN"); b.object = bx; b.operation = "INTERSECT"; b.solver = "EXACT"; WL.append((o, bx))
    # streams (faucet -> basin, drain -> water surface) and the swirling layer in the basin
    def stream(name):
        bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=32, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name
        o.data.materials.append(WF); bpy.ops.object.shade_smooth(); return o
    S1 = stream("tapstream"); S2 = stream("tailstream")
    b = S2.modifiers.new("cut", "BOOLEAN"); b.object = CUT; b.operation = "DIFFERENCE"
    sw = lathe("swirl", [(0.017, bowl_z(0.017) + 0.003), (0.030, bowl_z(0.030) + 0.006), (0.055, bowl_z(0.055) + 0.004), (0.075, bowl_z(0.075) + 0.0012), (0.075, bowl_z(0.075) - 0.002), (0.017, bowl_z(0.017) - 0.002), (0.017, bowl_z(0.017) + 0.003)], 96, SWM, sy=0.9)
    cut(sw, CUT, None)
    bpy.ops.mesh.primitive_torus_add(major_radius=RING_R, minor_radius=0.0021, major_segments=64, minor_segments=16); RING = bpy.context.active_object; RING.data.materials.append(M["gold"]); bpy.ops.object.shade_smooth()
    RING.rotation_mode = "XYZ"
    # ---- lights
    def alight(energy, size, col, off, tgt):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.location = V(off); rk.look_at(o, tgt); return o
    alight(120, 1.6, (1.0, 0.975, 0.95), (-0.9, -1.4, 1.5), (0.05, 0, 0.6)); alight(45, 2.2, (0.94, 0.97, 1.0), (1.3, -1.2, 0.5), (0.05, 0, 0.55))
    alight(60, 1.2, (1.0, 1.0, 1.0), (0.4, -0.4, 1.7), (0.05, 0, 0.5))
    cam = rk.camera(sc, (0, -2, 0.6), (0, 0, 0.5), 35); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 50; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    mp = WF.node_tree.nodes[WF["mapping"]]

    def update(t, f):
        st = straight(t)
        for o in trap: o.hide_render = st
        for o in strv: o.hide_render = not st
        L = levels(t)
        (oL, bL), (oR, bR), (oA, bA) = WL
        if L is None:
            for o, _ in WL: o.hide_render = True
        else:
            l1, l2, dep, front = L
            for o, _ in WL: o.hide_render = False
            bL.location = (-0.03, 0.05, (0.30 + l1) / 2); bL.scale = (0.06 + 0.0001, 0.1 - 0.0004, l1 - 0.30)
            bL.location.x = (-0.05 + 0.045) / 2; bL.scale.x = 0.095
            bR.location = ((0.045 + 0.112) / 2, 0.05, (0.30 + l2) / 2); bR.scale = (0.067, 0.1 - 0.0004, l2 - 0.30)
            if dep > 0.01 and front < 0.999:
                x0 = lerp(0.1125, XSTK - 0.03, front); zt = WEIR + 0.0015 + 0.009 * dep
                bA.location = ((x0 + XSTK) / 2, 0.05, (WEIR - 0.01 + zt) / 2); bA.scale = (XSTK - x0, 0.1 - 0.0004, zt - (WEIR - 0.01)); oA.hide_render = False
            else: oA.hide_render = True
            bL.location.y = bR.location.y = bA.location.y = 0.0502
        # ring
        rs = ring_state(t)
        if rs is None or st: RING.hide_render = True
        else:
            RING.hide_render = False; x, z, tilt, spin = rs; RING.location = (x, 0.0, z); RING.rotation_euler = (math.radians(tilt), 0, math.radians(spin))
        # faucet stream
        ss = stream_span(t); fl_ = tap_flow(t)
        if ss is None: S1.hide_render = True
        else:
            a, bb = ss; zt_ = SPOUT.z - a * (SPOUT.z - (bowl_z(0.04) + 0.002)); zb_ = SPOUT.z - bb * (SPOUT.z - (bowl_z(0.04) + 0.002))
            S1.hide_render = (zt_ - zb_) < 0.004; S1.location = (0, SPOUT.y, (zt_ + zb_) / 2); S1.scale = (0.0042, 0.0042, max(0.001, zt_ - zb_))
        ts = tail_stream(t); lv = (L[0] if L else 0.50)
        if ts < 0.02 or L is None: S2.hide_render = True
        else:
            S2.hide_render = False; ztop = 0.70; S2.location = (0.0, 0.0, (ztop + lv) / 2); S2.scale = (0.0055 * (0.4 + 0.6 * ts), 0.0055 * (0.4 + 0.6 * ts), ztop - lv)
        bw = basin_water(t); sw.hide_render = bw < 0.02; sw.scale = (1, 1, 1); sw.location = (0, 0, -0.004 * (1 - bw)); SWM.node_tree.nodes[SWM["mapping"]].inputs["Rotation"].default_value = (0, 0, -t * 4.0)
        mp.inputs["Location"].default_value = (0.0, 0.0, t * 3.5)
        (loc, tgt), lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = fs
        sc.cycles.samples = SPP[0]; sc.frame_set(f)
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
