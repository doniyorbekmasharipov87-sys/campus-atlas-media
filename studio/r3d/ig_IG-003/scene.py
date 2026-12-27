"""WHICH POINT OF A ROLLING BIKE WHEEL STANDS STILL? — Campus Atlas Instagram Reel IG-003. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920. World unit = 1 m, z up; the wheel rolls along +x, axle along y, camera on the -y side.
Road wheel 700x25C (ETRTO 25-622, outer radius 0.336 m), 24 radial spokes, gumwall tyre with one gold paint spot, dark-blue fork.
Rolling without slipping: hub x = X(tau), wheel angle about +y = X / R (top moves forward). Every frame is a real render;
motion blur (180 deg shutter, or a 1/60 s 'photo') comes from keyframes at frame -1 / +1 = the true states at t -/+ exposure/2.
Train set for the closing question: flanged steel wheel (tread r 0.46 m) on a 60 kg-class rail.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix, Euler


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lathe(name, prof, segs, m, smooth=True):
    """revolve a closed (r, y) profile about the y axis (wheel axle) -> mesh in the xz plane"""
    bm = bmesh.new(); ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.sin(a), y, -r * math.cos(a))) for r, y in prof])
    n = len(prof)
    for k in range(segs):
        A, B = ring[k], ring[(k + 1) % segs]
        for i in range(n):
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


def tyre_mat():
    """gumwall tyre: dark tread band (|normal.y| small), tan sidewalls, one gold paint spot at local angle 0 (bottom at beta = 0)"""
    m = bpy.data.materials.new("tyre"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    b.inputs["Roughness"].default_value = 0.68
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    sn = N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], sn.inputs[0])
    ab = N("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sn.outputs[1], ab.inputs[0])
    side = N("ShaderNodeMapRange"); side.inputs[1].default_value = 0.55; side.inputs[2].default_value = 0.70; nt.links.new(ab.outputs[0], side.inputs[0])
    # angle of the point around the axle: atan2(x, -z) = 0 at the local bottom
    nz = N("ShaderNodeMath"); nz.operation = "MULTIPLY"; nz.inputs[1].default_value = -1; nt.links.new(sp.outputs[2], nz.inputs[0])
    at = N("ShaderNodeMath"); at.operation = "ARCTAN2"; nt.links.new(sp.outputs[0], at.inputs[0]); nt.links.new(nz.outputs[0], at.inputs[1])
    aa = N("ShaderNodeMath"); aa.operation = "ABSOLUTE"; nt.links.new(at.outputs[0], aa.inputs[0])
    spot = N("ShaderNodeMath"); spot.operation = "LESS_THAN"; spot.inputs[1].default_value = SPOT_HALF; nt.links.new(aa.outputs[0], spot.inputs[0])
    tread = N("ShaderNodeMix"); tread.data_type = "RGBA"; tread.inputs[6].default_value = (*hexcol("#2B2F33"), 1); tread.inputs[7].default_value = (*hexcol("#B79D74"), 1)
    nt.links.new(side.outputs[0], tread.inputs[0])
    gold = N("ShaderNodeMix"); gold.data_type = "RGBA"; gold.inputs[7].default_value = (*hexcol("#D8A34A"), 1)
    nt.links.new(tread.outputs[2], gold.inputs[6]); nt.links.new(spot.outputs[0], gold.inputs[0]); nt.links.new(gold.outputs[2], b.inputs["Base Color"])
    # fine tread texture (file tread) + sidewall ribs
    nzt = N("ShaderNodeTexNoise"); nzt.inputs["Scale"].default_value = 900; bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.0002
    nt.links.new(nzt.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def build_wheel(M):
    parts = []
    # tyre: elliptical section 27 mm wide, from the rim hook (r 0.3125) to the tread (r 0.336)
    a, cy = 0.0135, R - 0.0135
    prof = [(cy + a * math.cos(u) * (1.0 if math.cos(u) > 0 else 0.85), 0.95 * a * math.sin(u)) for u in np.linspace(math.pi * 0.62, -math.pi * 0.62, 40)]
    prof = [(0.3105, prof[-1][1] * 0.8)] + [p for p in prof] + [(0.3105, prof[0][1] * 0.8)]
    prof = [(r_, -y_) for r_, y_ in prof]
    parts.append(lathe("tyre", prof, 256, M["tyre"]))
    # rim: aluminium box section 20 mm wide, 22 mm deep, with brake track
    rp = [(0.3115, -0.0098), (0.3115, 0.0098), (0.3070, 0.0100), (0.2990, 0.0098), (0.2915, 0.0070), (0.2895, 0.0030), (0.2895, -0.0030), (0.2915, -0.0070), (0.2990, -0.0098), (0.3070, -0.0100)]
    parts.append(lathe("rim", rp, 192, M["rim"]))
    # hub shell, flanges, axle end caps, quick-release lever
    hp = [(0.0060, -0.050), (0.0120, -0.050), (0.0120, -0.036), (0.0230, -0.033), (0.0235, -0.029), (0.0140, -0.027), (0.0130, -0.010), (0.0115, 0.0),
          (0.0130, 0.010), (0.0140, 0.027), (0.0235, 0.029), (0.0230, 0.033), (0.0120, 0.036), (0.0120, 0.050), (0.0060, 0.050)]
    hub = lathe("hub", hp, 64, M["hub"]); parts.append(hub)
    # 24 radial spokes, alternate sides, 2 mm, with nipples at the rim
    for k in range(24):
        ang = 2 * math.pi * (k + 0.5) / 24; s = 1 if k % 2 else -1
        d = V((math.sin(ang), 0, -math.cos(ang)))
        p0 = d * 0.0205 + V((0, s * 0.031, 0)); p1 = d * 0.2905 + V((0, s * 0.0020, 0))
        parts.append(cyl(0.0010, p0, p1, M["spoke"], 10, "spoke")); parts.append(cyl(0.0019, d * 0.2835 + V((0, s * 0.0023, 0)), d * 0.2915 + V((0, s * 0.0020, 0)), M["spoke"], 12, "nip"))
    # valve (Presta) between two spokes
    dv = V((math.sin(VALVE_A), 0, -math.cos(VALVE_A))); parts.append(cyl(0.0030, dv * 0.2895, dv * 0.268, M["valve"], 16, "valve"))
    w = join(parts, "wheel"); w.rotation_mode = "XYZ"
    # axle + QR (do not rotate) -> part of the fork object
    return w


def build_fork(M):
    parts = [cyl(0.0050, (0, -0.062, 0), (0, 0.062, 0), M["qr"], 20, "axle")]
    parts.append(cyl(0.0105, (0, -0.066, 0), (0, -0.060, 0), M["qr"], 24, "nut"))
    lv = cyl(0.0042, (0.004, -0.070, 0.002), (0.060, -0.073, 0.010), M["qr"], 16, "lever"); parts.append(lv)
    # fork legs: tapered tubes from the dropouts (y = +-0.052) to the crown, 0.385 m above the axle, crown 35 mm behind the axle
    for s_ in (-1, 1):
        p0, p1 = V((0.0, s_ * 0.052, 0.0)), V((-0.035, s_ * 0.050, 0.392)); d = p1 - p0
        bpy.ops.mesh.primitive_cone_add(radius1=0.0085, radius2=0.0135, depth=d.length, vertices=32, location=(p0 + p1) / 2); o = bpy.context.active_object
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(M["fork"]); bpy.ops.object.shade_smooth(); parts.append(o)
        parts.append(cyl(0.0100, (0, s_ * 0.052, -0.004), (0, s_ * 0.052, 0.020), M["fork"], 24, "drop"))
    crown = cyl(0.019, (-0.035, -0.066, 0.396), (-0.035, 0.066, 0.396), M["fork"], 32, "crown"); crown.scale = (1.0, 1.0, 1.0); parts.append(crown)
    parts.append(cyl(0.0140, (-0.035, 0, 0.40), (-0.165, 0, 0.92), M["fork"], 32, "steerer"))
    parts.append(cyl(0.0185, (-0.065, 0, 0.52), (-0.165, 0, 0.92), M["head"], 32, "headtube"))
    f = join(parts, "fork"); return f


def build_train(M):
    """flanged wheel (tread r 0.46, flange tip r 0.49) on a 60 kg-class rail with concrete sleepers"""
    WP = [(0.0700, -0.080), (0.1150, -0.080), (0.1150, -0.068), (0.4000, -0.030), (0.4300, -0.030), (0.4520, -0.034), (0.4600, -0.030),
          (0.4600, 0.040), (0.4655, 0.060), (0.4780, 0.066), (0.4900, 0.072), (0.4930, 0.078), (0.4880, 0.086), (0.4620, 0.090),
          (0.4300, 0.092), (0.4000, 0.088), (0.1150, 0.060), (0.1150, 0.080), (0.0700, 0.080)]
    tw = lathe("twheel", WP, 192, M["steel"])
    ax = cyl(0.080, (0, -0.085, 0), (0, 0.95, 0), M["steel_d"], 48, "taxle")
    tw = join([tw, ax], "twheel")
    # axle box (bearing housing, does not turn): housing, end cover, 6 bolt heads
    bx = [cyl(0.125, (0, -0.10, 0), (0, -0.24, 0), M["box"], 48, "abox"), cyl(0.10, (0, -0.24, 0), (0, -0.262, 0), M["box"], 48, "acover")]
    for k in range(6):
        a = 2 * math.pi * k / 6; bx.append(cyl(0.012, (0.078 * math.sin(a), -0.262, 0.078 * math.cos(a)), (0.078 * math.sin(a), -0.274, 0.078 * math.cos(a)), M["steel_d"], 6, "bolt"))
    abox = join(bx, "axlebox")
    # rail profile (y across, z up), head top at z = -0.46 -> wheel tread touches at the head centre (y = 0.0)
    RP = [(-0.075, 0), (0.075, 0), (0.075, 0.011), (0.012, 0.030), (0.008, 0.124), (0.034, 0.135), (0.036, 0.168), (0.030, 0.172), (-0.030, 0.172), (-0.036, 0.168),
          (-0.034, 0.135), (-0.008, 0.124), (-0.012, 0.030), (-0.075, 0.011)]
    bm = bmesh.new(); L0, L1 = -12.0, 40.0
    A = [bm.verts.new((L0, y, z - 0.172 - 0.46)) for y, z in RP]; B = [bm.verts.new((L1, y, z - 0.172 - 0.46)) for y, z in RP]; n = len(RP)
    for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
    bm.faces.new(A[::-1]); bm.faces.new(B)
    me = bpy.data.meshes.new("rail"); bm.to_mesh(me); bm.free(); me.materials.append(M["rail"]); rail = link(bpy.data.objects.new("rail", me))
    sl = []
    for k in range(-20, 66):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(k * 0.6, 0.30, -0.632 - 0.11)); o = bpy.context.active_object; o.scale = (0.26, 2.6, 0.22); o.data.materials.append(M["sleeper"]); sl.append(o)
    sleepers = join(sl, "sleepers")
    bpy.ops.mesh.primitive_plane_add(size=1, location=(10, 0, -0.80)); g = bpy.context.active_object; g.scale = (120, 60, 1); g.data.materials.append(M["ballast"])
    return tw, abox, [rail, sleepers, g]


SPP = [3]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 2.0; sc.render.motion_blur_position = "CENTER"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.78
    M = dict(tyre=tyre_mat(), rim=mat("rim", "#A3A9AD", 1.0, 0.45, bump=0.05, bscale=2000), hub=mat("hub", "#34495E", 0.35, 0.50),
             spoke=mat("spoke", "#B4B9BD", 1.0, 0.45), valve=mat("valve", "#A3A9AD", 1.0, 0.5), qr=mat("qr", "#8E959A", 1.0, 0.48),
             fork=mat("fork", "#34495E", 0.0, 0.48), head=mat("head", "#2C3E50", 0.0, 0.5),
             floor=mat("floor", "#C9CBC7", 0.0, 0.70, bump=0.30, bscale=180, bdist=0.0015),
             arrow_t=mat("arrow_t", "#328F83", 0.0, 0.55), arrow_s=mat("arrow_s", "#34495E", 0.0, 0.55), arrow_g=mat("arrow_g", "#D8A34A", 0.0, 0.5),
             arrow_r=mat("arrow_r", "#B94B42", 0.0, 0.55), trail=mat("trail", "#D8A34A", 0.0, 0.5),
             steel=mat("steel", "#A3A9AD", 1.0, 0.50, bump=0.05, bscale=1500), steel_d=mat("steel_d", "#7F868B", 1.0, 0.55),
             rail=mat("rail", "#8C8F8E", 1.0, 0.55, bump=0.08, bscale=400), sleeper=mat("sleeper", "#C9CBC7", 0.0, 0.7, bump=0.2, bscale=60),
             box=mat("box", "#34495E", 0.0, 0.55),
             ballast=mat("ballast", "#A7A39A", 0.0, 0.7, bump=0.6, bscale=60, bdist=0.004))
    # floor: light concrete road, subtle colour variation so the motion reads
    fl = M["floor"]; nt = fl.node_tree; b = nt.nodes["Principled BSDF"]; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol("#BFC1BD"), 1); cr.color_ramp.elements[1].color = (*hexcol("#D2D4D0"), 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0])
    cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 6.0; mr.inputs[2].default_value = 20.0
    nt.links.new(cd.outputs["View Distance"], mr.inputs[0]); fm = nt.nodes.new("ShaderNodeMix"); fm.data_type = "RGBA"; fm.inputs[7].default_value = (*hexcol("#E8E8E3"), 1)
    # painted dashed cycle-lane line 0.35 m behind the wheel (1 m dash, 1 m gap, 10 cm wide): shows the speed over the road
    N = nt.nodes.new; gp = N("ShaderNodeNewGeometry"); sx = N("ShaderNodeSeparateXYZ"); nt.links.new(gp.outputs["Position"], sx.inputs[0])
    dy = N("ShaderNodeMath"); dy.operation = "SUBTRACT"; dy.inputs[1].default_value = 0.35; nt.links.new(sx.outputs[1], dy.inputs[0])
    ay = N("ShaderNodeMath"); ay.operation = "ABSOLUTE"; nt.links.new(dy.outputs[0], ay.inputs[0])
    iy = N("ShaderNodeMath"); iy.operation = "LESS_THAN"; iy.inputs[1].default_value = 0.05; nt.links.new(ay.outputs[0], iy.inputs[0])
    hx = N("ShaderNodeMath"); hx.operation = "MULTIPLY"; hx.inputs[1].default_value = 0.5; nt.links.new(sx.outputs[0], hx.inputs[0])
    fx = N("ShaderNodeMath"); fx.operation = "FRACT"; nt.links.new(hx.outputs[0], fx.inputs[0])
    ix = N("ShaderNodeMath"); ix.operation = "LESS_THAN"; ix.inputs[1].default_value = 0.5; nt.links.new(fx.outputs[0], ix.inputs[0])
    dm = N("ShaderNodeMath"); dm.operation = "MULTIPLY"; nt.links.new(iy.outputs[0], dm.inputs[0]); nt.links.new(ix.outputs[0], dm.inputs[1])
    pm = N("ShaderNodeMix"); pm.data_type = "RGBA"; pm.inputs[7].default_value = (*hexcol("#EEEEE8"), 1); nt.links.new(cr.outputs[0], pm.inputs[6]); nt.links.new(dm.outputs[0], pm.inputs[0])
    nt.links.new(pm.outputs[2], fm.inputs[6]); nt.links.new(mr.outputs[0], fm.inputs[0]); nt.links.new(fm.outputs[2], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(20, 0, 0)); floor = bpy.context.active_object; floor.scale = (200, 200, 1); floor.data.materials.append(fl)
    wheel = build_wheel(M); fork = build_fork(M)
    try: wheel.cycles.motion_steps = 3
    except Exception: pass
    # velocity arrows (unit length along +x, origin at the tail); scaled per frame
    def arrow(name, m):
        bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=24, location=(0.5, 0, 0), rotation=(0, math.pi / 2, 0)); s_ = bpy.context.active_object
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=False); s_.name = name + "_s"; s_.data.materials.append(m); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cone_add(radius1=1, radius2=0, depth=1, vertices=24, location=(0.5, 0, 0), rotation=(0, math.pi / 2, 0)); h_ = bpy.context.active_object
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=False); h_.name = name + "_h"; h_.data.materials.append(m); bpy.ops.object.shade_smooth()
        return s_, h_
    ARW = {k: arrow(k, M[m_]) for k, m_ in (("ht", "arrow_t"), ("tt", "arrow_t"), ("bt", "arrow_t"), ("ts", "arrow_s"), ("bs", "arrow_s"), ("tg", "arrow_g"))}
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16); zero = bpy.context.active_object; zero.data.materials.append(M["arrow_r"]); bpy.ops.object.shade_smooth()
    # cycloid trail of the gold spot (tube, rebuilt per frame)
    cu = bpy.data.curves.new("trail", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0020; cu.bevel_resolution = 3
    trail = link(bpy.data.objects.new("trail", cu)); trail.data.materials.append(M["trail"])
    tw, abox, track = build_train(M)
    # lights follow the action (key, fill, rim)
    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; return o
    KEY = alight(70, 1.6, (1.0, 0.975, 0.95)); FILL = alight(22, 2.2, (0.94, 0.97, 1.0)); RIM = alight(45, 1.2, (1.0, 1.0, 1.0))
    cam = rk.camera(sc, (0, -2, 0.4), (0, 0, 0.3), 50); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 2000; cam.data.dof.use_dof = True
    bike = [wheel, fork, floor, trail, zero] + [o for p in ARW.values() for o in p]
    trainset = [tw, abox] + track

    def place_lights(c, scale=1.0):
        c = V(c)
        for o, off in ((KEY, (-1.1, -1.5, 1.7)), (FILL, (1.6, -1.2, 0.6)), (RIM, (0.6, 1.6, 1.5))):
            o.location = c + V(off) * scale; rk.look_at(o, c)

    def set_arrow(k, tail, length, rad, vis):
        s_, h_ = ARW[k]
        if not vis or abs(length) < 1e-4:
            s_.hide_render = h_.hide_render = True; return
        s_.hide_render = h_.hide_render = False; sg = 1 if length > 0 else -1; hl = min(abs(length) * 0.45, rad * 4.2)
        s_.location = tail; s_.scale = ((abs(length) - hl) * sg, rad, rad); s_.rotation_euler = (0, 0, 0)
        h_.location = V(tail) + V(((abs(length) - hl) * sg, 0, 0)); h_.scale = (hl * sg, rad * 2.3, rad * 2.3)

    def key_states(objs_states, f):
        """objs_states: [(obj, [(loc, rot) at f-1, f, f+1])] -> linear keyframes (motion blur over [f-1, f+1])"""
        for o, st in objs_states:
            o.animation_data_clear()
            for df, (loc, rot) in zip((-1, 0, 1), st):
                o.location = loc; o.keyframe_insert("location", frame=f + df)
                if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f + df)
            for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

    def aim(o, loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def update(t, f):
        k = shot(t); train = k == len(shot_bounds) - 2
        for o in bike: o.hide_render = train
        for o in trainset: o.hide_render = not train
        for o in ARW.values():
            for x in o: x.hide_render = True
        zero.hide_render = True; trail.hide_render = True
        ex = exposure(t)                       # (video-time half exposure for the camera, real-time half exposure for the wheel or None)
        if train:
            st = []
            for dt in (-ex[0], 0, ex[0]):
                X = train_x(t + dt); st.append(((X, 0, 0), (0, X / 0.46, 0)))
            key_states([(tw, st), (abox, [(l_, None) for l_, _ in st])], f)
            (loc, tgt), lens, Nf = cam_train(t); place_lights((train_x(t), 0, -0.3), 1.3)
        else:
            st_w, st_f = [], []
            X = hub_x_t(t)
            for dtau in (-ex[1], 0, ex[1]):
                Xd = X + V_ * dtau; st_w.append(((Xd, 0, R), (0, Xd / R, 0))); st_f.append(((Xd, 0, R), None))
            key_states([(wheel, st_w), (fork, st_f)], f)
            place_lights((X, 0, 0.35))
            for name, tail, L, vis in arrows(t, X):
                set_arrow(name, V(tail), L, 0.0075, vis)
            zr = zero_dot(t)
            if zr > 0: zero.hide_render = False; zero.location = (X, -0.10, zr); zero.scale = (zr, zr, zr)
            tr = trail_pts(t)
            if tr is not None and len(tr) > 1:
                trail.hide_render = False; cu.splines.clear(); sp = cu.splines.new("POLY"); sp.points.add(len(tr) - 1)
                sp.points.foreach_set("co", np.c_[tr, np.ones(len(tr))].ravel().astype(np.float32))
            (loc, tgt), lens, Nf = cam_bike(t)
        # camera with its own blur keys (video time)
        cst = []
        for dt in (-ex[0], 0, ex[0]):
            (l_, t_), _, _ = cam_train(t + dt) if train else cam_bike(t + dt); cst.append((l_, t_))
        cam.animation_data_clear(); cam.data.lens = lens
        for df, (l_, t_) in zip((-1, 0, 1), cst):
            cam.location = l_; cam.rotation_quaternion = aim(cam, l_, t_); cam.keyframe_insert("location", frame=f + df); cam.keyframe_insert("rotation_quaternion", frame=f + df)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = Nf
        sc.cycles.samples = spp_for(t, SPP[0])
        sc.frame_set(f)
    return sc, update, dict(cam=cam, wheel=wheel)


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
