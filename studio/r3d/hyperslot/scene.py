"""HYPERBOLIC SLOT — a straight rod passes a curved slot. Campus Atlas Europe Instagram Reel, 22 Dec 2026 09:00.
Real 3D, Blender Cycles; everything is driven per frame by update(t) from motion.py / geom.py (exact line geometry, involute gear drive 96:16).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
import realkit as rk
from geom import *
from motion import *
import re
src = open(os.path.join(HERE, "..", "three_machines", "scenes.py")).read()
exec(src[src.index("def involute_outline"):src.index("def build_gears")])          # the owner-reference involute gear functions
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.34, 0.077, 0.72), (0.0, 0.91, 0.35)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
V = Vector
Z1, Z2, MOD = 16, 96, 0.25                                      # pinion, turntable
R1, R2 = Z1 * MOD / 2, Z2 * MOD / 2; AL = math.radians(-45); PC = V(((R1 + R2) * math.cos(AL), (R1 + R2) * math.sin(AL), -10.7))

def emis(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = s
    return m
def brushed(name, col, rough, scale=(1.2, 1.2, 60)):
    m = rk.material(name, col, 1.0, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = 3
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = rough - 0.07; r.inputs["To Max"].default_value = rough + 0.09
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"])
    return m
def obj(me, m, parent=None):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    o.parent = parent; return o
def cyl(r, h, loc, m, v=96, rot=(0, 0, 0), bev=0.0, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.active_object
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3; b.limit_method = "ANGLE"
    o.modifiers.new("wn", "WEIGHTED_NORMAL"); o.parent = parent; return o
def torus(R, r, loc, m, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=128, minor_segments=12, location=loc); o = bpy.context.active_object
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = parent; return o
def curve(pts, r, m, name):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); return o

def slot_wall(kind):
    """Right-hand slot outline from the open bottom (inner wall) over the round top to the bottom (outer wall): offsets of the rod's path by W."""
    zz = np.linspace(-9.8, ZT, 90); inn, out = [], []
    for z in zz:
        if kind == "curved": r = r_of(z); n = np.array([r, -K * K * z]); n /= np.linalg.norm(n)       # gradient of r^2 - k^2 z^2
        else: r, n = A, np.array([1.0, 0.0])
        inn.append((r - W * n[0], z - W * n[1])); out.append((r + W * n[0], z + W * n[1]))
    c = np.array([r_of(ZT) if kind == "curved" else A, ZT]); a1 = math.atan2(out[-1][1] - c[1], out[-1][0] - c[0])
    cap = [(c[0] + W * math.cos(a1 + math.pi * (1 - i / 16)), c[1] + W * math.sin(a1 + math.pi * (1 - i / 16))) for i in range(1, 16)]
    def clip(P):                                                # cut at the plate's bottom edge
        P = [p for p in P]; q = []
        for a, b in zip(P, P[1:]):
            if a[1] < PZ0 <= b[1]: f = (PZ0 - a[1]) / (b[1] - a[1]); q.append((a[0] + f * (b[0] - a[0]), PZ0))
            if b[1] >= PZ0: q.append(b)
        return q
    return clip(inn) + cap + clip(out)[::-1]
