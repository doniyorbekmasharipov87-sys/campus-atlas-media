"""CAN YOU DRINK THROUGH A 20-METRE STRAW? — Campus Atlas Instagram Reel IG-012. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920.
A rocks glass of blue-dyed water (glass IOR 1.5, water IOR 1.333) on a felt coaster on a light wooden floor; a clear Ø 8 mm straw
(IOR 1.49) rises straight up from it to a perfect vacuum pump 20.3 m above the water surface, clipped every metre to a square survey
mast with 1 m bands and painted numbers. The water column inside the straw rises (model speed), stops at 10.33 m (gold marker ring)
and, boiling in the vacuum at 20 C, settles at 10.11 m. Cutaway shot: glass, water, straw and column cut by the plane y = 0 with
teal arrows of air pressing on the open water surface.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def bsdf(m): return m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal=0.0, r=0.5, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r); b = bsdf(m)
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def clear(n, col, ior, r=0.0):
    m = mat(n, "#FFFFFF", 0, r); b = bsdf(m); b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = ior; b.inputs["Base Color"].default_value = (*col, 1); return m


def lathe(name, prof, segs, m, half=False, x=0.0, y=0.0):
    """revolve a closed (r, z) loop about the vertical axis through (x, y). half=True: keep y >= 0 only, flat caps on the cut plane"""
    bm = bmesh.new(); ring = []; n = len(prof)
    na = segs // 2 + 1 if half else segs
    for k in range(na):
        a = (math.pi * k / (na - 1)) if half else 2 * math.pi * k / segs
        ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for k in range(na - 1 if half else na):
        A, B_ = ring[k], ring[(k + 1) % na]
        for i in range(n):
            j = (i + 1) % n
            if prof[i][0] < 1e-9 and prof[j][0] < 1e-9: continue
            try: bm.faces.new((A[i], A[j], B_[j], B_[i]))
            except ValueError: pass
    if half:
        for rr in (ring[0], ring[-1][::-1]):
            try: bm.faces.new(rr)
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    if half: bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = abs(p.normal.y) < 0.995 and abs(p.normal.z) < 0.995
    me.materials.append(m)
    o = link(bpy.data.objects.new(name, me)); o.location = (x, y, 0); return o


def glass_profile():
    zs = np.linspace(0.0012, H_G - 0.0012, 25)
    ro, ri = r_out(H_G), r_in(H_G); rm = (ro + ri) / 2
    outer = [(0.0, 0.0), (0.0405, 0.0)] + [(r_out(z), z) for z in zs]
    rim = [(ro - 0.0002, H_G - 0.0005), (ro - 0.0007, H_G - 0.0001), (rm, H_G), (ri + 0.0007, H_G - 0.0001), (ri + 0.0002, H_G - 0.0005)]
    inner = [(r_in(z), z) for z in zs[::-1] if z > Z_FLOOR + 0.004] + [(r_in(Z_FLOOR + 0.002) - 0.0015, Z_FLOOR + 0.0006), (0.0, Z_FLOOR)]
    return outer + rim + inner


def water_profile(ov=0.0002):
    """water in the glass as an annulus around the straw (inner radius = straw outer radius, so the volumes never overlap)"""
    zs = np.linspace(Z_FLOOR, ZW_G, 22); ro = R_SO + 0.0003
    return [(ro, Z_FLOOR + 0.0001), (r_in(Z_FLOOR + 0.002) - 0.0015 + ov, Z_FLOOR + 0.0007)] + [(r_in(z) + ov, z) for z in zs if z > Z_FLOOR + 0.004] + [(ro, ZW_G)]


def straw_profile(z0, z1, e=0.0004):
    # extra rows 0.4 mm from the ends keep the smooth normals of the long side faces horizontal (no cap averaging)
    return [(R_SI, z0), (R_SO, z0), (R_SO, z0 + e), (R_SO, z1 - e), (R_SO, z1), (R_SI, z1), (R_SI, z1 - e), (R_SI, z0 + e)]


def tube_profile(r, z0, z1, men=0.0012):
    """solid water column of radius r from z0 to z1 with a concave meniscus (water wets the straw)"""
    rs = np.linspace(r, 0, 9)
    top = [(rr, z1 - men * (1 - (rr / r) ** 2)) for rr in rs]
    return [(0.0, z0), (r, z0), (r, z0 + 0.0004), (r, z1 - men - 0.0004)] + top


def text_obj(body, size, loc, m, rot=(math.pi / 2, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new("t" + body, "FONT"); cu.body = body; cu.size = size; cu.extrude = 0.0008; cu.align_x = align; cu.align_y = "CENTER"
    try: cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    except Exception: pass
    o = link(bpy.data.objects.new("t" + body, cu)); o.location = loc; o.rotation_euler = rot; cu.materials.append(m); return o


def box(name, size, loc, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.scale = size; o.name = name; o.data.materials.append(m)
    if bevel: b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 2
    return o


SPP = [6]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True
    sc.cycles.max_bounces = 14; sc.cycles.glossy_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 12; sc.cycles.transparent_max_bounces = 4; sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 0.5
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.denoising_quality = "BALANCED"; sc.cycles.denoising_use_gpu = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.85
    # materials
    GL = clear("glass", (0.97, 0.985, 0.98), 1.50, 0.03)
    GC = mat("glass_cut", "#DCE6E6", 0, 0.35); b = bsdf(GC); b.inputs["Transmission Weight"].default_value = 0.55; b.inputs["IOR"].default_value = 1.5
    WAT = clear("water", (0.32, 0.64, 0.86), 1.333)                          # water with a little blue dye, so the column is visible
    WC = mat("water_cut", "#6FA9C6", 0, 0.30); b = bsdf(WC); b.inputs["Transmission Weight"].default_value = 0.45; b.inputs["IOR"].default_value = 1.333
    STR = clear("straw", (0.96, 0.975, 0.98), 1.49, 0.06)
    SC_ = mat("straw_cut", "#D9E3E6", 0, 0.35); b = bsdf(SC_); b.inputs["Transmission Weight"].default_value = 0.5; b.inputs["IOR"].default_value = 1.49
    FLOOR = mat("floor", "#D8CFBF", 0, 0.62, bump=0.06, bscale=40, bdist=0.0006)
    nt = FLOOR.node_tree; b = nt.nodes["Principled BSDF"]; wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol("#CDBFA8"), 1); cr.color_ramp.elements[1].color = (*hexcol("#DDD3C2"), 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    COAST = mat("coaster", "#34495E", 0, 0.62, bump=0.1, bscale=500)
    BAND_D = mat("band_dark", "#34495E", 0, 0.55); BAND_L = mat("band_light", "#E8E8E3", 0, 0.55); INKM = mat("ink", "#262C32", 0, 0.6)
    METAL = mat("metal", "#A3A9AD", 1.0, 0.48, bump=0.02, bscale=900); DARK = mat("clip", "#3A4046", 0, 0.55)
    GOLDM = mat("gold", "#D8A34A", 0.0, 0.45); FACE = mat("gauge", "#F2F1EC", 0, 0.5); REDM = mat("needle", "#B94B42", 0, 0.5)
    # floor + coaster
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); fl = bpy.context.active_object; fl.scale = (400, 400, 1); fl.data.materials.append(FLOOR)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.058, depth=0.004, vertices=96, location=(0, 0, 0.002)); co = bpy.context.active_object; co.data.materials.append(COAST)
    bv = co.modifiers.new("bv", "BEVEL"); bv.width = 0.0012; bv.segments = 3
    glass = lathe("glass", glass_profile(), 160, GL); glass_h = lathe("glass_half", glass_profile(), 160, GC, half=True)
    water = lathe("water", water_profile(), 160, WAT); water_h = lathe("water_half", water_profile(0.0), 160, WC, half=True)
    for o in (glass, glass_h, water, water_h): o.location.z = LIFT
    ZT = ZW + H_TOP
    straw = lathe("straw", straw_profile(Z_SB, ZT + 0.02), 48, STR); straw_h = lathe("straw_half", straw_profile(Z_SB, ZW + 0.6), 48, SC_, half=True)
    # water column (rebuilt per frame: height changes)
    col = link(bpy.data.objects.new("col", bpy.data.meshes.new("col"))); col.data.materials.append(WAT)
    col_h = link(bpy.data.objects.new("col_h", bpy.data.meshes.new("col_h"))); col_h.data.materials.append(WC)
    # survey mast: light-grey 5 x 5 cm square rod, dark-blue 1.5 cm stripe at every metre (0 m = water surface), number above each
    # stripe (left half of the face), ticks every 10 cm on the right edge; turned so its face looks along the camera line behind the straw
    piv = link(bpy.data.objects.new("mast", None)); piv.location = (MAST_X, MAST_Y, 0); piv.rotation_euler = (0, 0, math.radians(MAST_ROT))
    MASTM = mat("mast", "#C9CBC7", 0, 0.55)
    def mbox(n, size, loc, m):
        o = box(n, size, loc, m); o.parent = piv; return o
    hm = ZW + 21.0; mbox("mast_rod", (MAST_W, MAST_W, hm), (0, 0, hm / 2), MASTM); fy = -MAST_W / 2
    for k in range(0, 21):
        mbox(f"stripe{k}", (MAST_W + 0.001, MAST_W + 0.001, 0.015), (0, 0, ZW + k), BAND_D)
        if k: tm = text_obj(str(k), 0.024, (-0.0158, fy - 0.0006, ZW + k + 0.030), INKM); tm.parent = piv
        for j in range(1, 10):
            mbox(f"tick{k}_{j}", (0.016 if j == 5 else 0.009, 0.0012, 0.003), (MAST_W / 2 - (0.008 if j == 5 else 0.0045), fy - 0.0004, ZW + k + 0.1 * j), BAND_D)
    # straw clips every metre from 0.5 m: arm from the mast face + ring around the straw
    for k in range(0, 20):
        z = ZW + k + 0.5
        L = math.hypot(MAST_X, MAST_Y) - MAST_W / 2 - R_SO - 0.002; ang = math.atan2(MAST_Y, MAST_X); rc = R_SO + 0.002 + L / 2
        box(f"arm{k}", (L, 0.007, 0.007), (rc * math.cos(ang), rc * math.sin(ang), z), DARK, 0.0012).rotation_euler = (0, 0, ang)
        bpy.ops.mesh.primitive_torus_add(major_radius=R_SO + 0.0014, minor_radius=0.0014, location=(0, 0, z), major_segments=32, minor_segments=10); bpy.context.active_object.data.materials.append(DARK)
    # gold marker ring at the air limit 10.33 m (appears when the column stops)
    bpy.ops.mesh.primitive_torus_add(major_radius=R_SO + 0.0018, minor_radius=0.0013, location=(0, 0, ZW + H_MAX), major_segments=40, minor_segments=12); ring = bpy.context.active_object; ring.data.materials.append(GOLDM)
    # perfect vacuum pump at the top (metal body, round gauge reading full vacuum), mounted on the mast
    pp = link(bpy.data.objects.new("pumpgrp", None)); pp.location = (0, 0, ZT); pp.rotation_euler = (0, 0, math.radians(MAST_ROT))
    def pb(o): o.parent = pp; return o
    pb(box("pump", (0.15, 0.12, 0.17), (0.0, 0.0, 0.095), METAL, 0.008))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.012, vertices=64, location=(0, -0.064, 0.10), rotation=(math.pi / 2, 0, 0)); pb(bpy.context.active_object).data.materials.append(FACE)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.046, minor_radius=0.004, location=(0, -0.070, 0.10), rotation=(math.pi / 2, 0, 0)); pb(bpy.context.active_object).data.materials.append(DARK)
    nd = pb(box("needle", (0.036, 0.002, 0.004), (-0.012, -0.072, 0.106), REDM)); nd.rotation_euler = (0, math.radians(-30), 0)
    vt = text_obj("VACUUM", 0.011, (0, -0.0712, 0.074), INKM); vt.parent = pp
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.03, vertices=48, location=(0, 0, 0.195)); pb(bpy.context.active_object).data.materials.append(DARK)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.012, vertices=24, location=(0, 0, 0.004)); pb(bpy.context.active_object).data.materials.append(DARK)
    # arrows of air pressing on the open water surface (cutaway only): shaft + cone, teal
    TEALM = mat("arrow", "#328F83", 0, 0.5); arrows = []
    for k, (r, a) in enumerate(((0.020, 0.2), (0.031, 0.8), (0.020, 2.6), (0.031, 2.2), (0.026, 1.5))):
        x, y = r * math.cos(a), r * math.sin(a) * 0.55 + 0.004
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=0.016, vertices=16, location=(x, y, ZW + 0.016)); s_ = bpy.context.active_object; s_.data.materials.append(TEALM)
        bpy.ops.mesh.primitive_cone_add(radius1=0.0042, depth=0.008, vertices=24, location=(x, y, ZW + 0.0045), rotation=(math.pi, 0, 0)); c_ = bpy.context.active_object; c_.data.materials.append(TEALM)
        arrows.append((s_, c_, y))
    # vapour bubbles at the column top (boiling in the vacuum)
    BUB = clear("bubble", (1, 1, 1), 1.0 / 1.333, 0.02); bubbles = []
    rng = np.random.default_rng(5)
    for k in range(16):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=14, ring_count=8, location=(0, 0, 0)); bo = bpy.context.active_object; bo.data.materials.append(BUB)
        bo["ph"] = float(rng.uniform(0, 1)); bo["ang"] = float(rng.uniform(0, 2 * math.pi)); bo["rr"] = float(rng.uniform(0.0, 0.0022)); bo["sz"] = float(rng.uniform(0.00035, 0.0009)); bubbles.append(bo)
    # light: soft sun key + fill sun (work at every height) + 2 soft areas near the glass; none visible in reflections
    def sun(energy, ang, rot, colr):
        d = bpy.data.lights.new("sun", "SUN"); d.energy = energy; d.angle = math.radians(ang); d.color = colr
        o = link(bpy.data.objects.new("sun", d)); o.rotation_euler = rot; o.visible_glossy = False; o.visible_transmission = False; return o
    sun(3.2, 12, (math.radians(52), 0, math.radians(-38)), (1.0, 0.975, 0.95)); sun(1.0, 30, (math.radians(70), 0, math.radians(120)), (0.94, 0.97, 1.0))
    def alight(energy, size, col_, loc, tgt=(0, 0, 0.06)):
        o = rk.area_light(sc, loc, energy, size, tgt); o.data.color = col_; o.data.shape = "DISK"; o.visible_glossy = False; o.visible_transmission = False; return o
    AREAS = [alight(16, 0.9, (1.0, 0.975, 0.95), (-0.70, -0.75, 0.80)), alight(14, 0.7, (1.0, 1.0, 1.0), (0.10, 0.75, 0.70))]
    if os.environ.get('NOAREA'):
        for o_ in AREAS: o_.hide_render = True
    camo = rk.camera(sc, (0, -1, 0.4), (0, 0, 0.1), 50); camo.rotation_mode = "QUATERNION"; camo.data.sensor_fit = "VERTICAL"; camo.data.sensor_height = 24.0
    camo.data.clip_start = 0.004; camo.data.clip_end = 600; camo.data.dof.use_dof = True; camo.data.dof.aperture_fstop = 8.0

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def set_mesh(o, prof, half, segs=40):
        tmp = lathe("tmp", prof, segs, o.data.materials[0], half=half); prev = o.data
        o.data = tmp.data; bpy.data.objects.remove(tmp)
        if prev.users == 0: bpy.data.meshes.remove(prev)

    old = []

    def update(t, f):
        cm = cut_mode(t); h = column_h(t)
        glass.hide_render = cm; water.hide_render = cm; glass_h.hide_render = not cm; water_h.hide_render = not cm
        straw.hide_render = cm; straw_h.hide_render = not cm
        ztop = ZW + h
        prof = tube_profile(R_SI + 0.00015, Z_SB + 0.0002, ztop)
        if cm: set_mesh(col_h, tube_profile(R_SI, Z_SB + 0.0002, min(ztop, ZW + 0.6)), True)
        else: set_mesh(col, prof, False)
        col.hide_render = cm; col_h.hide_render = not cm
        ring.hide_render = t < T_STOP - 0.1
        ka = seg(t, VOICE[1] + 2.9, VOICE[1] + 3.5) if cm else 0.0          # arrows appear on "the air outside pushes"
        for s_, c_, y in arrows:
            s_.hide_render = c_.hide_render = ka < 0.02
            bob = 0.0015 * math.sin(t * 6.0 + y * 400)                      # gentle push motion
            s_.location.z = ZW + 0.016 + 0.010 * (1 - ka) + bob; c_.location.z = ZW + 0.0045 + 0.010 * (1 - ka) + bob
        bo_on = boiling(t)
        for bo in bubbles:
            bo.hide_render = not bo_on
            if bo_on:
                u = ((t - T_BOIL0) * 0.9 + bo["ph"]) % 1.0                     # each bubble: grows on the wall a little below the top, rises, pops
                z = ztop - 0.012 + 0.0115 * u; s = bo["sz"] * (0.4 + 0.9 * u)
                bo.location = (bo["rr"] * math.cos(bo["ang"]), bo["rr"] * math.sin(bo["ang"]), z); bo.scale = (s, s, s)
                if z + s > ztop - 0.0004: bo.hide_render = True
        (loc, tgt), lens = cam(t)
        camo.animation_data_clear(); camo.data.lens = lens
        camo.location = loc; camo.rotation_quaternion = aim(loc, tgt)
        camo.data.dof.focus_distance = (V(tgt) - V(loc)).length
        camo.data.dof.aperture_fstop = 11.0 if lens < 30 else 8.0
        gl = shot(t) in (0, 1, 6)                       # shots with the glass of water: HIGH denoise + deep bounces (no speckle in the water)
        sc.cycles.denoising_quality = "HIGH" if gl else "BALANCED"
        sc.cycles.max_bounces, sc.cycles.glossy_bounces, sc.cycles.transmission_bounces = (18, 4, 16) if gl else (14, 3, 12)
        sc.cycles.samples = SPP[0]; sc.frame_set(f)
    return sc, update


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update = build(res, spp)
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
