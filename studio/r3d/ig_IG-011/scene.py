"""WILL MELTING ICE OVERFLOW A FULL GLASS? — Campus Atlas Instagram Reel IG-011. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920.
A brim-full rocks glass of fresh water (glass IOR 1.5, water IOR 1.333) with one floating 100 g ice cube (IOR 1.31, rounded superellipsoid,
109.1 mL) that drifts slowly; its float height is solved from Archimedes (91.7 % below the water line). Cutaway shots: the same glass,
water and cube cut by the plane y = 0 (near half removed); the cube's cut face is coloured teal below the water line (the 100 mL it pushes
aside) and gold above it (the extra 9 mL). Melt = time-lapse: the cube shrinks and rounds while it keeps floating; the water line stays.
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


def lathe(name, prof, segs, m, half=False):
    """revolve a closed (r, z) cross-section loop about z. half=True: only y >= 0 (angles 0..pi) with flat caps on the cut plane"""
    bm = bmesh.new(); ring = []; n = len(prof)
    na = segs // 2 + 1 if half else segs
    for k in range(na):
        a = (math.pi * k / (na - 1)) if half else 2 * math.pi * k / segs
        ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for k in range(na - 1 if half else na):
        A, B_ = ring[k], ring[(k + 1) % na]
        for i in range(n):
            j = (i + 1) % n
            if prof[i][0] < 1e-9 and prof[j][0] < 1e-9: continue          # both on the axis: no face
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
    for p in me.polygons: p.use_smooth = abs(p.normal.y) < 0.995 and abs(p.normal.z) < 0.995     # flat cut caps, flat top/bottom discs
    me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    md = o.modifiers.new("ws", "WEIGHTED_NORMAL") if False else None
    return o


def glass_profile():
    """simple closed (r, z) loop: foot -> outer wall -> rounded rim -> inner wall -> floor -> axis"""
    zs = np.linspace(0.0012, H_G - 0.0012, 25)
    ro, ri = r_out(H_G), r_in(H_G); rm = (ro + ri) / 2
    outer = [(0.0, 0.0), (0.0405, 0.0)] + [(r_out(z), z) for z in zs]
    rim = [(ro - 0.0002, H_G - 0.0005), (ro - 0.0007, H_G - 0.0001), (rm, H_G), (ri + 0.0007, H_G - 0.0001), (ri + 0.0002, H_G - 0.0005)]
    inner = [(r_in(z), z) for z in zs[::-1] if z > Z_FLOOR + 0.004] + [(r_in(Z_FLOOR + 0.002) - 0.0015, Z_FLOOR + 0.0006), (0.0, Z_FLOOR)]
    return outer + rim + inner


def water_profile(ov=0.0002):
    zs = np.linspace(Z_FLOOR, ZW, 22)
    return [(0.0, Z_FLOOR + 0.0001), (r_in(Z_FLOOR + 0.002) - 0.0015 + ov, Z_FLOOR + 0.0007)] + [(r_in(z) + ov, z) for z in zs if z > Z_FLOOR + 0.004] + [(0.0, ZW)]


def ice_mesh_template(nsub=22):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=nsub, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]) if False else None
    dirs = np.array([v.co.normalized()[:] for v in bm.verts]); bm.free()
    return dirs


DIRS = None
def ice_bm(a, p, rot, zc, half):
    """superellipsoid |x|^p+|y|^p+|z|^p = a^p, rotated about z by rot, centred at (0, 0, zc); half: keep world y >= 0 and cap the cut"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=22, use_grid_fill=True)
    c, s = math.cos(rot), math.sin(rot)
    for v in bm.verts:
        d = v.co.normalized(); x, y, z = d
        r = a * (abs(x) ** p + abs(y) ** p + abs(z) ** p) ** (-1.0 / p)
        x, y, z = x * r, y * r, z * r
        v.co = (c * x - s * y, s * x + c * y, z + zc)
    if half:
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -0.0003, 0), plane_no=(0, 1, 0), clear_inner=True)
        cut_edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        bv = list({v for e in cut_edges for v in e.verts})
        if len(bv) >= 3:
            cx = sum(v.co.x for v in bv) / len(bv); cz = sum(v.co.z for v in bv) / len(bv)
            ctr = bm.verts.new((cx, -0.0003, cz))
            for e in cut_edges:
                v0, v1 = e.verts
                # orient every fan triangle so that its normal points to -y (out of the kept half, towards the camera)
                n_y = (v0.co.z - cz) * (v1.co.x - cx) - (v0.co.x - cx) * (v1.co.z - cz)   # y of (v0-c) x (v1-c)
                tri = (v0, v1, ctr) if n_y < 0 else (v1, v0, ctr)
                try: bm.faces.new(tri)
                except ValueError: pass
    if not half: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