def plate(kind, m, edge):
    e = bpy.data.objects.new("plate_" + kind, None); bpy.context.scene.collection.objects.link(e)
    R = slot_wall(kind); Lf = [(-x, z) for x, z in R][::-1]
    c = 0.8; poly = [(-PX, PZ0)] + Lf + R + [(PX, PZ0), (PX, PZ1 - c), (PX - c, PZ1), (-PX + c, PZ1), (-PX, PZ1 - c)]
    me = bpy.data.meshes.new("pl"); bm = bmesh.new()
    fr = [bm.verts.new((x, -T / 2, z)) for x, z in poly]; bk = [bm.verts.new((x, T / 2, z)) for x, z in poly]; n = len(poly)
    for i in range(n): j = (i + 1) % n; bm.faces.new((fr[i], bk[i], bk[j], fr[j]))
    for tri in tessellate_polygon([[V((x, z, 0)) for x, z in poly]]):
        bm.faces.new([fr[i] for i in tri]); bm.faces.new([bk[i] for i in reversed(tri)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); obj(me, m, e)
    for P in (Lf, R):
        for y in (-T / 2, T / 2): o = curve([(x, y, z) for x, z in P], 0.085, edge, "edge"); o.parent = e
    return e

def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.glossy_bounces = 3
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.13); ST = brushed("steel", (0.72, 0.73, 0.75), 0.27)
    TI = brushed("titan", (0.30, 0.315, 0.345), 0.36, (0.5, 1, 26)); DK = rk.material("dark", (0.035, 0.035, 0.042), 0.85, 0.27)
    CM, VM = rk.material("cm", CYAN, 1, 0.24), rk.material("vm", (0.42, 0.12, 0.85), 1, 0.24)
    CE, VE, EE = emis("ce", CYAN, 1.1), emis("ve", (0.40, 0.08, 0.95), 1.5), emis("ee", EMERALD, 1.25)
    WE = emis("we", (0.8, 0.86, 1), 1.0)
    f = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.11)); f.scale = (10, 10, 1); f.location = (0, 0, -14.4)
    # base, hub, posts and clamps
    cyl(15.6, 1.9, (0, 0, -13.35), DK, 160, bev=0.2); torus(15.0, 0.09, (0, 0, -12.4), CE)
    cyl(5.0, 1.3, (0, 0, -11.8), ST, bev=0.1)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12; cyl(0.38, 0.35, (14.2 * math.cos(a), 14.2 * math.sin(a), -12.25), CH, 6)
    for s in (-1, 1):
        cyl(0.55, 26.4, (s * 13.75, 0, 0.7), CH, 48); cyl(0.95, 0.8, (s * 13.75, 0, -12.0), ST, 48, bev=0.08); cyl(0.7, 0.5, (s * 13.75, 0, 14.1), VM, 48, bev=0.08)
        for z in (-6.5, 2.2, 10.8):
            bpy.ops.mesh.primitive_cube_add(location=(s * 13.35, 0, z)); o = bpy.context.active_object; o.scale = (1.05, 0.85, 0.75); bpy.ops.object.transform_apply(scale=True)
            o.data.materials.append(VM); b = o.modifiers.new("b", "BEVEL"); b.width = 0.12; b.segments = 3
            cyl(0.26, 0.3, (s * 12.95, -0.95, z), CH, 6, rot=(math.pi / 2, 0, 0))
    # turntable (96-tooth involute gear) and pinion (16 teeth)
    TB = bpy.data.objects.new("TB", None); sc.collection.objects.link(TB)
    g = gear_mesh(Z2, MOD, 1.0, ST, "table"); g.parent = TB; g.location = (0, 0, -10.7)
    cyl(11.0, 0.06, (0, 0, -10.19), DK, 160, parent=TB); torus(10.0, 0.05, (0, 0, -10.15), CM, TB); torus(3.2, 0.1, (0, 0, -10.12), CM, TB)
    cyl(1.6, 0.9, (0, 0, -9.8), CH, 6, bev=0.08, parent=TB)
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24; cyl(0.2, 0.16, (8.2 * math.cos(a), 8.2 * math.sin(a), -10.1), CH, 6, parent=TB)
    PN = bpy.data.objects.new("PN", None); sc.collection.objects.link(PN); PN.location = PC
    p = gear_mesh(Z1, MOD, 1.2, CM, "pinion"); p.parent = PN
    cyl(0.75, 1.9, (0, 0, 0.2), CH, 6, bev=0.05, parent=PN); cyl(1.7, 1.7, (PC.x, PC.y, -12.2), DK, 64, bev=0.1)
    # rods
    def rod_frame(k, s):
        a = 360 / NR * k + (0 if s == 1 else 360 / NR / 2); foot, d = rod_pt(a, ZB, s), rod_dir(a, s)
        return Matrix.Translation(V(foot)) @ V(d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    L = float(np.linalg.norm(rod_pt(0, ZT) - rod_pt(0, ZB)))
    def rodmesh(r, m, cap):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=L, location=(0, 0, L / 2)); o = bpy.context.active_object; bpy.ops.object.transform_apply(location=True)
        bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.data.materials.append(cap)
        for poly in o.data.polygons:
            if abs(poly.normal.z) > 0.9: poly.material_index = int(poly.normal.z > 0); poly.use_smooth = False
        me = o.data; bpy.data.objects.remove(o); return me
    ME = [rodmesh(RHO, CH, EE), rodmesh(RHO, rk.material("chv", (0.66, 0.5, 1.0), 1, 0.16), VE)]
    rods = []
    for fam, s in ((0, 1), (1, -1)):
        for k in range(NR):
            o = bpy.data.objects.new(f"rod{fam}_{k}", ME[fam]); sc.collection.objects.link(o); o.parent = TB; M0 = rod_frame(k, s)
            c = cyl(0.62, 0.95, (0, 0, 0.62), VM if fam == 0 else CM, 48, bev=0.06); c.parent = TB; c.matrix_local = M0 @ Matrix.Translation((0, 0, 0.5))
            rods.append((o, c, M0, k, fam))
    PCV, PST = plate("curved", TI, CE), plate("straight", TI, VE)
    # crossing marker, trace, axis and radius bar
    ring = torus(0.50, 0.11, (0, 0, 0), EE); ring.rotation_mode = "QUATERNION"
    HM = 70; hz = np.linspace(ZT, PZ0, HM)
    TR = [[curve([(s * r_of(z), 0, z) for z in np.linspace(a, b, 4)], 0.17, EE, "tr") for a, b in zip(hz, hz[1:])] for s in (1, -1)]
    axis = curve([(0, -0.75, -9.0), (0, -0.75, 13.8)], 0.05, WE, "axis")
    bar = cyl(0.075, 1.0, (0.5, 0, 0), EE, 16, rot=(0, math.pi / 2, 0)); bpy.context.view_layer.objects.active = bar
    bar.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True); bar.location = (0, -0.75, 0)
    knob = [cyl(0.22, 0.12, (0, -0.8, 0), EE, 32, rot=(math.pi / 2, 0, 0)) for _ in range(2)]
    # lights
    def Lt(loc, e, size, col, tgt=(0, 0, 0)):
        o = rk.area_light(sc, loc, e, size, tgt); o.data.color = col; o.visible_camera = False; return o
    Lt((-34, -16, 24), 42000, 11, CYAN); Lt((36, -14, 20), 46000, 11, (0.60, 0.33, 1.0))
    Lt((8, -46, 40), 40000, 26, (1, 1, 1)); Lt((0, 6, 52), 26000, 30, (0.95, 0.97, 1)); Lt((-10, 40, 26), 30000, 22, (0.85, 0.93, 1))
    strip = Lt((-6, -40, 4), 9000, 5, (1, 1, 1)); strip.data.shape = "RECTANGLE"; strip.data.size_y = 34
    cam = rk.camera(sc, (0, -60, 0), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36
    cam.data.dof.use_dof = True

    def polar(az, el, d, c):                                    # az 0 = front (-y), positive to the right
        a, e = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), d * math.sin(e)))
    CZ = 0.4
    LOOPCAM = (-28, 13, 61, V((0, 0, CZ)), 40)
    def camera(t):                                              # -> location, target, lens, focus point, fstop
        if t < CUTS[0]:
            k = seg(t, 0, 3.3); k2 = seg(t, 3.0, 5.9)
            az, el, d = lerp(-28, 12, k), lerp(13, 7, k), lerp(61, 56, k); az = lerp(az, 34, k2); el = lerp(el, 16, k2); d = lerp(d, 60, k2)
            return polar(az, el, d, (0, 0, CZ)), V((0, 0, CZ)), 40, V((0, -2, 0)), 5.6
        if t < CUTS[1]:
            k = (t - CUTS[0]) / 2.05; c = V((5.4, 0, lerp(3.4, 5.0, smooth(k)))); az = lerp(-46, -30, smooth(k))
            return polar(az, lerp(14, 20, k), lerp(46, 34, smooth(k * 1.4)), c), c, 40, V((8, -1, 8)), 4.0
        if t < CUTS[2]:
            k = (t - CUTS[1]) / 2.7; z = cross_z(phi(t)); c = V((r_of(z), 0, z)); tg = V((lerp(c.x, 6.2, 0.35), 0, z * 0.86 - 1.6))
            return polar(lerp(-40, -12, smooth(k)), lerp(16, 6, k), lerp(21, 25, k), tg), tg, 40, c, 3.2
        if t < CUTS[3]:
            k = (t - CUTS[2]) / 4.4; return V((lerp(-3, 3, smooth(k)), -58, 1.5)), V((0, 0, CZ)), 40, V((0, 0, 0)), 11
        u = seg(t, CUTS[3], 18.4); az = lerp(6, 74, u); el = lerp(4, 24, u); d = lerp(58, 62, u)
        w = seg(t, 18.2, 22.0); az = lerp(az, LOOPCAM[0], w); el = lerp(el, LOOPCAM[1], w); d = lerp(d, LOOPCAM[2], w)
        return polar(az, el, d, (0, 0, CZ)), V((0, 0, CZ)), 40, V((0, -4, 0)), 6.3
    def show(o, on):
        o.hide_render = not on
        for c in o.children: c.hide_render = not on
    def update(t):
        ph = phi(t); TB.rotation_euler = (0, 0, math.radians(ph)); PN.rotation_euler = (0, 0, math.radians(-ph * Z2 / Z1 + 135 + 180 / Z1))
        B = CUTS[0] <= t < CUTS[1]; show(PCV, not B); show(PST, B)
        if B and t >= T_HIT: u = t - T_HIT; PST.location.y = 0.09 * math.sin(40 * u) * math.exp(-9 * u)
        else: PST.location.y = 0
        for o, c, M0, k, fam in rods:
            g = 1.0 if (k == 0 and fam == 0) else grow(t, k, fam); vis = g > 0.004
            o.hide_render = c.hide_render = not vis
            if vis: o.matrix_local = M0 @ Matrix.Diagonal((1, 1, g, 1)); q = min(1, g * 6); c.matrix_local = M0 @ Matrix.Translation((0, 0, 0.5)) @ Matrix.Scale(q, 4)
        C, D = CUTS[1] <= t < CUTS[2], CUTS[2] <= t < CUTS[3]; z = cross_z(ph); c_ = math.cos(math.radians(ph)); on = (C or D) and PZ0 <= z <= ZT and abs(c_) > 0.05
        ring.hide_render = not on
        sx = 1 if c_ > 0 else -1
        if on: ring.location = (sx * r_of(z), 0, z); ring.rotation_quaternion = V(rod_dir(ph)).to_track_quat("Z", "Y")
        axis.hide_render = not D; bar.hide_render = knob[0].hide_render = knob[1].hide_render = not (D and on)
        if on: bar.scale = (sx * r_of(z), 1, 1); bar.location = (0, -0.75, z); knob[0].location = (0, -0.8, z); knob[1].location = (sx * r_of(z), -0.8, z)
        for segs, p0 in ((TR[0], PHI_IN), (TR[1], PHI_IN + 180)):
            zz = (cross_z(ph) if ph < p0 - 2 * PHI_IN - 0.01 else -99) if D and ph > p0 else 99      # everything above zz is already drawn
            for q, o in enumerate(segs): o.hide_render = not hz[q + 1] >= zz
        loc, tgt, lens, foc, fs = camera(t); cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens
        cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = fs / 10       # scene unit = 1 cm drawn as 1 m -> strong DOF needs a small f-number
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
