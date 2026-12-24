"""ZIPPER — Campus Atlas Europe YouTube Short (CAE-B50-DS002). Real 3D, Blender Cycles; every tooth is placed each frame from the
zipper kinematics in zgeom.py (rigid teeth on inextensible tape edges, slider channel = circular bend RB). World unit = 1 mm.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from kit3d import *
import bmesh
from motion import *
import zgeom as Z
TCD = os.environ.get("TC", "/home/claude/zp")
ZT = 1.0                                   # tooth half height
PZ0, PZ1 = 1.25, 2.15                      # slider plate z range (top plate; bottom mirrored)
EX1 = (-12.0, 68.0, 14.0)                  # exploded single tooth (shot 2)
EX2 = (-2.0, 60.0, 15.0)                   # exploded locked pair (shot 5)


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def tooth_mesh(name, m, mirror=False):
    """Extruded outline (round tip) with bevel, + bump sphere (union) - hollow sphere (difference); booleans applied."""
    pts = Z.outline_local(20)
    me = bpy.data.meshes.new(name + "_b"); bm = bmesh.new()
    lo = [bm.verts.new((u, v, -ZT)) for u, v in pts]; hi = [bm.verts.new((u, v, ZT)) for u, v in pts]; n = len(pts)
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.22; bv.segments = 3; bv.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="bv")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=Z.RBUMP, location=(Z.UB, Z.VB, 0)); bump = bpy.context.active_object
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=Z.RHOL, location=(Z.UH, Z.VH, 0)); hol = bpy.context.active_object
    for cut, op in ((bump, "UNION"), (hol, "DIFFERENCE")):
        b = o.modifiers.new("bo", "BOOLEAN"); b.operation = op; b.object = cut; b.solver = "EXACT"
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="bo"); bpy.data.objects.remove(cut)
    if mirror:
        for v in o.data.vertices: v.co.x = -v.co.x
        o.data.flip_normals()
    for p in o.data.polygons: p.use_smooth = True
    es = o.modifiers.new("es", "EDGE_SPLIT"); es.split_angle = math.radians(40)
    return o


def fabric(name, col):
    m = rk.material(name, col, 0.0, 0.86); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    tc, wv1, wv2, mx, bp = N("ShaderNodeTexCoord"), N("ShaderNodeTexWave"), N("ShaderNodeTexWave"), N("ShaderNodeMath"), N("ShaderNodeBump")
    for w, d in ((wv1, "X"), (wv2, "Y")): w.wave_type = "BANDS"; w.bands_direction = d; w.inputs["Scale"].default_value = 0.9; w.inputs["Distortion"].default_value = 0.6
    mx.operation = "MULTIPLY"; bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(tc.outputs["Object"], wv1.inputs[0]); nt.links.new(tc.outputs["Object"], wv2.inputs[0])
    nt.links.new(wv1.outputs[1], mx.inputs[0]); nt.links.new(wv2.outputs[1], mx.inputs[1]); nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Sheen Weight"].default_value = 0.4
    return m


S_GRID = [i * 0.5 for i in range(-50, 313)]          # tape arc length samples (y from -25 to 156)
ACROSS = [(0.55, 0.0), (-0.8, 0.0), (-4.0, 0.0), (-8.0, 0.0), (-12.5, 0.0)]   # offsets along -u (outwards) from the edge


def tape_verts(side, y_s):
    out = []
    for s in S_GRID:
        (x, y), u, v, th = Z.frame(s, y_s, side)
        for a, _ in ACROSS:
            for zz in (-0.3, 0.3): out += [x + a * u[0], y + a * u[1], zz]
    return out


def tape_mesh(name, m, side, y_s):
    vs = tape_verts(side, y_s); nA = len(ACROSS); nS = len(S_GRID)
    idx = lambda i, j, k: (i * nA + j) * 2 + k
    fs = []
    for i in range(nS - 1):
        for j in range(nA - 1):
            fs.append((idx(i, j, 1), idx(i + 1, j, 1), idx(i + 1, j + 1, 1), idx(i, j + 1, 1)))
            fs.append((idx(i, j, 0), idx(i, j + 1, 0), idx(i + 1, j + 1, 0), idx(i + 1, j, 0)))
        fs.append((idx(i, 0, 0), idx(i + 1, 0, 0), idx(i + 1, 0, 1), idx(i, 0, 1)))
        fs.append((idx(i, nA - 1, 0), idx(i, nA - 1, 1), idx(i + 1, nA - 1, 1), idx(i + 1, nA - 1, 0)))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(vs[3 * k:3 * k + 3]) for k in range(len(vs) // 3)], [], fs)
    if side > 0: me.flip_normals()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = link(bpy.data.objects.new(name, me)); return o


def diamond_outline():
    """Centre wedge of the slider: free space between the open rows (slider frame), from shapely, minus 0.35 mm margin."""
    from shapely.geometry import Polygon, Point, box as sbox
    from shapely.ops import unary_union
    base = Polygon(Z.outline_local()); loc = unary_union([base, Point(Z.UB, Z.VB).buffer(Z.RBUMP, 24)])
    polys = []
    for q in range(0, 21):
        yy = 100.0 + q * Z.P / 20
        for sd, k, s in Z.teeth(yy):
            (x, y), u, v, th = Z.frame(s, yy, sd)
            if yy - 2 < y < yy + 26: polys.append(Polygon([(x + a * u[0] + b * v[0], y - yy + a * u[1] + b * v[1]) for a, b in loc.exterior.coords]))
    occ = unary_union(polys).buffer(0.35)
    free = sbox(-12, 2.0, 12, 12.6).difference(occ)
    if free.geom_type != "Polygon": free = max(free.geoms, key=lambda g: g.intersection(sbox(-0.5, 8, 0.5, 12.6)).area)
    free = free.intersection(sbox(-12, 2.0, 12, 12.6)).simplify(0.05)
    return [(y, x) for x, y in list(free.exterior.coords)[:-1]]          # slab() wants (u = up-ish, v = x); we map u -> y_rel


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 6
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*hexcol("#C9CBC7"), 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    TB = rk.material("toothL", hexcol("#4C759A"), 0.65, 0.42); TM = rk.material("toothR", hexcol("#72A99A"), 0.65, 0.42)
    GH = rk.material("ghost", hexcol("#9FD2C4"), 0.0, 0.18, 0.88, 1.45)
    FA = fabric("tapeL", hexcol("#303B42")); FB_ = fabric("tapeR", hexcol("#2E3A40"))
    ST = brushed("steel", (0.42, 0.43, 0.45), 0.36, (0.02, 0.5, 0.02)); STD = rk.material("steeldark", (0.30, 0.31, 0.33), 1.0, 0.5)
    FL = rk.material("floor", hexcol("#E8E9E6"), 0.0, 0.9)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 60, -9)); fl = bpy.context.active_object; fl.scale = (900, 900, 1); fl.data.materials.append(FL)
    # ---------------------------------------------------------------- teeth
    tL = tooth_mesh("tL", TB); tR = tooth_mesh("tR", TM, mirror=True)
    TEETH = []
    for sd, k, s in Z.teeth(100.0):
        src = tL if sd < 0 else tR; o = bpy.data.objects.new(f"t{sd}_{k}", src.data); link(o); o.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(40)
        TEETH.append((o, sd, s))
    tL.hide_render = tR.hide_render = True; tL.location = tR.location = (0, -500, 0)
    # exploded copies
    ex1 = bpy.data.objects.new("ex1", tL.data); link(ex1); ex1.rotation_mode = "XYZ"
    exL = bpy.data.objects.new("exL", tL.data); link(exL)
    exRm = tR.data.copy(); exRm.materials[0] = GH; exR = bpy.data.objects.new("exR", exRm); link(exR)
    # ---------------------------------------------------------------- tapes
    tapeL = tape_mesh("tapeL", FA, -1, 100.0); tapeR = tape_mesh("tapeR", FB_, 1, 100.0)
    # bottom stop + top stops
    box((2 * (Z.E0 + 1.8), 2.2, 2.2), (0, -1.6, 0), STD, bev=0.4)
    for sd in (-1, 1): box((2.6, 2.0, 2.0), (sd * (Z.E0 + 0.4), 0, 0), STD, bev=0.35).name = f"topstop{sd}"
    TOPST = [o for o in bpy.data.objects if o.name.startswith("topstop")]
    # ---------------------------------------------------------------- slider (built at ys = 0, moved per frame)
    SL = empty("slider"); TOP = empty("topgrp", SL)
    W0 = Z.E0 + 2.9
    def plate_outline():                    # (u = y_rel, v = x) loop, wide enough for the open rows
        o = []
        for yr in [i * 0.5 for i in range(-10, 27)]:
            x, y, th = Z.edge(yr + 0.0, 0.0, -1); hw = max(W0, -x + 2.4 + 1.6 * math.sin(th)) if yr > 0 else W0
            o.append((yr, hw))
        return [(u, v) for u, v in o] + [(u, -v) for u, v in reversed(o)]
    po = plate_outline()
    def swapyz(o):
        for v in o.data.vertices: v.co.y, v.co.z = v.co.z, v.co.y
        o.data.flip_normals(); return o
    top = swapyz(slab("topplate", po, [], PZ0, PZ1, ST, TOP)); bot = swapyz(slab("botplate", po, [], -PZ1, -PZ0, ST, SL))
    for o in (top, bot): bevel(o, 0.25)
    dm = diamond_outline(); di = swapyz(slab("diamond", dm, [], -PZ0 - 0.02, PZ0 + 0.02, STD, SL)); bevel(di, 0.2)
    for sgn in (-1, 1):                    # outer lips (above and below the tape, outside the tooth legs)
        for zz in (PZ0 - 0.35, -PZ0 + 0.35):
            lp = box((1.1, 8.0, 0.7), (sgn * (W0 + 0.2), -1.5, zz), ST, bev=0.25, parent=TOP if zz > 0 else SL)
    bail = torus(2.6, 0.55, (0, 5.0, PZ1 + 0.2), ST, TOP, rot=(0, PI / 2, 0), seg_=48)
    tab = box((6.0, 13.0, 1.0), (0, -3.0, PZ1 + 1.1), ST, rot=(math.radians(-8), 0, 0), bev=0.45, parent=TOP)
    hole = cyl(1.4, 1.2, (0, -7.5, PZ1 + 1.0), STD, 32, rot=(0, 0, 0), parent=TOP)
    # ---------------------------------------------------------------- lights (soft studio, no hard glare)
    KEY = rk.area_light(sc, (-60, -20, 120), 9.0e5, 120, (0, 70, 0)); KEY.data.color = (1.0, 0.98, 0.95)
    FIL = rk.area_light(sc, (90, 40, 70), 3.0e5, 140, (0, 70, 0)); FIL.data.color = (0.92, 0.96, 1.0)
    RIM = rk.area_light(sc, (0, 220, 60), 3.5e5, 100, (0, 70, 0))
    for L in (KEY, FIL, RIM): L.visible_camera = False
    cam = rk.camera(sc, (0, -100, 80), (0, 60, 0), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.clip_start = 0.5; cam.data.clip_end = 5000
    cam.data.dof.use_dof = True; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    def camera(t, y):
        """location, target, focus point, f-number, lens"""
        if t < 2.4:                                                       # hook: macro 3/4 following the slider down
            k = seg(t, -0.3, 2.6); c = V((0, y + 6, 0)); return polar(lerp(-34, -20, k), lerp(42, 50, k), lerp(78, 66, k), c), c, c, 8, 50
        if t < 7.3:                                                       # exploded tooth next to the open rows
            k = seg(t, 2.4, 7.3); c = V((lerp(-10, -9, k), lerp(69, 71, k), lerp(10, 11, k))); return polar(lerp(-55, -35, k), lerp(30, 38, k), lerp(64, 58, k), c), c, V(EX1), 8, 50
        if t < 12.3:                                                      # top view, whole channel
            k = seg(t, 7.3, 12.3); c = V((0, y + lerp(4, 8, k), 0)); return polar(lerp(-6, 4, k), lerp(78, 84, k), lerp(118, 108, k), c), c, c, 11, 50
        if t < 18.0:                                                      # slow motion macro at the merge point
            k = seg(t, 12.3, 18.0); c = V((0, y + 2.5, 0)); return polar(lerp(8, -6, k), lerp(80, 76, k), lerp(52, 46, k), c), c, c, 9, 60
        if t < 25.0:                                                      # exploded locked pair above the closed chain
            k = seg(t, 18.0, 25.0); c = V((lerp(-2, -1, k), lerp(60, 61, k), lerp(13, 14, k))); return polar(lerp(-28, 22, k), lerp(34, 42, k), lerp(48, 44, k), c), c, V(EX2), 8, 50
        if t < 29.4:                                                      # opening, 3/4 view into the cut-away slider
            k = seg(t, 25.0, 29.4); c = V((0, y + 7, 0)); return polar(lerp(28, 16, k), lerp(52, 58, k), lerp(70, 76, k), c), c, c, 9, 50
        if t < 33.4:                                                      # orbit + reassembly, follows the closing slider
            k = seg(t, 29.4, 33.4); c = V((0, lerp(y - 10, y - 18, k), 0)); return polar(lerp(-60, 60, k), lerp(40, 34, k), lerp(115, 125, k), c), c, c, 12, 50
        k = seg(t, 33.4, DUR); c = V((0, 100, 0)); return polar(lerp(60, 70, k), lerp(34, 38, k), lerp(125, 140, k), c), c, c, 14, 50
    def update(t):
        y = ys(t)
        for o, sd, s in TEETH:
            (x, yy), u, v, th = Z.frame(s, y, sd); o.location = (x, yy, 0); o.rotation_euler = (0, 0, th if sd < 0 else -th)
        for ob, sd in ((tapeL, -1), (tapeR, 1)): ob.data.vertices.foreach_set("co", tape_verts(sd, y)); ob.data.update()
        for o in TOPST:
            sd = -1 if o.name.endswith("-1") else 1; (x, yy), u, v, th = Z.frame(Z.P * Z.NT + 0.5 + (2.5 if sd > 0 else 0), y, sd)
            o.location = (x + 0.4 * sd * 0 - 0.2 * u[0], yy + 0.0, 0); o.rotation_euler = (0, 0, th if sd < 0 else -th)
        SL.location = (0, y, 0); p = plate(t); TOP.location = (26 * p, 0, 10 * p); TOP.rotation_euler = (0, math.radians(-12) * p, 0)
        # exploded single tooth (shot 2): rotates to show the bump face, then the hollow face
        a1 = seg(t, 2.0, 2.8) * (1 - seg(t, 7.1, 7.6)); ex1.hide_render = a1 < 0.01
        ex1.location = V(EX1) + V((0, 0, 8 * (1 - a1))); ex1.rotation_euler = (math.radians(70), 0, math.radians(lerp(-40, 330, seg(t, 2.6, 7.2))))
        ex1.scale = (2.4 * a1,) * 3
        # exploded pair (shot 5): the real relative motion of tooth pair (L_k, R_k) while the slider passes them
        a2 = seg(t, 17.6, 18.4) * (1 - seg(t, 24.8, 25.4)); exL.hide_render = exR.hide_render = a2 < 0.01
        kk = 12; sL = Z.P * kk + 1.25; sR = sL + Z.P / 2; yq = lerp(sL - 9.0, sR + 1.0, seg(t, 18.4, 20.7))
        (xl, yl), ul, vl, thl = Z.frame(sL, yq, -1); (xr, yr), ur, vr, thr = Z.frame(sR, yq, 1)
        import mathutils
        ML = mathutils.Matrix.Translation((xl, yl, 0)) @ mathutils.Matrix.Rotation(thl, 4, "Z"); MR = mathutils.Matrix.Translation((xr, yr, 0)) @ mathutils.Matrix.Rotation(-thr, 4, "Z")
        BASE = mathutils.Matrix.Translation(V(EX2)) @ mathutils.Matrix.Rotation(math.radians(lerp(170, 215, seg(t, 18.0, 25.0))), 4, "Z") @ mathutils.Matrix.Scale(a2 * 1.6, 4) @ mathutils.Matrix.Translation((-(xl + xr) / 2, -(yl + yr) / 2 - 1.0, 0))
        exL.matrix_world = BASE @ ML; exR.matrix_world = BASE @ MR
        loc, tgt, foc, N, lens = camera(t, y); cam.location = loc; cam.data.lens = lens
        d = tgt - loc; zc = -d.normalized(); up = V((0, 0.55, 1)).normalized() if abs(zc.z) < 0.8 else V((0, 1, 0.2)).normalized()
        xc = up.cross(zc).normalized(); yc = zc.cross(xc); cam.rotation_quaternion = Matrix((xc, yc, zc)).transposed().to_quaternion()
        cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = N
        KEY.location = loc + V((-60, 40, 120)); KEY.rotation_quaternion = (tgt - KEY.location).to_track_quat("-Z", "Y") if False else KEY.rotation_quaternion
    return sc, update


if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
