"""ONE HANDLE: HOW DOES A SINGLE-LEVER TAP MIX HOT AND COLD? Campus Atlas Instagram Reel IG-029. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). Units = millimetres. A tall single-lever basin mixer (generic, no brand) behind a
round ceramic vessel basin on a stone counter; water runs at frame 0. Cutaway: the viewer-side half of the body shell, spout and
cartridge housing slides away; exploded view lifts the upper disc, slider, stem and lever; the fixed lower ceramic disc shows its
HOT / COLD / OUT holes; the upper disc comes back translucent with its hollow outlined; open areas (hollow ∩ hole) light up in
hot/cold colours, computed per frame with shapely (discs.py). All lever / disc / water motion comes from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from discs import HOT, COLD, OUT, HOLLOW0, hollow
from mathutils import Vector as V, Matrix, Euler


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.003):
    m = rk.material(n, hexcol(h), metal, r)
    if bump:
        N, L, b = nodes(m); nz = N.new("ShaderNodeTexNoise"); bp = N.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 6
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lathe(name, prof, segs, m, parent=None, part="full", mcut=None, smooth=True):
    """surface of revolution of the closed profile loop [(r, z)]; part = full | back (x >= 0 half, kept) | front (x <= 0 half, cut away);
    half parts are closed by cap faces in the cut plane x = 0 (mcut material)"""
    full = part == "full"; a0 = {"full": 0.0, "back": -math.pi / 2, "front": math.pi / 2}[part]
    n = segs if full else max(1, segs // 2); bm = bmesh.new(); rings = []
    for k in range(n + 1):
        a = a0 + (2 * math.pi if full else math.pi) * k / n
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    P = len(prof)
    for k in range(n):
        A, B = rings[k], rings[k + 1]
        for i in range(P):
            j = (i + 1) % P
            if prof[i][0] < 1e-7 and prof[j][0] < 1e-7: continue
            try: bm.faces.new([A[i], A[j], B[j], B[i]])
            except ValueError: pass
    if not full:
        for ring in (rings[0], rings[-1]):
            try: bm.faces.new(ring)
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth and abs(p.normal.x) < 0.999
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    if parent is not None: o.parent = parent
    if mcut is not None:
        o.data.materials.append(mcut)
        for p in o.data.polygons:
            if abs(p.normal.x) > 0.999 and abs(p.center.x) < 1e-3: p.material_index = 1
    return o


def shape_curve(name, polys, depth, m, parent=None, z=0.0, bevel=0.0):
    """filled 2D shape (shapely polygons, holes allowed) extruded +-depth/2 about z"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2; cu.bevel_depth = bevel
    set_shape(cu, polys)
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m); o.location = (0, 0, z)
    if parent is not None: o.parent = parent
    return o


def set_shape(cu, polys):
    cu.splines.clear()
    for pg in polys:
        if pg.is_empty: continue
        geoms = getattr(pg, "geoms", [pg])
        for g in geoms:
            if g.area < 1e-4: continue
            for ring in [g.exterior] + list(g.interiors):
                pts = list(ring.coords)[:-1]
                sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
                for i, (x, y) in enumerate(pts): sp.points[i].co = (x, y, 0, 1)


