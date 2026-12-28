"""A STOPPED CLOCK OR A SLOW CLOCK — WHICH IS RIGHT MORE OFTEN? Campus Atlas Instagram Reel IG-014. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). Two round wall clocks on a warm plaster wall: clock A (dark-blue case) has stopped at
10:10:37, clock B (natural-metal case) runs but loses 10 min a day. Teal 'TRUE TIME' hands (hour + minute) appear over the dials in the
time-lapse shots. Clock B has a modelled motion work behind its dial (cannon pinion 12T teal, minute wheel 36T + pinion 10T metal,
hour wheel 40T gold, 12:1), shown in a cutaway with the dial removed. Hand angles and gear angles come from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, coat=0.0, alpha=1.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.45
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def brushed(n, h, r):
    """natural metal with fine concentric brushing (anisotropic look via a ring texture in the roughness)"""
    m = mat(n, h, 1.0, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 260; wv.inputs["Distortion"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = r - 0.06; mr.inputs["To Max"].default_value = r + 0.06
    nt.links.new(wv.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"]); return m


def lathe(name, prof, segs, m):
    """profile (r, z) revolved about local z"""
    bm = bmesh.new(); ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    n = len(prof)
    for k in range(segs):
        A, B = ring[k], ring[(k + 1) % segs]
        for i in range(n - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); return link(bpy.data.objects.new(name, me))


def prism(name, pts, z0, z1, m, smooth=False):
    """closed 2D outline (local x, y) extruded from z0 to z1"""
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    caps = [bm.faces.new(hi), bm.faces.new(list(reversed(lo)))]
    bmesh.ops.triangulate(bm, faces=caps, quad_method="BEAUTY", ngon_method="EAR_CLIP")
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    if smooth:
        for p in o.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = min(0.0004, (z1 - z0) * 0.3); bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def cyl(name, r, z0, z1, m, v=64, x=0.0, y=0.0, bev=0.0003):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=v, location=(x, y, (z0 + z1) / 2)); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def tube(name, ro, ri, z0, z1, m, x=0.0, y=0.0):
    prof = [(ri, z0), (ro, z0), (ro, z1), (ri, z1), (ri, z0)]
    o = lathe(name, prof, 48, m); o.location = (x, y, 0); return o


def involute_outline(Z, m, alpha=math.radians(20), n_flank=6):
    r = m * Z / 2; rb = r * math.cos(alpha); ra = r + m; rf = r - 1.25 * m
    inv = lambda a: math.tan(a) - a
    th0 = math.pi / (2 * Z) + inv(alpha); t_a = math.sqrt((ra / rb) ** 2 - 1); pts = []
    for k in range(Z):
        c = 2 * math.pi * k / Z; flank = []
        for i in range(n_flank + 1):
            tt = t_a * i / n_flank; rr = rb * math.sqrt(1 + tt * tt); ph = tt - math.atan(tt); flank.append((rr, th0 - ph))
        lower = [(rr, c - a) for rr, a in flank]; upper = [(rr, c + a) for rr, a in reversed(flank)]
        pts += [(rf, c - th0 - 0.02)] + ([(rb, c - th0)] if rf < rb else []) + lower + upper + ([(rb, c + th0)] if rf < rb else []) + [(rf, c + th0 + 0.02)]
        pts.append((rf, c + math.pi / Z))
    return [(rr * math.cos(a), rr * math.sin(a)) for rr, a in pts]


def gear(name, Z, m, z0, z1, mt, spokes=0, hub=0.0):
    o = prism(name, involute_outline(Z, m), z0, z1, mt, smooth=True)
    if spokes:   # crossed-out wheel: 4 windows between rim and hub
        rr = m * Z / 2 - 2.6 * m; rh = hub + 0.6 * m; cutters = []
        for k in range(spokes):
            a0 = 2 * math.pi * k / spokes + 0.22; a1 = 2 * math.pi * (k + 1) / spokes - 0.22
            pts = [(rh * math.cos(a), rh * math.sin(a)) for a in np.linspace(a0 + 0.25, a1 - 0.25, 6)] + [(rr * math.cos(a), rr * math.sin(a)) for a in np.linspace(a1, a0, 14)]
            c = prism(name + f"_w{k}", pts, z0 - 0.001, z1 + 0.001, mt); cutters.append(c)
            b = o.modifiers.new(f"w{k}", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; b.solver = "EXACT"
        apply_mods(o)
        for c in cutters: bpy.data.objects.remove(c)
        b2 = o.modifiers.new("bv", "BEVEL"); b2.width = 0.00015; b2.segments = 1; b2.limit_method = "ANGLE"
    return o


def apply_mods(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)


def hand_outline(L, tail, w0, w1, tip="round"):
    """hand pointing to local +y (12 o'clock): tail below the centre, width w0 at the hub tapering to w1"""
    pts = [(-w0 * 0.55, -tail), (-w0 / 2, 0.0)]
    pts += [(-w1 / 2, L - w1)] + [(w1 / 2 * math.cos(a), L - w1 + w1 * 0.9 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)][1:-1] + [(w1 / 2, L - w1)]
    pts += [(w0 / 2, 0.0), (w0 * 0.55, -tail)]
    return pts


def text_obj(name, s, size, m, z0, depth):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = depth / 2
    try: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m); o.location.z = z0 + depth / 2; return o


