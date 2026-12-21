"""Mesh/material helpers (from studio/r3d/tusi/scene.py) + lathe + bevel-gear mesh."""
import math, numpy as np, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
import realkit as rk
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.34, 0.077, 0.72), (0.0, 0.91, 0.35)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
V = Vector; PI = math.pi
FY = (PI / 2, 0, 0)                                              # cylinder axis along y

def emis(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = s
    return m
def brushed(name, col, rough, scale):
    m = rk.material(name, col, 1.0, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = 3
    q = nt.nodes.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = rough - 0.07; q.inputs["To Max"].default_value = rough + 0.10
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0]); nt.links.new(n.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Roughness"])
    return m
def lathed(name, col, rough):                                    # concentric turning marks round the y axis
    m = rk.material(name, col, 1.0, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    tc, mp, ln, n1, q = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeVectorMath"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange")
    mp.inputs["Scale"].default_value = (1, 0, 1); ln.operation = "LENGTH"; n1.noise_dimensions = "1D"; n1.inputs["Scale"].default_value = 9; n1.inputs["Detail"].default_value = 4
    q.inputs["To Min"].default_value = rough - 0.08; q.inputs["To Max"].default_value = rough + 0.10
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ln.inputs[0]); nt.links.new(ln.outputs["Value"], n1.inputs["W"]); nt.links.new(n1.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Roughness"])
    return m
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def empty(name, parent=None): return link(bpy.data.objects.new(name, None), parent)
def bevel(o, w, s=3): b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = s; b.limit_method = "ANGLE"
def cyl(rad, h, loc, m, v=64, rot=FY, bev=0.0, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=rad, depth=h, location=loc, rotation=rot); o = bpy.context.active_object
    o.data.materials.append(m)
    if v > 8: bpy.ops.object.shade_smooth()
    if bev: bevel(o, bev)
    if v > 8: o.modifiers.new("wn", "WEIGHTED_NORMAL")
    o.parent = parent; return o
def box(size, loc, m, rot=(0, 0, 0), bev=0.08, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); bevel(o, bev); o.parent = parent; return o
def torus(Rm, rm, loc, m, parent=None, rot=FY, seg_=160):
    bpy.ops.mesh.primitive_torus_add(major_radius=Rm, minor_radius=rm, major_segments=seg_, minor_segments=12, location=loc, rotation=rot); o = bpy.context.active_object
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = parent; return o
def circ(rad, n=96, c=(0, 0)): return [(c[0] + rad * math.cos(2 * PI * i / n), c[1] + rad * math.sin(2 * PI * i / n)) for i in range(n)]
def slab(name, outer, holes, y0, y1, m, parent=None, bev=0.0, smooth_wall=True):
    """Solid plate from 2D loops (u, v) with u = z (up), v = x (right); y from y0 (front) to y1 (back)."""
    loops = [outer] + holes; me = bpy.data.meshes.new(name); bm = bmesh.new(); fr, bk = [], []
    for lp in loops:
        a = [bm.verts.new((v, y0, u)) for u, v in lp]; b = [bm.verts.new((v, y1, u)) for u, v in lp]; n = len(lp)
        for i in range(n): f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])); f.smooth = smooth_wall
        fr += a; bk += b
    for t in tessellate_polygon([[V((u, v, 0)) for u, v in lp] for lp in loops]):
        try: bm.faces.new([fr[i] for i in t]); bm.faces.new([bk[i] for i in reversed(t)])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me), parent); es = o.modifiers.new("es", "EDGE_SPLIT"); es.split_angle = math.radians(35); return o
def bar(m, rad):                                                 # unit bar along local z; placed per frame with put()
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=rad, depth=1, location=(0, 0, 0.5)); o = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True); bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.rotation_mode = "QUATERNION"; return o
def cone(m, rad, h):
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=rad, depth=h, location=(0, 0, -h / 2)); o = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True); o.data.materials.append(m); o.rotation_mode = "QUATERNION"; return o
def put(o, tip, a, b, hd=0.9):                                   # arrow from a to b (hidden when very short)
    d = V(b) - V(a); L = d.length; on = L > 0.25; o.hide_render = tip.hide_render = not on
    if on:
        q = d.to_track_quat("Z", "Y"); h = min(hd, L * 0.6); k = h / hd
        o.location = a; o.rotation_quaternion = q; o.scale = (1, 1, L - h * 0.8); tip.location = b; tip.rotation_quaternion = q; tip.scale = (k, k, k)

def mesh(name, vs, fs, m, parent=None, split=32, smooth_=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); b = [bm.verts.new(v) for v in vs]
    for f in fs:
        try: q = bm.faces.new([b[i] for i in f]); q.smooth = smooth_
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me), parent); es = o.modifiers.new("es", "EDGE_SPLIT"); es.split_angle = math.radians(split); return o
def lathe(name, prof, m, ax="x", n=96, parent=None, a0=0.0, a1=2 * math.pi, closed=True):
    """Revolve the closed profile [(axial, radius)] about axis ax; a partial sweep gets end caps."""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6; N = n if full else n + 1; k = len(prof); vs = []
    for i in range(N):
        a = a0 + (a1 - a0) * i / n; c, s = math.cos(a), math.sin(a)
        for h, q in prof: vs.append({"x": (h, -q * s, q * c), "y": (q * s, h, q * c), "z": (q * c, q * s, h)}[ax])
    fs = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % N) * k + (j + 1) % k, ((i + 1) % N) * k + j) for i in range(n) for j in range(k)]
    if not full: fs += [tuple(range(k)), tuple((N - 1) * k + j for j in range(k))]
    return mesh(name, vs, fs, m, parent)
def bevelgear(name, U, F, L, kt, bore, m, parent=None, back=0.0):
    """U = unit vectors of the outline (geom.pts), F = (e1, e2, axis). Teeth run from kt*L to L towards the apex; bore = hole radius; back = extra blank behind the heel."""
    e1, e2, e3 = (np.array(v, float) for v in F); n = len(U); H, T = U * L, U * L * kt; nb = 48
    zh = float(np.min(H @ e3)) + back if back else float(np.mean(H @ e3)); zt = float(np.mean(T @ e3))
    circ_ = lambda z: [bore * (math.cos(2 * PI * i / nb) * e1 + math.sin(2 * PI * i / nb) * e2) + z * e3 for i in range(nb)]
    vs = list(H) + list(T) + circ_(zh) + circ_(zt); fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % nb, 2 * n + nb + (i + 1) % nb, 2 * n + nb + i) for i in range(nb)]
    for o0, i0, P in ((0, 2 * n, H), (n, 2 * n + nb, T)):
        l2 = [[V((p @ e1, p @ e2, 0)) for p in P], [V((bore * math.cos(2 * PI * i / nb), bore * math.sin(2 * PI * i / nb), 0)) for i in range(nb)]]
        idx = [o0 + i for i in range(n)] + [i0 + i for i in range(nb)]; fs += [tuple(idx[i] for i in t) for t in tessellate_polygon(l2)]
    return mesh(name, [tuple(v) for v in vs], fs, m, parent, split=24)