SPP = [6]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True
    sc.cycles.max_bounces = 12; sc.cycles.glossy_bounces = 4; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 10; sc.cycles.transparent_max_bounces = 4; sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 0.5
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.denoising_use_gpu = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.85
    # materials
    G_ = mat("glass", "#FFFFFF", 0, 0.03); b = bsdf(G_); b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.50
    b.inputs["Base Color"].default_value = (0.97, 0.985, 0.98, 1)
    GC = mat("glass_cut", "#DCE6E6", 0, 0.35); b = bsdf(GC); b.inputs["Transmission Weight"].default_value = 0.55; b.inputs["IOR"].default_value = 1.5    # frosted cut glass
    WAT = mat("water", "#FFFFFF", 0, 0.0); b = bsdf(WAT); b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.333; b.inputs["Base Color"].default_value = (0.86, 0.945, 0.975, 1)
    WC = mat("water_cut", "#9EC3D6", 0, 0.30); b = bsdf(WC); b.inputs["Transmission Weight"].default_value = 0.45; b.inputs["IOR"].default_value = 1.333
    # ice: clear with a frosted, slightly uneven skin (roughness 0.08-0.30 from noise) + a faint milky core
    ICE = bpy.data.materials.new("ice"); ICE.use_nodes = True; nt = ICE.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.31; b.inputs["Base Color"].default_value = (0.93, 0.97, 1.0, 1)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 70; nz.inputs["Detail"].default_value = 4
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.10; mr.inputs[4].default_value = 0.24; nt.links.new(nz.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.0002; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    # faint cool absorption inside the ice (no scattering -> no sampling grain at 2 spp)
    va = nt.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (0.80, 0.90, 0.97, 1); va.inputs["Density"].default_value = 6.0
    nt.links.new(va.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    # ice in the cutaway: frosted white-blue, cut face coloured by height (teal below the water line, gold above), weight HL keyed per frame
    IC = bpy.data.materials.new("ice_cut"); IC.use_nodes = True; nt = IC.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.45; b.inputs["Transmission Weight"].default_value = 0.25; b.inputs["IOR"].default_value = 1.31
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = ZW + 0.004; nt.links.new(sp.outputs[2], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexcol("#328F83"), 1); mx.inputs[7].default_value = (*hexcol("#D8A34A"), 1)
    nt.links.new(gt.outputs[0], mx.inputs[0])
    hl = nt.nodes.new("ShaderNodeValue"); hl.name = "HL"; hl.outputs[0].default_value = 0.0
    hla = nt.nodes.new("ShaderNodeValue"); hla.name = "HLA"; hla.outputs[0].default_value = 0.0         # separate weight for the gold (above) part
    ka = nt.nodes.new("ShaderNodeMix"); ka.data_type = "FLOAT"; nt.links.new(gt.outputs[0], ka.inputs[0]); nt.links.new(hl.outputs[0], ka.inputs[2]); nt.links.new(hla.outputs[0], ka.inputs[3])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.inputs[6].default_value = (*hexcol("#EEF3F6"), 1)
    km = nt.nodes.new("ShaderNodeMath"); km.operation = "MULTIPLY"; km.inputs[1].default_value = 0.82; nt.links.new(ka.outputs[0], km.inputs[0]); nt.links.new(km.outputs[0], mx2.inputs[0]); nt.links.new(mx.outputs[2], mx2.inputs[7]); nt.links.new(mx2.outputs[2], b.inputs["Base Color"])
    TBL = mat("table", "#D8CFBF", 0, 0.62, bump=0.06, bscale=40, bdist=0.0006)
    nt = TBL.node_tree; b = nt.nodes["Principled BSDF"]; wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 9; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol("#CDBFA8"), 1); cr.color_ramp.elements[1].color = (*hexcol("#DDD3C2"), 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    COAST = mat("coaster", "#34495E", 0, 0.62, bump=0.1, bscale=500)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); tb = bpy.context.active_object; tb.scale = (6, 6, 1); tb.data.materials.append(TBL)
    # a felt coaster under the glass (dark blue, matte)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.058, depth=0.004, vertices=96, location=(0, 0, 0.002)); co = bpy.context.active_object; co.data.materials.append(COAST)
    bv = co.modifiers.new("bv", "BEVEL"); bv.width = 0.0012; bv.segments = 3
    lift = 0.004                                           # everything stands on the coaster
    glass = lathe("glass", glass_profile(), 160, G_); glass_h = lathe("glass_half", glass_profile(), 160, GC, half=True)
    water = lathe("water", water_profile(), 160, WAT); water_h = lathe("water_half", water_profile(0.0), 160, WC, half=True)
    for o in (glass, glass_h, water, water_h): o.location.z = lift
    ice = link(bpy.data.objects.new("ice", bpy.data.meshes.new("ice"))); ice.data.materials.append(ICE)
    ice_h = link(bpy.data.objects.new("ice_h", bpy.data.meshes.new("ice_h"))); ice_h.data.materials.append(IC)
    for o in (ice, ice_h): o.location.z = lift
    # tiny air bubbles frozen in the ice (real cubes have them): small spheres parented to the cube, hero only
    rng = np.random.default_rng(11); bubbles = []
    BUB = mat("bubble", "#FFFFFF", 0, 0.05); b = bsdf(BUB); b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.0 / 1.31
    for k in range(26):
        q = rng.uniform(-0.45, 0.45, 3); q[2] *= 0.6
        bpy.ops.mesh.primitive_uv_sphere_add(radius=float(rng.uniform(0.0003, 0.0009)), segments=12, ring_count=8, location=(0, 0, 0)); bo = bpy.context.active_object; bo.data.materials.append(BUB); bo["q"] = list(map(float, q)); bubbles.append(bo)
    # soft 3-point light (key, fill, rim), invisible in reflections
    def alight(energy, size, col, loc, tgt=(0, 0, 0.06)):
        o = rk.area_light(sc, loc, energy, size, tgt); o.data.color = col; o.data.shape = "DISK"; o.visible_glossy = False; o.visible_transmission = False; return o
    alight(42, 0.9, (1.0, 0.975, 0.95), (-0.70, -0.75, 0.80)); alight(16, 1.4, (0.94, 0.97, 1.0), (0.90, -0.55, 0.35)); alight(30, 0.7, (1.0, 1.0, 1.0), (0.10, 0.75, 0.70))
    camo = rk.camera(sc, (0, -1, 0.4), (0, 0, 0.1), 50); camo.rotation_mode = "QUATERNION"; camo.data.sensor_fit = "VERTICAL"; camo.data.sensor_height = 24.0
    camo.data.clip_start = 0.005; camo.data.clip_end = 100; camo.data.dof.use_dof = True; camo.data.dof.aperture_fstop = 8.0

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    nIC = IC.node_tree.nodes

    def update(t, f):
        cm = cut_mode(t); present = ice_present(t)
        glass.hide_render = cm; water.hide_render = cm; glass_h.hide_render = not cm; water_h.hide_render = not cm
        a, p, zc, rot = ice_pose(t)
        tgt_obj = ice_h if cm else ice; other = ice if cm else ice_h
        other.hide_render = True; tgt_obj.hide_render = not present
        if present:
            bm = ice_bm(a, p, rot, zc, cm); bm.to_mesh(tgt_obj.data); bm.free()
            for pl in tgt_obj.data.polygons: pl.use_smooth = not (cm and abs(pl.normal.y) > 0.999)      # the cut cap stays flat
        c, s = math.cos(rot), math.sin(rot)
        for bo in bubbles:
            q = bo["q"]; x, y, z = q[0] * a, q[1] * a, q[2] * a
            bo.location = (c * x - s * y, s * x + c * y, z + zc + lift); bo.hide_render = cm or not present or melt_frac(t) < 0.75
        # cut-face highlight weights (teal below the water line from "below the surface", gold above from "extra nine")
        nIC["HL"].outputs[0].default_value = HL(t); nIC["HLA"].outputs[0].default_value = HLA(t)
        (loc, tgt), lens = cam(t)
        camo.animation_data_clear(); camo.data.lens = lens
        camo.location = loc; camo.rotation_quaternion = aim(loc, tgt)
        camo.data.dof.focus_distance = (V(tgt) - V(loc)).length
        sc.cycles.samples = SPP[0]; sc.frame_set(f)
    return sc, update


def HL(t):
    try:
        from composite_times import T_BELOW
    except Exception:
        T_BELOW = VOICE[1] + 4.6
    return smooth((t - (T_BELOW - 0.3)) / 0.6) if cut_mode(t) else 0.0


def HLA(t):
    try:
        from composite_times import T_EXTRA
    except Exception:
        T_EXTRA = VOICE[3] + 3.0
    return smooth((t - (T_EXTRA - 0.3)) / 0.6) if cut_mode(t) else 0.0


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
