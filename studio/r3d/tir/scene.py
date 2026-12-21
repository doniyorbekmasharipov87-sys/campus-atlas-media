"""TOTAL INTERNAL REFLECTION — light follows a bent glass rod (Instagram Reel, 21 Dec 2026 17:00, V3.8 slot).
Real-3D Blender Cycles, 540x960 -> 1080x1920, 60 fps. The beam path is the exact meridional ray trace from tir_trace.py
(Snell + Fresnel, n = 1.50, theta_c = 41.8 deg). The light front is drawn slowed down (label says so).
Usage: python3 scene.py <f0> <f1> <outdir> [spp] | python3 scene.py still <t1,t2,...> <outdir> [spp]
Units: 1 = 1 cm. Rod A (bend radius 5 cm) at the origin, rod B (bend radius 2 cm) at x + 26, fibre model at y + 26."""
import sys, os, math, time, json
import bpy
from mathutils import Vector
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d/tir")
import realkit as rk
import tir_trace as TT

FPS = 60
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.34, 0.077, 0.72), (0.0, 0.91, 0.35)
A_ = 0.8; Z0 = 4.0; BX = 26.0; FY = 0.0; FX = 80.0
END_T = 33.4
SA, HA = TT.trace(5.0); SB, HB = TT.trace(2.0)
TA0, TA1 = 0.25, 7.2          # light front through rod A (screen time)
TB0, TB1 = 16.25, 19.0        # light front through rod B


