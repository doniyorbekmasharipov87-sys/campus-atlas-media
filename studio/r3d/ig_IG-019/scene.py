"""WHY DOES A TAPE MEASURE STAND OUT STRAIGHT IN MID-AIR? Campus Atlas Instagram Reel IG-019. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). Two generic tape-measure cases (no brand) at the edge of an oak workbench: case A
(the real, curved blade) on a birch riser, case B (same steel and thickness, flattened) on the bench. Blade meshes are rebuilt every
frame from motion.blade_line (elastica under own weight, the coil inside the case, the fold model), with a printed face, plain
back, steel edges and an end hook. Two cut sections on the bench show the cross-sections (cut faces teal).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix

TEX = os.path.join(os.environ.get("TC", "/home/claude/ic19"), "blade_print.png")
M_ACROSS = 11


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, coat=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.4
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def node(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k == "op": n.operation = v
        elif k == "dt": n.data_type = v
        else: n.inputs[k].default_value = v
    return n


def print_mat():
    m = mat("print", "#E2BE4E", 0.0, 0.46, coat=0.15); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(TEX); tx.interpolation = "Cubic"; tx.extension = "CLIP"
    uv = nt.nodes.new("ShaderNodeUVMap"); nt.links.new(uv.outputs["UV"], tx.inputs["Vector"]); nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    return m


def wood_mat(name, c1, c2, scale=(1, 1, 1), ring=4.0):
    m = mat(name, c1, 0.0, 0.58); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; L(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = ring; wv.inputs["Distortion"].default_value = 2.2; wv.inputs["Detail"].default_value = 6; wv.inputs["Detail Scale"].default_value = 3.0; wv.inputs["Detail Roughness"].default_value = 0.6
    L(mp.outputs["Vector"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol(c1), 1); cr.color_ramp.elements[1].color = (*hexcol(c2), 1); L(wv.outputs["Fac"], cr.inputs[0])
    L(cr.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.0005; L(wv.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def roll_mat():
    """edge of the coiled blade: fine concentric rings (yellow paint / dark steel edge)"""
    m = mat("roll", "#C9A43F", 0.3, 0.5); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    vm = node(nt, "ShaderNodeCombineXYZ"); L(sep.outputs["X"], vm.inputs["X"]); L(sep.outputs["Y"], vm.inputs["Y"])
    ln = node(nt, "ShaderNodeVectorMath", op="LENGTH"); L(vm.outputs[0], ln.inputs[0])
    ml = node(nt, "ShaderNodeMath", op="MULTIPLY"); L(ln.outputs["Value"], ml.inputs[0]); ml.inputs[1].default_value = 1 / 0.0009
    fr = node(nt, "ShaderNodeMath", op="FRACT"); L(ml.outputs[0], fr.inputs[0])
    sm = node(nt, "ShaderNodeMapRange"); L(fr.outputs[0], sm.inputs["Value"]); sm.inputs["From Min"].default_value = 0.55; sm.inputs["From Max"].default_value = 0.9
    mx = node(nt, "ShaderNodeMix", dt="RGBA"); L(sm.outputs["Result"], mx.inputs["Factor"]); mx.inputs[6].default_value = (*hexcol("#DDB847"), 1); mx.inputs[7].default_value = (*hexcol("#5E5A52"), 1)
    L(mx.outputs[2], b.inputs["Base Color"]); return m


def box(name, cx, cy, cz, sx, sy, sz, m, bev=0.0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz)); o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    o.data.materials.append(m)
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = seg; bv.limit_method = "NONE"; bpy.ops.object.transform_apply(scale=True)
    return o


def cyl(name, r, depth, loc, rot, m, verts=64, bev=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def rrect(w, h, r, n=10, cx=0.0, cz=0.0):
    """rounded rectangle polygon in xz (counter-clockwise), centre (cx, cz)"""
    pts = []
    for (ox, oz, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + ox + r * math.cos(a), cz + oz + r * math.sin(a)))
    return pts


def ring_solid(name, outer, inner, y0, y1, m):
    """extruded ring between two closed xz polygons (same count) from y0 to y1"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); n = len(outer)
    lo = [[bm.verts.new((x, y, z)) for (x, z) in P] for P, y in ((outer, y0), (outer, y1), (inner, y0), (inner, y1))]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[0][i], lo[0][j], lo[1][j], lo[1][i]))          # outer skin
        bm.faces.new((lo[2][j], lo[2][i], lo[3][i], lo[3][j]))          # inner skin
        bm.faces.new((lo[0][j], lo[0][i], lo[2][i], lo[2][j]))          # y0 face
        bm.faces.new((lo[1][i], lo[1][j], lo[3][j], lo[3][i]))          # y1 face
    bm.normal_update(); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = False
    return o


