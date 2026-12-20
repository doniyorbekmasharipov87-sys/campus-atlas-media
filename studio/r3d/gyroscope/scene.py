"""GYROSCOPE — held at one end only: fall or circle? Campus Atlas Europe evening Q&A Short, 21 Dec 2026.
Real-3D Blender Cycles, 9:16 (540x960 render -> 1080x1920), 60 fps. Every part is driven per frame by update(t):
axle angles theta(t), phi(t) come from gyro_sim.py (exact heavy-top equations, RK4); the wheel spin is DRAWN slower (label says so).
Usage: python3 scene.py <f0> <f1> <outdir> [spp]      |  python3 scene.py still <t1,t2,...> <outdir> [spp]
Units: 1 = 1 cm. Pivot P = (0, 0, 14). Wheel centre at r = 8 cm along the axle; rim R = 5 cm."""
import sys, math, os, time
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
import realkit as rk

FPS = 60
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = np.load(os.environ.get("GYRO_SIM", "/home/claude/gy/gyro_sim.npz"))
ST, STH, SPH = SIM["t"], SIM["theta"], SIM["phi"]
REL, SLOW_END, SLOW = 2.0, 3.4, 4.0           # release at 2.0 s; slow motion x4 until 3.4 s; real time after
SPIN_DRAWN = 1.2                              # rev/s on screen (real: 50 rev/s = 3000 rpm)
P = Vector((0, 0, 14.0)); RW = 8.0
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.34, 0.077, 0.72), (0.0, 0.91, 0.35)   # linear of #00E5FF #9D4EDD #00F5A0 (owner 20 Dec 21:08)
END_T = 33.6


def sim_t(t):
    if t < REL: return 0.0
    if t < SLOW_END: return (t - REL) / SLOW
    return (SLOW_END - REL) / SLOW + (t - SLOW_END)


def angles(t):
    s = sim_t(t); return float(np.interp(s, ST, STH)), float(np.interp(s, ST, SPH))