def smooth(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def seg(t, t0, t1): return smooth((t - t0) / (t1 - t0))
def P3(p, dx=0.0): return Vector((p[0] + dx, 0.0, p[1]))


def emissive(name, col, strength=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.4
    return m


def curve_obj(name, pts, bevel, mat, caps=True, res=4):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = bevel; cu.bevel_resolution = res
    cu.use_fill_caps = caps
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p[0], p[1], p[2], 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat)
    return o


def rod_centre(RB, dx, n_arc=96):
    pts = [(-14.0 + dx, 0, Z0), (0.0 + dx, 0, Z0)]
    for k in range(1, n_arc):
        a = -math.pi / 2 + math.pi * k / n_arc; pts.append((RB * math.cos(a) + dx, 0, Z0 + RB + RB * math.sin(a)))
    pts += [(0.0 + dx, 0, Z0 + 2 * RB), (-9.0 + dx, 0, Z0 + 2 * RB)]
    return pts


def path_lengths(segs):
    out, s = [], 0.0
    for p0, p1, I, kind in segs:
        L = math.dist(p0, p1); out.append((s, L)); s += L
    return out, s


def build():
    sc = rk.scene(res=RES, samples=SPP, fps=FPS)
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    sc.cycles.transmission_bounces = 8; sc.cycles.max_bounces = 10
    M = {}
    M["glass"] = rk.material("glass", (0.88, 0.98, 1.0), metal=0.0, rough=0.0, trans=1.0, ior=1.5)
    M["glassB"] = rk.material("glassB", (0.92, 0.95, 1.0), metal=0.0, rough=0.02, trans=1.0, ior=1.46)
    M["chrome"] = rk.material("chrome", (0.93, 0.93, 0.95), metal=1.0, rough=0.06)
    M["titan"] = rk.material("titan", (0.32, 0.33, 0.36), metal=1.0, rough=0.3)
    M["dark"] = rk.material("dark", (0.03, 0.03, 0.035), metal=0.6, rough=0.35)
    M["violet"] = rk.material("violetmet", VIOLET, metal=1.0, rough=0.3)
    M["cyanmet"] = rk.material("cyanmet", CYAN, metal=1.0, rough=0.25)
    M["coat"] = rk.material("coat", (0.25, 0.06, 0.55), metal=0.0, rough=0.45)
    M["jacket"] = rk.material("jacket", (0.02, 0.025, 0.03), metal=0.0, rough=0.5)
    M["card"] = rk.material("card", (0.12, 0.12, 0.13), metal=0.0, rough=0.8)
    M["floor"] = rk.material("floor", (0.004, 0.004, 0.005), metal=0.0, rough=0.18)
    rk.floor(M["floor"]).scale = (5, 5, 1)
    objs = {}
    for name, RB, dx, segs, hits in (("A", 5.0, 0.0, SA, HA), ("B", 2.0, BX, SB, HB)):
        rod = curve_obj("rod" + name, rod_centre(RB, dx), A_, M["glass"], caps=True, res=6)
        # clamps (titanium blocks with chrome bolts) on the two straight legs + bench plate
        bpy.ops.mesh.primitive_cube_add(location=(-5.0 + dx, 0, 0.35)); b = bpy.context.active_object; b.scale = (11.5, 3.2, 0.35); b.data.materials.append(M["dark"])
        bv = b.modifiers.new("b", "BEVEL"); bv.width = 0.12; bv.segments = 3
        for cx, cz in ((-11.0, Z0), (-4.0, Z0)):
            bpy.ops.mesh.primitive_cube_add(location=(cx + dx, 0, (cz - A_) / 2 + 0.35)); c = bpy.context.active_object
            c.scale = (0.9, 1.4, (cz - A_ - 0.7) / 2); c.data.materials.append(M["titan"]); bv = c.modifiers.new("b", "BEVEL"); bv.width = 0.1; bv.segments = 2
            for sy in (-1.0, 1.0):
                bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.28, depth=0.3, location=(cx + dx, sy * 1.45, cz - A_ - 0.5), rotation=(math.pi / 2, 0, 0))
                bpy.context.active_object.data.materials.append(M["chrome"])
        # upper leg support post (violet anodised) at the far end
        zt = Z0 + 2 * RB
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.35, depth=zt - A_ - 0.7, location=(-7.5 + dx, 0, (zt - A_ + 0.7) / 2)); bpy.context.active_object.data.materials.append(M["violet"])
        # laser module along the incoming beam
        p0, p1 = segs[0][0], segs[0][1]; dvec = Vector((p1[0] - p0[0], 0, p1[1] - p0[1])).normalized()
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.75, depth=4.0, location=tuple(P3(p0, dx) - dvec * 2.0))
        las = bpy.context.active_object; las.rotation_euler = dvec.to_track_quat("Z", "Y").to_euler(); las.data.materials.append(M["titan"])
        bv = las.modifiers.new("b", "BEVEL"); bv.width = 0.08; bv.segments = 2
        bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.12, location=tuple(P3(p0, dx) - dvec * 0.02))
        ring = bpy.context.active_object; ring.rotation_euler = las.rotation_euler; ring.data.materials.append(M["cyanmet"])
        # target card where the beam exits
        bpy.ops.mesh.primitive_cube_add(location=(-11.6 + dx, 0, zt)); cd = bpy.context.active_object; cd.scale = (0.08, 2.2, 2.2); cd.data.materials.append(M["card"])
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.18, depth=zt - 2.2, location=(-11.6 + dx, 0, (zt - 2.2) / 2)); bpy.context.active_object.data.materials.append(M["chrome"])
        # beam segments
        lens_, total = path_lengths(segs); beams = []
        for k, ((q0, q1, I, kind), (s0, L)) in enumerate(zip(segs, lens_)):
            st = (3.5 if kind == "leak" else 2.4) * max(0.12, I)
            o = curve_obj(f"beam{name}{k}", [P3(q0, dx), P3(q1, dx)], 0.07 if kind != "leak" else 0.11, emissive(f"bm{name}{k}", CYAN if kind != "leak" else (0.55, 0.2, 1.0), st), caps=True, res=2)
            beams.append((o, s0, L))
        sparks = []
        for k, h in enumerate(hits):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=tuple(P3(h["p"], dx)), segments=16, ring_count=8)
            s_ = bpy.context.active_object; mm = emissive(f"sp{name}{k}", (0.6, 0.95, 1.0) if h["kind"] != "leak" else (0.7, 0.4, 1.0), 6.0); s_.data.materials.append(mm)
            # path position of the hit = end of the segment that ends there
            sh = next(s0 + L for (q0, q1, I, kind), (s0, L) in zip(segs, lens_) if math.dist(q1, h["p"]) < 1e-6)
            sparks.append((s_, sh, mm))
        spot = None
        if segs[-1][3] == "out":
            q = segs[-1][1]
            bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.45, fill_type="NGON", location=(-11.5 + dx, 0, q[1]), rotation=(0, math.pi / 2, 0))
            spot = bpy.context.active_object; spot.data.materials.append(emissive(f"spot{name}", CYAN, 8.0 * segs[-1][2] + 0.6))
        objs[name] = dict(beams=beams, total=total, sparks=sparks, spot=spot, hits=hits, dx=dx)
    # angle markers: normal line + arc at a chosen hit (A: hit 9, upper leg, 62.2 deg; B: the leak, 25.7 deg)
    markers = {}
    for name, idx in (("A", 8), ("B", next(i for i, h in enumerate(HB) if h["kind"] == "leak"))):
        o = objs[name]; h = o["hits"][idx]; segs = SA if name == "A" else SB; dx = o["dx"]
        q = h["p"]; si = next(i for i, s in enumerate(segs) if math.dist(s[1], q) < 1e-6)
        din = Vector((segs[si][1][0] - segs[si][0][0], segs[si][1][1] - segs[si][0][1])).normalized()
        # wall normal (inward) from geometry
        RB = 5.0 if name == "A" else 2.0
        if q[0] > 1e-6:
            c = Vector((0.0, Z0 + RB)); r = Vector(q) - c; n = r.normalized() * (-1 if r.length > RB else 1)
        else:
            zc = Z0 if abs(q[1] - Z0) < A_ + 1e-6 else Z0 + 2 * RB; n = Vector((0, 1 if q[1] < zc else -1))
        a = P3(q, dx) + Vector((n.x, 0, n.y)) * 2.4; b = P3(q, dx) - Vector((n.x, 0, n.y)) * 0.9
        nl = curve_obj("normal" + name, [b, a], 0.035, emissive("nm" + name, (0.95, 0.95, 1.0), 3.0))
        # arc from the normal (pointing into the glass) to the reversed incoming ray
        v1 = n; v2 = -din; a1 = math.atan2(v1.y, v1.x); a2 = math.atan2(v2.y, v2.x)
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        arc = [P3((q[0] + 1.3 * math.cos(a1 + da * k / 32), q[1] + 1.3 * math.sin(a1 + da * k / 32)), dx) for k in range(33)]
        ar = curve_obj("arc" + name, arc, 0.045, emissive("ar" + name, EMERALD if name == "A" else (0.7, 0.35, 1.0), 4.0))
        markers[name] = (nl, ar, P3(q, dx), math.degrees(abs(da)))
    # fibre cable model (magnified), along +X at y = FY, z = 9
    FZ = 9.0; layers = []
    for r, x0, x1, m, dxe in ((3.4, -12, -2, M["jacket"], 0.0), (2.5, -12, 1.5, M["coat"], 2.0), (1.6, -12, 5.0, M["glassB"], 4.0), (0.5, -12, 8.5, M["glass"], 6.0)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r, depth=x1 - x0, location=((x0 + x1) / 2 + FX, FY, FZ), rotation=(0, math.pi / 2, 0))
        o = bpy.context.active_object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); layers.append((o, o.location.copy(), dxe))
    core_beam = curve_obj("corebeam", [(-12 + FX, FY, FZ), (14.55 + FX, FY, FZ)], 0.2, emissive("cb", CYAN, 4.0))
    bpy.ops.mesh.primitive_cube_add(location=(-3 + FX, FY, 0.4)); b = bpy.context.active_object; b.scale = (13, 4.5, 0.4); b.data.materials.append(M["dark"])
    for x in (-10, -5):
        bpy.ops.mesh.primitive_cube_add(location=(x + FX, FY, (FZ - 3.4) / 2 + 0.4)); c = bpy.context.active_object; c.scale = (0.8, 1.6, (FZ - 3.4 - 0.8) / 2 + 0.01); c.data.materials.append(M["titan"])
    # lights: cyan rim left, violet rim right, soft key + top
    def L(loc, e, size, col, tgt):
        o = rk.area_light(sc, loc, e, size, tgt); o.data.color = col; o.visible_camera = False; o.visible_transmission = True; return o
    for tgt, ox in (((0, 0, 8), 0.0), ((BX, 0, 6), BX), ((-2 + FX, FY, 9), -2.0 + FX)):
        L((ox - 18, -8 + tgt[1], 16), 300 * 36, 5, CYAN, tgt); L((ox + 18, -8 + tgt[1], 14), 320 * 36, 5, (0.62, 0.35, 1.0), tgt)
        L((ox + 4, -20 + tgt[1], 30), 150 * 36, 12, (1, 1, 1), tgt)
        bl = L((ox - 4, 30 + tgt[1], 18), 200 * 36, 18, (0.85, 0.95, 1.0), tgt); bl.visible_glossy = False; bl.visible_diffuse = False   # backlight: seen only through the glass
    cam = rk.camera(sc, (-10, -30, 10), (-8, 0, 5), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6

    def front_pos(o, s):
        for ob, s0, L in o["beams"]:
            if s0 <= s <= s0 + L:
                sp = ob.data.splines[0].points; p0 = Vector(sp[0].co[:3]); p1 = Vector(sp[1].co[:3]); return p0.lerp(p1, (s - s0) / max(L, 1e-9))
        ob, s0, L = o["beams"][-1]; return Vector(ob.data.splines[0].points[1].co[:3])

    def sfront(name, t):
        o = objs[name]; t0, t1 = (TA0, TA1) if name == "A" else (TB0, TB1)
        return o["total"] * max(0.0, min(1.0, (t - t0) / (t1 - t0)))

    MA = markers["A"][2]; MB = markers["B"][2]

    def cam_seg(t):
        if t < 4.0:          # A wide hero shot of the whole rod, pushing in as the light enters
            k = seg(t, 0, 4.0); return vlerp((-7, -46, 12), (-3, -33, 10), k), vlerp((-5, 0, 8.0), (-2, 0, 8.5), k), 44
        if t < 7.4:          # B follow the front through the bend
            f = front_pos(objs["A"], sfront("A", t)); return f + Vector((2, -19, 2.5)), f, 50
        if t < 14.0:         # C macro on one reflection with the normal and the angle
            k = seg(t, 7.4, 14.0); return MA + vlerp((3, -11, 2.5), (-2, -10, 3.5), k), MA, 55
        if t < 16.0:         # D orbit the whole rod
            k = seg(t, 14.0, 16.0); ang = lerp(-0.55, 0.35, k); return Vector((-3 + 36 * math.sin(ang), -36 * math.cos(ang), 15)), Vector((-3, 0, 8.5)), 40
        if t < 20.0:         # E tight bend: front, then hold on the leak
            k = seg(t, 16.0, 19.0); f = front_pos(objs["B"], max(sfront("B", t), 3.0)); tg = f.lerp(MB, seg(t, 17.6, 18.6))
            return tg + vlerp((-2, -16, 3), (2, -14, 2.5), k), tg, 50
        if t < 27.8:         # F fibre model: cutaway/exploded, slow orbit
            k = seg(t, 20.0, 27.8); ang = lerp(0.62, 0.38, k)
            c = Vector((FX + 1, FY, 8.5)); return c + Vector((52 * math.sin(ang), -52 * math.cos(ang), lerp(15, 10, k))), c + Vector((lerp(0.5, 2.5, k), 0, 0)), 40
        k = seg(t, 27.8, END_T)    # G pull back over both rods for the end card
        return vlerp((-2, -30, 14), (6, -62, 26), k), vlerp((2, 0, 8), (6, 6, 6), k), 40

    BOUNDS = [4.0, 7.4, 14.0, 16.0, 27.8]          # 20.0 is a hard cut (rods -> fibre model are far apart)

    def update(t):
        for name in ("A", "B"):
            o = objs[name]; s = sfront(name, t)
            for ob, s0, L in o["beams"]:
                u = (s - s0) / max(L, 1e-9); ob.data.bevel_factor_end = max(0.0, min(1.0, u)); ob.hide_render = u <= 0
            for sp, sh, mm in o["sparks"]:
                dt = (s - sh) / o["total"] * ((TA1 - TA0) if name == "A" else (TB1 - TB0))
                sp.hide_render = dt < 0; sp.scale = [max(0.35, 1.6 * math.exp(-dt * 3.0))] * 3
            if o["spot"] is not None: o["spot"].hide_render = s < o["total"] - 1e-6
        for name, (nl, ar, q, ang) in markers.items():
            vis = (8.2 <= t < 14.2) if name == "A" else (18.4 <= t < 20.0)
            nl.hide_render = ar.hide_render = not vis
            g = seg(t, 8.2, 9.0) if name == "A" else seg(t, 18.4, 19.0); ar.data.bevel_factor_end = max(0.001, g)
        ex = seg(t, 20.6, 21.8)
        for ob, h0, dxe in layers: ob.location.x = h0.x + dxe * ex
        core_beam.data.bevel_factor_end = max(0.001, seg(t, 21.8, 23.0)); core_beam.hide_render = t < 21.8
        loc, tgt, lens = cam_seg(t)
        for b0 in BOUNDS:
            if b0 <= t < b0 + 0.8:
                pl, pt, plens = cam_seg(b0 - 1e-4); k = smooth((t - b0) / 0.8)
                loc = pl.lerp(loc, k); tgt = pt.lerp(tgt, k); lens = lerp(plens, lens, k)
        cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens; cam.data.dof.focus_distance = (loc - tgt).length
    return sc, update


if __name__ == "__main__":
    SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    RES = (540, 960)
    sc, update = build()
    out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    if sys.argv[1] == "still":
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True)
            print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for f in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{f:04d}.jpg"
            if os.path.exists(p): continue
            update(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
