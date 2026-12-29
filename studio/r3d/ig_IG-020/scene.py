"""WHY DOES A SEAT BELT SLIDE SLOWLY BUT LOCK ON A HARD PULL? Campus Atlas Instagram Reel IG-020. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A generic seat-belt retractor (no brand) on a warm trim panel: steel frame,
webbing roll on the spool, top guide, webbing up to the latch plate; the housing cover is on in the hook and removed for the
cutaway. Mechanism side (-Y): fixed gold ring with 20 internal ratchet teeth, teal pawl on the spool hub, heavy steel inertia disc
with 24 outer teeth, a spool arm + light coil spring to the disc, and the vehicle sensor (steel ball in a cone cup + red lever).
All motion comes from motion.py (state tables built from the real voice timings).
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


def webbing_mat():
    """woven polyester webbing: dark grey, twill ribs across the width + fine weave noise; UV u = length (m), v = width 0..1"""
    m = mat("webbing", "#3E444B", 0.0, 0.62); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    uv = nt.nodes.new("ShaderNodeUVMap"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs["UV"], sep.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.0; L(sep.outputs["X"], mu.inputs[0])
    mv = nt.nodes.new("ShaderNodeMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = WW; L(sep.outputs["Y"], mv.inputs[0])
    tw = nt.nodes.new("ShaderNodeMath"); tw.operation = "ADD"; L(mu.outputs[0], tw.inputs[0]); L(mv.outputs[0], tw.inputs[1])     # twill diagonal
    sc = nt.nodes.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = 1 / 0.0011; L(tw.outputs[0], sc.inputs[0])
    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; L(sc.outputs[0], sn.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(mu.outputs[0], cb.inputs["X"]); L(mv.outputs[0], cb.inputs["Y"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 4; L(cb.outputs[0], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L(sn.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 0.6; L(nz.outputs["Fac"], ad.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.0002; L(ad.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    # two thin light edge stripes (typical webbing selvedge)
    ed = nt.nodes.new("ShaderNodeMath"); ed.operation = "PINGPONG"; ed.inputs[1].default_value = 0.5; L(sep.outputs["Y"], ed.inputs[0])
    st = nt.nodes.new("ShaderNodeMapRange"); L(ed.outputs[0], st.inputs["Value"]); st.inputs["From Min"].default_value = 0.035; st.inputs["From Max"].default_value = 0.025
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(st.outputs["Result"], mx.inputs["Factor"])
    mx.inputs[6].default_value = (*hexcol("#3E444B"), 1); mx.inputs[7].default_value = (*hexcol("#8A9096"), 1); L(mx.outputs[2], b.inputs["Base Color"])
    return m


def roll_mat():
    """the end face of the webbing roll: concentric layers (radius period = webbing thickness)"""
    m = mat("roll", "#3E444B", 0.0, 0.62); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(sep.outputs["X"], cb.inputs["X"]); L(sep.outputs["Y"], cb.inputs["Y"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(cb.outputs[0], ln.inputs[0])
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 1 / TW; L(ln.outputs["Value"], ml.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; L(ml.outputs[0], fr.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); L(fr.outputs[0], mr.inputs["Value"]); mr.inputs["From Min"].default_value = 0.7; mr.inputs["From Max"].default_value = 0.95
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs["Result"], mx.inputs["Factor"])
    mx.inputs[6].default_value = (*hexcol("#454B52"), 1); mx.inputs[7].default_value = (*hexcol("#2C3136"), 1); L(mx.outputs[2], b.inputs["Base Color"])
    return m


def box(name, cx, cy, cz, sx, sy, sz, m, bev=0.0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz)); o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    o.data.materials.append(m); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = seg; bv.limit_method = "NONE"
    return o


def cyl(name, r, depth, loc, rot, m, verts=64, bev=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def rrect(w, h, r, n=10, cx=0.0, cz=0.0):
    pts = []
    for (ox, oz, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + ox + r * math.cos(a), cz + oz + r * math.sin(a)))
    return pts


def circle(r, n, cx=0.0, cz=0.0): return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def slab(name, poly, y0, y1, m, bev=0.0, holes=()):
    """extruded xz polygon from y0 to y1 (optional round holes as (cx, cz, r) cut with booleans)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in poly]; b = [bm.verts.new((x, y1, z)) for x, z in poly]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(len(poly)): j = (i + 1) % len(poly); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); bmesh_fix(o)
    for (hx, hz, hr) in holes:
        c = cyl(name + "_h", hr, abs(y1 - y0) + 0.004, (hx, (y0 + y1) / 2, hz), (math.pi / 2, 0, 0), m, 48); c.hide_render = True; c.hide_viewport = True
        bo = o.modifiers.new("h", "BOOLEAN"); bo.object = c; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def ring_solid(name, outer, inner, y0, y1, m, bev=0.0):
    """extruded ring between two closed xz polygons (same count, both counter-clockwise) from y0 to y1"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); n = len(outer)
    lo = [[bm.verts.new((x, y, z)) for (x, z) in P] for P, y in ((outer, y0), (outer, y1), (inner, y0), (inner, y1))]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[0][i], lo[0][j], lo[1][j], lo[1][i])); bm.faces.new((lo[2][j], lo[2][i], lo[3][i], lo[3][j]))
        bm.faces.new((lo[0][j], lo[0][i], lo[2][i], lo[2][j])); bm.faces.new((lo[1][i], lo[1][j], lo[3][j], lo[3][i]))
    bm.normal_update(); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    bmesh_fix(o)
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40)
    return o


def bmesh_fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()


def xz_of_clock(r, c): return (r * math.cos(-c), r * math.sin(-c))


def pivot_empty(name, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None)); e.location = loc; return e


def parent_to(o, p):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()


# ---------------- webbing strip (fixed topology, rebuilt per frame along a polyline in the xz plane at y = 0)
class Strip:
    def __init__(self, name, n, m):
        self.n = n; me = bpy.data.meshes.new(name); M = 2; nv = n * 4
        me.vertices.add(nv); faces = []
        q = lambda i, k: i * 4 + k            # k: 0 top-left(y-) 1 top-right(y+) 2 bot-right 3 bot-left
        for i in range(n - 1):
            faces += [(q(i, 0), q(i + 1, 0), q(i + 1, 1), q(i, 1)), (q(i, 3), q(i, 2), q(i + 1, 2), q(i + 1, 3)),
                      (q(i, 0), q(i, 3), q(i + 1, 3), q(i + 1, 0)), (q(i, 1), q(i + 1, 1), q(i + 1, 2), q(i, 2))]
        faces += [(q(0, 0), q(0, 1), q(0, 2), q(0, 3)), (q(n - 1, 0), q(n - 1, 3), q(n - 1, 2), q(n - 1, 1))]
        me.loops.add(len(faces) * 4); me.polygons.add(len(faces))
        me.polygons.foreach_set("loop_start", np.arange(0, len(faces) * 4, 4)); me.polygons.foreach_set("vertices", np.array(faces).ravel())
        me.polygons.foreach_set("use_smooth", np.zeros(len(faces), bool))
        self.uvl = me.uv_layers.new(name="UVMap"); self.faces = np.array(faces); me.update()
        self.o = link(bpy.data.objects.new(name, me)); me.materials.append(m)

    def set(self, pts, u0):
        P = np.array(pts); n = self.n
        d = np.gradient(P, axis=0); d /= (np.linalg.norm(d, axis=1)[:, None] + 1e-12); nrm = np.stack([d[:, 1], -d[:, 0]], 1)   # in-plane normal
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        co = np.zeros((n, 4, 3)); hw = WW / 2; ht = TW / 2
        for k, (yy, oo) in enumerate(((-hw, ht), (hw, ht), (hw, -ht), (-hw, -ht))):
            co[:, k, 0] = P[:, 0] + nrm[:, 0] * oo; co[:, k, 1] = yy; co[:, k, 2] = P[:, 1] + nrm[:, 1] * oo
        me = self.o.data; me.vertices.foreach_set("co", co.ravel())
        U = np.repeat(s + u0, 4); Vv = np.tile([0.0, 1.0, 1.0, 0.0], n)
        luv = np.stack([U, Vv], -1)[self.faces.ravel()]; self.uvl.data.foreach_set("uv", luv.ravel()); me.update()


def resample(poly, n):
    P = np.array(poly, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)


def tangent_left(R, gx, gz):
    """tangent point on the circle (centre 0, radius R) for the line to G, on the left (the webbing leaves the roll's left side)"""
    d = math.hypot(gx, gz); a = math.atan2(gz, gx); b = math.acos(R / d)
    cands = [(R * math.cos(a + b), R * math.sin(a + b)), (R * math.cos(a - b), R * math.sin(a - b))]
    return min(cands, key=lambda p: p[0])


def helix_arc(r0, c0, c1, y, rc, wire, turns, n=360):
    """points of a coil spring wound along the arc of radius r0 from clock angle c0 to c1, at y"""
    pts = []
    for k in range(n + 1):
        u = k / n; c = c0 + (c1 - c0) * u; ph = 2 * math.pi * turns * u
        rr = r0 + rc * math.cos(ph); yy = y + rc * math.sin(ph); x, z = xz_of_clock(rr, c); pts.append((x, yy, z))
    return pts


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 1.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.8
    Mt = dict(steel=mat("steel", "#A3A9AD", 0.85, 0.45, bump=0.08, bscale=1500, bdist=0.00005), dsteel=mat("dsteel", "#8B9196", 0.85, 0.5),
              gold=mat("ring", "#D8A34A", 0.25, 0.50), teal=mat("pawl", "#328F83", 0.0, 0.50), blue=mat("hub", "#34495E", 0.0, 0.55),
              dark=mat("plast", "#262C32", 0.0, 0.58), cover=mat("cover", "#34495E", 0.0, 0.62, bump=0.12, bscale=1200, bdist=0.0001),
              panel=mat("panel", "#D8CFBF", 0.0, 0.68, bump=0.10, bscale=400, bdist=0.0002), white=mat("mark", "#E8E8E3", 0.0, 0.55),
              red=mat("lever", "#B94B42", 0.0, 0.52), grey=mat("cup", "#C9CBC7", 0.0, 0.55), ball=mat("ball", "#B8BDC1", 0.9, 0.45),
              spring=mat("spring", "#C9CBC7", 0.8, 0.45))
    WEB = webbing_mat()
    # trim panel behind
    box("panel", 0.0, 0.052, 0.10, 0.60, 0.012, 0.90, Mt["panel"], 0.004)
    # frame: two side plates, back plate, top bracket with the guide slot, bottom tie
    plate = rrect(0.070, 0.080, 0.008, 8, 0.001, -0.005)
    for s_ in (-1, 1):
        y0, y1 = (s_ * 0.0255, s_ * 0.0275) if s_ > 0 else (-0.0275, -0.0255)
        slab(f"plate{s_}", plate, min(y0, y1), max(y0, y1), Mt["steel"], 0.0006, holes=((0.026, -0.036, 0.0025), (-0.026, -0.036, 0.0025)))
    box("back", 0.0365, 0.0, -0.005, 0.0025, 0.057, 0.080, Mt["steel"], 0.0006)
    box("tie", 0.0, 0.0, -0.0445, 0.066, 0.051, 0.0020, Mt["steel"], 0.0005)
    box("topbar", 0.006, 0.0, 0.0345, 0.060, 0.057, 0.0025, Mt["steel"], 0.0006)
    gx, gz = GUIDE
    box("guide_f", gx - 0.0022, 0.0, gz - 0.004, 0.0030, WW + 0.010, 0.020, Mt["dark"], 0.0010)
    box("guide_b", gx + TW + 0.0024, 0.0, gz - 0.004, 0.0030, WW + 0.010, 0.020, Mt["dark"], 0.0010)
    for s_ in (-1, 1): box(f"guide_e{s_}", gx + TW / 2 + 0.0001, s_ * (WW / 2 + 0.0035), gz - 0.004, 0.0078, 0.003, 0.020, Mt["dark"], 0.0008)
    box("bolt_plate", 0.044, 0.0, 0.012, 0.010, 0.030, 0.030, Mt["steel"], 0.0008)
    cyl("bolt", 0.0062, 0.004, (0.044, 0.0, 0.012), (0, math.pi / 2, 0), Mt["dsteel"], 6, 0.0006)
    # spool: axle, core, webbing roll (scaled per frame)
    cyl("axle", 0.0045, 0.0700, (0, -0.0090, 0), (math.pi / 2, 0, 0), Mt["dsteel"], 48)
    roll = cyl("roll", 1.0, WW, (0, 0, 0), (math.pi / 2, 0, 0), roll_mat(), 160)
    rollside = roll_mat()
    roll.data.materials[0] = rollside
    strip = Strip("web", 90, WEB)
    # latch plate (tongue) on the end of the webbing
    latch = pivot_empty("latch")
    for o in (box("lh", 0.0, 0.0, 0.010, 0.058, 0.012, 0.022, Mt["dark"], 0.004, 3),
              box("lt_l", -0.0095, 0.0, 0.034, 0.005, 0.0024, 0.030, Mt["steel"], 0.0007), box("lt_r", 0.0095, 0.0, 0.034, 0.005, 0.0024, 0.030, Mt["steel"], 0.0007),
              box("lt_t", 0.0, 0.0, 0.0470, 0.024, 0.0024, 0.006, Mt["steel"], 0.0008), box("lt_b", 0.0, 0.0, 0.0215, 0.024, 0.0024, 0.005, Mt["steel"], 0.0007)):
        parent_to(o, latch)
    # fixed ring with internal ratchet teeth (gold)
    n_in = NT * 36; inner = []
    for k in range(n_in):
        c = 2 * math.pi * k / n_in; inner.append(xz_of_clock(ring_surface(c), c))
    inner = inner[::-1]                                   # clock order -> counter-clockwise in xz
    outer = circle(RING_OUT, n_in)
    ring_solid("ring", outer, [inner[(i) % n_in] for i in range(n_in)], RING_Y[0], RING_Y[1], Mt["gold"])
    for k in range(3):
        c = math.radians(30 + 120 * k); x, z = xz_of_clock(RING_OUT - 0.0028, c)
        cyl(f"rivet{k}", 0.0016, 0.0012, (x, RING_Y[0] - 0.0004, z), (math.pi / 2, 0, 0), Mt["dsteel"], 24, 0.0003)
    # spool side: hub plate + marker, pawl + pivot pin (all parented to the spool pivot)
    sp = pivot_empty("spool")
    hub = cyl("hubplate", HUB_R, HUB_Y[1] - HUB_Y[0], (0, (HUB_Y[0] + HUB_Y[1]) / 2, 0), (math.pi / 2, 0, 0), Mt["blue"], 96, 0.0004); parent_to(hub, sp)
    x, z = xz_of_clock((HUB_R + 0.0142) / 2, PIV_C + math.pi)
    mk = box("hubmark", 0, HUB_Y[0] - 0.0002, 0, HUB_R - 0.0142, 0.0005, 0.0016, Mt["white"]); mk.location = (x, HUB_Y[0] - 0.0002, z); mk.rotation_euler = (0, PIV_C + math.pi, 0); parent_to(mk, sp)
    pawl_piv = pivot_empty("pawlpiv"); px, pz = xz_of_clock(PIV_R, PIV_C); pawl_piv.location = (px, 0, pz); parent_to(pawl_piv, sp)
    # pawl outline in its own local frame (u radial at PIV_C, v tangential +c) at beta = 0, then mapped to xz
    piv_l, tip_l, a0 = pawl_local(0.0)
    dirv = np.array([math.cos(a0), math.sin(a0)]); perp = np.array([-dirv[1], dirv[0]])
    shape = []
    for k in range(13):          # rounded tail around the pivot
        ang = math.pi / 2 + math.pi * k / 12; shape.append(piv_l + 0.0030 * (math.cos(ang) * dirv + math.sin(ang) * perp))
    shape += [piv_l + dirv * PAWL_L * 0.72 - perp * 0.0030, tip_l - perp * 0.0012 - dirv * 0.0004, tip_l + perp * 0.0010, piv_l + dirv * PAWL_L * 0.55 + perp * 0.0030]
    def uv_to_xz(p):
        u, v = p; c = PIV_C + math.atan2(v, u); r = math.hypot(u, v); return xz_of_clock(r, c)
    poly = [uv_to_xz(p) for p in shape]
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    if area < 0: poly = poly[::-1]
    pw = slab("pawl", poly, PAWL_Y[0], PAWL_Y[1], Mt["teal"], 0.0004)
    bpy.context.view_layer.update(); pw.data.transform(Matrix.Translation(V((-px, 0, -pz)))); pw.location = (px, 0, pz); parent_to(pw, pawl_piv)
    pin = cyl("pawlpin", 0.0011, 0.0034, (px, PAWL_Y[0] - 0.0006, pz), (math.pi / 2, 0, 0), Mt["dsteel"], 24); parent_to(pin, sp)
    # inertia disc with 24 outer teeth (flank at disc-frame clock angles k * DPITCH; body 8 deg behind it, then a 7 deg gap)
    dp = pivot_empty("disc")
    pts = []
    for k in range(DISC_NT):
        base = k * DPITCH
        for c, r in ((base - math.radians(8.0), DISC_R), (base - math.radians(5.5), DISC_TR), (base - math.radians(0.4), DISC_TR), (base, DISC_R)):
            pts.append(xz_of_clock(r, c))
        for j in range(1, 4): pts.append(xz_of_clock(DISC_R, base + math.radians(7.0) * j / 4))
    pts = pts[::-1]
    dsk = slab("disc", pts, DISC_Y[0], DISC_Y[1], Mt["steel"], 0.0003); parent_to(dsk, dp)
    dm = box("discmark", 0, 0, 0, DISC_R - 0.0062, 0.0005, 0.0016, Mt["white"]); x, z = xz_of_clock((DISC_R + 0.0062) / 2, DISC_LUG - math.radians(40))
    dm.location = (x, DISC_Y[0] - 0.0002, z); dm.rotation_euler = (0, DISC_LUG - math.radians(40), 0); parent_to(dm, dp)
    x, z = xz_of_clock(0.0084, DISC_LUG); dpost = cyl("discpost", 0.0010, 0.0036, (x, DISC_Y[0] - 0.0018, z), (math.pi / 2, 0, 0), Mt["dsteel"], 20); parent_to(dpost, dp)
    for k in range(3):
        x, z = xz_of_clock(0.0062, DISC_LUG + math.radians(60 + 120 * k)); h_ = cyl(f"discdot{k}", 0.0011, 0.0004, (x, DISC_Y[0] - 0.0001, z), (math.pi / 2, 0, 0), Mt["dsteel"], 20); parent_to(h_, dp)
    # spool arm in front of the disc (on the axle end) + its spring post
    arm_poly = []
    x0, z0 = 0, 0
    for k in range(17): arm_poly.append(xz_of_clock(0.0050, HUB_LUG + math.pi / 2 + math.pi * k / 16))
    for k in range(17): arm_poly.append(xz_of_clock(0.0096, HUB_LUG - math.radians(11) + math.radians(22) * k / 16))
    arm_poly = arm_poly[::-1]
    arm = slab("arm", arm_poly, -0.0436, -0.0414, Mt["blue"], 0.0004); parent_to(arm, sp)
    x, z = xz_of_clock(0.0084, HUB_LUG); apost = cyl("armpost", 0.0010, 0.0030, (x, -0.0412 + 0.0001, z), (math.pi / 2, 0, 0), Mt["dsteel"], 20); parent_to(apost, sp)
    x, z = xz_of_clock(0.0074, HUB_LUG); am = box("armmark", x, -0.0438, z, 0.0034, 0.0004, 0.0012, Mt["white"]); am.rotation_euler = (0, HUB_LUG, 0); parent_to(am, sp)
    nut = cyl("axlenut", 0.0040, 0.0020, (0, -0.0444, 0), (math.pi / 2, 0, 0), Mt["dsteel"], 6, 0.0003); parent_to(nut, sp)
    # spring curve object (rebuilt per frame)
    sme = bpy.data.meshes.new("spring"); NSP, NRG = 361, 8
    sme.vertices.add(NSP * NRG); sf = []
    for i_ in range(NSP - 1):
        for j_ in range(NRG): sf.append((i_ * NRG + j_, i_ * NRG + (j_ + 1) % NRG, (i_ + 1) * NRG + (j_ + 1) % NRG, (i_ + 1) * NRG + j_))
    sme.loops.add(len(sf) * 4); sme.polygons.add(len(sf)); sme.polygons.foreach_set("loop_start", np.arange(0, len(sf) * 4, 4)); sme.polygons.foreach_set("vertices", np.array(sf).ravel())
    sme.polygons.foreach_set("use_smooth", np.ones(len(sf), bool)); sme.update(); spring = link(bpy.data.objects.new("spring", sme)); spring.data.materials.append(Mt["spring"])
    def tube(P, rad):
        P = np.array(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
        a = np.cross(d, [0, 1.0, 0]); a /= (np.linalg.norm(a, axis=1)[:, None] + 1e-12); b = np.cross(d, a)
        ang = np.linspace(0, 2 * np.pi, NRG, endpoint=False)
        V_ = P[:, None, :] + rad * (np.cos(ang)[None, :, None] * a[:, None, :] + np.sin(ang)[None, :, None] * b[:, None, :])
        sme.vertices.foreach_set("co", V_.reshape(-1).astype(np.float32)); sme.update()
    # vehicle sensor: housing, cone cup, ball, lever
    yc = (LEV_Y[0] + LEV_Y[1]) / 2; ybc = BALL_Y
    box("senshouse", 0.0060, ybc, -0.0348, 0.030, 0.014, 0.0040, Mt["dark"], 0.0008)
    box("sensarm", 0.0175, ybc - 0.0010, -0.0262, 0.0040, 0.010, 0.0200, Mt["dark"], 0.0008)
    apex_z = BALL0[1] - BALL_R / math.cos(CONE); top_r = 0.0075
    bm = bmesh.new(); nseg = 64; ringv = []
    for (r, z) in ((0.0, apex_z - 0.0012), (0.0012 / math.tan(CONE) + 0.0, apex_z - 0.0012 + 0.0), (top_r + 0.0012, apex_z + top_r * math.tan(CONE) - 0.0004),
                   (top_r, apex_z + top_r * math.tan(CONE)), (0.0003, apex_z + 0.0002)):
        ringv.append([bm.verts.new((BALL0[0] + r * math.cos(2 * math.pi * k / nseg), ybc + r * math.sin(2 * math.pi * k / nseg), z)) for k in range(nseg)])
    for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 4)):
        for k in range(nseg): j = (k + 1) % nseg; bm.faces.new((ringv[a_][k], ringv[a_][j], ringv[b_][j], ringv[b_][k]))
    me = bpy.data.meshes.new("cup"); bm.to_mesh(me); bm.free(); cup = link(bpy.data.objects.new("cup", me)); cup.data.materials.append(Mt["grey"]); bmesh_fix(cup)
    for p in cup.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=BALL_R, segments=48, ring_count=24, location=(BALL0[0], ybc, BALL0[1])); ball = bpy.context.active_object; ball.data.materials.append(Mt["ball"]); bpy.ops.object.shade_smooth()
    lev = pivot_empty("lever", (LEV_PIV[0], 0, LEV_PIV[1]))
    a0, end0, tip0 = lever(0.0)
    # lever drawn along +x in its local frame (rotated by -a0 about y later): bar from the pivot to the end + up-turned finger
    lv = box("leverbar", -LEV_L / 2, yc, 0.0, LEV_L + 0.003, LEV_Y[1] - LEV_Y[0], LEV_TH, Mt["red"], 0.0003)
    fg = box("finger", -LEV_L + 0.0007, (FINGER_Y[0] + FINGER_Y[1]) / 2, (FINGER + LEV_TH / 2) / 2, 0.0014, FINGER_Y[1] - FINGER_Y[0], FINGER + LEV_TH / 2, Mt["red"], 0.0002)
    hd = cyl("leverhub", 0.0018, LEV_Y[1] - LEV_Y[0] + 0.001, (0, yc, 0), (math.pi / 2, 0, 0), Mt["red"], 32)
    for o in (lv, fg, hd): o.location = (o.location[0] + LEV_PIV[0], o.location[1], o.location[2] + LEV_PIV[1]); parent_to(o, lev)
    cyl("leverpin", 0.0008, LEV_Y[1] - LEV_Y[0] + 0.004, (LEV_PIV[0], yc, LEV_PIV[1]), (math.pi / 2, 0, 0), Mt["dsteel"], 16)
    # cover (housing): hides everything but the panel in the hook
    cx0, cx1 = COVER["x"]; cz0, cz1 = COVER["z"]; cy0, cy1 = COVER["y"]
    cov = box("cover", (cx0 + cx1) / 2, (cy0 + cy1) / 2, (cz0 + cz1) / 2, cx1 - cx0, cy1 - cy0, cz1 - cz0, Mt["cover"], 0.008, 4)
    bez = box("bezel", gx + TW / 2, 0.0, cz1 + 0.0012, 0.010, WW + 0.012, 0.0030, Mt["dark"], 0.0010)
    ins = box("cov_inset", (cx0 + cx1) / 2 + 0.001, cy0 - 0.0006, (cz0 + cz1) / 2 - 0.004, cx1 - cx0 - 0.016, 0.0016, cz1 - cz0 - 0.030, Mt["blue"], 0.004, 3)
    cap = box("cov_cap", (cx0 + cx1) / 2, (cy0 + cy1) / 2, cz1 - 0.004, cx1 - cx0 + 0.002, cy1 - cy0 + 0.002, 0.010, Mt["dark"], 0.004, 3)
    ribs = [box(f"cov_rib{k}", cx1 + 0.0006, cy0 + 0.012 + k * 0.006, (cz0 + cz1) / 2 - 0.01, 0.0016, 0.0022, 0.050, Mt["dark"], 0.0006) for k in range(4)]
    cvl = [cov, bez, ins, cap, *ribs]
    for k, (bx_, bz_) in enumerate(((0.030, -0.036), (-0.030, -0.036))):
        cvl.append(cyl(f"cscrew{k}", 0.0026, 0.0012, (bx_, cy0 - 0.0004, bz_), (math.pi / 2, 0, 0), Mt["dsteel"], 24, 0.0003))
    # soft 3-point light around the shot target
    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.visible_camera = False; o.visible_glossy = False; return o
    LK = [(alight(60, 1.2, (1.0, 0.96, 0.91)), V((-0.9, -1.1, 1.0))), (alight(24, 1.5, (0.93, 0.96, 1.0)), V((1.2, -0.9, 0.3))),
          (alight(30, 0.8, (1.0, 1.0, 1.0)), V((0.3, 1.1, 0.9)))]
    cam = rk.camera(sc, (0, -1, 0.3), (0, 0, 0.05), 40); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.004; cam.data.clip_end = 30; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc_ = zc_.cross(xc)
        return Matrix((xc, yc_, zc_)).transposed().to_quaternion()

    def update(t, f):
        s = state(t); th, lag, beta, u = float(s["th"]), float(s["lag"]), float(s["beta"]), float(s["ball"]); p = float(s["pay"])
        R = coil_r(p); roll.scale = (R, R, 1.0); roll.rotation_euler = (math.pi / 2, th, 0)
        sp.rotation_euler = (0, th, 0); dp.rotation_euler = (0, th - lag, 0); pawl_piv.rotation_euler = (0, beta, 0)
        # webbing path: tangent on the roll -> guide -> straight up to the latch plate
        tx, tz = tangent_left(R, gx, gz); zt = LATCH_Z0 + p
        path = resample([(tx, tz), (gx, gz), (gx, zt + 0.004)], strip.n); strip.set(path, -p)
        latch.location = (gx, 0.0, zt)
        # spring between the arm post (spool) and the disc post
        c0, c1 = th + HUB_LUG + math.radians(4.5), th - lag + DISC_LUG - math.radians(4.5)
        pts_ = helix_arc(0.0084, c0, c1, -0.0424, 0.0009, 0.0003, 6)
        tube(pts_, 0.00028)
        bx_, bz_ = ball_pos(u); ball.location = (bx_, ybc, bz_); ball.rotation_euler = (0, BALL_TRAVEL * u / BALL_R, 0)
        a_, _, _ = lever(u); lev.rotation_euler = (0, -(a_ - math.pi), 0)
        for o in cvl: o.hide_render = not cover_on(t)
        (loc, tgt), lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        dist = (V(tgt) - V(loc)).length; cam.data.dof.focus_distance = dist; cam.data.dof.aperture_fstop = 14.0 * max(1.0, dist / 0.25)
        for i_, (o, off) in enumerate(LK):
            k_ = max(0.25, dist / 0.55); o.location = V(tgt) + off * k_; rk.look_at(o, tgt)
            o.data.size = (1.2, 1.5, 0.8)[i_] * k_; o.data.energy = (60, 24, 30)[i_] * k_ * k_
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