def build(res, spp):
    from shapely.geometry import Point
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "HIGH"
    sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = False; sc.cycles.denoising_prefilter = "NONE"; sc.cycles.blur_glossy = 1.0
    try: sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception: pass
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.8

    # ---- stone counter, tiled wall
    cm = mat("stone", "#C9CBC7", 0.0, 0.60); N, L, b = nodes(cm)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.02; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.6
    cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs["A"].default_value = (*hexcol("#CDCFCB"), 1); cr.inputs["B"].default_value = (*hexcol("#BDBFBA"), 1)
    L.new(nz.outputs["Fac"], cr.inputs["Factor"]); L.new(cr.outputs["Result"], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -120, -15)); ct = bpy.context.active_object; ct.scale = (1600, 620, 30); ct.data.materials.append(cm)
    m_ = ct.modifiers.new("b", "BEVEL"); m_.width = 3; m_.segments = 3
    wm = mat("tiles", "#D8CFBF", 0.0, 0.62); N, L, b = nodes(wm)
    br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.012; br.offset = 0.0
    br.inputs["Color1"].default_value = (*hexcol("#DCD4C5"), 1); br.inputs["Color2"].default_value = (*hexcol("#D5CCBC"), 1); br.inputs["Mortar"].default_value = (*hexcol("#C4BAA9"), 1)
    tcw = N.new("ShaderNodeTexCoord"); mpw = N.new("ShaderNodeMapping"); mpw.inputs["Scale"].default_value = (1 / 150.0, 1 / 75.0, 1); L.new(tcw.outputs["Object"], mpw.inputs["Vector"]); L.new(mpw.outputs[0], br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 190, 600), rotation=(math.radians(90), 0, 0)); wl = bpy.context.active_object; wl.scale = (3000, 1300, 1); wl.data.materials.append(wm)

    # ---- vessel basin (white ceramic), drain
    cer = mat("basin", "#EEEDE8", 0.0, 0.40)
    BC = V((BOWL_C[0], BOWL_C[1], 0))
    BOWL = [(0.0, 14.0), (60.0, 15.0), (95.0, 24.0), (125.0, 48.0), (140.0, 84.0), (144.0, 119.0), (146.5, 124.0), (150.0, 122.0), (152.0, 112.0), (150.0, 84.0),
            (136.0, 46.0), (104.0, 14.0), (84.0, 2.0), (84.0, 0.0), (0.0, 0.0)]
    bo = lathe("bowl", BOWL, 128, cer); bo.location = BC
    steel = mat("steel", "#A3A9AD", 1.0, 0.45, bump=0.03, bscale=120.0, bdist=0.003)
    satin = mat("satin", "#B7BCBF", 1.0, 0.45)
    dr = lathe("drain", [(0.0, 14.6), (19.0, 14.6), (20.5, 15.6), (21.5, 14.3), (0.0, 14.3)], 64, satin); dr.location = BC
    dark = mat("dark", "#262C32", 0.0, 0.70)
    for k in range(6):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(BC.x, BC.y, 14.8)); s_ = bpy.context.active_object; s_.scale = (26, 2.2, 0.4); s_.rotation_euler = (0, 0, math.radians(30 * k)); s_.data.materials.append(dark)

    # ---- tap: body shell, spout, cap; cutaway halves (front = x <= 0 half moves away)
    FRONT = link(bpy.data.objects.new("FRONT", None))
    cutm = mat("cut", "#7F8A92", 0.0, 0.62, bump=0.05, bscale=6.0, bdist=0.01)
    BODY = [(28.0, 0.0), (28.0, 4.0), (25.5, 7.0), (24.0, 10.0), (24.0, 233.0), (23.0, 236.0), (19.0, 236.0), (19.0, 152.0), (6.0, 146.0), (6.0, 0.0)]
    HALVES, FULL = [], []
    HALVES.append(lathe("body_b", BODY, 128, steel, part="back", mcut=cutm)); HALVES.append(lathe("body_f", BODY, 128, steel, FRONT, part="front", mcut=cutm))
    FULL.append(lathe("body", BODY, 128, steel)); BODYB = [HALVES[0]]
    # spout: tube along -y at SPOUT_Z with a downward aerator; as a curve with bevel (full) + half shells for the cutaway
    def spout_tube(name, ang0, ang1, parent, m, mc):
        bm = bmesh.new(); ro, ri = 10.5, 7.0; segs = 32; path = [(0.0, -10.0), (0.0, SPOUT_Y + 18.0)]
        # straight part as half/full tube: rings along y
        rings = []
        ys = np.linspace(-10.0, SPOUT_Y + 14.0, 30)
        for y in ys:
            ring = []
            for k in range(segs + 1):
                a = ang0 + (ang1 - ang0) * k / segs
                ring.append((bm.verts.new((ro * math.cos(a), y, SPOUT_Z + ro * math.sin(a))), bm.verts.new((ri * math.cos(a), y, SPOUT_Z + ri * math.sin(a)))))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for k in range(segs):
                o0, i0 = rings[i][k]; o1, i1 = rings[i][k + 1]; O0, I0 = rings[i + 1][k]; O1, I1 = rings[i + 1][k + 1]
                bm.faces.new([o0, O0, O1, o1]); bm.faces.new([i0, i1, I1, I0])
        closed = abs(ang1 - ang0 - 2 * math.pi) < 1e-6
        if not closed:
            for i in range(len(rings) - 1):
                for k in (0, segs):
                    o0, i0 = rings[i][k]; O0, I0 = rings[i + 1][k]; bm.faces.new([o0, i0, I0, O0])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = not (abs(p.normal.x) > 0.999)
        o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); o.data.materials.append(mc)
        for p in o.data.polygons:
            if abs(p.normal.x) > 0.999: p.material_index = 1
        if parent is not None: o.parent = parent
        return o
    FULL.append(spout_tube("spout", 0.0, 2 * math.pi, None, steel, cutm))
    HALVES.append(spout_tube("spout_b", -math.pi / 2, math.pi / 2, None, steel, cutm)); HALVES.append(spout_tube("spout_f", math.pi / 2, 1.5 * math.pi, FRONT, steel, cutm))
    # spout end: rounded cap + aerator (full; it is in front of the cut, kept whole)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=10.5, location=(0, SPOUT_Y + 14.0, SPOUT_Z)); cap_ = bpy.context.active_object; cap_.data.materials.append(steel)
    for p in cap_.data.polygons: p.use_smooth = True
    AER = [(0.0, -14.0), (8.2, -14.0), (8.6, -13.2), (8.6, -4.0), (0.0, -4.0)]
    ae = lathe("aerator", AER, 64, satin); ae.location = (0, SPOUT_Y + 14.0, SPOUT_Z)
    mesh_ = mat("mesh", "#6E7478", 1.0, 0.55)
    am = lathe("aer_mesh", [(0.0, -14.2), (7.0, -14.2), (7.0, -14.0), (0.0, -14.0)], 48, mesh_); am.location = (0, SPOUT_Y + 14.0, SPOUT_Z)

    # ---- cartridge: housing (cut halves), base with 3 ports, inlet tubes (hot / cold), lower disc (fixed)
    plastic = mat("cart", "#D8CFBF", 0.0, 0.55)
    HOUS = [(17.5, 178.0), (17.5, 226.0), (15.5, 226.0), (15.5, 190.0), (13.2, 190.0), (13.2, 186.0), (0.0, 186.0), (0.0, 178.0)]
    HALVES.append(lathe("hous_b", HOUS, 96, plastic, part="back", mcut=mat("cart_cut", "#C3B9A8", 0.0, 0.62)))
    HALVES.append(lathe("hous_f", HOUS, 96, plastic, FRONT, part="front", mcut=mat("cart_cut2", "#C3B9A8", 0.0, 0.62)))
    FULL.append(lathe("hous", HOUS, 96, plastic))
    hotm = mat("hot", "#B94B42", 0.0, 0.50); coldm = mat("cold", "#4F7FA8", 0.0, 0.50)
    for nm, (cx, cy), m_ in (("hot_tube", (-4.6, -5.6), hotm), ("cold_tube", (4.6, -5.6), coldm)):
        tb = lathe(nm, [(0.0, 12.0), (3.4, 12.0), (3.4, 186.0), (0.0, 186.0)], 32, m_); tb.location = (cx, cy, 0)
    # ceramic material: warm white, semi-matte (alumina)
    ceram = mat("ceramic", "#EFECE4", 0.0, 0.48, bump=0.015, bscale=60.0, bdist=0.002)
    disc_c = Point(0, 0).buffer(12.5, quad_segs=48)
    lower_poly = disc_c.difference(HOT).difference(COLD).difference(OUT)
    LOW = shape_curve("lower_disc", [lower_poly], 6.0, ceram, z=Z_DISC - 3.0)
    # water seen through the holes: hot / cold / mixed, 3 mm below the disc
    waterh = mat("w_hot", "#C8665B", 0.0, 0.30); waterc = mat("w_cold", "#6E9CC4", 0.0, 0.30); waterm = mat("w_mix", "#B8A6B4", 0.0, 0.35)
    shape_curve("pool_hot", [HOT], 0.4, waterh, z=Z_DISC - 6.4); shape_curve("pool_cold", [COLD], 0.4, waterc, z=Z_DISC - 6.4)
    for m_, col in ((waterh, "#C8665B"), (waterc, "#6E9CC4")):
        b = m_.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexcol(col), 1); b.inputs["Emission Strength"].default_value = 0.6; shape_curve("pool_out", [OUT], 0.4, dark, z=Z_DISC - 9.0)
    # open-area highlights (hollow ∩ hole) just above the interface, rebuilt every frame
    gl_h = mat("gl_hot", "#D86A5C", 0.0, 0.40); gl_c = mat("gl_cold", "#7AAED8", 0.0, 0.40)
    for m_, col in ((gl_h, "#D86A5C"), (gl_c, "#7AAED8")):
        b = m_.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexcol(col), 1); b.inputs["Emission Strength"].default_value = 0.0
    HL_H = shape_curve("hl_hot", [], 0.3, gl_h, z=Z_DISC + 0.25); HL_C = shape_curve("hl_cold", [], 0.3, gl_c, z=Z_DISC + 0.25)

    # ---- upper disc (moves): disc with a hollow recess underneath (2.5 mm deep) + top plate; ghost (translucent) for the top view
    UD = link(bpy.data.objects.new("UD", None))
    ceram_u = mat("ceramic_u", "#E9DFC9", 0.0, 0.48)
    N, L, b = nodes(ceram_u); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); GH = mx.inputs[0]; GH.default_value = 0.0
    L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    ring_poly = disc_c.difference(HOLLOW0)
    UDS = [shape_curve("ud_ring", [ring_poly], 2.5, ceram_u, UD, z=1.25), shape_curve("ud_top", [disc_c], 2.0, ceram_u, UD, z=3.5)]
    goldm = mat("gold", "#D8A34A", 0.0, 0.45)
    b = goldm.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexcol("#D8A34A"), 1); b.inputs["Emission Strength"].default_value = 0.0; GOLD_E = b.inputs["Emission Strength"]
    outline = HOLLOW0.buffer(0.35).difference(HOLLOW0.buffer(-0.35))
    OL = shape_curve("hollow_line", [outline], 0.2, goldm, UD, z=0.3); OL.hide_render = True   # hollow outline drawn at the interface (ghost view)
    rimm = mat("rim", "#F4F3EE", 0.0, 0.5); RIM = shape_curve("rim_line", [disc_c.buffer(0.15).difference(disc_c.buffer(-0.15))], 0.2, rimm, UD, z=0.3); RIM.hide_render = True
    # teal marker notch on the upper disc rim (shows the turn)
    tealm = mat("teal", "#328F83", 0.0, 0.50)
    mk = Point(0, -11.6).buffer(0.9, quad_segs=12); shape_curve("ud_mark", [mk], 0.3, tealm, UD, z=4.65)

    # ---- assembly that lifts in the exploded view: slider block, stem with ball, pivot pin, lever cap + handle
    AS = link(bpy.data.objects.new("AS", None))          # z offset only
    SL = link(bpy.data.objects.new("SL", None)); SL.parent = AS   # slides (s) and turns (psi)
    bpy.ops.mesh.primitive_cylinder_add(radius=11.5, depth=9.0, location=(0, 0, Z_DISC + 4.5 + 4.5), vertices=64); sb = bpy.context.active_object; sb.data.materials.append(tealm); sb.parent = SL
    m_ = sb.modifiers.new("b", "BEVEL"); m_.width = 0.6; m_.segments = 2
    for p in sb.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    bon = lathe("bonnet", [(9.0, 232.0), (18.9, 232.0), (18.9, 235.6), (17.5, 236.4), (9.0, 236.4)], 96, satin, AS)   # bonnet ring closes the body top (lifts with the cartridge top)
    PIV = link(bpy.data.objects.new("PIV", None)); PIV.parent = AS        # turns (psi) at the pivot; child LV tilts (alpha)
    LV = link(bpy.data.objects.new("LV", None)); LV.parent = PIV; LV.location = (0, 0, Z_PIV)
    stem = lathe("stem", [(0.0, -16.5), (2.6, -16.5), (2.6, 29.0), (0.0, 29.0)], 32, satin, LV)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=3.6, location=(0, 0, -15.0)); bl_ = bpy.context.active_object; bl_.data.materials.append(satin); bl_.parent = LV
    for p in bl_.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(radius=2.0, depth=30.0, location=(0, 0, Z_PIV), rotation=(0, math.radians(90), 0)); pin = bpy.context.active_object; pin.data.materials.append(satin); pin.parent = PIV
    # cap (turns with psi), sits on top of the body
    head = lathe("head", [(0.0, 22.0), (13.0, 22.0), (13.4, 23.5), (13.0, 27.5), (10.5, 31.6), (0.0, 32.6)], 96, steel, LV)   # lever head tilts with the lever, 4 mm above the body
    # handle: bevelled bar from the stem top towards the viewer, slight upward bend
    bm = bmesh.new()
    prof = [(-7.5, -3.6), (7.5, -3.6), (7.5, 3.6), (-7.5, 3.6)]
    path = [(0.0, 26.5), (-14.0, 28.5), (-40.0, 31.0), (-70.0, 33.0), (-96.0, 34.5)]
    rings = []
    for k, (y, z) in enumerate(path):
        w = 1.0 - 0.18 * k / (len(path) - 1)
        rings.append([bm.verts.new((x * w, y, z + zz)) for x, zz in prof])
    for k in range(len(rings) - 1):
        a, c = rings[k], rings[k + 1]
        for i in range(4): bm.faces.new([a[i], a[(i + 1) % 4], c[(i + 1) % 4], c[i]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("handle"); bm.to_mesh(me); bm.free()
    hd = link(bpy.data.objects.new("handle", me)); hd.data.materials.append(steel); hd.parent = LV
    m_ = hd.modifiers.new("b", "BEVEL"); m_.width = 3.0; m_.segments = 4; m_.limit_method = "NONE"
    for p in hd.data.polygons: p.use_smooth = True
    hd.modifiers.new("ws", "WEIGHTED_NORMAL")

    # ---- water stream (rebuilt each frame) + a ripple disc where it lands
    wat = rk.material("water", (0.97, 0.98, 1.0), 0.0, 0.12, trans=0.5, ior=1.33)   # aerated stream: milky-clear
    N, L, b = nodes(wat); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 3
    tco = N.new("ShaderNodeTexCoord"); mpp = N.new("ShaderNodeMapping"); mpp.inputs["Scale"].default_value = (1.0, 1.0, 0.25); L.new(tco.outputs["Object"], mpp.inputs["Vector"]); L.new(mpp.outputs[0], nz.inputs["Vector"])
    WT = nz.inputs["W"]; bpw = N.new("ShaderNodeBump"); bpw.inputs["Strength"].default_value = 0.35; bpw.inputs["Distance"].default_value = 0.5
    L.new(nz.outputs["Fac"], bpw.inputs["Height"]); L.new(bpw.outputs["Normal"], b.inputs["Normal"])
    WME = bpy.data.meshes.new("stream"); WS = link(bpy.data.objects.new("stream", WME)); WS.data.materials.append(wat)
    AX, AY = 0.0, SPOUT_Y + 14.0

    def set_stream(t):
        d = disc(t); span = stream_span(t, FALL_H); WME.clear_geometry()
        if span is None or d["flow"] < 0.05 and span[0] < 0.01 and span[1] >= FALL_H and False: return 0.0
        if span is None: return 0.0
        q = max(d["flow"], 4.0) / A_FULL                                      # tail keeps its shape while it falls
        r0 = 8.5 * math.sqrt(max(q, 0.45)); v0 = 900.0 * q                               # mm/s at the aerator (model)
        top, bot = span; zs = np.linspace(top, bot, 40); vs, fs = [], []; segs = 32
        for z in zs:
            v = math.sqrt(v0 * v0 + 2 * G * z); r = r0 * math.sqrt(v0 / v) * (1.0 + 0.04 * math.sin(z * 0.21 + t * 40.0))
            if z in (top, bot) and (z > 0.5 and z < FALL_H - 0.5): r *= 0.6
            for k in range(segs): a = 2 * math.pi * k / segs; vs.append((AX + r * math.cos(a), AY + r * math.sin(a), AER_Z - z))
        for i in range(len(zs) - 1):
            for k in range(segs): fs.append((i * segs + k, i * segs + (k + 1) % segs, (i + 1) * segs + (k + 1) % segs, (i + 1) * segs + k))
        vs.append((AX, AY, AER_Z - top)); vs.append((AX, AY, AER_Z - bot)); c0, c1 = len(vs) - 2, len(vs) - 1
        for k in range(segs): fs.append((c0, (k + 1) % segs, k)); fs.append((c1, (len(zs) - 1) * segs + k, (len(zs) - 1) * segs + (k + 1) % segs))
        WME.from_pydata(vs, [], fs); WME.update()
        for p in WME.polygons: p.use_smooth = True
        return bot

    # thin water film where the stream lands (only while it reaches the basin)
    POOL = lathe("pool", [(0.0, 0.0), (1.0, 0.0), (1.0, 0.35), (0.0, 0.35)], 64, wat); POOL.location = (AX, AY, AER_Z - FALL_H - 0.1)

    # ---- lights follow the camera target
    LT = []
    def alight(energy, size, col, rel):
        Ld = bpy.data.lights.new("L", "AREA"); Ld.energy = energy; Ld.size = size; Ld.color = col
        o = link(bpy.data.objects.new("L", Ld)); LT.append((o, np.array(rel), energy)); return o
    alight(2.6e6, 220.0, (1.0, 0.95, 0.88), (-300.0, -340.0, 420.0))
    alight(1.0e6, 260.0, (0.88, 0.93, 1.0), (360.0, -300.0, 160.0))
    alight(1.5e6, 160.0, (1.0, 1.0, 1.0), (90.0, 300.0, 380.0))
    cam = rk.camera(sc, (0, -600, 200), (0, 0, 100), 40); cam.rotation_mode = "QUATERNION"; cam.data.clip_start = 2.0; cam.data.clip_end = 80000

    def update(t, f):
        d = disc(t); a, p = d["alpha"], d["psi"]
        za, zu = z_assy(t), z_udisc(t)
        AS.location = (0, 0, za)
        SL.rotation_euler = (0, 0, math.radians(p)); SL.location = (0, 0, 0)
        # slider translation in its own (turned) frame: s towards -y'
        ca, sa = math.cos(math.radians(p)), math.sin(math.radians(p)); s = d["s"]
        SL.location = (s * sa, -s * ca, 0)   # rotate (0, -s) by psi
        PIV.rotation_euler = (0, 0, math.radians(p))
        LV.rotation_euler = (-math.radians(a), 0, 0)
        UD.location = (s * sa, -s * ca, Z_DISC + zu); UD.rotation_euler = (0, 0, math.radians(p))
        g = ghost(t); GH.default_value = 0.0; OL.hide_render = g < 0.5; RIM.hide_render = g < 0.5; GOLD_E.default_value = 1.2
        for o in UDS: o.hide_render = g >= 0.5
        top_view = g > 0.02 and zu < 0.5
        hp = d["poly"]; set_shape(HL_H.data, [hp.intersection(HOT)] if top_view else []); set_shape(HL_C.data, [hp.intersection(COLD)] if top_view else [])
        for m_ in (gl_h, gl_c): m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2 * g
        k_ = cut_open(t); FRONT.location = (-14.0 * k_, -150.0 * k_, 0); closed = cut_open(t) < 1e-5
        for o in HALVES: o.hide_render = closed
        for o in BODYB: o.hide_render = o.hide_render or g >= 0.5
        for o in FULL: o.hide_render = not closed
        bot = set_stream(t); WT.default_value = t * 1.6
        reach = bot >= FALL_H - 0.01 and stream_span(t, FALL_H) is not None and stream_span(t, FALL_H)[0] < FALL_H - 5
        q = max(d["flow"], 4.0) / A_FULL; POOL.scale = (30.0 * math.sqrt(q), 30.0 * math.sqrt(q), 1.0) if reach else (1e-3, 1e-3, 1.0); POOL.hide_render = True
        loc, tgt, lens, upv = camera(t, True); cam.location = loc
        fw = V(tgt) - V(loc); fw.normalize(); rt = fw.cross(V(tuple(upv))); rt.normalize(); up = rt.cross(fw)
        cam.rotation_quaternion = Matrix((rt, up, -fw)).transposed().to_quaternion()
        cam.data.lens = lens
        for o, rel, e in LT: o.location = tuple(np.array(tgt) + rel * max(0.35, min(1.0, np.linalg.norm(np.array(loc) - np.array(tgt)) / 500.0))); rk.look_at(o, tgt); o.data.energy = e * max(0.35, min(1.0, np.linalg.norm(np.array(loc) - np.array(tgt)) / 500.0)) ** 2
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
