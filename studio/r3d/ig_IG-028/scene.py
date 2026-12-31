"""HOW DOES A CLICK PEN REMEMBER: OUT, THEN IN? Campus Atlas Instagram Reel IG-028. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). Units = millimetres. A generic click pen (no brand) stands in a lab clamp over
paper on an oak desk; a fingertip clicks the button. Cutaway: the front half of the barrel (with its rib and the clamp ring half)
slides away and shows the button/plunger (teal, 4 saw teeth, 2 keys), the rotator (gold, 2 fins) on top of the refill, the barrel
ribs (ramp - notch - ramp - channel) and the return spring near the tip. A 3D 'unrolled wall' relief below the mechanism shows the
same parts flattened out (fins, ribs, teeth) moving in sync. All motion comes from motion.mech() (contact-solved, no overlap).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix, Quaternion


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.003):
    m = rk.material(n, hexcol(h), metal, r)
    if bump:
        N, L, b = nodes(m); nz = N.new("ShaderNodeTexNoise"); bp = N.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 6
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lathe_half(name, prof, segs, a0, m, parent, smooth_side=True, mcut=None, full=False, minner=None):
    """surface of revolution of the CLOSED profile loop prof [(r, z), ...] over angles a0 .. a0 + pi (or a full turn), closed by two
    cap faces in the cut plane (y = 0) -> a solid half for the cutaway"""
    n = max(1, segs // 2) if not full else segs; bm = bmesh.new(); rings = []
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
    for ring in ((rings[0], rings[-1]) if not full else ()):
        try: bm.faces.new(ring)
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) == 2 and (abs(fs[0].normal.y) > 0.999) != (abs(fs[1].normal.y) > 0.999): e.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth_side and abs(p.normal.y) < 0.999
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); o.parent = parent
    if mcut is not None:
        o.data.materials.append(mcut)
        for p in o.data.polygons:
            if abs(p.normal.y) > 0.999: p.material_index = 1
    if minner is not None:
        o.data.materials.append(minner); k = len(o.data.materials) - 1
        for p in o.data.polygons:
            c = p.center; rr = math.hypot(c.x, c.y)
            if abs(p.normal.y) < 0.999 and rr > 1e-3 and (p.normal.x * c.x + p.normal.y * c.y) / rr < -0.5: p.material_index = k
    return o


def column_solid(name, cols, f, l0, l1, m, parent=None, closed=False, smooth=False):
    """solid from columns [(theta, z_bottom, z_top), ...]; f(theta, z, layer) -> xyz; layers l0 (back/outer) and l1 (front/inner).
    Consecutive columns at the same theta form a vertical wall (e.g. the notch)."""
    bm = bmesh.new(); C = []
    for th, zb, zt in cols:
        C.append([bm.verts.new(f(th, zb, l0)), bm.verts.new(f(th, zt, l0)), bm.verts.new(f(th, zt, l1)), bm.verts.new(f(th, zb, l1))])
    def face(vs):
        try: bm.faces.new(vs)
        except ValueError: pass
    n = len(C)
    for i in range(n - 1 + (1 if closed else 0)):
        a, b = C[i], C[(i + 1) % n]; dd = (cols[i][0] - cols[(i + 1) % n][0]) % 360.0; same = dd < 1e-9 or dd > 360.0 - 1e-9
        face([a[0], a[3], b[3], b[0]])                      # bottom (or wall)
        if not same:
            face([a[0], b[0], b[1], a[1]]); face([a[1], b[1], b[2], a[2]]); face([a[3], a[2], b[2], b[3]])
    if not closed: face(C[0][::-1]); face(C[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    if parent is not None: o.parent = parent
    return o


def rib_cols(a0, lo=-1e9, hi=1e9):
    """columns of one rib starting at a0 (= 12 + 180k): ramp to the notch wall at a0 + 78, ramp to a0 + 156"""
    cols = []
    for th in np.arange(a0, a0 + RAMP + 1e-6, 1.5): cols.append((th, B0 + S * (th - a0) / RAMP, RIB_TOP))
    for th in np.arange(a0 + RAMP, a0 + 2 * RAMP + 1e-6, 1.5): cols.append((th, B0 + S * (th - a0 - RAMP) / RAMP, RIB_TOP))
    out = []
    for c in cols:
        if lo - 1e-6 <= c[0] <= hi + 1e-6: out.append(c)
    # exact cut at lo / hi
    def at(th):
        a = th - a0
        return (th, B0 + S * ((a if a < RAMP else a - RAMP) / RAMP), RIB_TOP)
    if a0 < lo < a0 + 2 * RAMP and (not out or out[0][0] > lo + 1e-6): out.insert(0, at(lo))
    if a0 < hi < a0 + 2 * RAMP and (not out or out[-1][0] < hi - 1e-6): out.append(at(hi))
    return out


def polar(th, z, r): a = math.radians(th); return (r * math.cos(a), r * math.sin(a), z)


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 6
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = False; sc.cycles.denoising_prefilter = "NONE"
    try: sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception: pass
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.85

    # ---- oak desk (soft warm, fine grain) + a sheet of paper under the pen
    dm = mat("oak", "#C8AD86", 0.0, 0.62); N, L, b = nodes(dm)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (40000.0, 40000.0 * 0.07, 1.0); L.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 0.022; wv.inputs["Distortion"].default_value = 14.0; wv.inputs["Detail Scale"].default_value = 2.5; wv.inputs["Detail"].default_value = 4; L.new(mp.outputs[0], wv.inputs["Vector"])
    cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs["A"].default_value = (*hexcol("#CBB18C"), 1); cr.inputs["B"].default_value = (*hexcol("#BEA27D"), 1)
    L.new(wv.outputs["Fac"], cr.inputs["Factor"]); L.new(cr.outputs["Result"], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, PAPER_Z - 0.15)); dk = bpy.context.active_object; dk.scale = (40000, 40000, 1); dk.data.materials.append(dm)
    wm = mat("wall", "#D8CFBF", 0.0, 0.80)
    for loc_, rot_ in (((0, 650, 600), (math.radians(90), 0, 0)), ((650, 0, 600), (math.radians(90), 0, math.radians(90)))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc_, rotation=rot_); w_ = bpy.context.active_object; w_.scale = (4000, 1400, 1); w_.data.materials.append(wm)
    pm = mat("paper", "#EEEBE2", 0.0, 0.70, bump=0.15, bscale=1.5, bdist=0.02)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-20, 25, PAPER_Z)); pp = bpy.context.active_object; pp.scale = (210, 297, 1); pp.rotation_euler = (0, 0, math.radians(-12)); pp.data.materials.append(pm)

    # ---- materials
    barrel = mat("barrel", "#34495E", 0.0, 0.52, bump=0.02, bscale=4.0, bdist=0.01)
    barrel_cut = mat("barrel_cut", "#5A7088", 0.0, 0.62, bump=0.05, bscale=10.0, bdist=0.01)
    inner = mat("barrel_in", "#7F93A8", 0.0, 0.58)
    grip = mat("grip", "#262C32", 0.0, 0.70, bump=0.12, bscale=3.0, bdist=0.02)
    grip_cut = mat("grip_cut", "#3A424A", 0.0, 0.70)
    teal = mat("teal", "#328F83", 0.0, 0.50)
    gold = mat("gold", "#D8A34A", 0.0, 0.50)
    steel = mat("steel", "#A3A9AD", 1.0, 0.42, bump=0.02, bscale=80.0, bdist=0.002)
    brass = mat("brass", "#B8955A", 1.0, 0.45)
    tube = mat("tube", "#E3E2DC", 0.0, 0.48)
    rubber = mat("rubber", "#3A3F44", 0.0, 0.72)

    # ---- barrel (nose + body + top lip) as one lathe part; ribs; grip; clip
    PEN = link(bpy.data.objects.new("PEN", None)); FRONT = link(bpy.data.objects.new("FRONT", None)); FRONT.parent = PEN
    BAR = [(1.35, 0.0), (2.2, 3.0), (3.4, 8.0), (4.4, 13.0), (4.85, 16.5), (5.0, 18.5), (5.0, BAR_TOP), (2.7, BAR_TOP), (2.7, LIP_Z), (R_BAR_IN, LIP_Z),
           (R_BAR_IN, 18.5), (2.6, 18.5), (2.6, 8.0), (1.7, 8.0), (1.7, 3.0), (1.0, 3.0), (1.0, 0.0)]
    GRIP = [(5.0, 22.0), (5.32, 22.6), (5.32, 49.4), (5.0, 50.0)]
    HALVES, FULL = [], []
    for nm, prof, m_, mc in (("barrel", BAR, barrel, barrel_cut), ("grip", GRIP, grip, grip_cut)):
        HALVES.append(lathe_half(nm + "_back", prof, 128, 0.0, m_, PEN, mcut=mc, minner=inner))
        HALVES.append(lathe_half(nm + "_front", prof, 128, math.pi, m_, FRONT, mcut=mc, minner=inner))
        FULL.append(lathe_half(nm + "_full", prof, 128, 0.0, m_, PEN, full=True))
    # grip rings (fine ridges) as part of the grip material via bump is enough; a seam ring where nose meets body
    rib_f = lambda th, z, lay: polar(th, z, (R_BAR_IN + 0.05) if lay == 0 else R_RIB_IN)
    ribm = mat("rib", "#6E849B", 0.0, 0.56)
    column_solid("rib_back", rib_cols(12.0), rib_f, 0, 1, ribm, PEN)
    column_solid("rib_front", rib_cols(192.0), rib_f, 0, 1, ribm, FRONT)
    # clip (steel strip on the back-right, follows the barrel)
    bm = bmesh.new(); cw = 1.6
    pts = [(5.0, 117.0), (6.4, 116.2), (6.6, 110.0), (6.4, 88.0), (5.6, 84.0), (5.2, 83.0)]
    for k in range(len(pts) - 1):
        (r0, z0), (r1, z1) = pts[k], pts[k + 1]
    clip_th = 55.0; ca, sa = math.cos(math.radians(clip_th)), math.sin(math.radians(clip_th)); tx, ty = -sa, ca
    rows = []
    for r_, z_ in pts:
        row = []
        for w in (-cw, cw):
            for dr in (0.0, 0.45):
                row.append(bm.verts.new(((r_ + dr) * ca + w * tx, (r_ + dr) * sa + w * ty, z_)))
        rows.append(row)
    for k in range(len(rows) - 1):
        a, c = rows[k], rows[k + 1]
        for (i, j) in ((0, 2), (2, 3), (3, 1), (1, 0)):
            bm.faces.new([a[i], a[j], c[j], c[i]])
    bm.faces.new([rows[0][0], rows[0][1], rows[0][3], rows[0][2]]); bm.faces.new([rows[-1][0], rows[-1][2], rows[-1][3], rows[-1][1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("clip"); bm.to_mesh(me); bm.free()
    clip = link(bpy.data.objects.new("clip", me)); clip.data.materials.append(steel); clip.parent = PEN
    mod = clip.modifiers.new("bev", "BEVEL"); mod.width = 0.15; mod.segments = 2

    # ---- plunger (button): stem + button lathe, 4 saw teeth ring, 2 keys
    PL = link(bpy.data.objects.new("PL", None))
    STEM = [(R_PL_IN, 1.5), (R_PL_OUT, 1.5), (R_PL_OUT, BTN_OFF), (3.0, BTN_OFF), (3.0, BTN_OFF + 6.5), (2.85, BTN_OFF + 7.4), (2.3, BTN_OFF + 7.9), (0.0, BTN_OFF + 8.0),
            (0.0, BTN_OFF + 1.0), (R_PL_IN, BTN_OFF + 1.0)]
    lathe_half("stem", STEM, 96, 0.0, teal, PL, full=True)
    cols = []
    for k in range(4):
        w = 45.0 + 90.0 * k
        for th in np.arange(w, w + 90.0 - 1e-6, 1.5): cols.append((th, u_pl(th + 1e-3) if th == w else u_pl(th), 1.55))
        cols.append((w + 90.0, SP, 1.55))
    cols = [c for c in cols]
    teeth_f = lambda th, z, lay: polar(th, z, R_PL_OUT if lay == 0 else R_PL_IN)
    # walls: column at w with bottom ~0 follows the column at w (prev tooth end) with bottom SP
    column_solid("teeth", cols, teeth_f, 0, 1, teal, PL, closed=True)
    KEY_TOP = LIP_Z - 0.05 - plunger_z(ZC, 188.0)
    key_f = lambda th, z, lay: polar(th, z, R_PL_OUT - 0.05 if lay == 1 else 3.45)
    for c0 in (0.0, 180.0):
        column_solid(f"key{int(c0)}", [(c0 - 8, 1.2, KEY_TOP), (c0 - 4, 1.2, KEY_TOP), (c0, 1.2, KEY_TOP), (c0 + 4, 1.2, KEY_TOP), (c0 + 8, 1.2, KEY_TOP)], key_f, 0, 1, teal, PL)

    # ---- rotator: hub + 2 fins (gold) + teal marker stripe on the hub
    ROT = link(bpy.data.objects.new("ROT", None))
    HUB = [(0.0, -5.0), (R_HUB, -5.0), (R_HUB, -1.3), (0.0, -1.3)]
    lathe_half("hub", HUB, 64, 0.0, gold, ROT, full=True)
    fin_f = lambda th, z, lay: polar(th, z, R_FIN if lay == 0 else R_HUB - 0.1)
    for k in (0, 1):
        column_solid(f"fin{k}", [(th + 180 * k, -3.0, -S * (0 - th) / RAMP) for th in np.arange(-FINW, 1e-6, 2.0)], fin_f, 0, 1, gold, ROT)
    mk_f = lambda th, z, lay: polar(th, z, R_HUB + 0.06 if lay == 0 else R_HUB - 0.05)
    column_solid("marker", [(th, -4.6, -1.7) for th in np.arange(-100.0, -79.9, 2.5)], mk_f, 0, 1, teal, ROT, smooth=True)

    # ---- refill (origin = tip) + ball + collar; spring as a curve
    REF = link(bpy.data.objects.new("REF", None))
    TIPP = [(0.0, 0.62), (0.42, 0.75), (0.95, 4.5), (0.95, 8.0), (0.0, 8.0)]
    lathe_half("brass", TIPP, 64, 0.0, brass, REF, full=True)
    lathe_half("tube", [(0.0, 7.9), (1.45, 7.9), (1.45, REFILL_L - 5.0), (0.0, REFILL_L - 5.0)], 64, 0.0, tube, REF, full=True)
    lathe_half("collar", [(1.4, 20.0), (2.25, 20.0), (2.25, 21.2), (1.4, 21.2)], 64, 0.0, tube, REF, full=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.5, location=(0, 0, 0.5)); ball = bpy.context.active_object
    for p in ball.data.polygons: p.use_smooth = True
    ball.data.materials.append(steel); ball.parent = REF
    cu = bpy.data.curves.new("spring", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.21; cu.bevel_resolution = 3
    spl = cu.splines.new("POLY"); NSP = 7 * 24 + 1; spl.points.add(NSP - 1)
    spring = link(bpy.data.objects.new("spring", cu)); spring.data.materials.append(steel)
    def set_spring(z0, z1):
        for i in range(NSP):
            u = i / (NSP - 1); a = 2 * math.pi * 7 * u
            ze = z0 + 0.25 + (z1 - z0 - 0.5) * u
            spl.points[i].co = (1.92 * math.cos(a), 1.92 * math.sin(a), ze, 1.0)

    # ---- fingertip (skin with subsurface + nail), from the back-top
    skin = rk.material("skin", hexcol("#C69276"), 0.0, 0.55); N, L, b = nodes(skin)
    b.inputs["Subsurface Weight"].default_value = 0.25; b.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.25); b.inputs["Subsurface Scale"].default_value = 1.2
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 8; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.05
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    FING = link(bpy.data.objects.new("FING", None))
    fdir = V((-0.46, 0.31, 0.83)).normalized(); RF = 6.4
    side = V((-0.56, -0.83, 0.0)); dors = (side - fdir * side.dot(fdir)).normalized()      # dorsal side faces the camera (thumbnail visible)
    lat = fdir.cross(dors).normalized()
    Mf = Matrix(((lat.x, dors.x, fdir.x), (lat.y, dors.y, fdir.y), (lat.z, dors.z, fdir.z))).to_4x4()
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    LEN = 52.0
    for v in bm.verts:
        x, y, z = v.co
        zz = z * RF if z < 0 else z * RF * 0.85 + LEN * min(1.0, (z + 0.0) * 1.0 + 0.0) if False else None
        if z <= 0:   # pad: slightly flattened on the palmar side (-y)
            rx, ry, rz = RF * 0.92, RF * (0.80 if y < 0 else 0.95), RF * 0.95
            v.co = V((x * rx, y * ry, z * rz))
        else:        # shaft: tapering out a little, end cap far up (out of shot)
            k = z; rr = RF * (1.0 + 0.10 * k)
            v.co = V((x * rr * 0.92, y * rr * (0.82 if y < 0 else 0.95), k * LEN))
    me = bpy.data.meshes.new("finger"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    fo = link(bpy.data.objects.new("finger", me)); fo.data.materials.append(skin); fo.parent = FING
    lowest = min((Mf @ v.co).z for v in me.vertices)
    fo.matrix_world = Matrix.Translation((0, 0, -lowest)) @ Mf
    fo.matrix_parent_inverse = Matrix.Identity(4)
    fo.matrix_basis = Matrix.Translation((0, 0, -lowest)) @ Mf
    nail = rk.material("nail", hexcol("#E4C4B4"), 0.0, 0.34)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1.0); nl = bpy.context.active_object
    for p in nl.data.polygons: p.use_smooth = True
    nl.data.materials.append(nail); nl.parent = FING
    Mn = Matrix(((lat.x, fdir.x, dors.x), (lat.y, fdir.y, dors.y), (lat.z, fdir.z, dors.z))).to_4x4()
    c0 = V((0, 0, -lowest)) + fdir * (RF * 0.25 + 7.0) + dors * (RF * 0.95 * (1.0 + 0.10 * (7.0 + RF * 0.25) / LEN) - 0.35)
    nl.matrix_basis = Matrix.Translation(c0) @ Mn @ Matrix.Diagonal((4.1, 6.2, 0.6, 1.0))
    # ---- lab clamp: base plate, rod, boss, arm, split ring with rubber lining around the barrel at z ~ 60
    rod_x = 46.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(rod_x, 0, PAPER_Z + 3.0)); bp_ = bpy.context.active_object; bp_.scale = (70, 48, 6); bp_.data.materials.append(rubber)
    m_ = bp_.modifiers.new("b", "BEVEL"); m_.width = 1.5; m_.segments = 3
    bpy.ops.mesh.primitive_cylinder_add(radius=4.0, depth=200, location=(rod_x, 0, PAPER_Z + 100)); rod = bpy.context.active_object; rod.data.materials.append(steel)
    for p in rod.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    bpy.ops.mesh.primitive_cube_add(size=1, location=(rod_x, 0, 60)); boss = bpy.context.active_object; boss.scale = (14, 14, 16); boss.data.materials.append(rubber)
    m_ = boss.modifiers.new("b", "BEVEL"); m_.width = 1.2; m_.segments = 3
    bpy.ops.mesh.primitive_cylinder_add(radius=2.6, depth=rod_x - 8.0, location=((rod_x + 8.0) / 2 + 0.5, 0.0, 60), rotation=(0, math.radians(90), 0)); arm = bpy.context.active_object; arm.data.materials.append(steel)
    for p in arm.data.polygons: p.use_smooth = abs(p.normal.x) < 0.5
    RING = [(5.33, 56.0), (8.2, 56.0), (8.2, 64.0), (5.33, 64.0)]
    HALVES.append(lathe_half("ring_back", RING, 96, 0.0, steel, PEN, mcut=rubber)); HALVES.append(lathe_half("ring_front", RING, 96, math.pi, steel, FRONT, mcut=rubber))
    FULL.append(lathe_half("ring_full", RING, 96, 0.0, steel, PEN, full=True))
    LIN = [(5.02, 56.5), (5.34, 56.5), (5.34, 63.5), (5.02, 63.5)]
    HALVES.append(lathe_half("lin_back", LIN, 96, 0.0, rubber, PEN)); HALVES.append(lathe_half("lin_front", LIN, 96, math.pi, rubber, FRONT))
    FULL.append(lathe_half("lin_full", LIN, 96, 0.0, rubber, PEN, full=True))

    # ---- 'unrolled wall' relief (MAP), pops in below the mechanism
    MAP = link(bpy.data.objects.new("MAP", None)); MCZ = 92.4; MAP.location = (0, MAP_Y, MCZ)
    plate = mat("plate", "#D8CFBF", 0.0, 0.66)
    def clipmat(name, hexc):
        m = mat(name, hexc, 0.0, 0.50); N, L, b = nodes(m)
        tco = N.new("ShaderNodeTexCoord"); tco.object = MAP; sx = N.new("ShaderNodeSeparateXYZ"); L.new(tco.outputs["Object"], sx.inputs[0])
        ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sx.outputs["X"], ab.inputs[0])
        gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = MAP_XHALF; L.new(ab.outputs[0], gt.inputs[0])
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(gt.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], N["Material Output"].inputs["Surface"]); return m
    gold_c = clipmat("gold_clip", "#D8A34A")
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.35, 0)); pl_ = bpy.context.active_object; pl_.scale = (2 * MAP_XHALF + 1.8, 0.6, 12.6); pl_.data.materials.append(plate); pl_.parent = MAP
    m_ = pl_.modifiers.new("b", "BEVEL"); m_.width = 0.25; m_.segments = 2
    def mapf(depth0, depth1, zoff=0.0):
        def f(th, z, lay):
            x, zz = map_xz(th, z); return (x, -(depth0 if lay == 0 else depth1), zz - MCZ + zoff)
        return f
    for a0 in (-168.0, 12.0, 192.0):
        cl = rib_cols(a0, MAP_TH[0], MAP_TH[1])
        if len(cl) > 1: column_solid(f"mrib{int(a0)}", cl, mapf(0.0, 0.8), 0, 1, barrel, MAP)
    # map plunger strip (relative to P; moved in z), map fins (relative to zf at phi = MAP_C, moved in x/z)
    mstrip_cols = []
    for k in range(-1, 3):
        w = 45.0 + 90.0 * k
        for th in np.arange(w, w + 90.0 - 1e-6, 1.5):
            if MAP_TH[0] <= th <= MAP_TH[1]: mstrip_cols.append((th, u_pl(th + 1e-3) if th == w else u_pl(th), 2.0))
        if MAP_TH[0] <= w + 90 <= MAP_TH[1]: mstrip_cols.append((w + 90.0, SP, 2.0))
    mstrip_cols.insert(0, (MAP_TH[0], u_pl(MAP_TH[0]), 2.0)); mstrip_cols.append((MAP_TH[1], u_pl(MAP_TH[1]), 2.0))
    def mrel(depth0, depth1):
        def f(th, z, lay):
            x = MK * math.radians(th - MAP_C) * R_MAP; return (x, -(depth0 if lay == 0 else depth1), MK * z)
        return f
    MSTRIP = column_solid("mstrip", mstrip_cols, mrel(0.05, 0.5), 0, 1, teal, MAP)
    MFINS = []
    for k in range(3):
        o = column_solid(f"mfin{k}", [(MAP_C + th, -3.0, -S * (0 - th) / RAMP) for th in np.arange(-FINW, 1e-6, 2.0)], mrel(0.0, 0.9), 0, 1, gold_c, MAP); MFINS.append(o)

    # ---- lights follow the camera target
    LT = []
    def alight(energy, size, col, rel):
        Ld = bpy.data.lights.new("L", "AREA"); Ld.energy = energy; Ld.size = size; Ld.color = col
        o = link(bpy.data.objects.new("L", Ld)); LT.append((o, np.array(rel))); return o
    alight(2.4e6, 170.0, (1.0, 0.95, 0.88), (-260.0, -300.0, 380.0))
    alight(0.9e6, 230.0, (0.88, 0.93, 1.0), (330.0, -260.0, 140.0))
    alight(1.4e6, 120.0, (1.0, 1.0, 1.0), (80.0, 380.0, 260.0))
    Lf = bpy.data.lights.new("Lfill", "AREA"); Lf.energy = 0.0; Lf.size = 40.0; Lf.color = (1.0, 0.98, 0.95); LFO = link(bpy.data.objects.new("Lfill", Lf))
    cam = rk.camera(sc, (0, -100, 50), (0, 0, 0), 50); cam.rotation_mode = "QUATERNION"; cam.data.clip_start = 0.5; cam.data.clip_end = 80000

    def aim(loc, tgt): return (V(tgt) - V(loc)).to_track_quat("-Z", "Y")

    def update(t, f):
        zf, phi, P, pr = mech(t)
        PL.location = (0, 0, P); ROT.location = (0, 0, zf); ROT.rotation_euler = (0, 0, math.radians(phi))
        tz = zf - REFILL_L; REF.location = (0, 0, tz); set_spring(8.0, tz + 20.0)
        bt = P + BTN_OFF + 8.0; FING.location = (0, 0, bt + 0.02 + 0.7 * (1.0 - pr))
        FRONT.location = front_offset(t); closed = cut_open(t) < 1e-5
        for o in HALVES: o.hide_render = closed
        for o in FULL: o.hide_render = not closed
        ms = map_scale(t); MAP.scale = (max(ms, 1e-4),) * 3; vis = ms > 1e-3
        for o in [MAP] + list(MAP.children): o.hide_render = not vis
        MSTRIP.location = (0, 0, MAP_Z0 + MK * (P - B0) - MCZ)
        for k, o in enumerate(MFINS):
            ph = (phi + 180.0 * (k % 2) - MAP_TH[0]) % 360.0 + MAP_TH[0] - (360.0 if k == 2 else 0.0)   # copies inside the map window
            o.location = (MK * math.radians(ph - MAP_C) * R_MAP, 0, MAP_Z0 + MK * (zf - B0) - MCZ)
        loc, tgt, lens = camera(t); cam.location = loc; cam.rotation_quaternion = aim(loc, tgt); cam.data.lens = lens
        for o, rel in LT: o.location = tuple(np.array(tgt) + rel); rk.look_at(o, tgt)
        dvec = np.array(loc) - np.array(tgt); dist = float(np.linalg.norm(dvec)); LFO.location = tuple(np.array(tgt) + dvec * 0.8 + np.array((0, 0, 0.15 * dist))); rk.look_at(LFO, tgt)
        Lf.energy = 2.5 * dist * dist * cut_open(t)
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