def smooth(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def seg(t, t0, t1): return smooth((t - t0) / (t1 - t0))


def emissive(name, col, strength=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.4
    return m


def mats():
    M = {}
    M["chrome"] = rk.material("chrome", (0.93, 0.93, 0.95), metal=1.0, rough=0.05)
    M["steel"] = rk.material("steel", (0.70, 0.71, 0.73), metal=1.0, rough=0.26)
    M["brass"] = rk.material("polished", (0.92, 0.93, 0.95), metal=1.0, rough=0.24)       # rim: polished steel
    M["cyanmet"] = rk.material("cyanmet", CYAN, metal=1.0, rough=0.25); M["violetmet"] = rk.material("violetmet", VIOLET, metal=1.0, rough=0.25)
    M["titan"] = rk.material("titan", (0.30, 0.31, 0.34), metal=1.0, rough=0.32)
    M["dark"] = rk.material("dark", (0.03, 0.03, 0.035), metal=0.8, rough=0.28)
    M["floor"] = rk.material("floor", (0.004, 0.004, 0.005), metal=0.0, rough=0.2)
    M["gold"] = emissive("emE", EMERALD, 1.6); M["rose"] = emissive("viE", VIOLET, 2.4); M["white"] = emissive("whE", (0.9, 0.92, 1.0), 1.2)
    return M


def cyl_x(r, length, x0, m, v=96, parent=None, bevel=0.0, name="c"):
    """Cylinder along local +X from x0 to x0+length."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=length, location=(x0 + length / 2, 0, 0), rotation=(0, math.pi / 2, 0))
    o = bpy.context.active_object; o.name = name; bpy.ops.object.transform_apply(location=True, rotation=True)
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    o.modifiers.new("wn", "WEIGHTED_NORMAL")
    if parent: o.parent = parent
    return o


def tube_x(r_in, r_out, width, xc, m, n=96, name="tube", parent=None):
    """Annular tube with axis along local X, centred at x = xc."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for x in (xc - width / 2, xc + width / 2):
        rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n))) for r in (r_in, r_out) for i in range(n)])
    lo, hi = rings
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[n + i], lo[n + j], hi[n + j], hi[n + i])); bm.faces.new((lo[i], hi[i], hi[j], lo[j]))
        bm.faces.new((hi[i], hi[n + i], hi[n + j], hi[j])); bm.faces.new((lo[i], lo[j], lo[n + j], lo[n + i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    es = o.modifiers.new("es", "EDGE_SPLIT"); es.split_angle = math.radians(40)
    if parent: o.parent = parent
    return o


def sphere(r, loc, m, parent=None, seg_=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg_, ring_count=seg_ // 2)
    o = bpy.context.active_object; bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    if parent: o.parent = parent
    return o


def box(sx, sy, sz, loc, m, parent=None, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object
    o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    if parent: o.parent = parent
    return o


def empty(name, parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    if parent: e.parent = parent
    return e


def arrow(length, radius, m, name):
    """Arrow along local +Z from origin; returns parent empty (scale z to stretch)."""
    e = empty(name)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=length * 0.74, location=(0, 0, length * 0.37))
    s = bpy.context.active_object; bpy.ops.object.shade_smooth(); s.data.materials.append(m); s.parent = e
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=radius * 2.5, depth=length * 0.26, location=(0, 0, length * 0.87))
    c = bpy.context.active_object; bpy.ops.object.shade_smooth(); c.data.materials.append(m); c.parent = e
    return e


def point_arrow(a, origin, vec, show):
    a.location = origin
    a.rotation_euler = Vector(vec).to_track_quat("Z", "Y").to_euler()
    a.scale = (1, 1, 1) if show else (0, 0, 0)


def lights(sc, target, s=7.0):
    def L(loc, e, size, col):
        o = rk.area_light(sc, tuple(v * s + c for v, c in zip(loc, (0, 0, 0))), e * s * s, size * s, target); o.data.color = col
        o.visible_camera = False; o.visible_transmission = False; o.visible_glossy = True
        return o
    L((-2.6, -1.0, 2.4), 300, 0.7, CYAN)          # cyan rim, left
    L((2.6, -1.0, 2.1), 340, 0.7, (0.62, 0.35, 1.0))  # violet rim, right
    L((0.6, -2.8, 4.4), 260, 2.0, (1, 1, 1))      # soft white key
    L((0.0, -0.6, 5.6), 220, 3.0, (0.95, 0.97, 1.0))  # soft top light
    bk = L((0, 2.4, 3.4), 170, 2.0, (0.92, 0.95, 1.0))  # back light
    bk.visible_glossy = False


def build():
    sc = rk.scene(res=RES, samples=SPP, fps=FPS); M = mats()
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    rk.floor(M["floor"]).scale = (4, 4, 1)
    # --- stand: base, bolts, post, collar, pivot ball
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=7.0, depth=1.2, location=(0, 0, 0.6)); b = bpy.context.active_object
    b.data.materials.append(M["dark"]); bv = b.modifiers.new("b", "BEVEL"); bv.width = 0.15; bv.segments = 3; bv.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth(); b.modifiers.new("wn", "WEIGHTED_NORMAL")
    bpy.ops.mesh.primitive_torus_add(major_radius=6.2, minor_radius=0.12, location=(0, 0, 1.2)); bpy.context.active_object.data.materials.append(M["cyanmet"]); bpy.ops.object.shade_smooth()
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.45, depth=0.35, location=(5.1 * math.cos(a), 5.1 * math.sin(a), 1.35))
        bpy.context.active_object.data.materials.append(M["chrome"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.55, depth=12.6, location=(0, 0, 7.5)); o = bpy.context.active_object
    bpy.ops.object.shade_smooth(); o.data.materials.append(M["chrome"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.6, depth=0.9, location=(0, 0, 1.6)); o = bpy.context.active_object
    bpy.ops.object.shade_smooth(); o.data.materials.append(M["titan"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.85, depth=0.7, location=(0, 0, 12.9)); o = bpy.context.active_object
    bpy.ops.object.shade_smooth(); o.data.materials.append(M["violetmet"])
    sphere(0.62, tuple(P), M["chrome"])
    # --- axle frame AX (local +X = axle direction); wheel frame WH spins about local X
    AX = empty("AX"); AX.location = P; AX.rotation_mode = "XYZ"
    cyl_x(0.78, 1.3, -0.65, M["violetmet"], name="socket", parent=AX, bevel=0.06)          # cup sitting on the pivot ball
    cyl_x(0.35, 11.2, 0.6, M["steel"], name="axle", parent=AX)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.62, depth=0.55, location=(11.9, 0, 0), rotation=(0, math.pi / 2, 0))
    nut = bpy.context.active_object; nut.data.materials.append(M["chrome"]); nut.parent = AX
    parts = []                                                                          # (object, explode dx)
    races = [tube_x(0.35, 0.75, 0.5, RW + s, M["chrome"], name="race", parent=AX) for s in (-0.55, 0.55)]
    parts += [(races[0], -1.2), (races[1], 1.2)]
    WH = empty("WH", AX); WH.rotation_mode = "XYZ"
    balls = []
    for s in (-0.55, 0.55):
        for k in range(9):
            bb = sphere(0.22, (0, 0, 0), M["chrome"], parent=AX, seg_=24); bb["a0"] = 2 * math.pi * k / 9; bb["xs"] = s; balls.append(bb)
    housing = tube_x(1.19, 1.6, 1.8, RW, M["cyanmet"], name="housing", parent=WH)
    seals = [tube_x(0.75, 1.19, 0.08, RW + s, M["dark"], name="seal", parent=WH) for s in (-0.86, 0.86)]
    cutter = box(3.0, 3.0, 3.0, (RW, -3.0, 3.0), M["dark"], parent=AX, bevel=0)          # quarter section (local -Y, +Z), not spinning
    cutter.hide_render = True; cutter.display_type = "WIRE"
    for o in [housing] + seals:
        bo = o.modifiers.new("cut", "BOOLEAN"); bo.object = cutter; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"; bo.show_render = False; bo.show_viewport = False
    rim = tube_x(4.0, 5.0, 1.2, RW, M["brass"], name="rim", n=160, parent=WH)
    spokes = []
    for k in range(6):
        a = 2 * math.pi * k / 6
        sp = box(0.32, 0.25, 1.2, (RW, 2.8 * math.cos(a), 2.8 * math.sin(a)), M["steel"], parent=WH, bevel=0.05)
        sp.rotation_euler = (a - math.pi / 2, 0, 0); spokes.append(sp)
    bolts = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.28, depth=0.25, location=(RW + 0.68, 4.5 * math.cos(a), 4.5 * math.sin(a)), rotation=(0, math.pi / 2, 0))
        bo_ = bpy.context.active_object; bo_.data.materials.append(M["chrome"]); bo_.parent = WH; bolts.append(bo_)
    parts += [(housing, 0.0), (seals[0], -0.6), (seals[1], 0.6), (rim, 5.0)] + [(s, 2.6) for s in spokes] + [(b_, 5.0) for b_ in bolts]
    homes = {o.name: o.location.copy() for o, _ in parts}
    # --- prop under the free end (pulled away at release)
    prop = empty("prop"); prop.location = (11.9, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.6, depth=0.6, location=(0, 0, 0.3)); o = bpy.context.active_object; o.data.materials.append(M["titan"]); o.parent = prop; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.32, depth=13.0, location=(0, 0, 6.6)); o = bpy.context.active_object; o.data.materials.append(M["chrome"]); o.parent = prop; bpy.ops.object.shade_smooth()
    box(0.9, 0.9, 0.25, (0, 0, 13.3), M["violetmet"], parent=prop, bevel=0.08)
    # --- vectors: L (gold, along the axle), tau (rose, horizontal at the pivot), weight (white, down at the wheel centre); L-tip trail
    aL = arrow(7.0, 0.22, M["gold"], "L"); aT = arrow(5.5, 0.22, M["rose"], "tau"); aG = arrow(4.0, 0.2, M["white"], "W")
    cu = bpy.data.curves.new("trail", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.11; cu.bevel_resolution = 2
    spl = cu.splines.new("POLY"); NTR = 180; spl.points.add(NTR)
    RT = RW + 7.0
    for i in range(NTR + 1):
        a = 2 * math.pi * i / NTR; spl.points[i].co = (RT * math.cos(a), RT * math.sin(a), 0, 1)
    trail = bpy.data.objects.new("trail", cu); sc.collection.objects.link(trail); cu.materials.append(emissive("trE", EMERALD, 1.4))
    lights(sc, (0, 0, 11))
    cam = rk.camera(sc, (16, -22, 13), (6, 0, 13), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6

    def hub_world(phi, theta):
        u = Vector((math.sin(theta) * math.cos(phi), math.sin(theta) * math.sin(phi), math.cos(theta)))
        return P + RW * u, u

    def follow(phi, off):                        # camera offset expressed in the precessing frame (rotated by phi only)
        c, s = math.cos(phi), math.sin(phi); return Vector((off[0] * c - off[1] * s, off[0] * s + off[1] * c, off[2]))

    def cam_seg(t, th, ph):
        hub, u = hub_world(ph, th)
        if t < 3.4:      # A macro on the spinning wheel, prop pulled away at 2.0 s, slow motion dip
            k = seg(t, 0, 3.4); return vlerp((27, -24, 18.5), (23, -27, 17.5), k), vlerp((7.0, 0, 12.6), (5.5, 0, 12.4), k), 48, "A"
        if t < 9.0:      # B 360 orbit pulling back
            k = (t - 3.4) / 5.6; ang = -0.9 + 2 * math.pi * smooth(k); rad = lerp(34, 46, smooth(k * 1.6)); z = lerp(18, 24, smooth(k))
            return Vector((rad * math.sin(ang), -rad * math.cos(ang), z)), Vector((0, 0, lerp(12.5, 11.0, smooth(k)))), lerp(45, 42, k), "B"
        if t < 12.8:     # C vector view from above
            k = seg(t, 9.0, 12.8); ang = lerp(-0.5, -0.1, k)
            return Vector((40 * math.sin(ang), -40 * math.cos(ang), lerp(36, 39, k))), Vector((0, 0, 11.0)), 33, "C"
        if t < 16.5:     # D follow cam, cutaway of the hub bearings
            k = seg(t, 12.8, 16.5); off = vlerp((8.0, -23.0, 8.0), (6.0, -19.0, 6.5), k)
            return hub + follow(ph, off), hub + follow(ph, (0.4, 0, 0)), 50, "D"
        if t < 21.0:     # E fixed side view, real time
            k = seg(t, 16.5, 21.0); return vlerp((-5, -52, 16), (5, -50, 15), k), Vector((0, 0, 10.5)), 45, "E"
        if t < 25.0:     # F exploded view, follow cam three-quarter
            k = seg(t, 21.0, 25.0); off = vlerp((14, -26, 10), (10, -28, 8), k)
            return hub + follow(ph, off), hub + follow(ph, (2.4, 0, 0)), 45, "F"
        if t < 27.8:     # G low macro looking up at the circling wheel
            k = seg(t, 25.0, 27.8); return vlerp((4, -32, 4.0), (-3, -30, 5.0), k), Vector((0, 0, 12.5)), 36, "G"
        k = seg(t, 27.8, END_T)                    # H slow pull back for the end card
        return vlerp((-3, -30, 5.0), (22, -58, 28), k), vlerp((0, 0, 12.5), (0, 0, 9.5), k), lerp(36, 40, k), "H"

    BOUNDS = [3.4, 9.0, 12.8, 16.5, 21.0, 25.0, 27.8]

    def update(t):
        th, ph = angles(t)
        AX.rotation_euler = (0, th - math.pi / 2, ph)
        psi = 2 * math.pi * SPIN_DRAWN * t
        WH.rotation_euler = (psi, 0, 0)
        for bb in balls:
            a = bb["a0"] + psi * 0.4; bb.location = (RW + bb["xs"], 0.97 * math.cos(a), 0.97 * math.sin(a))
        # prop: pulled out sideways at release (slow motion)
        u = seg(t, REL - 0.05, REL + 0.9); prop.location = (11.9, -16 * u * u, 0); prop.hide_render = u >= 0.999
        for o in prop.children: o.hide_render = u >= 0.999
        # cutaway 12.9 - 16.6 s: boolean on
        cut = 12.9 <= t < 16.6
        for o in [housing] + seals: o.modifiers["cut"].show_render = cut
        cutter.location = (RW, -3.0 + 0 * t, 3.0)
        # exploded 21.2 - 24.8 s
        ex = seg(t, 21.3, 22.2) * (1 - seg(t, 23.9, 24.8))
        for o, dx in parts:
            h0 = homes[o.name]; o.location = (h0.x + dx * ex, h0.y, h0.z)
        for bb in balls: bb.location.x += (1.2 if bb["xs"] > 0 else -1.2) * ex
        # vectors 9.0 - 16.6 s (+ weight again at 21 - 25)
        hub, uax = hub_world(ph, th)
        showv = 9.2 <= t < 12.8
        point_arrow(aL, hub + uax * 5.2, uax, showv)
        tdir = Vector((-math.sin(ph), math.cos(ph), 0))
        point_arrow(aT, P + Vector((0, 0, 0.9)), tdir, showv)
        point_arrow(aG, hub + Vector((0, 0, -5.6)), (0, 0, -1), showv or 21.0 <= t < 25.0)
        # trail of the L tip from 9.6 s
        if t >= 9.6:
            th0, ph0 = angles(9.6); trail.rotation_euler = (0, 0, ph0)
            trail.data.bevel_factor_end = min(1.0, (ph - ph0) / (2 * math.pi)); trail.hide_render = not (t < 12.8)
            dz = (RW + 7.0) * math.cos(th); trail.location = (0, 0, P.z + dz)
        else:
            trail.hide_render = True
        # camera with 0.8 s blends at segment boundaries
        loc, tgt, lens, _ = cam_seg(t, th, ph)
        for b0 in BOUNDS:
            if b0 <= t < b0 + 0.8:
                pl, pt, plens, _ = cam_seg(b0 - 1e-4, th, ph) if False else cam_seg(b0 - 1e-4, *angles(b0 - 1e-4))
                k = smooth((t - b0) / 0.8); loc = pl.lerp(loc, k); tgt = pt.lerp(tgt, k); lens = lerp(plens, lens, k)
        cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens
        cam.data.dof.focus_distance = (loc - (hub if 12.8 <= t < 16.5 or 21.0 <= t < 25.0 or t < 3.4 else Vector(tgt))).length
    return sc, update


if __name__ == "__main__":
    if sys.argv[1] == "still":
        SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    else:
        SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    RES = (540, 960)
    sc, update = build()
    if sys.argv[1] == "still":
        out = sys.argv[3]; os.makedirs(out, exist_ok=True)
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True)
            print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        out = sys.argv[3]; os.makedirs(out, exist_ok=True)
        for f in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{f:04d}.jpg"
            if os.path.exists(p): continue
            update(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