def slab(name, poly, y0, y1, m, bev=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in poly]; b = [bm.verts.new((x, y1, z)) for x, z in poly]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(len(poly)): j = (i + 1) % len(poly); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 3; bv.limit_method = "ANGLE"
    return o


# ---------------- blade mesh with fixed topology
class Blade:
    def __init__(self, name, nst, mats, caps=(1, 1)):
        self.n = nst; M = M_ACROSS; self.M = M
        me = bpy.data.meshes.new(name); nv = nst * M * 2
        me.vertices.add(nv); faces, fm = [], []
        top = lambda i, j: i * M + j; bot = lambda i, j: nst * M + i * M + j
        for i in range(nst - 1):
            for j in range(M - 1):
                faces.append((top(i, j), top(i + 1, j), top(i + 1, j + 1), top(i, j + 1))); fm.append(0)
                faces.append((bot(i, j), bot(i, j + 1), bot(i + 1, j + 1), bot(i + 1, j))); fm.append(1)
            faces.append((top(i, 0), bot(i, 0), bot(i + 1, 0), top(i + 1, 0))); fm.append(2)
            faces.append((top(i, M - 1), top(i + 1, M - 1), bot(i + 1, M - 1), bot(i, M - 1))); fm.append(2)
        for (i, c) in ((0, caps[0]), (nst - 1, caps[1])):
            for j in range(M - 1):
                q = (top(i, j), top(i, j + 1), bot(i, j + 1), bot(i, j)); faces.append(q if i == 0 else q[::-1]); fm.append(c)
        me.loops.add(len(faces) * 4); me.polygons.add(len(faces))
        me.polygons.foreach_set("loop_start", np.arange(0, len(faces) * 4, 4)); me.polygons.foreach_set("vertices", np.array(faces).ravel())
        me.polygons.foreach_set("material_index", np.array(fm)); me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        self.uvl = me.uv_layers.new(name="UVMap"); self.faces = np.array(faces)
        me.update(); self.o = link(bpy.data.objects.new(name, me))
        for m in mats: me.materials.append(m)
        self.yl = np.linspace(-BW / 2, BW / 2, M)

    def set(self, base, s, x, z, dep):
        """centreline in the case frame -> vertices (world)"""
        tx, tz = np.gradient(x), np.gradient(z); nn = np.hypot(tx, tz) + 1e-12; tx, tz = tx / nn, tz / nn
        nx, nz = tz, -tx                                           # 'up' normal for the outside blade
        prof = -(dep[:, None]) * (1 - (2 * self.yl[None, :] / BW) ** 2)    # concave up
        v = []
        for off in (BT / 2, -BT / 2):
            o_ = prof + off
            X = base[0] + x[:, None] + nx[:, None] * o_; Z = base[2] + z[:, None] + nz[:, None] * o_; Y = base[1] + np.broadcast_to(self.yl[None, :], X.shape)
            v.append(np.stack([X, Y, Z], -1).reshape(-1, 3))
        co = np.concatenate(v); me = self.o.data; me.vertices.foreach_set("co", co.ravel())
        U = np.concatenate([np.repeat(s / 2.0, self.M), np.repeat(s / 2.0, self.M)]); Vv = np.concatenate([np.tile((self.yl / BW + 0.5), self.n)] * 2)
        luv = np.stack([U, Vv], -1)[self.faces.ravel()]; self.uvl.data.foreach_set("uv", luv.ravel()); me.update()
        return nx, nz


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.8
    Mt = dict(blue=mat("caseblue", "#34495E", 0.0, 0.62, bump=0.15, bscale=900, bdist=0.0002), grey=mat("insert", "#8E949A", 0.0, 0.52),
              inner=mat("inner", "#A9ADAA", 0.0, 0.65), gold=mat("lock", "#D8A34A", 0.0, 0.55), metal=mat("metal", "#A3A9AD", 0.85, 0.45),
              dark=mat("dark", "#262C32", 0.0, 0.6), back=mat("bback", "#D9B84A", 0.0, 0.5), edge=mat("bedge", "#8C9196", 0.8, 0.45),
              teal=mat("cut", "#328F83", 0.0, 0.55), floor=mat("floor", "#C9CBC7", 0.0, 0.7), screw=mat("screw", "#7D8388", 0.8, 0.5))
    PR = print_mat()
    # workbench (oak), riser (birch), floor far below
    box("bench", -0.585, 0.0, -0.02, 1.23, 1.6, 0.04, wood_mat("oak", "#C8A97E", "#B08D62", (1, 8, 1), 1.2), 0.0025)
    box("riser", -0.055, YA, RISER_H / 2, 0.11, 0.085, RISER_H, wood_mat("birch", "#D2B48A", "#C29F72", (6, 1, 1), 2.5), 0.002)
    oak_leg = wood_mat("oakleg", "#C2A276", "#AD8A5E", (8, 8, 1), 1.2)
    for lx in (-1.14, -0.035):
        for ly in (-0.74, 0.74): box(f"leg{lx}{ly}", lx, ly, -0.895, 0.05, 0.05, 1.71, oak_leg, 0.003)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -1.75)); fl = bpy.context.active_object; fl.data.materials.append(Mt["floor"])
    parts = {}

    def build_case(tag, base):
        bx, by, bz = base; cx, cz = bx - CASE_L / 2, bz + CASE_H / 2
        outer = rrect(CASE_L, CASE_H, 0.014, 10, cx, cz); inner = rrect(CASE_L - 0.005, CASE_H - 0.005, 0.0115, 10, cx, cz)
        hw = BW / 2 + 0.001
        near = ring_solid(f"band_n{tag}", outer, inner, by - hw, by, Mt["blue"]); far = ring_solid(f"band_f{tag}", outer, inner, by, by + hw, Mt["blue"])
        cut = box(f"slot{tag}", bx - 0.001, by, bz + MOUTH_Z, 0.012, BW + 0.0016, 0.0042, Mt["dark"]); cut.hide_render = True; cut.hide_viewport = True
        for o in (near, far): bo = o.modifiers.new("slot", "BOOLEAN"); bo.object = cut; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
        wall = 0.0055; P = rrect(CASE_L, CASE_H, 0.014, 10, cx, cz)
        wn = slab(f"wall_n{tag}", P, by - hw - wall, by - hw, Mt["blue"], 0.0025); wf = slab(f"wall_f{tag}", P, by + hw, by + hw + wall, Mt["blue"], 0.0025)
        wif = slab(f"wall_fi{tag}", rrect(CASE_L - 0.005, CASE_H - 0.005, 0.0115, 10, cx, cz), by + hw - 0.0004, by + hw, Mt["inner"])
        sx, sz = bx + SPOOL[0], bz + SPOOL[1]
        ins_n = cyl(f"ins_n{tag}", 0.0245, 0.0016, (sx, by - hw - wall - 0.0006, sz), (math.pi / 2, 0, 0), Mt["grey"], 96, 0.0006)
        ins_f = cyl(f"ins_f{tag}", 0.0245, 0.0016, (sx, by + hw + wall + 0.0006, sz), (math.pi / 2, 0, 0), Mt["grey"], 96, 0.0006)
        rim = cyl(f"rim_n{tag}", 0.0085, 0.0024, (sx, by - hw - wall - 0.0012, sz), (math.pi / 2, 0, 0), Mt["blue"], 64, 0.0006)
        scr = []
        for k in range(3):
            a = math.radians(90 + 120 * k); px, pz = cx + 0.029 * math.cos(a) * 1.05, cz + 0.029 * math.sin(a) * 1.05
            px = min(max(px, bx - CASE_L + 0.008), bx - 0.008); pz = min(max(pz, bz + 0.008), bz + CASE_H - 0.008)
            scr.append(cyl(f"scr{tag}{k}", 0.0021, 0.0012, (px, by - hw - wall - 0.0003, pz), (math.pi / 2, 0, 0), Mt["screw"], 24, 0.0003))
        lock = box(f"lock{tag}", bx - 0.018, by, bz + CASE_H + 0.0012, 0.018, 0.012, 0.004, Mt["gold"], 0.0012)
        rid = [box(f"rid{tag}{k}", bx - 0.024 + k * 0.004, by, bz + CASE_H + 0.0034, 0.0012, 0.011, 0.0008, Mt["gold"], 0.0003) for k in range(4)]
        guard = box(f"guard{tag}", bx + 0.0006, by, bz + MOUTH_Z - 0.0034, 0.0030, BW + 0.004, 0.0016, Mt["metal"], 0.0005)
        clip = box(f"clip{tag}", bx - 0.040, by + hw + wall + 0.0022, bz + 0.040, 0.020, 0.0012, 0.050, Mt["metal"], 0.0005)
        foot = box(f"foot{tag}", bx - CASE_L / 2, by, bz + 0.0008, CASE_L - 0.02, CASE_D - 0.004, 0.0016, Mt["dark"], 0.0005)
        roll = cyl(f"roll{tag}", RC - 0.0004, BW, (sx, by, sz), (math.pi / 2, 0, 0), roll_mat(), 128)
        hub = cyl(f"hub{tag}", 0.0105, BW + 0.0016, (sx, by, sz), (math.pi / 2, 0, 0), Mt["grey"], 64, 0.0005)
        hubm = [box(f"hubm{tag}{k}", sx, by - BW / 2 - 0.0009, sz, 0.017, 0.0006, 0.0022, Mt["dark"]) for k in range(1)]
        hubp = bpy.data.objects.new(f"hubpivot{tag}", None); link(hubp); hubp.location = (sx, by, sz); bpy.context.view_layer.update()
        for o in (roll, hub, *hubm):
            mw = o.matrix_world.copy(); o.parent = hubp; o.matrix_parent_inverse = hubp.matrix_world.inverted()
        parts[tag] = dict(near=[near, wn, ins_n, rim, *scr], all=[near, far, wn, wf, wif, ins_n, ins_f, rim, *scr, lock, *rid, guard, clip, foot, roll, hub, *hubm], hub=hubp)

    build_case("A", case_base("A")); build_case("B", case_base("B"))
    blades = {w: Blade(f"blade{w}", NST, [PR, Mt["back"], Mt["edge"]]) for w in "AB"}
    # end hooks (local frame: x out along the blade, z = blade normal, y lateral)
    def hook(tag):
        me = bpy.data.meshes.new("hook" + tag); bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.017, BW + 0.0016, 0.0006), verts=bm.verts); bmesh.ops.translate(bm, vec=(-0.0085 + 0.0006, 0, 0.0005), verts=bm.verts)
        lip = bmesh.new(); bmesh.ops.create_cube(lip, size=1.0); bmesh.ops.scale(lip, vec=(0.0008, BW + 0.0016, 0.0105), verts=lip.verts); bmesh.ops.translate(lip, vec=(0.0010, 0, -0.0045), verts=lip.verts)
        bm.to_mesh(me); me2 = bpy.data.meshes.new("lip"); lip.to_mesh(me2); bm.free(); lip.free()
        o = link(bpy.data.objects.new("hook" + tag, me)); o.data.materials.append(Mt["metal"])
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.0002; bv.segments = 2
        l2 = link(bpy.data.objects.new("lip" + tag, me2)); l2.data.materials.append(Mt["metal"]); l2.parent = o
        bv = l2.modifiers.new("bv", "BEVEL"); bv.width = 0.0003; bv.segments = 2
        for k, yy in enumerate((-0.006, 0.006)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0016, segments=16, ring_count=8, location=(-0.0085, yy, 0.0008)); r_ = bpy.context.active_object; r_.scale = (1, 1, 0.45)
            r_.data.materials.append(Mt["screw"]); bpy.ops.object.shade_smooth(); r_.parent = o
        return o
    hooks = {w: hook(w) for w in "AB"}
    # bench cut sections (flat at BENCH_Y[0], curved at BENCH_Y[1]), cut faces teal at x = BENCH_X
    secs = []
    for zz, d_ in ((BENCH_Z[0], 0.0), (BENCH_Z[1], DEPTH)):
        bl = Blade(f"sec{zz}", 40, [PR, Mt["back"], Mt["edge"], Mt["teal"]], caps=(3, 2))
        s_ = np.linspace(0.30, 0.30 + BENCH_L, 40); x_ = -(s_ - 0.30); z_ = np.zeros(40)
        x0 = BENCH_X if not d_ else BENCH_X - 0.002
        bl.set((x0, BENCH_Y, zz), s_, x_, z_, np.full(40, d_)); secs.append(bl)
        top = zz - d_ - BT / 2
        if not d_: box(f"plinth{zz}", x0 - 0.032, BENCH_Y, top / 2, 0.052, 0.020, top, Mt["grey"], 0.0012)
        else:      # bridge over the flat section: deck + two legs outside the flat blade
            box("bridge", x0 - 0.035, BENCH_Y, top - 0.003, 0.030, 0.046, 0.006, Mt["grey"], 0.0010)
            for sy in (-1, 1): box(f"leg{sy}", x0 - 0.035, BENCH_Y + sy * 0.0200, (top - 0.006) / 2, 0.026, 0.005, top - 0.006, Mt["grey"], 0.0008)
    # soft 3-point light around the shot target
    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.visible_camera = False; o.visible_glossy = False; return o
    LK = [(alight(60, 1.2, (1.0, 0.96, 0.91)), V((-0.9, -1.1, 1.0))), (alight(22, 1.5, (0.93, 0.96, 1.0)), V((1.2, -0.9, 0.3))),
          (alight(30, 0.8, (1.0, 1.0, 1.0)), V((0.3, 1.1, 0.9)))]
    cam = rk.camera(sc, (0, -1, 0.3), (0, 0, 0.05), 40); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.004; cam.data.clip_end = 30; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def place_hook(w, base, s, x, z, nx, nz):
        ax, az = -(np.gradient(x)[0]), -(np.gradient(z)[0]); nn = math.hypot(ax, az); ax, az = ax / nn, az / nn
        X = V((ax, 0, az)); Zn = V((nx[0], 0, nz[0])); Y = Zn.cross(X)
        m3 = Matrix((X, Y, Zn)).transposed(); h = hooks[w]
        h.matrix_world = Matrix.Translation(V((base[0] + x[0], base[1], base[2] + z[0])) + Zn * (BT / 2)) @ m3.to_4x4()

    def update(t, f):
        for w in "AB":
            vis = w == "A" or show_b(t)
            b = blades[w]; base = case_base(w)
            for o in parts[w]["all"] + [b.o, hooks[w]] + list(hooks[w].children): o.hide_render = not vis
            if not vis: continue
            s, x, z, th, dep = blade_line(t, w); nx, nz = b.set(base, s, x, z, dep); place_hook(w, base, s, x, z, nx, nz)
            parts[w]["hub"].rotation_euler = (0, spool_angle(t, w), 0)
            if w == "A":
                for o in parts[w]["near"]: o.hide_render = cutaway(t)
        (loc, tgt), lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        dist = (V(tgt) - V(loc)).length; cam.data.dof.focus_distance = dist; cam.data.dof.aperture_fstop = fs * max(1.0, dist / 0.25)
        for i_, (o, off) in enumerate(LK):
            k_ = max(0.25, dist / 0.55); o.location = V(tgt) + off * k_; rk.look_at(o, tgt)
            o.data.size = (1.2, 1.5, 0.8)[i_] * k_; o.data.energy = (60, 22, 30)[i_] * k_ * k_
        sc.frame_set(f)
    return sc, update, dict(cam=cam)


if __name__ == "__main__":
    if not os.path.exists(TEX):
        os.makedirs(os.path.dirname(TEX), exist_ok=True); import subprocess; subprocess.run([sys.executable, os.path.join(HERE, "blade_tex.py"), TEX], check=True)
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