def build_clock(tag, cx, cz, case_m, M, motion_work=False):
    """local frame: dial plane z = 0 faces +z, 12 o'clock = +y. Empty rotated +90 deg about x maps local z -> world -y, local y -> world z."""
    root = link(bpy.data.objects.new("clock" + tag, None)); root.location = (cx, CLK_Y, cz); root.rotation_euler = (math.pi / 2, 0, 0)
    P = {}
    def own(o, keep=True): o.parent = root; return o
    # case: rounded bezel ring + deep back
    prof = [(R_DIAL - 0.002, 0.0015), (R_DIAL + 0.001, 0.0065), (R_DIAL + 0.006, 0.0095)] + [(R_CASE - 0.006 + 0.006 * math.sin(a), 0.0035 + 0.006 * math.cos(a)) for a in np.linspace(0, math.pi * 0.9, 10)]
    prof += [(R_CASE - 0.0015, -0.012), (R_CASE - 0.004, -0.040), (R_CASE - 0.010, -0.045), (0.0, -0.045)]
    P["case"] = own(lathe("case" + tag, prof, 192, case_m))
    # inner wall of the case behind the dial (seen in the cutaway)
    P["inner"] = own(lathe("inner" + tag, [(R_DIAL - 0.0005, -0.0035), (R_DIAL - 0.0005, -0.040), (0.0, -0.040)], 160, M["inside"]))
    # dial + printed rings + ticks + numerals
    dial = [own(cyl("dial" + tag, R_DIAL - 0.0005, -0.003, 0.0, M["dial"], v=192))]
    dial.append(own(tube("ring" + tag, 0.1285, 0.1275, 0.0, 0.00012, M["ink"])))
    for k in range(60):
        hour = k % 5 == 0; L, w = (0.020, 0.0046) if hour else (0.0085, 0.0018)
        a = 2 * math.pi * k / 60; r0 = 0.127 - L
        ob = own(prism(f"tick{tag}{k}", [(-w / 2, r0), (w / 2, r0), (w / 2, 0.127), (-w / 2, 0.127)], 0.0, 0.00025 if not hour else 0.00035, M["ink"]))
        ob.rotation_euler = (0, 0, -a); dial.append(ob)
    for k in range(1, 13):
        a = 2 * math.pi * k / 12; o = own(text_obj(f"num{tag}{k}", str(k), 0.026, M["ink"], 0.0, 0.0004)); o.location.x = 0.0905 * math.sin(a); o.location.y = 0.0905 * math.cos(a); dial.append(o)
    P["dial"] = dial
    # hands (hour z 0.003, minute 0.0055, second 0.008), hub cap
    P["hour"] = own(prism("hour" + tag, hand_outline(0.070, 0.016, 0.0105, 0.0060), 0.0030, 0.0045, M["hand"], smooth=True))
    P["min"] = own(prism("min" + tag, hand_outline(0.108, 0.020, 0.0080, 0.0036), 0.0055, 0.0068, M["hand"], smooth=True))
    sec = own(prism("sec" + tag, [(-0.0009, -0.030), (-0.0007, 0.118), (0.0007, 0.118), (0.0009, -0.030)], 0.0080, 0.0087, M["red"]))
    cw = cyl("secw" + tag, 0.0042, 0.0080, 0.0088, M["red"], y=-0.024); cw.parent = sec
    P["sec"] = sec
    P["cap"] = [own(cyl("cap" + tag, 0.0042, 0.0045, 0.0094, M["hand"], bev=0.0006)), own(cyl("capr" + tag, 0.0026, 0.0087, 0.0100, M["red"], bev=0.0005))]
    # teal TRUE-TIME hands, in front of everything
    P["ghour"] = own(prism("ghour" + tag, hand_outline(0.074, 0.010, 0.0120, 0.0070), 0.0112, 0.0122, M["ghost"], smooth=True))
    P["gmin"] = own(prism("gmin" + tag, hand_outline(0.114, 0.012, 0.0092, 0.0046), 0.0126, 0.0136, M["ghost"], smooth=True))
    P["gcap"] = own(cyl("gcap" + tag, 0.0052, 0.0110, 0.0140, M["ghost"]))
    if motion_work:
        # movement box (plastic) + plate, motion work in two layers behind the dial (calc.py: 12/36 x 10/40 = 12:1)
        mw = []
        mw.append(own(cyl("plate" + tag, 0.046, -0.024, -0.0165, M["plate"], v=96, bev=0.001)))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.031)); bx = bpy.context.active_object; bx.scale = (0.056, 0.056, 0.016)
        bv = bx.modifiers.new("bv", "BEVEL"); bv.width = 0.003; bv.segments = 3; bx.data.materials.append(M["movement"]); mw.append(own(bx))
        for k in range(4):  # screws on the plate
            a = math.pi / 4 + k * math.pi / 2; s = own(cyl(f"scr{tag}{k}", 0.0022, -0.0165, -0.0150, M["steel"], v=32, x=0.036 * math.cos(a), y=0.036 * math.sin(a), bev=0.0004)); mw.append(s)
        P["cannon"] = own(gear("cannon" + tag, 12, M1, -0.0140, -0.0110, M["teal"]))
        P["cannon_tube"] = own(tube("ctube" + tag, 0.0021, 0.0011, -0.0140, 0.0062, M["teal"]))
        P["mwheel"] = own(gear("mwheel" + tag, 36, M1, -0.01325, -0.01175, M["brass"], spokes=4, hub=0.0032))
        P["mpinion"] = own(gear("mpinion" + tag, 10, M2, -0.0100, -0.0070, M["brass"]))
        mw.append(own(cyl("marbor" + tag, 0.0011, -0.0165, -0.0062, M["steel"], v=24, x=MWX, y=MWY, bev=0.0002)))
        mw.append(own(cyl("mhub" + tag, 0.0032, -0.01325, -0.0100, M["brass"], v=32, x=MWX, y=MWY, bev=0.0002)))
        P["hwheel"] = own(gear("hwheel" + tag, 40, M2, -0.00925, -0.00775, M["gold"], spokes=4, hub=0.0036))
        P["htube"] = own(tube("htube" + tag, 0.0034, 0.0022, -0.00925, 0.0040, M["gold"]))
        P["mw"] = mw
    return root, P


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.45
    M = dict(wall=mat("wall", "#D8CFBF", 0.0, 0.70, bump=0.25, bscale=90, bdist=0.0008), dial=mat("dial", "#EFEEE8", 0.0, 0.58, bump=0.03, bscale=600),
             ink=mat("ink", "#262C32", 0.0, 0.55), hand=mat("hand", "#262C32", 0.15, 0.48), red=mat("red", "#B94B42", 0.0, 0.5),
             ghost=mat("ghost", "#328F83", 0.0, 0.5, alpha=0.88), caseA=mat("caseA", "#34495E", 0.0, 0.52, coat=0.15), caseB=brushed("caseB", "#A3A9AD", 0.48),
             inside=mat("inside", "#C9CBC7", 0.0, 0.65), plate=mat("plate", "#A3A9AD", 1.0, 0.5), movement=mat("movement", "#3E474F", 0.0, 0.6),
             steel=mat("steel", "#A3A9AD", 1.0, 0.45), teal=mat("teal", "#328F83", 0.3, 0.5), brass=brushed("brass", "#B8A47E", 0.5), gold=mat("goldm", "#D8A34A", 0.85, 0.45),
             shelf=mat("shelf", "#C9CBC7", 0.0, 0.6))
    # wall + a skirting-free plain plaster wall, slightly warm; a light floor far below is never in shot
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0.002, 1.6), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(M["wall"])
    A, PA = build_clock("A", 0.0, ZA, M["caseA"], M)
    B, PB = build_clock("B", 0.0, ZB, M["caseB"], M, motion_work=True)
    # soft 3-point light: key upper left, fill right, rim/top
    def alight(energy, size, col, off, tgt):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.location = V(off); rk.look_at(o, tgt); return o
    alight(85, 1.4, (1.0, 0.97, 0.93), (-1.0, -1.5, 2.6), (0, 0, 1.6)); alight(30, 2.0, (0.93, 0.96, 1.0), (1.4, -1.2, 1.3), (0, 0, 1.55))
    alight(28, 1.0, (1.0, 1.0, 1.0), (0.3, -0.5, 2.7), (0, 0, 1.6))
    cam = rk.camera(sc, (0, -2, 1.6), (0, 0, 1.6), 35); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.005; cam.data.clip_end = 30; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def set_hands(P, st):
        """st = dict(h=hour angle, m=minute angle, s=second angle, gh, gm (or None)) in radians clockwise from 12"""
        P["hour"].rotation_euler = (0, 0, -st["h"]); P["min"].rotation_euler = (0, 0, -st["m"]); P["sec"].rotation_euler = (0, 0, -st["s"])
        gh = st.get("gh")
        for k in ("ghour", "gmin", "gcap"): P[k].hide_render = gh is None
        if gh is not None: P["ghour"].rotation_euler = (0, 0, -gh); P["gmin"].rotation_euler = (0, 0, -st["gm"])

    def update(t, f):
        sa, sb = clock_A(t), clock_B(t)
        set_hands(PA, sa); set_hands(PB, sb)
        cutaway = dial_off(t)
        for o in PB["dial"]: o.hide_render = cutaway
        PB["sec"].hide_render = cutaway; PB["sec"].children[0].hide_render = cutaway
        th = sb["m_total"]          # cumulative minute-hand angle of B (drives the motion work)
        PB["cannon"].rotation_euler = (0, 0, PHI - th); PB["cannon_tube"].rotation_euler = (0, 0, -th)
        PB["mwheel"].location = (MWX, MWY, 0); PB["mwheel"].rotation_euler = (0, 0, PHI + math.pi + math.pi / 36 + th * 12 / 36)
        PB["mpinion"].location = (MWX, MWY, 0); PB["mpinion"].rotation_euler = (0, 0, PHI + math.pi + th / 3)
        PB["hwheel"].rotation_euler = (0, 0, PHI + math.pi / 40 - th / 12); PB["htube"].rotation_euler = (0, 0, -th / 12)
        (loc, tgt), lens, fs = cam_at(t)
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
