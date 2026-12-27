"""LEAVE THE FRIDGE DOOR OPEN - DOES THE KITCHEN GET COLDER OR WARMER? Campus Atlas Instagram Reel IG-005. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). World unit = 1 m, z up, fridge front at -y.
Freestanding larder fridge 600 x 660 x 1800 mm: insulated walls (skin / foam / liner), door hinged left with gasket, door bins and handle,
glass-look shelves, crisper drawer, food, interior lamp, evaporator cold plate with its tube on the inner back wall, wire-and-tube condenser on
the back, compressor in the machine recess, connecting tubes; kitchen: tiled floor, wall, base and wall cabinets, worktop, pendant lamp.
Dots are a MODEL of flows (labelled on screen): pale = cold air spilling out low, gold = room heat drawn in, red = heat released at the back,
teal/red beads = refrigerant in the tubes. Back wall hidden (cutaway) while the camera is behind; right side panel slides away (cutaway).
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


def mat(n, h, metal=0.0, r=0.55, bump=0.0, bscale=300.0, bdist=0.0003, emit=None):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*hexcol(emit), 1); b.inputs["Emission Strength"].default_value = 0.0
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 6
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def box(name, x0, x1, y0, y1, z0, z1, m, bev=0.0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.active_object; o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(scale=True)
    if bev > 0:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"
    o.data.materials.append(m); return o


def lathe(name, prof, segs, m, loc=(0, 0, 0)):
    """revolve an (r, z) profile about the z axis"""
    bm = bmesh.new(); ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    n = len(prof)
    for k in range(segs):
        A, B = ring[k], ring[(k + 1) % segs]
        for i in range(n - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = link(bpy.data.objects.new(name, me)); o.location = loc; return o


def tube(name, pts, r, m, res=10):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    cu.materials.append(m); return link(bpy.data.objects.new(name, cu))


def sphere(name, r, loc, m, sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=sub, location=loc); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def fillet(pts, r, n=5):
    """round the corners of a polyline (tube bends)"""
    out = [V(pts[0])]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = V(a), V(b), V(c); u = (a - b).normalized(); w = (c - b).normalized(); rr = min(r, (a - b).length / 2, (c - b).length / 2)
        p0, p1 = b + u * rr, b + w * rr
        for i in range(n + 1):
            s = i / n; out.append((p0 * (1 - s) + b * s) * (1 - s) + (b * (1 - s) + p1 * s) * s)
    out.append(V(pts[-1])); return [tuple(p) for p in out]


# ---------------------------------------------------------------- geometry of the refrigerant loop (also used by labels)
NP = 14; ZC0, ZC1 = 0.40, 1.62; YC = 0.362; XC = 0.235
def coil_pts():
    pts = []; pitch = (ZC1 - ZC0) / (NP - 1)
    for i in range(NP):
        z = ZC0 + i * pitch; xs = (-XC, XC) if i % 2 == 0 else (XC, -XC)
        pts += [(xs[0], YC, z), (xs[1], YC, z)]
    return pts, pitch


def evap_pts():
    zs = [1.66, 1.56, 1.46, 1.36]; pts = []
    for i, z in enumerate(zs):
        xs = (0.17, -0.17) if i % 2 == 0 else (-0.17, 0.17); pts += [(xs[0], 0.262, z), (xs[1], 0.262, z)]
    return pts


def loop_path():
    """closed refrigerant loop, with a colour tag per point: c = cold (teal), h = hot (red -> gold along the condenser)"""
    cp, pitch = coil_pts(); ep = evap_pts(); xe = cp[-1][0]
    P = []
    # capillary from the top of the condenser, through the back wall, into the top of the evaporator
    P += [(cp[-1], "w"), ((xe, 0.345, 1.70), "w"), ((0.17, 0.345, 1.70), "w"), ((0.17, 0.300, 1.66), "x"), ((0.17, 0.262, 1.66), "c")]
    P += [(p, "c") for p in ep[1:]]
    # suction line: out through the back wall, down the back to the compressor
    P += [((0.17, 0.300, 1.36), "x"), ((0.20, 0.346, 1.30), "c"), ((0.20, 0.346, 0.36), "c"), ((0.12, 0.250, 0.28), "c"), ((0.06, 0.225, 0.235), "c")]
    # discharge line: compressor -> bottom of the condenser
    P += [((-0.06, 0.225, 0.20), "h"), ((-0.16, 0.30, 0.22), "h"), ((-0.24, YC, 0.30), "h"), ((-XC - 0.005, YC, ZC0), "h")]
    P += [(p, "h") for p in cp]
    return P


SPP = [2]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True; sc.cycles.denoising_quality = "FAST"
    sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 1
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.62
    M = dict(skin=mat("skin", "#AEB4B8", 0.6, 0.45, bump=0.02, bscale=900), foam=mat("foam", "#D8CFBF", 0.0, 0.70, bump=0.25, bscale=400),
             liner=mat("liner", "#EDEDE8", 0.0, 0.50), gasket=mat("gasket", "#5A6066", 0.0, 0.65), handle=mat("handle", "#A3A9AD", 1.0, 0.45),
             shelf=mat("shelf", "#D3DCDC", 0.0, 0.30), trim=mat("trim", "#C9CBC7", 0.0, 0.50), plinth=mat("plinth", "#3E454C", 0.0, 0.62),
             plate=mat("plate", "#BCCBCD", 0.85, 0.50, bump=0.05, bscale=200), copper=mat("copper", "#B9805C", 1.0, 0.45), steelw=mat("steelw", "#4B5257", 0.6, 0.55),
             comp=mat("comp", "#34495E", 0.3, 0.50), rubber=mat("rubber", "#2E3337", 0.0, 0.70),
             cab=mat("cab", "#34495E", 0.0, 0.52), cab2=mat("cab2", "#C9CBC7", 0.0, 0.55), top=mat("top", "#CDBA9A", 0.0, 0.58, bump=0.08, bscale=60),
             wall=mat("wall", "#E8E8E3", 0.0, 0.70), shade=mat("shade", "#E8E8E3", 0.2, 0.50), bulb=mat("bulb", "#F4EBD8", 0.0, 0.40, emit="#FFD9A0"),
             lamp=mat("lamp", "#F4F4F0", 0.0, 0.4, emit="#F3F6FF"),
             milk=mat("milk", "#F2F2EE", 0.0, 0.55), blue=mat("blue", "#34495E", 0.0, 0.5), jar=mat("jar", "#D8A34A", 0.0, 0.45), lid=mat("lid", "#B94B42", 0.4, 0.45),
             apple=mat("apple", "#B94B42", 0.0, 0.45), bottle=mat("bottle", "#4F7A5C", 0.0, 0.40), cheese=mat("cheese", "#E2C46B", 0.0, 0.60),
             egg=mat("egg", "#E9DCC6", 0.0, 0.60), board=mat("board", "#B48E64", 0.0, 0.62), bowl=mat("bowl", "#E8E8E3", 0.0, 0.45),
             cold=mat("cold", "#6FA8C8", 0.0, 0.55, emit="#6FA8C8"), heat_in=mat("heat_in", "#D8A34A", 0.0, 0.50, emit="#D8A34A"),
             heat_out=mat("heat_out", "#B94B42", 0.0, 0.50, emit="#C9574C"), ref_c=mat("ref_c", "#328F83", 0.0, 0.45, emit="#328F83"),
             ref_h=mat("ref_h", "#B94B42", 0.0, 0.45, emit="#B94B42"), ref_w=mat("ref_w", "#D8A34A", 0.0, 0.45, emit="#D8A34A"))
    for k in ("cold", "heat_in", "heat_out", "ref_c", "ref_h", "ref_w"):
        M[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35
    # ------------------------------------------------ kitchen
    fl = bpy.data.objects.new("floor", bpy.data.meshes.new("floor")); link(fl)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0); bm.to_mesh(fl.data); bm.free(); fl.data.transform(Matrix.Diagonal((8, 8, 1, 1)))
    fm = bpy.data.materials.new("tiles"); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    b.inputs["Roughness"].default_value = 0.55
    tc = N("ShaderNodeTexCoord"); br = N("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.offset = 0.0
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 0.30, 1 / 0.30 * 2, 1); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], br.inputs["Vector"])
    br.inputs["Color1"].default_value = (*hexcol("#D8CFBF"), 1); br.inputs["Color2"].default_value = (*hexcol("#D2C8B6"), 1); br.inputs["Mortar"].default_value = (*hexcol("#A89E8E"), 1)
    br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 0.5
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.invert = True; nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    fl.data.materials.append(fm)
    wall = box("wall", -4, 4, 0.47, 0.50, 0, 3.0, M["wall"])
    backs = box("splash", -1.96, -0.32, 0.465, 0.47, 0.90, 1.45, M["cab2"])
    CK = [box("cab_body", -1.95, -0.335, -0.27, 0.465, 0.10, 0.86, M["cab2"]), box("cab_kick", -1.95, -0.335, -0.22, 0.465, 0.0, 0.10, M["plinth"])]
    for i, (x0, x1) in enumerate(((-1.94, -1.545), (-1.54, -1.145), (-1.14, -0.745), (-0.74, -0.345))):
        CK.append(box(f"cab_door{i}", x0, x1, -0.29, -0.27, 0.11, 0.85, M["cab"], 0.004))
        CK.append(box(f"cab_h{i}", x0 + 0.04, x0 + 0.20, -0.305, -0.29, 0.79, 0.805, M["handle"], 0.004))
    CK.append(box("worktop", -1.97, -0.325, -0.32, 0.47, 0.86, 0.90, M["top"], 0.004))
    CK.append(box("wallcab", -1.95, -0.335, 0.13, 0.465, 1.45, 2.15, M["cab2"], 0.003))
    for i, (x0, x1) in enumerate(((-1.94, -1.545), (-1.54, -1.145), (-1.14, -0.745), (-0.74, -0.345))):
        CK.append(box(f"wc_door{i}", x0, x1, 0.11, 0.13, 1.46, 2.14, M["cab"], 0.004))
    # worktop props: cutting board + bowl
    CK.append(box("board", -1.55, -1.20, -0.15, 0.10, 0.90, 0.918, M["board"], 0.006))
    lathe("bowl", [(0.0, 0.902), (0.06, 0.902), (0.10, 0.93), (0.13, 0.98), (0.125, 0.98), (0.095, 0.935), (0.055, 0.91), (0.0, 0.91)], 48, M["bowl"], (-0.80, 0.05, 0))
    # pendant lamp above the worktop
    LX, LY = -1.05, -0.02
    tube("cord", [(LX, LY, 3.2), (LX, LY, 2.06)], 0.004, M["rubber"])
    lathe("shade", [(0.02, 2.07), (0.03, 2.06), (0.06, 2.01), (0.15, 1.90), (0.155, 1.88), (0.148, 1.885), (0.055, 2.0), (0.02, 2.05)], 64, M["shade"], (LX, LY, 0))
    bulb = sphere("bulb", 0.042, (LX, LY, 1.915), M["bulb"]); bl = bpy.data.lights.new("bulbL", "POINT"); bl.energy = 0.0; bl.color = (1.0, 0.82, 0.6); bl.shadow_soft_size = 0.04
    blo = link(bpy.data.objects.new("bulbL", bl)); blo.location = (LX, LY, 1.90)
    # ------------------------------------------------ fridge cabinet: skin (outer) / foam / liner (inner) walls
    T = 0.05
    def wall3(name, x0, x1, y0, y1, z0, z1, out_ax, out_sg, in_ax=None, in_sg=None):
        objs = [box(name + "_foam", x0, x1, y0, y1, z0, z1, M["foam"])]
        lo, hi = [x0, y0, z0], [x1, y1, z1]
        a, b_ = lo[:], hi[:]
        if out_sg > 0: a[out_ax] = hi[out_ax]; b_[out_ax] = hi[out_ax] + 0.004
        else: a[out_ax] = lo[out_ax] - 0.004; b_[out_ax] = lo[out_ax]
        objs.append(box(name + "_skin", a[0], b_[0], a[1], b_[1], a[2], b_[2], M["skin"]))
        if in_ax is not None:
            a, b_ = lo[:], hi[:]
            if in_sg > 0: a[in_ax] = hi[in_ax]; b_[in_ax] = hi[in_ax] + 0.003
            else: a[in_ax] = lo[in_ax] - 0.003; b_[in_ax] = lo[in_ax]
            objs.append(box(name + "_liner", a[0], b_[0], a[1], b_[1], a[2], b_[2], M["liner"]))
        return objs
    XI0, XI1 = FX0 + T, FX1 - T
    F = []
    F += wall3("left", FX0, XI0, FY0, FY1, 0.05, FH, 0, -1, 0, +1)
    RIGHT = wall3("right", XI1, FX1, FY0, FY1, 0.05, FH, 0, +1, 0, -1)
    F += wall3("top", XI0, XI1, FY0, FY1, FH - T, FH, 2, +1, 2, -1)
    F += wall3("bottom", XI0, XI1, FY0, 0.06, 0.05, 0.10, 2, -1, 2, +1)
    F += wall3("rvert", XI0, XI1, 0.06, 0.11, 0.05, 0.28, 1, +1, 1, -1)
    F += wall3("rstep", XI0, XI1, 0.06, FY1, 0.28, 0.33, 2, -1, 2, +1)
    F += wall3("back", XI0, XI1, FY1 - T, FY1, 0.33, FH - T, 1, +1, 1, -1)
    F.append(box("kick", FX0, FX1, FY0 - 0.004, FY0 + 0.03, 0.0, 0.05, M["plinth"]))
    for x in (FX0 + 0.04, FX1 - 0.04):
        F.append(lathe("foot", [(0.0, 0.0), (0.018, 0.0), (0.018, 0.05), (0.0, 0.05)], 24, M["rubber"], (x, 0.29, 0)))
    # front frame edge trim (gasket landing)
    F.append(box("frame_fl", FX0, XI0 + 0.004, FY0 - 0.003, FY0, 0.05, FH, M["trim"]))
    RIGHT.append(box("frame_fr", XI1 - 0.004, FX1, FY0 - 0.003, FY0, 0.05, FH, M["trim"]))
    # interior: cold plate (evaporator) and its tube, shelves, crisper, food, lamp
    F.append(box("coldplate", -0.21, 0.21, 0.268, 0.277, 1.30, 1.71, M["plate"], 0.003))
    tube("evap_tube", fillet(evap_pts(), 0.05), 0.0045, M["plate"])
    for z in (0.56, 0.92, 1.27):
        F.append(box("shelf", XI0 + 0.004, XI1 - 0.004, -0.31, 0.25, z, z + 0.008, M["shelf"], 0.002))
        F.append(box("shelf_trim", XI0 + 0.004, XI1 - 0.004, -0.318, -0.305, z - 0.006, z + 0.014, M["trim"], 0.002))
    F.append(box("crisper", XI0 + 0.006, XI1 - 0.006, -0.31, 0.05, 0.105, 0.34, M["shelf"], 0.006))
    F.append(box("crisper_lid", XI0 + 0.004, XI1 - 0.004, -0.31, 0.25, 0.345, 0.353, M["shelf"], 0.002))
    F.append(box("crisper_handle", -0.10, 0.10, -0.322, -0.31, 0.30, 0.325, M["trim"], 0.003))
    # food on shelf 1 (z 0.568): milk carton, jar; shelf 2 (0.928): apples, bottle; shelf 3 (1.278): cheese + box
    F.append(box("milk", -0.18, -0.105, -0.10, -0.025, 0.568, 0.775, M["milk"], 0.004)); F.append(box("milk_top", -0.18, -0.105, -0.10, -0.025, 0.775, 0.80, M["blue"], 0.003))
    lathe("jar", [(0, 0.568), (0.042, 0.568), (0.045, 0.58), (0.045, 0.66), (0.038, 0.668), (0.0, 0.668)], 40, M["jar"], (0.06, -0.02, 0))
    lathe("jarlid", [(0, 0.666), (0.040, 0.666), (0.040, 0.69), (0.0, 0.69)], 40, M["lid"], (0.06, -0.02, 0))
    for (x, y) in ((-0.12, -0.12), (-0.04, -0.15), (-0.09, -0.04)):
        sphere("apple", 0.038, (x, y, 0.964), M["apple"])
    lathe("bottle", [(0, 0.928), (0.036, 0.928), (0.037, 1.10), (0.016, 1.16), (0.014, 1.21), (0.0, 1.21)], 40, M["bottle"], (0.13, 0.05, 0))
    F.append(box("cheese", -0.16, -0.04, -0.12, -0.03, 1.278, 1.33, M["cheese"], 0.006))
    F.append(box("tub", 0.02, 0.19, -0.08, 0.10, 1.278, 1.37, M["bowl"], 0.012))
    lamp = box("lamp", -0.06, 0.06, -0.20, -0.10, FH - T - 0.012, FH - T - 0.003, M["lamp"], 0.003)
    il = bpy.data.lights.new("in", "AREA"); il.energy = 0.0; il.size = 0.15; il.color = (0.95, 0.97, 1.0)
    ilo = link(bpy.data.objects.new("in", il)); ilo.location = (0, -0.15, FH - T - 0.02); ilo.rotation_euler = (0, 0, 0)
    # back: wire-and-tube condenser, brackets, compressor, tubes, power cord
    cp, pitch = coil_pts()
    tube("condenser", fillet(cp, pitch / 2, 6), 0.0035, M["steelw"])
    for i in range(14):
        x = -0.225 + i * 0.45 / 13; tube(f"wire{i}", [(x, YC + 0.006, ZC0 - 0.02), (x, YC + 0.006, ZC1 + 0.02)], 0.0013, M["steelw"])
    for z in (ZC0 - 0.03, ZC1 + 0.03):
        F.append(box("bracket", -0.25, 0.25, FY1 + 0.004, YC + 0.008, z - 0.008, z + 0.008, M["steelw"]))
    lathe("compressor", [(0.0, 0.06), (0.075, 0.06), (0.088, 0.08), (0.090, 0.17), (0.080, 0.215), (0.055, 0.238), (0.0, 0.245)], 48, M["comp"], (0.0, 0.215, 0))
    F.append(box("comp_base", -0.13, 0.13, 0.12, 0.31, 0.04, 0.06, M["steelw"], 0.003))
    for x, y in ((-0.10, 0.14), (0.10, 0.14), (-0.10, 0.29), (0.10, 0.29)):
        lathe("grommet", [(0, 0.0), (0.012, 0.0), (0.015, 0.02), (0.012, 0.04), (0, 0.04)], 16, M["rubber"], (x, y, 0.0))
    F.append(box("relay_box", 0.07, 0.13, 0.15, 0.22, 0.10, 0.16, M["gasket"], 0.006))
    P = loop_path(); pts = [p for p, _ in P]
    i_s = [i for i, (_, c) in enumerate(P) if c == "x"]
    tube("capillary", fillet(pts[:i_s[0] + 1], 0.03), 0.0022, M["copper"])
    tube("suction", fillet(pts[i_s[1]:i_s[1] + 6], 0.05), 0.0045, M["copper"])
    tube("discharge", fillet(pts[i_s[1] + 5:i_s[1] + 10], 0.04), 0.0035, M["copper"])
    tube("powercord", [(0.10, 0.20, 0.13), (0.16, 0.36, 0.06), (0.16, 0.45, 0.012), (0.30, 0.465, 0.012)], 0.004, M["rubber"])
    # door (hinge at the outer-left front corner) with gasket, bins, items, handle
    hinge = bpy.data.objects.new("hinge", None); link(hinge); hinge.location = (FX0, FY0 - 0.06, 0)
    D = [box("door", FX0, FX1, FY0 - 0.06, FY0 - 0.004, 0.012, FH - 0.004, M["skin"], 0.010, 3),
         box("door_liner", FX0 + 0.03, FX1 - 0.03, FY0 - 0.004, FY0 + 0.012, 0.06, FH - 0.05, M["liner"], 0.008),
         box("handle", FX1 - 0.06, FX1 - 0.04, FY0 - 0.105, FY0 - 0.085, 0.90, 1.55, M["handle"], 0.008)]
    for z in (0.95, 1.50):
        D.append(box("hpost", FX1 - 0.06, FX1 - 0.04, FY0 - 0.09, FY0 - 0.06, z - 0.015, z + 0.015, M["handle"], 0.004))
    for nm, (x0, x1, z0, z1) in {"gt": (FX0 + 0.01, FX1 - 0.01, FH - 0.04, FH - 0.016), "gb": (FX0 + 0.01, FX1 - 0.01, 0.03, 0.054),
                                 "gl": (FX0 + 0.01, FX0 + 0.034, 0.03, FH - 0.016), "gr": (FX1 - 0.034, FX1 - 0.01, 0.03, FH - 0.016)}.items():
        D.append(box("gasket_" + nm, x0, x1, FY0 - 0.004, FY0 + 0.010, z0, z1, M["gasket"], 0.006))
    for z in (0.38, 0.86, 1.36):
        D.append(box("bin", FX0 + 0.06, FX1 - 0.06, FY0 + 0.012, FY0 + 0.085, z, z + 0.012, M["shelf"], 0.003))
        D.append(box("bin_lip", FX0 + 0.06, FX1 - 0.06, FY0 + 0.080, FY0 + 0.090, z, z + 0.07, M["trim"], 0.003))
    for i, x in enumerate((-0.17, -0.08, 0.10)):
        o = lathe("dbottle", [(0, 0.392), (0.032, 0.392), (0.033, 0.58), (0.014, 0.64), (0.013, 0.68), (0, 0.68)], 32, M["bottle"] if i != 1 else M["milk"], (x, FY0 + 0.048, 0)); D.append(o)
    for i in range(5):
        o = sphere("egg", 1.0, (-0.18 + i * 0.05, FY0 + 0.048, 1.372 + 0.026), M["egg"], 2); o.scale = (0.021, 0.021, 0.028); D.append(o)
    for o in D:
        o.parent = hinge; o.matrix_parent_inverse = hinge.matrix_world.inverted()
    rg = bpy.data.objects.new("rightpanel", None); link(rg)
    for o in RIGHT: o.parent = rg
    # ------------------------------------------------ flow dots (shared mesh)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); dm = bpy.data.meshes.new("dot"); bm.to_mesh(dm); bm.free()
    for p in dm.polygons: p.use_smooth = True
    def dots(name, n, m):
        out = []
        for i in range(n):
            o = bpy.data.objects.new(f"{name}{i}", dm.copy() if False else dm); o.data = dm; link(o); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; out.append(o)
        return out
    dm.materials.append(M["cold"])
    rng = np.random.default_rng(5)
    COLD = dots("cold", 170, M["cold"]); HIN = dots("hin", 72, M["heat_in"]); HOUT = dots("hout", 108, M["heat_out"]); REF = dots("ref", 64, M["ref_c"])
    NC = 170; cR = dict(x=rng.uniform(-0.23, 0.23, NC), z=rng.uniform(0.12, 0.55, NC), ph=rng.uniform(0, 1, NC), ang=rng.uniform(-1.05, 1.05, NC), d=rng.uniform(0.35, 1.25, NC), s=rng.uniform(0.006, 0.010, NC))
    hR = dict(p0=np.c_[rng.uniform(-0.5, 0.45, 72), rng.uniform(-1.25, -0.55, 72), rng.uniform(0.95, 1.75, 72)], tx=rng.uniform(-0.19, 0.19, 72), tz=rng.uniform(1.33, 1.69, 72), ph=rng.uniform(0, 1, 72))
    oR = dict(x=rng.uniform(-0.23, 0.23, 108), z=rng.uniform(ZC0, ZC1, 108), ph=rng.uniform(0, 1, 108), w=rng.uniform(0, 6.28, 108))
    lp = fillet(pts, 0.03); tags = []
    # tag every filleted point by nearest original point index order
    seglen = [0.0]
    for a, b_ in zip(lp, lp[1:]): seglen.append(seglen[-1] + (V(b_) - V(a)).length)
    LTOT = seglen[-1]; lp_np = np.array(lp); sl_np = np.array(seglen)
    orig = np.array(pts); idx_c = []
    for p in lp:
        j = int(np.argmin(np.linalg.norm(orig - np.array(p), axis=1))); idx_c.append(P[j][1])
    i_comp = int(np.argmin(np.linalg.norm(lp_np - np.array((-0.06, 0.225, 0.20)), axis=1))); s_comp = sl_np[i_comp]
    i_coil0 = int(np.argmin(np.linalg.norm(lp_np - np.array(cp[0]), axis=1))); s_coil0 = sl_np[i_coil0]
    # ------------------------------------------------ lights + camera
    def alight(energy, size, col, loc, tgt):
        o = rk.area_light(sc, loc, energy, size, tgt); o.data.color = col; o.data.shape = "DISK"; return o
    alight(420, 2.6, (1.0, 0.975, 0.95), (2.6, -2.6, 3.0), (0, 0, 0.9))
    alight(160, 3.0, (0.94, 0.97, 1.0), (-2.4, -2.8, 1.6), (0, 0, 0.9))
    alight(260, 2.0, (1.0, 1.0, 1.0), (1.2, 2.6, 2.8), (0, 0, 0.9))
    cam = rk.camera(sc, (0, -3, 1), (0, 0, 1), 30); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.02; cam.data.clip_end = 60

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def put(o, p, s):
        if s <= 1e-4: o.hide_render = True; return
        o.hide_render = False; o.location = p; o.scale = (s, s, s)

    def update(t, f):
        a = door_angle(t); hinge.rotation_euler = (0, 0, -math.radians(a))
        on = smooth((a - 32) / 12)
        M["lamp"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0 * on; il.energy = 6.0 * on
        bon = seg(t, T_BULB, T_BULB + 0.25); M["bulb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 18.0 * bon; bl.energy = 22.0 * bon
        wall.hide_render = not wall_visible(t)
        po = panel_off(t); rg.location = (0.03 * po, 0.0, 2.3 * po)      # cutaway: the side panel lifts straight up out of the shot
        for o in RIGHT: o.hide_render = po > 0.98
        # cold air spill: sinks over the cabinet's front edge, then spreads over the floor (dense air); flow grows as the door opens
        LIFE = 3.0; emit = smooth((a - 28) / 25)
        for i, o in enumerate(COLD):
            u = ((t + 0.6) / LIFE + cR["ph"][i]) % 1.0; born = t + 0.6 - u * LIFE
            if born < -0.6 or i > int(len(COLD) * (0.35 + 0.65 * emit)): put(o, (0, 0, 0), 0); continue
            x0, z0 = cR["x"][i], cR["z"][i]
            if u < 0.30:
                k = u / 0.30; p = (x0, FY0 + 0.02 - 0.12 * k, z0 + (0.025 - z0) * k * k)
            else:
                k = (u - 0.30) / 0.70; dd = cR["d"][i] * (1 - (1 - k) ** 2); ang = cR["ang"][i]
                p = (x0 + dd * math.sin(ang), FY0 - 0.10 - dd * math.cos(ang), 0.025 + 0.02 * k)
            s = cR["s"][i] * min(1, u / 0.06) * min(1, (1 - u) / 0.25)
            put(o, p, s)
        # room heat drawn into the open cabinet towards the cold plate (gold)
        LIFE = 2.4
        for i, o in enumerate(HIN):
            u = ((t - T_IN) / LIFE + hR["ph"][i]) % 1.0; born = t - u * LIFE
            if born < T_IN: put(o, (0, 0, 0), 0); continue
            p0 = V(hR["p0"][i]); p1 = V((hR["tx"][i], 0.255, hR["tz"][i])); mid = V((p0.x * 0.4 + p1.x * 0.6, -0.30, (p0.z + p1.z) / 2 + 0.05))
            k = smooth(u) * 0.3 + u * 0.7; p = (p0 * (1 - k) + mid * k) * (1 - k) + (mid * (1 - k) + p1 * k) * k
            put(o, p, 0.0095 * min(1, u / 0.12) * min(1, (1 - u) / 0.12))
        # heat released at the back (red): rises from the condenser coil
        LIFE = 2.6
        for i, o in enumerate(HOUT):
            u = ((t - T_OUT) / LIFE + oR["ph"][i]) % 1.0; born = t - u * LIFE
            if born < T_OUT: put(o, (0, 0, 0), 0); continue
            z = oR["z"][i] + 0.55 * u * LIFE * 0.45; p = (oR["x"][i] + 0.02 * math.sin(oR["w"][i] + 4 * u), YC + 0.02 + 0.10 * u, z)
            put(o, p, 0.0095 * min(1, u / 0.10) * min(1, (1 - u) / 0.20))
        # refrigerant beads circulating in the loop (hidden inside the insulated wall)
        sp = 0.36
        for i, o in enumerate(REF):
            if t < T_LOOP: put(o, (0, 0, 0), 0); continue
            s_ = (i / len(REF) * LTOT + (t - T_LOOP) * sp) % LTOT; j = int(np.searchsorted(sl_np, s_) - 1); j = max(0, min(j, len(lp) - 2))
            k = (s_ - sl_np[j]) / max(1e-9, sl_np[j + 1] - sl_np[j]); p = V(lp[j]) * (1 - k) + V(lp[j + 1]) * k
            if 0.278 < p.y < 0.333 and p.z > 0.33: put(o, (0, 0, 0), 0); continue
            if s_ >= s_comp and s_ < s_coil0 + 0.0001: mm = M["ref_h"]
            elif s_ >= s_coil0: mm = M["ref_h"] if (s_ - s_coil0) < 0.45 * (LTOT - s_coil0) else M["ref_w"]
            else: mm = M["ref_c"]
            if j < 6 and s_ < s_comp and idx_c[j] == "w": mm = M["ref_w"]
            o.material_slots[0].material = mm; put(o, p, 0.0085)
        (loc, tgt), lens = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        sc.cycles.samples = SPP[0]; sc.frame_set(f)
    return sc, update, dict(cam=cam)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update, _ = build(res, spp)
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.image_settings.file_format = "PNG"; sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
