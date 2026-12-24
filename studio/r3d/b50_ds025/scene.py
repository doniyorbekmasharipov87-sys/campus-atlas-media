"""WASHING MACHINE BALANCE RING — Campus Atlas Europe Instagram Reel (CAE-B50-DS025). Real 3D, Blender Cycles. World unit = 1 mm.
Top-load washer: cabinet, outer tub on 4 suspension rods, perforated stainless basket with pulsator, wet towel lump, sealed balance
ring on the basket rim. The basket centre O orbits the fixed spin axis (origin) by the steady whirl Z of wmodel.state (drawn x EXAG),
the salt water surface is the rotating-frame paraboloid of wmodel.heights (true size, never exaggerated).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time, cmath
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from kit3d import *
import numpy as np
import wmodel as W
from motion import *
from mathutils.geometry import tessellate_polygon
TCD = os.environ.get("TC", "/home/claude/wm")
ZB = 586.0                         # ring channel floor (inside)
RB = 250.0                         # basket inner radius
ZT_ = 40.0                         # basket floor
CUT = (math.radians(-90 - 38), math.radians(-90 + 38))   # cutaway sector facing the camera (world, -y side)


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def plastic(name, hx, rough=0.55):
    m = rk.material(name, hexcol(hx), 0.0, rough); return m


def perforated(name):
    """stainless basket: brushed steel with a staggered grid of 5.2 mm round holes (procedural, object space, real transparency)."""
    m = brushed(name, (0.62, 0.63, 0.65), 0.45, (0.02, 0.02, 1.0)); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
    tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx.inputs[0])
    def op(o, a, bb=None, v=None):
        n = N("ShaderNodeMath"); n.operation = o
        for k, x in enumerate((a, bb)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L(x, n.inputs[k])
        return n.outputs[0]
    NA_ = 140; CH = 12.0
    ang = op("ARCTAN2", sx.outputs[1], sx.outputs[0]); u = op("MULTIPLY", ang, NA_ / (2 * math.pi)); v = op("DIVIDE", sx.outputs[2], CH)
    row = op("FLOOR", v); odd = op("MULTIPLY", op("FLOORED_MODULO", row, 2.0), 0.5); u2 = op("ADD", u, odd)
    fu = op("SUBTRACT", op("FRACT", u2), 0.5); fv = op("SUBTRACT", op("FRACT", v), 0.5)
    cw = 2 * math.pi * 251 / NA_
    dd = op("SQRT", op("ADD", op("POWER", op("MULTIPLY", fu, cw), 2.0), op("POWER", op("MULTIPLY", fv, CH), 2.0)))
    hole = op("LESS_THAN", dd, 2.6)
    band = op("MULTIPLY", op("GREATER_THAN", sx.outputs[2], 80.0), op("LESS_THAN", sx.outputs[2], 548.0))
    rad = op("SQRT", op("ADD", op("POWER", sx.outputs[0], 2.0), op("POWER", sx.outputs[1], 2.0)))
    wall = op("GREATER_THAN", rad, 248.0)
    a = op("MULTIPLY", op("MULTIPLY", hole, band), wall)
    if os.environ.get("HOLES", "dark") == "real":
        tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
        L(a, mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    else:                                                   # punched holes read as dark openings (no transparency rays) + rim bump
        dk = N("ShaderNodeBsdfDiffuse"); dk.inputs["Color"].default_value = (0.035, 0.038, 0.042, 1); mx = N("ShaderNodeMixShader")
        L(a, mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(dk.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
        rim = op("MULTIPLY", op("MULTIPLY", op("LESS_THAN", dd, 3.3), band), wall); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.6
        L(rim, bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def towel_mat():
    m = bpy.data.materials.new("towel"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    b.inputs["Base Color"].default_value = (*hexcol("#5F7FA3"), 1); b.inputs["Roughness"].default_value = 0.70; b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.5
    nz, bp = N("ShaderNodeTexNoise"), N("ShaderNodeBump"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 10
    bp.inputs["Strength"].default_value = 0.35; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def water_mat():
    m = bpy.data.materials.new("brine"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hexcol("#4FAFA5"), 1); b.inputs["Roughness"].default_value = 0.14
    b.inputs["Transmission Weight"].default_value = 0.55; b.inputs["IOR"].default_value = 1.34      # tinted for visibility (label on screen)
    return m


def ring_part(name, r0, r1, z0, z1, m, parent, a0=0.0, a1=2 * math.pi, n=192):
    prof = [(z0, r0), (z0, r1), (z1, r1), (z1, r0)]
    if abs(a1 - a0 - 2 * math.pi) < 1e-6: return lathe(name, prof, m, "z", n, parent)
    return lathe(name, prof, m, "z", max(8, int(n * (a1 - a0) / (2 * math.pi))), parent, a0, a1)


def liquid_mesh(z0, k, c, a0=0.0, a1=2 * math.pi, NA=176, K=30):
    """cross-sections of {z < z0 + k d^2} inside the ring channel, lofted round the ring (ring frame, mm)."""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    th = np.linspace(a0, a1, NA, endpoint=not full)[:, None]
    ri, ro, hc = W.RI + 0.25, W.RO - 0.25, W.HC - 0.4; wd = ro - ri
    f = lambda r: z0 + k * ((r * np.cos(th) - c.real) ** 2 + (r * np.sin(th) - c.imag) ** 2)
    def solve(target, lo, hi, fn):
        lo = np.broadcast_to(lo, target.shape).copy(); hi = np.broadcast_to(hi, target.shape).copy()
        for _ in range(36):
            m = (lo + hi) / 2; up = fn(m) > target; hi = np.where(up, m, hi); lo = np.where(up, lo, m)
        return (lo + hi) / 2
    one = np.ones((NA, 1))
    fi, fo = f(ri * one), f(ro * one)
    rA = np.where(fi >= 0, ri, solve(np.zeros((NA, 1)), ri, ro, f)); rB = np.where(fo <= hc, ro, solve(hc * one, ri, ro, f))
    S = lambda r: (r - ri) / wd + np.clip(f(r), 0, hc) / hc
    sA, sB = S(rA), S(rB); kk = np.linspace(0, 1, K)[None, :]
    st = sA + (sB - sA) * kk
    rr = solve(st, np.broadcast_to(rA, st.shape), np.broadcast_to(rB, st.shape), S)
    zz = np.clip(f(rr), 0, hc)
    dry = (fo <= 0)[:, 0]
    C1r = np.where(fo > hc, ro, rr[:, -1:]); C1z = np.where(fo > hc, hc, zz[:, -1:])
    C3r = np.where(fi >= 0, ri, rr[:, :1]); C3z = np.where(fi >= 0, 0.0, zz[:, :1])
    R = np.hstack([rr, C1r, ro * one, C3r]); Zs = np.hstack([zz, C1z, 0 * one, C3z]) + 0.25
    R[dry] = ro; Zs[dry] = 0.25
    P = R.shape[1]; vs = []
    for j in range(NA):
        cj, sj = math.cos(th[j, 0]), math.sin(th[j, 0])
        for i in range(P): vs.append((R[j, i] * cj, R[j, i] * sj, ZB + Zs[j, i]))
    nj = NA if full else NA - 1
    fs = [(j * P + i, j * P + (i + 1) % P, ((j + 1) % NA) * P + (i + 1) % P, ((j + 1) % NA) * P + i) for j in range(nj) for i in range(P)]
    if not full:
        for j in (0, NA - 1):
            pts, ids = [], []
            for i in range(P):
                p = (R[j, i], Zs[j, i])
                if not pts or (abs(p[0] - pts[-1][0]) + abs(p[1] - pts[-1][1]) > 1e-3): pts.append(p); ids.append(j * P + i)
            if len(pts) > 3 and abs(pts[0][0] - pts[-1][0]) + abs(pts[0][1] - pts[-1][1]) < 1e-3: pts.pop(); ids.pop()
            if len(pts) >= 3:
                for t3 in tessellate_polygon([[V((a, b, 0)) for a, b in pts]]): fs.append(tuple(ids[q] for q in (t3 if j else t3[::-1])))
    return vs, fs


def helix(name, r, wire, turns, mat, parent=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = wire; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); n = int(turns * 24); sp.points.add(n)
    o = link(bpy.data.objects.new(name, cu), parent); o.data.materials.append(mat); o["n"] = n; o["r"] = r; o["turns"] = turns; return o


def set_helix(o, p0, p1):
    """helix along the segment p0 -> p1"""
    sp = o.data.splines[0]; n = o["n"]; r = o["r"]; T = o["turns"]; ax = (p1 - p0); L_ = ax.length; a = ax / L_
    e1 = a.cross(V((1, 0, 0))).normalized() if abs(a.x) < 0.9 else a.cross(V((0, 1, 0))).normalized(); e2 = a.cross(e1)
    for i in range(n + 1):
        u = i / n; q = 2 * math.pi * T * u; p = p0 + ax * u + e1 * (r * math.cos(q)) + e2 * (r * math.sin(q)); sp.points[i].co = (p.x, p.y, p.z, 1)


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E3E7E8"), 1); bg.inputs[1].default_value = 0.30
    WHITE = plastic("cabinet", "#E6E8E7", 0.50); GREY = plastic("tub", "#8C979D", 0.60); RINGM = plastic("ring", "#C7CDD1", 0.55)
    DARK = plastic("dark", "#3E464C", 0.60); PULS = plastic("pulsator", "#B9C1C6", 0.55); FLOORM = plastic("floor", "#B9BEBF", 0.68)
    ST = brushed("steel", (0.58, 0.59, 0.61), 0.45, (0.02, 0.02, 0.5)); SPR = rk.material("spring", (0.55, 0.56, 0.58), 1.0, 0.45)
    BASK = perforated("basket"); TOW = towel_mat(); WAT = water_mat()
    ART = plastic("arTowel", "#A35C73", 0.5); ARW = plastic("arWater", "#2E8C84", 0.5); AXM = plastic("axis", "#2D3A4A", 0.5); HUBM = plastic("hub", "#F2F3F1", 0.5)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -150)); fl = bpy.context.active_object; fl.scale = (8000, 8000, 1); fl.data.materials.append(FLOORM)
    # ------------------------------------------------------------- cabinet (fixed)
    CAB, FRONT, DECK = empty("cab"), empty("front"), empty("deck")
    S2, ZC0, ZC1, TW = 340.0, -138.0, 780.0, 12.0
    box((2 * S2, TW, ZC1 - ZC0), (0, S2 - TW / 2, (ZC0 + ZC1) / 2), WHITE, bev=4, parent=CAB)
    for s in (-1, 1): box((TW, 2 * S2, ZC1 - ZC0), (s * (S2 - TW / 2), 0, (ZC0 + ZC1) / 2), WHITE, bev=4, parent=CAB)
    box((2 * S2, TW, ZC1 - ZC0), (0, -S2 + TW / 2, (ZC0 + ZC1) / 2), WHITE, bev=4, parent=FRONT)
    box((2 * S2 - 40, 2.0, 40), (0, -S2 - 0.5, ZC0 + 40), DARK, bev=1, parent=FRONT)                # kick panel line
    dk = slab("deck", [(S2, -S2), (S2, S2), (-S2, S2), (-S2, -S2)][::-1], [circ(276, 160)], 0, 16, WHITE, parent=DECK)
    dk.rotation_euler = (PI / 2, 0, 0); dk.location = (0, 0, ZC1)
    for s in (-1, 1):
        for q in (-1, 1): cyl(18, 14, (s * (S2 - 40), q * (S2 - 40), -143), DARK, 32, rot=(0, 0, 0), parent=CAB)
    box((2 * S2, 90, 150), (0, S2 - 45, ZC1 + 16 + 75), WHITE, bev=10, parent=CAB)                    # console
    box((2 * S2 - 60, 3.0, 96), (0, S2 - 91.2, ZC1 + 100), DARK, bev=2, parent=CAB)                  # console glass strip (matte dark)
    cyl(34, 22, (190, S2 - 100, ZC1 + 100), plastic("dial", "#D5D9DB", 0.5), 64, rot=(PI / 2, 0, 0), bev=2, parent=CAB)
    for x in (-210, -150, -90): box((36, 10, 18), (x, S2 - 96, ZC1 + 100), plastic(f"btn{x}", "#C9CED1", 0.5), bev=3, parent=CAB)
    lid = box((2 * S2 - 30, 560, 20), (0, 0, 0), WHITE, bev=8, parent=CAB)
    lid.location = (0, S2 - 92, ZC1 + 16 + 150 + 280); lid.rotation_euler = (math.radians(98), 0, 0)
    # ------------------------------------------------------------- tub assembly (translates with the whirl)
    TUB = empty("tub"); TUBF, TUBC = empty("tubfull", TUB), empty("tubcut", TUB)
    tprof = [(-10, 279), (690, 279), (690, 285), (-16, 285), (-16, 60), (-10, 60)]
    lathe("tubF", tprof[::-1], GREY, "z", 160, TUBF)
    lathe("tubC", tprof[::-1], GREY, "z", 130, TUBC, CUT[1], CUT[0] + 2 * math.pi)
    ring_part("tublip", 270, 285, 690, 704, GREY, TUBF); ring_part("tublipC", 270, 285, 690, 704, GREY, TUBC, CUT[1], CUT[0] + 2 * math.pi)
    cyl(95, 100, (0, 0, -66), DARK, 64, rot=(0, 0, 0), bev=4, parent=TUB)                         # drive motor housing
    cyl(22, 30, (0, 0, -126), ST, 32, rot=(0, 0, 0), parent=TUB)
    BR = []
    for k in range(4):
        a = math.radians(45 + 90 * k); p = V((312 * math.cos(a), 312 * math.sin(a), -24))
        b = box((44, 44, 16), p, ST, rot=(0, 0, a), bev=3, parent=TUB); BR.append(p)
    # suspension rods: cabinet corner pivot -> tub bracket, spring + damper cup under the bracket
    PIV = [V(((S2 - 34) * math.cos(math.radians(45 + 90 * k)) * math.sqrt(2), (S2 - 34) * math.sin(math.radians(45 + 90 * k)) * math.sqrt(2), ZC1 - 10)) for k in range(4)]
    RODS = []
    for k in range(4):
        rod = cyl(4.0, 1.0, (0, 0, 0), ST, 16, rot=(0, 0, 0)); rod.rotation_mode = "QUATERNION"
        cup = cyl(15, 44, (0, 0, 0), DARK, 32, rot=(0, 0, 0)); cup.rotation_mode = "QUATERNION"
        sp = helix(f"spr{k}", 11, 1.6, 7, SPR); RODS.append((rod, cup, sp))
        box((30, 30, 14), PIV[k], DARK, bev=3, parent=CAB)
    # ------------------------------------------------------------- basket assembly (rotates phi about O, translates with the whirl)
    BSK = empty("basket")
    lathe("basket", [(ZT_, 0), (ZT_, 252), (580, 252), (580, RB), (ZT_ + 4, RB), (ZT_ + 4, 0)][::-1], BASK, "z", 192, BSK)
    ring_part("bskrim", 244, 254, 574, 583, ST, BSK)
    PU = empty("puls", BSK)
    lathe("pulsdisc", [(ZT_ + 4, 0), (ZT_ + 4, 205), (ZT_ + 14, 200), (ZT_ + 22, 40), (ZT_ + 34, 0)][::-1], PULS, "z", 128, PU)
    for k in range(6):
        a = 2 * math.pi * k / 6; box((150, 10, 22), (110 * math.cos(a), 110 * math.sin(a), ZT_ + 22), PULS, rot=(0, 0, a), bev=4, parent=PU)
    cyl(30, 14, (0, 0, ZT_ + 38), HUBM, 64, rot=(0, 0, 0), bev=3, parent=PU)                       # hub = basket centre O (marker)
    RINGF, RINGL, RINGC = empty("ringfull", BSK), empty("ringlid", BSK), empty("ringcut", BSK)
    for (nm, r0, r1, z0, z1) in (("rfloor", W.RI - 3, W.RO + 3, ZB - 3, ZB), ("rin", W.RI - 3, W.RI, ZB, ZB + W.HC), ("rout", W.RO, W.RO + 3, ZB, ZB + W.HC)):
        ring_part(nm, r0, r1, z0, z1, RINGM, RINGF)
        ring_part(nm + "C", r0, r1, z0, z1, RINGM, RINGC, CUT[1] - PHI0[2], CUT[0] + 2 * math.pi - PHI0[2])
    ring_part("rlid", W.RI - 3, W.RO + 3, ZB + W.HC, ZB + W.HC + 3, RINGM, RINGL)
    RINGLC = empty("ringlidcut", BSK); ring_part("rlidC", W.RI - 3, W.RO + 3, ZB + W.HC, ZB + W.HC + 3, RINGM, RINGLC, CUT[1] - PHI0[2], CUT[0] + 2 * math.pi - PHI0[2])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(206, 0, 132)); tw = bpy.context.active_object
    tw.scale = (40, 80, 68); tw.parent = BSK; tw.data.materials.append(TOW); bpy.ops.object.shade_smooth()
    tw.modifiers.new("sub", "SUBSURF").levels = 1
    for nm, ns, stv in (("tw", 0.42, 0.20), ("tw2", 0.12, 0.05)):
        tx = bpy.data.textures.new(nm, "CLOUDS"); tx.noise_scale = ns; tx.noise_depth = 3; dm = tw.modifiers.new(nm, "DISPLACE"); dm.texture = tx; dm.strength = stv; dm.mid_level = 0.55
    LIQ = link(bpy.data.objects.new("liq", bpy.data.meshes.new("liq")), BSK); LIQ.data.materials.append(WAT)
    es = LIQ.modifiers.new("es", "EDGE_SPLIT"); es.split_angle = math.radians(40)
    # arrows (model forces, in the basket frame) + fixed spin axis marker
    ART_ = (bar(ART, 7), cone(ART, 17, 40)); ARW_ = (bar(ARW, 7), cone(ARW, 17, 40))
    for o in ART_ + ARW_: o.parent = BSK
    AX = cyl(5, 200, (0, 0, 760), AXM, 24, rot=(0, 0, 0))
    # ------------------------------------------------------------- lights + camera
    KEY = rk.area_light(sc, (-1400, -1600, 2400), 9.6e7, 1800, (0, 0, 300)); KEY.data.color = (1.0, 0.985, 0.96)
    FIL = rk.area_light(sc, (1700, -900, 1100), 2.7e7, 2000, (0, 0, 300)); FIL.data.color = (0.94, 0.97, 1.0)
    RIM = rk.area_light(sc, (300, 1900, 1900), 3.9e7, 1600, (0, 0, 300))
    TOP = rk.area_light(sc, (0, -150, 2600), 4.5e7, 1200, (0, 0, 0))
    for L_ in (KEY, FIL, RIM, TOP): L_.visible_camera = False
    cam = rk.camera(sc, (0, -2000, 1500), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.clip_start = 5; cam.data.clip_end = 40000
    cam.data.dof.use_dof = True; cam.rotation_mode = "QUATERNION"

    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    B = shot_bounds
    def camera(t, ph, O):
        """location, target, focus point, f-number, lens, up"""
        up = V((0, 0, 1))
        if t < B[1]:
            k = seg(t, -0.3, B[1] + 0.3); c = V((0, 40, lerp(330, 300, k))); return polar(lerp(-24, -16, k), lerp(62, 64, k), lerp(1650, 1480, k), c), c, c + V((0, 0, -100)), 16, 40, up
        if t < B[2]:
            k = seg(t, B[1], B[2]); c = V((0, 0, 300)); return c + V((0, lerp(-120, -80, k), lerp(1250, 1150, k))), c, c, 16, 40, V((0, 1, 0))
        if t < B[3]:
            k = seg(t, B[2], B[3]); c = V((0, 0, 300)); return polar(lerp(0, 18, k), lerp(80, 74, k), lerp(1150, 1120, k), c), c, c, 16, 40, up
        if t < B[4]:
            k = seg(t, B[3], B[4]); c = V((O.x * 0.5, O.y * 0.5, 170)); return polar(lerp(-30, -18, k), lerp(72, 66, k), lerp(1050, 900, k), c), c, c + V((0, 0, 60)), 16, 40, up
        if t < B[5]:
            k = seg(t, B[4], B[5]); c = V((245 * math.cos(CUT[1]), 245 * math.sin(CUT[1]), ZB + 20)); return polar(lerp(-48, -58, k), lerp(26, 20, k), lerp(420, 360, k), c), c, c, 11, 50, up
        if t < B[6]:
            k = seg(t, B[5], B[6]); c = V((0, 0, ZB)); return c + V((0, lerp(-100, -60, k), lerp(1300, 1200, k))), c, c, 16, 40, V((0, 1, 0))
        if t < B[7]:                                           # camera turns with the drum: macro over the side opposite the towel, then across
            k = seg(t, B[6], B[7]); a = ph + math.pi
            q = seg(t, B[6] + 1.5, B[7] - 0.1); rr = lerp(245, 40, q); c = V((O.x + rr * math.cos(a), O.y + rr * math.sin(a), ZB + 20))
            back = V((math.cos(a), math.sin(a), 0)); loc = c - back * lerp(60, 120, q) + V((0, 0, lerp(330, 1250, q)))
            return loc, c, c, lerp(9, 16, k), 50, -back
        if t < B[8]:
            k = seg(t, B[7], B[8]); c = V((0, 0, lerp(300, 330, k))); return polar(lerp(-34, -22, k), lerp(14, 20, k), lerp(1850, 1700, k), c), c, c, 18, 40, up
        k = seg(t, B[8], DUR); c = V((0, 40, 320)); return polar(lerp(-20, -14, k), lerp(60, 62, k), lerp(1600, 1500, k), c), c, c + V((0, 0, -100)), 16, 40, up

    cache = {}
    def update(t):
        n = rpm(t); liq = liquid(t); ph = phi(t)
        key = (round(n, 3), liq)
        if key not in cache: cache.clear(); cache[key] = W.state(n, liq)
        Z, h, mf, (z0, k) = cache[key]
        Zw = Z * cmath.exp(1j * ph) * EXAG; O = V((Zw.real, Zw.imag, 0))
        BSK.location = O; BSK.rotation_euler = (0, 0, ph); TUB.location = O
        b = shot_bounds
        cut_ring = b[4] <= t < b[5]; open_ring = b[5] <= t < b[7]; cut_tub = (b[4] <= t < b[5]) or (b[7] <= t < b[8])
        hide_cab = b[1] <= t < b[7]; hide_front = b[7] <= t < b[8]
        def vis(par, on):
            for o in par.children_recursive:
                if o.hide_render != (not on): o.hide_render = not on
        vis(RINGF, not cut_ring); vis(RINGC, cut_ring); vis(RINGL, not (open_ring or cut_ring)); vis(RINGLC, cut_ring)
        vis(TUBF, not cut_tub); vis(TUBC, cut_tub)
        vis(CAB, not hide_cab); vis(FRONT, not (hide_cab or hide_front)); vis(DECK, not hide_cab)
        for (rod, cup, sp) in RODS:
            for o in (rod, cup, sp):
                if o.hide_render != hide_cab: o.hide_render = hide_cab
        # liquid (true size), in the ring frame; spin axis C relative to O is -Z (true mm)
        if LIQ.hide_render != (not liq): LIQ.hide_render = not liq
        if liq:
            if cut_ring: a0, a1 = CUT[1] - ph, CUT[0] + 2 * math.pi - ph
            else: a0, a1 = 0.0, 2 * math.pi
            vs, fs = liquid_mesh(z0, k, -Z, a0, a1)
            me = bpy.data.meshes.new("liq"); me.from_pydata(vs, [], fs); me.validate(); me.materials.append(WAT)
            for p in me.polygons: p.use_smooth = True
            old = LIQ.data; LIQ.data = me
            if old.users == 0: bpy.data.meshes.remove(old)
        # suspension rods (pivot fixed, bracket moves with the tub)
        for kk, (rod, cup, sp) in enumerate(RODS):
            p0 = PIV[kk]; p1 = BR[kk] + O; d = (p1 - p0); u = d.normalized(); q = d.to_track_quat("Z", "Y")
            end = p1 + u * 110
            rod.location = (p0 + end) / 2; rod.rotation_quaternion = q; rod.scale = (1, 1, (end - p0).length)
            cup.location = p1 + u * 90; cup.rotation_quaternion = q
            set_helix(sp, p1 + u * 10, p1 + u * 66)
        # arrows: towel pull (run 1, 12-16.5 s) radial from O toward the towel; run 2 macro: towel pull + water pull
        a1_ = arrows(t); a2_ = arrows2(t); zA = ZB + 70
        if a1_ > 0.02:
            Lf = 190 * a1_ * min(1.0, (n / 600.0) ** 2); put(*ART_, V((30, 0, 262)), V((30 + Lf, 0, 262)), hd=40)
        elif a2_ > 0.02:
            mfw = complex(mf); Lt = 215 * a2_; Lw = 215 * a2_ * abs(mfw) / (W.M_U * W.R_U)
            put(*ART_, V((30, 0, zA)), V((30 + Lt, 0, zA)), hd=40)
            u = mfw / abs(mfw); put(*ARW_, V((30 * u.real, 30 * u.imag, zA)), V(((30 + Lw) * u.real, (30 + Lw) * u.imag, zA)), hd=40)
        else:
            for o in ART_: o.hide_render = True
        if not (a2_ > 0.02):
            for o in ARW_: o.hide_render = True
        if AX.hide_render != (not (b[5] <= t < b[7])): AX.hide_render = not (b[5] <= t < b[7])
        loc, tgt, foc, Nf, lens, upv = camera(t, ph, O); cam.location = loc; cam.data.lens = lens
        d = tgt - loc; zc = -d.normalized(); xc = upv.cross(zc)
        if xc.length < 1e-6: xc = V((1, 0, 0)).cross(zc)
        xc.normalize(); yc = zc.cross(xc); cam.rotation_quaternion = Matrix((xc, yc, zc)).transposed().to_quaternion()
        cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = Nf
        return dict(O=O, Z=Z, ph=ph, mf=mf, n=n)
    return sc, update


if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); r_ = update(float(tt)); print("liq", len(bpy.data.objects["liq"].data.vertices), len(bpy.data.objects["liq"].data.polygons), bpy.data.objects["liq"].hide_render, [round(v,1) for v in bpy.data.objects["liq"].dimensions]); print("cam", tt, tuple(round(x) for x in sc.camera.location), tuple(round(x) for x in r_["O"]), round(math.degrees(r_["ph"]) % 360)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS); tu = time.time() - t0; sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True) if not os.environ.get("TU") else print(fr, round(time.time() - t0, 2), "upd", round(tu, 2), flush=True)
