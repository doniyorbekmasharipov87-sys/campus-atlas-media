"""TUSI COUPLE — only circles turn, yet a pin runs straight. Campus Atlas Europe Instagram Reel, 23 Dec 2026 09:00.
Real 3D, Blender Cycles; every part is driven per frame by update(t) from motion.py / geom.py (40-tooth planet in an 80-tooth ring, involute teeth).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
import realkit as rk
from geom import *
from motion import *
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

def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.glossy_bounces = 3
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.11); ST = brushed("steel", (0.74, 0.75, 0.78), 0.25, (1.2, 40, 1.2))
    TI = brushed("titan", (0.27, 0.285, 0.32), 0.34, (6, 0.5, 6)); DK = rk.material("dark", (0.035, 0.035, 0.042), 0.85, 0.26)
    CM, VM, EMt = rk.material("cm", CYAN, 1, 0.22), rk.material("vm", (0.42, 0.12, 0.85), 1, 0.22), rk.material("em", (0.0, 0.62, 0.30), 1, 0.2)
    CE, VE, EE = emis("ce", CYAN, 1.3), emis("ve", (0.42, 0.10, 0.98), 1.9), emis("ee", EMERALD, 1.6)
    fl = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.10)); fl.scale = (12, 12, 1); fl.location = (0, 0, -16.2)
    # --- fixed frame: ring gear, bezel, back spokes, base
    slab("ring", circ(12.7, 200), [hole()], -0.9, 0.9, lathed("ringm", (0.60, 0.61, 0.65), 0.27))
    slab("housing", circ(13.3, 200), [circ(12.55, 200)], -1.15, 1.6, TI); torus(12.62, 0.085, (0, -1.16, 0), CE)
    for k in range(20):
        a = 2 * PI * (k + 0.5) / 20; cyl(0.3, 0.3, (11.85 * math.sin(a), -1.0, 11.85 * math.cos(a)), CH, 6, bev=0.03)
    for k in range(3):
        a = 2 * PI * k / 3; box((1.3, 0.9, 11.8), (7.4 * math.sin(a), 4.0, 7.4 * math.cos(a)), DK, (0, a, 0), 0.15)
        cyl(0.55, 3.2, (12.75 * math.sin(a), 2.8, 12.75 * math.cos(a)), CH, 32)
    cyl(2.1, 1.5, (0, 4.0, 0), DK, bev=0.15); torus(1.75, 0.10, (0, 3.2, 0), VE)
    box((19, 9.5, 1.6), (0, 2.2, -15.4), DK, bev=0.3); box((17.6, 0.10, 0.10), (0, -2.58, -15.0), CE, bev=0.02)
    for s in (-1, 1):
        box((2.4, 2.4, 6.2), (s * 7.2, 0.4, -12.3), TI, (0, s * 0.42, 0), 0.25); cyl(0.42, 0.4, (s * 7.6, -0.95, -13.4), CH, 6, bev=0.04)
    # --- crank: shaft, arm with counterweight, flywheel behind
    CR = empty("CR"); cyl(0.95, 8.2, (0, 5.4, 0), CH, parent=CR)
    slab("arm", [(-3.6 + 2.1 * math.cos(a), 2.1 * math.sin(a)) for a in np.linspace(PI * 0.62, PI * 1.38, 24)] + [(5 + 1.15 * math.cos(a), 1.15 * math.sin(a)) for a in np.linspace(-PI / 2, PI / 2, 20)],
         [], 1.35, 2.15, CM, CR)
    cyl(1.3, 0.9, (0, 1.75, 0), CH, 6, bev=0.08, parent=CR)
    slab("fly", circ(10.4, 160), [circ(8.7, 160)], 7.0, 8.8, TI, CR); torus(10.42, 0.12, (0, 7.9, 0), VE, CR)
    for k in range(5):
        a = 2 * PI * k / 5; box((0.9, 0.7, 7.6), (5.0 * math.sin(a), 7.9, 5.0 * math.cos(a)), DK, (0, a, 0), 0.12, CR)
    cyl(1.9, 1.8, (0, 7.9, 0), ST, bev=0.12, parent=CR)
    # --- planet: 40-tooth wheel, 8-arm spider with 8 rim pins (pin 0 = the hero pin)
    PL = empty("PL"); hs = [circ(0.92, 40, (2.75 * math.cos(2 * PI * (k + .5) / 8), 2.75 * math.sin(2 * PI * (k + .5) / 8))) for k in range(8)]
    PLM = [rk.material("pl", (0.52, 0.30, 0.98), 1, 0.2), rk.material("pld", (0.085, 0.05, 0.16), 1, 0.3)]; PLO = slab("planet", planet(), hs, -0.75, 0.75, PLM[0], PL)
    cyl(0.62, 4.0, (0, 0.35, 0), CH, parent=PL); cyl(1.15, 0.45, (0, -1.35, 0), CH, 6, bev=0.05, parent=PL); cyl(0.5, 0.35, (0, -1.7, 0), VM, bev=0.05, parent=PL)
    PINS, SPID = [], []
    for k in range(8):
        a = 2 * PI * k / 8; box((0.34, 0.22, 4.2), (2.75 * math.sin(a), -1.28, 2.75 * math.cos(a)), CH, (0, a, 0), 0.05, PL); SPID.append(bpy.context.active_object)
        P0 = (r * math.sin(a), r * math.cos(a)); cyl(0.56, 0.42, (P0[0], -1.32, P0[1]), CH, 48, bev=0.05, parent=PL); SPID.append(bpy.context.active_object)
        col = [(EE, EMt), (CE, CM), (VE, VM), (CE, CM)][k % 4]
        lit = cyl(0.36, 0.5, (P0[0], -1.72, P0[1]), col[0], 40, bev=0.06, parent=PL); PINS.append(lit)
    hero = [cyl(0.42, 1.9, (0, -2.3, r), CH, 48, bev=0.05, parent=PL), cyl(0.55, 0.30, (0, -3.32, r), EE, 48, bev=0.08, parent=PL), torus(0.86, 0.10, (0, -1.62, r), EE, PL, seg_=64)]
    # --- traces: 8 straight lines, 64 pieces each (comet for the hero pin, full lines in shot C)
    NQ = 64; e = np.linspace(-R, R, NQ + 1); TR = []
    for k in range(8):
        a = PI * k / 8; m = [EE, CE, VE, CE][k % 4]; row = []
        for q in range(NQ):
            c = (e[q] + e[q + 1]) / 2; o = cyl(0.12 if k else 0.17, e[1] - e[0] + 0.01, (c * math.sin(a), -1.0, c * math.cos(a)), m, 10, rot=(0, a, 0)); row.append(o)
        TR.append(row)
    # --- piston unit (group PU moves with the pin; cylinder CY fixed after the drop)
    LR = 26.0; YP = -2.45; PU, CYG = empty("PU"), empty("CY")
    torus(0.98, 0.34, (0, YP, 0), VM, PU, seg_=64); cyl(0.46, LR - 1.6, (0, YP, LR / 2 + 0.3), CH, 40, rot=(0, 0, 0), parent=PU)
    cyl(3.72, 2.6, (0, YP, LR + 0.6), ST, 96, rot=(0, 0, 0), bev=0.18, parent=PU)
    for z in (-0.35, 0.35): torus(3.70, 0.13, (0, YP, LR + 0.6 + z * 1.7), VE if z > 0 else DK, PU, rot=(0, 0, 0), seg_=96)
    cyl(1.1, 0.5, (0, YP, LR - 0.9), CH, 6, rot=(0, 0, 0), bev=0.05, parent=PU)
    def shell(name, r0, r1, a0, a1, z0, z1, m, n=72):              # part of a tube (cutaway); angle 0 = back (+y)
        me = bpy.data.meshes.new(name); bm = bmesh.new(); g = []
        for i in range(n + 1):
            a = lerp(a0, a1, i / n); s, c = math.sin(a), math.cos(a); g.append([bm.verts.new((q * s, YP + q * c, z)) for q, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
        for i in range(n):
            for j in range(4): f = bm.faces.new((g[i][j], g[i][(j + 1) % 4], g[i + 1][(j + 1) % 4], g[i + 1][j])); f.smooth = j in (1, 3)
        for h in (g[0], g[-1]): bm.faces.new(h)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); o = link(bpy.data.objects.new(name, me), CYG)
        o.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(35); return o
    ZB, ZT = 14.6, 39.6; A0, A1 = math.radians(-112), math.radians(112)
    shell("tube", 3.86, 4.55, A0, A1, ZB, ZT, TI); shell("foot", 0.6, 5.3, math.radians(-150), math.radians(150), ZB - 0.7, ZB, ST); shell("head", 0.0001, 5.3, A0, A1, ZT, ZT + 0.9, ST)
    for a in (A0, A1):
        o = cyl(0.07, ZT - ZB, (4.6 * math.sin(a), YP + 4.6 * math.cos(a), (ZB + ZT) / 2), CE, 12, rot=(0, 0, 0), parent=CYG)
    for z in (20, 27, 34): shell("rib", 4.5, 4.95, A0, A1, z, z + 0.5, CH)
    for s in (-1, 1):
        cyl(0.42, 27.6, (s * 5.9, 0.6, 25.85), CH, 32, rot=(0, 0, 0), parent=CYG); box((2.2, 1.6, 0.8), (s * 5.4, 0.2, 39.9), DK, parent=CYG); box((2.4, 2.4, 0.8), (s * 5.4, 0.1, 14.3), DK, parent=CYG)
    # --- explanation arrows (shot D)
    AY = -4.0; VE2 = emis("ve2", (0.62, 0.16, 1.0), 2.6); ARR = [(bar(CE, 0.2), cone(CE, 0.55, 1.2)), (bar(VE2, 0.2), cone(VE2, 0.55, 1.2)), (bar(CE, 0.2), cone(CE, 0.55, 1.1)), (bar(VE2, 0.2), cone(VE2, 0.55, 1.1))]
    axis = cyl(0.045, 24.5, (0, AY + 0.5, 0), emis("we", (0.8, 0.86, 1), 0.8), 10, rot=(0, 0, 0))
    # --- lights
    def Lt(loc, en, size, col, tgt=(0, 0, 0)):
        o = rk.area_light(sc, loc, en, size, tgt); o.data.color = col; o.visible_camera = False; return o
    Lt((-34, -18, 22), 44000, 11, CYAN); Lt((36, -16, 18), 48000, 11, (0.60, 0.33, 1.0))
    Lt((6, -50, 40), 44000, 26, (1, 1, 1)); Lt((0, 4, 60), 30000, 30, (0.95, 0.97, 1)); Lt((-12, 44, 26), 32000, 22, (0.85, 0.93, 1)); Lt((40, 26, 10), 22000, 14, CYAN)
    st = Lt((-7, -44, 4), 10000, 5, (1, 1, 1)); st.data.shape = "RECTANGLE"; st.data.size_y = 40
    # back lights do not light the mirror floor (no light patches in the reflection)
    lc = bpy.data.collections.new("nofloor")
    for o in sc.collection.objects:
        if o.type in ("MESH", "CURVE") and o is not fl: lc.objects.link(o)
    for o in sc.collection.objects:
        if o.type == "LIGHT" and o.location.y > 0: o.light_linking.receiver_collection = lc
    cam = rk.camera(sc, (0, -60, 0), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.dof.use_dof = True
    def polar(az, el, d, c):                                     # az 0 = front (-y), positive to the right
        a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    HC = V((0, 0, -0.5)); L0 = (-30, 12, 66)
    def camera(t):                                               # location, target, lens, focus point, f-stop
        if t < CUTS[0]:
            k = seg(t, 0, 3.65); k2 = math.sin(PI * k)
            return polar(lerp(L0[0], 22, k), lerp(L0[1], 9, k), lerp(L0[2], 63, k) - 2 * k2, HC), HC, 40, V((0, -2, 0)), 5.6
        if t < CUTS[1]:
            k = (t - CUTS[0]) / (CUTS[1] - CUTS[0]); th = math.radians(theta(t) * 0.42); c = V((R * math.sin(th) * 0.86, -0.9, R * math.cos(th) * 0.90))
            return polar(lerp(-34, 16, smooth(k)), lerp(4, 24, k), lerp(19, 22, k), c), c, 40, V((R * math.sin(2.38 * th), -0.9, R * math.cos(2.38 * th))), 3.5
        if t < CUTS[2]:
            k = (t - CUTS[1]) / (CUTS[2] - CUTS[1]); return polar(lerp(16, -14, smooth(k)), lerp(-3, 10, k), lerp(56, 63.5, smooth(k * 1.3)), HC), HC, 40, V((0, -1.5, 0)), 7
        if t < CUTS[3]:
            k = (t - CUTS[2]) / (CUTS[3] - CUTS[2]); return polar(lerp(-9, 7, smooth(k)), 3, 61.5, HC), HC, 40, V((0, -2, 0)), 9
        if t < CUTS[4]:
            k = seg(t, CUTS[3], CUTS[4]); c = V((0, 0, 18.6)); return polar(lerp(-52, -10, k), lerp(12, 6, k), lerp(99, 94, k), c), c, 40, V((0, -2, 8)), 8
        if t < CUTS[5]:
            u = (t - CUTS[4]) / (CUTS[5] - CUTS[4]); k = smooth(u); c = V((0, 1.5 * k, 18.6)); return polar(lerp(-34, 58, k), lerp(5, 15, k), lerp(91, 97, k), c), c, 40, V((0, 0, 8)), 8
        w = seg(t, CUTS[5], DUR); return polar(lerp(34, L0[0], w), lerp(20, L0[1], w), lerp(63, L0[2], w), HC), HC, 40, V((0, -2, 0)), 5.6
    def show(o, on):
        o.hide_render = not on
        for c in o.children: c.hide_render = not on
    # sweep history for the traces
    def swept(t, k, win):                                         # covered interval of rim point k over the last win seconds
        t1 = np.linspace(max(0, win), 0, 60); return [2 * r * math.cos(math.radians(TH(t - q) - 22.5 * k)) for q in t1]
    def TH(t):
        if t < 0: return TH0 + W0 * t
        return theta(t)
    def update(t):
        th = theta(t); a = math.radians(th); CR.rotation_euler = (0, a, 0); c = centre(th)
        PL.location = (c[0], 0, c[1]); PL.rotation_euler = (0, -a, 0); h = 2 * r * math.cos(a)
        A, B, C, D = t < CUTS[0] or t >= CUTS[5], CUTS[0] <= t < CUTS[1], CUTS[1] <= t < CUTS[2], CUTS[2] <= t < CUTS[3]; E = CUTS[3] <= t < CUTS[5]
        for k in range(1, 8): PINS[k].hide_render = not C
        for o in SPID: o.hide_render = D
        PLO.data.materials[0] = PLM[1 if D else 0]
        cut = CUTS[1] if C else CUTS[2] if D else CUTS[0] if B else CUTS[3] if E else -9 if t < CUTS[0] else CUTS[5]
        for k in range(8):
            on = k == 0 or C
            if on:
                win = 0.62 if A or E else 9.0; win = min(win, t - cut); s = swept(t, k, win); lo, hi = min(s), max(s)
                if D or B: lo, hi = -R, R
            for q in range(NQ): TR[k][q].hide_render = not (on and lo <= (e[q] + e[q + 1]) / 2 <= hi)
        for (x, y) in ARR: x.hide_render = y.hide_render = True
        axis.hide_render = True
        if D:
            C3, P3 = (c[0], AY, c[1]), (0, AY, h); put(*ARR[0], (0, AY, 0), C3, 1.2); put(*ARR[1], C3, P3, 1.2)
            if t > 9.7: put(*ARR[2], (0, AY - 0.15, c[1]), (c[0], AY - 0.15, c[1]), 1.1); put(*ARR[3], (c[0], AY - 0.15, h), (0, AY - 0.15, h), 1.1)
        show(PU, E); show(CYG, E); d = drop(t); PU.location = (0, -d, h); CYG.location = (0, -d * 1.25, 0)        # slides on along the pin axis
        loc, tgt, lens, foc, fs = camera(t); cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens
        cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = fs / 10        # 1 cm drawn as 1 m -> small f-number for real DOF
    return sc, update

if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        step = int(sys.argv[6]) if len(sys.argv) > 6 else 1
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1, step):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
