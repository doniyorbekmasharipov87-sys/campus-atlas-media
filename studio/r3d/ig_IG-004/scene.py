"""THE WHEEL SPINS FORWARDS - WHY DOES THE VIDEO SHOW IT GOING BACKWARDS? Campus Atlas Instagram Reel IG-004. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps. World unit = 1 m, z up; the car drives along +x, wheel axle along y, camera on the -y side.
Front wheel of a compact car: tyre 205/55 R16 (rolling radius 0.316 m), 16-inch 5-spoke alloy (5 x 114.3 bolt circle), vented brake disc,
fixed brake caliper, wheel arch cut into a dark-blue body side, asphalt road with dashed lane line. The car and camera stand still in x and the
road slides by (same relative motion). Every frame is a render of the true state at its own instant = the camera's sampling; a 1/1000 s
shutter gives the real (small) blur from keyframes at frame -1 / +1 = true states at t -/+ 1/2000 s.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix

YF = -0.085                      # y of the wheel's outer face plane (spoke faces), tyre outer sidewall at about -0.10


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, coat=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if coat:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.45
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lathe(name, prof, segs, m, smooth=True, closed=True):
    """revolve an (r, y) profile about the y axis -> mesh in the xz plane"""
    bm = bmesh.new(); ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.sin(a), y, r * math.cos(a))) for r, y in prof])
    n = len(prof); last = n if closed else n - 1
    for k in range(segs):
        A, B = ring[k], ring[(k + 1) % segs]
        for i in range(last):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    me.materials.append(m); return link(bpy.data.objects.new(name, me))


def cyl(r, p0, p1, m, verts=24, name="cyl"):
    p0, p1 = V(p0), V(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(p0 + p1) / 2); o = bpy.context.active_object; o.name = name
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(m); bpy.ops.object.shade_smooth()
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; return o


def onemat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0


def apply_mods(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)


def spoke_mesh(name, phi, m, w0=0.062, w1=0.058, r0=0.072, r1=0.200, n=14):
    """one alloy spoke: tapered, dished (face sinks 14 mm mid-span), rounded edges; phi = angle from top, clockwise seen from -y"""
    bm = bmesh.new(); rings = []
    for i in range(n + 1):
        s = i / (n - 1 + 1); r = lerp(r0, r1, s); w = lerp(w0, w1, s) * (1 - 0.30 * math.sin(math.pi * s) ** 1.5) * (1 + 0.35 * s ** 6); yf = YF + 0.014 * math.sin(math.pi * s) ** 0.8 + 0.006 * s
        yb = yf + 0.030; hw = w / 2
        # cross-section: front face slightly crowned, chamfered edges
        sec = [(-hw, yb), (-hw, yf + 0.006), (-hw * 0.82, yf), (0, yf - 0.002), (hw * 0.82, yf), (hw, yf + 0.006), (hw, yb)]
        rings.append([bm.verts.new((u, y_, r)) for u, y_ in sec])
    k = len(rings[0])
    for i in range(n):
        A, B = rings[i], rings[i + 1]
        for j in range(k):
            bm.faces.new((A[j], A[(j + 1) % k], B[(j + 1) % k], B[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = link(bpy.data.objects.new(name, me))
    md = o.modifiers.new("sub", "SUBSURF"); md.levels = 1; md.render_levels = 2
    o.rotation_euler = (0, math.radians(phi), 0); return o


def build_wheel(M, nsp):
    parts, sp = [], []
    # tyre 205/55 R16: bead r 0.2032, tread r 0.316, section 205 mm (y -0.1025..0.1025, outer side at -y), 4 tread grooves
    prof = []
    for u in np.linspace(0, 1, 26):                    # outer sidewall: bead -> shoulder
        r = lerp(0.2085, 0.300, u); prof.append((r, -0.088 - 0.016 * math.sin(math.pi * min(1, u * 1.15)) ** 0.7))
    tread = [(0.306, -0.099), (0.3135, -0.094), (0.316, -0.088)]
    for g in (-0.055, -0.020, 0.020, 0.055):           # grooves 9 mm wide, 7 mm deep
        tread += [(0.316, g - 0.0065), (0.309, g - 0.0045), (0.309, g + 0.0045), (0.316, g + 0.0065)]
    tread += [(0.316, 0.088), (0.3135, 0.094), (0.306, 0.099)]
    inner = [(lerp(0.300, 0.2085, u), 0.088 + 0.016 * math.sin(math.pi * min(1, (1 - u) * 1.15)) ** 0.7) for u in np.linspace(0, 1, 18)]
    prof += tread + inner + [(0.2040, 0.080), (0.2040, -0.080)]
    parts.append(lathe("tyre", prof, 288, M["tyre"]))
    # alloy rim: outer lip (machined), barrel, inner flange
    rp = [(0.2035, 0.090), (0.2150, 0.093), (0.2165, 0.083), (0.2040, 0.078), (0.1950, 0.070), (0.1930, 0.010), (0.1900, -0.040), (0.1960, -0.068),
          (0.2045, -0.078), (0.2170, -0.084), (0.2185, -0.093), (0.2120, -0.098), (0.2010, -0.094), (0.1960, -0.088), (0.1870, -0.080), (0.1840, -0.060),
          (0.1840, 0.060), (0.1890, 0.070), (0.1980, 0.088)]
    parts.append(lathe("rim", rp, 192, M["alloy"]))
    # centre disc with bolt pockets, centre cap
    hp = [(0.0, YF - 0.010), (0.028, YF - 0.009), (0.031, YF - 0.004), (0.036, YF - 0.002), (0.080, YF + 0.002), (0.084, YF + 0.010), (0.080, YF + 0.040), (0.0, YF + 0.040)]
    parts.append(lathe("hubface", hp, 96, M["alloy"]))
    parts.append(lathe("cap", [(0.0, YF - 0.0135), (0.020, YF - 0.0125), (0.0265, YF - 0.0095), (0.0270, YF - 0.004), (0.0, YF - 0.004)], 64, M["cap"]))
    for k in range(5):                                  # lug nuts on the 114.3 mm bolt circle, between the spokes
        a = math.radians(72 * k + 36); d = V((math.sin(a), 0, math.cos(a)))
        parts.append(cyl(0.0110, d * 0.05715 + V((0, YF - 0.012, 0)), d * 0.05715 + V((0, YF + 0.004, 0)), M["nut"], 6, "nut"))
    for k in range(nsp):
        o = spoke_mesh(f"spoke{k}", 360 * k / nsp, M["alloy"]); sp.append(o)
    # tyre valve between spoke 0 and 1, near the lip
    a = math.radians(180 / nsp + 8); d = V((math.sin(a), 0, math.cos(a)))
    parts.append(cyl(0.0042, d * 0.192 + V((0, -0.086, 0)), d * 0.192 + V((0, -0.100, 0)), M["valve"], 16, "valve"))
    w = join(parts, "wheel"); w.rotation_mode = "XYZ"; w.location = (0, 0, RT - 0.004)
    for o in sp: apply_mods(o)
    for o in sp:
        o.parent = w; o.location = (0, 0, 0)
    return w, sp


def build_static(M):
    parts = []
    # vented brake disc (does turn, joined to the wheel later) and fixed caliper
    disc = lathe("disc", [(0.075, 0.020), (0.140, 0.020), (0.140, 0.048), (0.075, 0.048)], 128, M["disc"])
    disc.location = (0, 0, RT - 0.004)
    cal = cyl(0.040, (0, 0.005, 0), (0, 0.060, 0), M["caliper"], 32, "cal"); cal.scale = (1.0, 1.0, 1.0)
    bpy.ops.mesh.primitive_cube_add(size=1); cb = bpy.context.active_object; cb.scale = (0.11, 0.050, 0.060)
    bv = cb.modifiers.new("b", "BEVEL"); bv.width = 0.012; bv.segments = 4; cb.data.materials.append(M["caliper"])
    a = math.radians(-118); cb.location = (0.128 * math.sin(a), 0.034, RT + 0.128 * math.cos(a)); cb.rotation_euler = (0, a, 0); bpy.ops.object.shade_smooth()
    apply_mods(cb); bpy.data.objects.remove(cal)
    # body side with wheel arch (boolean), wheel-arch liner, sill
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.80, 0.60, 0.62)); body = bpy.context.active_object; body.scale = (3.4, 1.40, 0.86)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.372, depth=3, vertices=160, location=(0, 0, RT), rotation=(math.pi / 2, 0, 0)); cutter = bpy.context.active_object
    bo = body.modifiers.new("arch", "BOOLEAN"); bo.object = cutter; bo.operation = "DIFFERENCE"
    bv = body.modifiers.new("bev", "BEVEL"); bv.width = 0.06; bv.segments = 6; bv.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = body; apply_mods(body); bpy.data.objects.remove(cutter); onemat(body, M["paint"])
    bpy.ops.object.shade_smooth()
    try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    except Exception: pass
    # arch lip trim (dark grey plastic) and liner
    lip = lathe("lip", [(0.372, -0.100), (0.392, -0.104), (0.392, -0.084), (0.372, -0.080)], 160, M["trim"])
    lip.location = (0, 0, RT)
    liner = lathe("liner", [(0.366, -0.040), (0.366, 0.30), (0.360, 0.30), (0.360, -0.040)], 160, M["liner"]); liner.location = (0, 0, RT)
    # remove the part of lip / liner below the body (cut at z < 0.18 local road clearance)
    for o in (lip, liner):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.5 + 0.17)); cc = bpy.context.active_object; cc.scale = (2, 2, 1.0)
        b2 = o.modifiers.new("cut", "BOOLEAN"); b2.object = cc; b2.operation = "DIFFERENCE"; apply_mods(o); bpy.data.objects.remove(cc); onemat(o, o.data.materials[0])
    # side window glass and a crease line on the door
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.0, 0.62, 1.30)); gl = bpy.context.active_object; gl.scale = (2.2, 1.2, 0.36); gl.data.materials.append(M["glass"])
    gb = gl.modifiers.new("b", "BEVEL"); gb.width = 0.04; gb.segments = 4; apply_mods(gl)
    det = []
    # door seam behind the arch, shoulder crease, sill, wheel-well back wall
    for loc, sc_ in (((-0.62, -0.1035, 0.66), (0.006, 0.004, 0.80)), ((-0.8, -0.1035, 0.93), (3.3, 0.004, 0.008)), ((-1.45, -0.112, 0.215), (2.0, 0.03, 0.05))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.scale = sc_; o.data.materials.append(M["seam"]); det.append(o)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.33, 0.45)); o = bpy.context.active_object; o.scale = (0.9, 0.02, 0.6); o.data.materials.append(M["liner"]); det.append(o)
    return [disc, cb, body, lip, liner, gl] + det, disc


def road_mat():
    m = bpy.data.materials.new("road"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    b.inputs["Roughness"].default_value = 0.70
    tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs[0])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40.0; nz.inputs["Detail"].default_value = 10; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol("#5F6466"), 1); cr.color_ramp.elements[1].color = (*hexcol("#80858A"), 1); nt.links.new(nz.outputs["Fac"], cr.inputs[0])
    vz = N("ShaderNodeTexVoronoi"); vz.inputs["Scale"].default_value = 260.0; nt.links.new(tc.outputs["Object"], vz.inputs["Vector"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45; bp.inputs["Distance"].default_value = 0.002; nt.links.new(vz.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    # dashed lane line 0.55 m in front of the tyre (y = -0.70, 12 cm wide, 3 m dash / 6 m gap) + solid edge line behind (hidden by the car)
    dy = N("ShaderNodeMath"); dy.operation = "SUBTRACT"; dy.inputs[1].default_value = -0.46; nt.links.new(sx.outputs[1], dy.inputs[0])
    ay = N("ShaderNodeMath"); ay.operation = "ABSOLUTE"; nt.links.new(dy.outputs[0], ay.inputs[0])
    iy = N("ShaderNodeMath"); iy.operation = "LESS_THAN"; iy.inputs[1].default_value = 0.06; nt.links.new(ay.outputs[0], iy.inputs[0])
    hx = N("ShaderNodeMath"); hx.operation = "DIVIDE"; hx.inputs[1].default_value = 3.6; nt.links.new(sx.outputs[0], hx.inputs[0])
    fx = N("ShaderNodeMath"); fx.operation = "FRACT"; nt.links.new(hx.outputs[0], fx.inputs[0])
    ix = N("ShaderNodeMath"); ix.operation = "LESS_THAN"; ix.inputs[1].default_value = 1 / 3; nt.links.new(fx.outputs[0], ix.inputs[0])
    dm = N("ShaderNodeMath"); dm.operation = "MULTIPLY"; nt.links.new(iy.outputs[0], dm.inputs[0]); nt.links.new(ix.outputs[0], dm.inputs[1])
    pm = N("ShaderNodeMix"); pm.data_type = "RGBA"; pm.inputs[7].default_value = (*hexcol("#E4E4DE"), 1); nt.links.new(cr.outputs[0], pm.inputs[6]); nt.links.new(dm.outputs[0], pm.inputs[0])
    # haze into the light studio background with distance
    cd = N("ShaderNodeCameraData"); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = 7.0; mr.inputs[2].default_value = 26.0
    nt.links.new(cd.outputs["View Distance"], mr.inputs[0]); fm = N("ShaderNodeMix"); fm.data_type = "RGBA"; fm.inputs[7].default_value = (*hexcol("#E8E8E3"), 1)
    nt.links.new(pm.outputs[2], fm.inputs[6]); nt.links.new(mr.outputs[0], fm.inputs[0]); nt.links.new(fm.outputs[2], b.inputs["Base Color"])
    return m


SPP = [2]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 1
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 2.0; sc.render.motion_blur_position = "CENTER"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.80
    M = dict(tyre=mat("tyre", "#33383C", 0.0, 0.66, bump=0.25, bscale=900, bdist=0.0002), alloy=mat("alloy", "#A3A9AD", 1.0, 0.45, bump=0.03, bscale=2500, coat=0.3),
             cap=mat("cap", "#34495E", 0.3, 0.45), nut=mat("nut", "#8E959A", 1.0, 0.45), valve=mat("valve", "#3A3F44", 0.0, 0.6),
             disc=mat("disc", "#7F868B", 1.0, 0.55, bump=0.10, bscale=600), caliper=mat("caliper", "#8E959A", 0.6, 0.55),
             paint=mat("paint", "#34495E", 0.35, 0.45, coat=0.5), trim=mat("trim", "#4A5056", 0.0, 0.62), liner=mat("liner", "#2C3135", 0.0, 0.80, bump=0.4, bscale=200),
             glass=mat("glass", "#5E6B75", 0.3, 0.22), seam=mat("seam", "#25303A", 0.0, 0.6), gold=mat("gold", "#D8A34A", 0.6, 0.45, coat=0.3), red=mat("red", "#B94B42", 0.3, 0.50, coat=0.3))
    road = bpy.data.objects.new("road", bpy.data.meshes.new("road")); link(road)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0); bm.to_mesh(road.data); bm.free()
    road.data.transform(Matrix.Diagonal((1000, 60, 1, 1))); road.data.materials.append(road_mat())
    W5, SP5 = build_wheel(M, 5); W6, SP6 = build_wheel(M, 6)
    static, disc = build_static(M)
    for w in (W5, W6):
        try: w.cycles.motion_steps = 3
        except Exception: pass

    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; return o
    KEY = alight(90, 1.8, (1.0, 0.975, 0.95)); FILL = alight(30, 2.4, (0.94, 0.97, 1.0)); RIM = alight(55, 1.4, (1.0, 1.0, 1.0))
    for o, off in ((KEY, (-1.3, -1.9, 1.9)), (FILL, (1.9, -1.5, 0.7)), (RIM, (0.9, 1.0, 2.2))):
        o.location = V((0, 0, RT)) + V(off); rk.look_at(o, (0, 0, RT))
    cam = rk.camera(sc, (0, -2, 0.4), (0, 0, 0.3), 35); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 400; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def key3(o, path, vals, f):
        o.animation_data_clear()
        for df, v in zip((-1, 0, 1), vals):
            setattr(o, path, v); o.keyframe_insert(path, frame=f + df)

    def update(t, f):
        k = shot(t); X, kmh, he, nsp, slow = state(t)
        W, SP = (W6, SP6) if nsp == 6 else (W5, SP5)
        for w_, sp_ in ((W5, SP5), (W6, SP6)):
            hid = w_ is not W; w_.hide_render = hid
            for o in sp_: o.hide_render = hid
        # spoke colours: gold spoke 0 + red spoke 4 only in the explanation and the true-motion proof
        mark = (k == 2) or (k == 3 and t > SLOW3)
        for i, o in enumerate(SP5):
            o.data.materials[0] = M["gold"] if (mark and i == 0) else (M["red"] if (k == 2 and i == 4 and t >= 18.2 + 1.0) else M["alloy"])
        v = kmh / 3.6
        ths = []
        for dtau in (-he, 0.0, he):
            ths.append(math.radians(wheel_angle(t) + 360.0 * v * dtau / C))
        key3(W, "rotation_euler", [(0, a, 0) for a in ths], f)
        key3(disc, "rotation_euler", [(0, a, 0) for a in ths], f)
        # road slides by -X (procedural texture in object space, plane 2 km long)
        xs = [-(X + v * dtau) for dtau in (-he, 0.0, he)]
        key3(road, "location", [(xx, 0, 0) for xx in xs], f)
        (loc, tgt), lens, fs = cam_at(t)
        cam.animation_data_clear(); cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = fs
        sc.cycles.samples = SPP[0]
        sc.frame_set(f)
    return sc, update, dict(cam=cam)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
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
