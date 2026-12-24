"""BICYCLE FREEHUB — Campus Atlas Europe Instagram Reel (CAE-B50-DS018). Real 3D, Blender Cycles 5.3.1. World unit = 1 mm.
Every moving part is set per frame from motion.py (simulated ratchet) and geom.py (pawl angle from the no-overlap rule).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np, bpy, bmesh
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
import realkit as rk
from kit3d import link, empty, cyl, box, lathe, mesh, smooth, seg, lerp, PI
import geom as G
from motion import *
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union

P_CH = 12.7; NC, NR = 16, 32; R1 = P_CH * NC / (2 * PI); R2 = P_CH * NR / (2 * PI); Z2 = -70.0; MLINK = 92
COGS = [11, 12, 14, 16, 18, 21, 24, 28]; YC = lambda i: -57.0 + 4.35 * i; YCH = YC(COGS.index(16))
Y_RF, Y_RB = -22.0, -18.0                                     # ring / pawl section (front face at -22 = cutaway plane)
OFF_C = -12.0 - 279.86                                         # freehub phase: top pawl sits near 102 deg on screen in the macro shots
CS_OUT, FH_OUT = -420.0, -46.0
XC = 8.7                                                        # cut from the exploded view to the cutaway section


def _chainL(X):
    d = math.hypot(X, Z2); b = math.asin((R2 - R1) / d); return 2 * math.sqrt(d * d - (R2 - R1) ** 2) + R2 * (PI + 2 * b) + R1 * (PI - 2 * b)


_lo, _hi = 300.0, 700.0
for _ in range(80):
    _m = (_lo + _hi) / 2; _lo, _hi = (_m, _hi) if _chainL(_m) < MLINK * P_CH else (_lo, _m)
X2 = _lo; LCH = MLINK * P_CH                                    # chainring centre (x, Z2): chain loop = exactly 92 links


class Path:
    """Chain pitch line: top span cog->chainring, chainring arc (CW), bottom span back, cog arc (CW)."""
    def __init__(s):
        O1, O2 = np.array([0.0, 0.0]), np.array([X2, Z2]); dv = O2 - O1; d = np.linalg.norm(dv); e = dv / d; n = np.array([-e[1], e[0]]); b = math.asin((R2 - R1) / d)
        mt, mb = -math.sin(b) * e + math.cos(b) * n, -math.sin(b) * e - math.cos(b) * n
        s.P1t, s.P2t, s.P2b, s.P1b = O1 + R1 * mt, O2 + R2 * mt, O2 + R2 * mb, O1 + R1 * mb; s.O1, s.O2 = O1, O2
        s.ls = np.linalg.norm(s.P2t - s.P1t); s.a2 = math.atan2(*mt[::-1]); s.a1 = math.atan2(*mb[::-1]); s.arc2 = R2 * (PI + 2 * b); s.arc1 = R1 * (PI - 2 * b)
        s.k = [0, s.ls, s.ls + s.arc2, 2 * s.ls + s.arc2, 2 * s.ls + s.arc2 + s.arc1]
    def at(s, q):
        q %= s.k[4]
        if q < s.k[1]: return s.P1t + (s.P2t - s.P1t) * q / s.ls
        if q < s.k[2]: a = s.a2 - (q - s.k[1]) / R2; return s.O2 + R2 * np.array([math.cos(a), math.sin(a)])
        if q < s.k[3]: return s.P2b + (s.P1b - s.P2b) * (q - s.k[2]) / s.ls
        a = s.a1 - (q - s.k[3]) / R1; return s.O1 + R1 * np.array([math.cos(a), math.sin(a)])


PATH = Path()
SEAT1 = math.degrees(PATH.a1 + PATH.k[3] / R1) % (360 / NC)   # roller seat angles at rotation 0 (s0 = 0)
SEAT2 = math.degrees(PATH.a2 + PATH.k[1] / R2) % (360 / NR)


def sprocket_poly(n, phase, bore, holes=0):
    rp = P_CH / (2 * math.sin(PI / n)); seats = [Point(rp * math.cos(math.radians(phase + 360 * k / n)), rp * math.sin(math.radians(phase + 360 * k / n))).buffer(4.05, 20) for k in range(n)]
    p = Point(0, 0).buffer(rp + 3.1, 4 * n).difference(unary_union(seats)).difference(Point(0, 0).buffer(bore, 64))
    for k in range(holes): a = math.radians(360 * k / holes + 7); rr = (bore + rp - 6) / 2; p = p.difference(Point(rr * math.cos(a), rr * math.sin(a)).buffer((rp - 6 - bore) / 2 - 2.5, 24))
    return p


def extrude(name, poly, y0, y1, m, parent=None, split=30):
    """Shapely polygon in the section plane (x, z) -> solid from y0 to y1."""
    polys = list(poly.geoms) if poly.geom_type == "MultiPolygon" else [poly]; me = bpy.data.meshes.new(name); bm = bmesh.new()
    for pg in polys:
        loops = [list(pg.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in pg.interiors]; fr, bk = [], []
        for lp in loops:
            a = [bm.verts.new((x, y0, z)) for x, z in lp]; b = [bm.verts.new((x, y1, z)) for x, z in lp]; n = len(lp)
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            fr += a; bk += b
        for t in tessellate_polygon([[V((x, z, 0)) for x, z in lp] for lp in loops]):
            try: bm.faces.new([fr[i] for i in t]); bm.faces.new([bk[i] for i in reversed(t)])
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me), parent); es = o.modifiers.new("es", "EDGE_SPLIT"); es.split_angle = math.radians(split)
    for f in me.polygons: f.use_smooth = True
    return o


def mat(name, col, metal, rough, coat=0.0):
    m = rk.material(name, col, metal, rough); b = m.node_tree.nodes["Principled BSDF"]
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.35
    return m


def tube(name, pts, r, m, parent=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    cu.materials.append(m); return link(bpy.data.objects.new(name, cu), parent)


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"; sc.cycles.max_bounces = 5; sc.cycles.glossy_bounces = 3
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in [x for x in ("AgX - Base Contrast",)] else "None"
    try: sc.view_settings.look = "AgX - Base Contrast"
    except Exception: sc.view_settings.look = "None"
    # world: beige studio backdrop for camera rays, soft beige ambient for lighting
    sc.render.film_transparent = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.compression = 30
    w = sc.world; nt = w.node_tree; bg = nt.nodes["Background"]; bg.inputs[0].default_value = (0.80, 0.76, 0.68, 1); bg.inputs[1].default_value = 0.30
    cam_bg = nt.nodes.new("ShaderNodeBackground"); BGV = cam_bg.inputs[1]; cam_bg.inputs[0].default_value = (1.0, 0.86, 0.64, 1); BGV.default_value = 1.75
    lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(cam_bg.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["World Output"].inputs[0])
    STEEL = mat("steel", (0.56, 0.58, 0.60), 1, 0.46); RINGM = mat("ringsteel", (0.66, 0.67, 0.69), 1, 0.45); FHM = mat("freehub", (0.40, 0.42, 0.45), 1, 0.52)
    PAWL = mat("pawl", (0.085, 0.20, 0.145), 0.35, 0.48); SHELL = mat("shell", (0.055, 0.16, 0.285), 0.35, 0.52); SPR = mat("spring", (0.72, 0.73, 0.75), 1, 0.45)
    RIM = mat("rim", (0.60, 0.61, 0.63), 1, 0.50); TYRE = mat("tyre", (0.040, 0.040, 0.043), 0, 0.70); SPK = mat("spoke", (0.62, 0.63, 0.65), 1, 0.45)
    FRAME = mat("frame", (0.10, 0.125, 0.15), 0.0, 0.55, 0.2); CRANK = mat("crank", (0.30, 0.32, 0.34), 1, 0.50); PED = mat("pedal", (0.06, 0.06, 0.065), 0, 0.62)
    CHM = mat("chain", (0.47, 0.48, 0.50), 1, 0.50); COG = [mat(f"cog{i}", (0.58 - 0.015 * i, 0.60 - 0.015 * i, 0.62 - 0.012 * i), 1, 0.46 + 0.01 * i) for i in range(8)]
    AXM = mat("axle", (0.30, 0.31, 0.33), 1, 0.5)
    # ------------------------------------------------------------ wheel (rim, tyre, 32 spokes, hub shell, ratchet ring): turns with phi_h
    WH = empty("WH")
    lathe("rim", [(-10, 290), (-10, 311), (-8.5, 313.5), (8.5, 313.5), (10, 311), (10, 290), (6, 286), (-6, 286)], RIM, "y", 192, WH)
    bpy.ops.mesh.primitive_torus_add(major_radius=325.0, minor_radius=14.0, major_segments=192, minor_segments=24, rotation=(PI / 2, 0, 0)); ty = bpy.context.active_object; ty.data.materials.append(TYRE); bpy.ops.object.shade_smooth(); ty.parent = WH
    lathe("shell", [(-22, 19.05), (-22, 23), (-19, 23), (-19, 29), (-15, 29), (-15, 21), (29, 21), (29, 29), (33, 29), (33, 21), (38, 19), (38, 13.8), (-17.95, 13.8), (-17.95, 19.05)], SHELL, "y", 128, WH)
    RING = extrude("ring", G.RING0, Y_RF, Y_RB, RINGM, WH, split=20)
    for side, yf in ((0, -17.0), (1, 31.0)):
        for j in range(16):
            ha = j * 22.5 + side * 11.25; ra = ha + (67.5 if j % 2 == 0 else -67.5); yo = yf + (0.8 if j % 2 else -0.8)
            hp = V((24 * math.cos(math.radians(ha)), yo, 24 * math.sin(math.radians(ha)))); rp_ = V((288 * math.cos(math.radians(ra)), 2.0 if side else -2.0, 288 * math.sin(math.radians(ra))))
            tube("spoke", [tuple(hp), tuple(rp_)], 1.0, SPK, WH)
    # ------------------------------------------------------------ freehub body (core with pawl pockets, spline sleeve), 3 pawls, 3 coil springs
    FHO = empty("FHO"); FH = empty("FH", FHO)
    extrude("fhcore", G.body_poly(), Y_RF + 0.1, Y_RB - 0.1, FHM, FH, split=25); cyl(13.0, 17.0, (0, -9.0, 0), FHM, 64, parent=FH)
    SPL = [cyl(17.2, 37.0, (0, -41.2, 0), FHM, 96, parent=FH), cyl(13.5, 1.2, (0, -22.7, 0), FHM, 64, parent=FH)]
    P0 = G.PAWL0; pv = G.pol(G.RP, 0.0); pawl_loc = Polygon([(x - pv[0], z - pv[1]) for x, z in P0.exterior.coords])
    PAWLS = []
    for at in G.PAWL_AT:
        o = extrude("pawl", pawl_loc, Y_RF + 0.25, Y_RB - 0.25, PAWL, FH, split=25); o.rotation_mode = "XYZ"; q = G.pol(G.RP, at); o.location = (q[0], 0, q[1]); PAWLS.append((o, at))
        cyl(0.45, 3.6, (q[0], (Y_RF + Y_RB) / 2, q[1]), SPR, 16, parent=FH)               # pivot pin
    SPRINGS = []
    for at in G.PAWL_AT:
        cu = bpy.data.curves.new("spr", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.11; cu.bevel_resolution = 3
        sp = cu.splines.new("POLY"); sp.points.add(7 * 16); cu.materials.append(SPR); so = link(bpy.data.objects.new("spr", cu), FH); SPRINGS.append((sp, at))
    def set_spring(sp, at, alpha):
        A = np.array(G.spring_ends(alpha, at)); B = np.array(G.spring_base(at)); ax = A - B; L = np.linalg.norm(ax); ax /= L; nrm = np.array([-ax[1], ax[0]]); yc = (Y_RF + Y_RB) / 2; n = len(sp.points)
        for i, p in enumerate(sp.points):
            u = i / (n - 1); ph = 2 * PI * 7 * u; r = 0.46; xz = B + ax * (0.12 + u * (L - 0.24)) + nrm * r * math.cos(ph); p.co = (xz[0], yc + r * math.sin(ph), xz[1], 1)
    # ------------------------------------------------------------ axle (fixed)
    AXS = cyl(5.0, 97.2, (0, 26.6, 0), AXM, 32); AXF = cyl(5.0, 128.0, (0, -86.0, 0), AXM, 32)
    # ------------------------------------------------------------ drive-side group: cassette (on the freehub splines), chain, chainring + cranks, frame
    DSO = empty("DSO"); CSO = empty("CSO", FH)
    for i, n in enumerate(COGS): extrude(f"cog{n}", sprocket_poly(n, SEAT1 if n == 16 else 0.0, 17.5, 5 if n >= 21 else 0), YC(i) - 0.9, YC(i) + 0.9, COG[i], CSO, split=35) if False else extrude(f"cog{n}", sprocket_poly(n, SEAT1 if n == 16 else 0.0, 17.5, 0), YC(i) - 0.75, YC(i) + 0.75, COG[i], CSO, split=35)
    CR = empty("CR", DSO); CR.location = (X2, 0, Z2)
    extrude("ring32", sprocket_poly(NR, SEAT2, 44.0), YCH - 0.75, YCH + 0.75, COG[2], CR, split=35)
    for k in range(4): a = math.radians(90 * k + 45); box((8, 4, 36), (30 * math.cos(a), YCH - 3, 30 * math.sin(a)), CRANK, (0, -a + PI / 2, 0), 1.5, CR)
    cyl(16, 6, (0, YCH - 4, 0), CRANK, 48, bev=1, parent=CR)
    PEDS = []
    for side in (-1, 1):
        y = -56.0 if side < 0 else 56.0; arm = empty("arm", CR); arm.rotation_mode = "XYZ"; arm.rotation_euler.y = 0 if side < 0 else PI
        box((172.5 + 24, 10, 22), (86.0, y, 0), CRANK, (0, 0, 0), 4, arm); pe = empty("ped", arm); pe.location = (172.5, 0, 0)
        cyl(4.5, 40, (0, y + side * 22, 0), AXM, 24, parent=pe); box((98, 84, 16), (0, y + side * 84, 0), PED, (0, 0, 0), 3, pe); box((92, 78, 17), (0, y + side * 84, 0), CRANK, (0, 0, 0), 2, pe)
        PEDS.append((arm, pe, side))
    cyl(20, 72, (X2, 0, Z2), FRAME, 64, bev=2, parent=DSO); cyl(8, 120, (X2, 0, Z2), AXM, 32, parent=DSO)
    tube("stay", [(22, -71, 6), (110, -70, -14), (X2 - 26, -24, Z2 + 8)], 9.0, FRAME, DSO); tube("stay2", [(22, 71, 6), (110, 70, -14), (X2 - 26, 24, Z2 + 8)], 9.0, FRAME, DSO)
    for s in (-1, 1): box((44, 5, 30), (14, s * 71, 2), FRAME, (0, 0.25, 0), 1.5, DSO)
    st_dir = V((-math.cos(math.radians(73)), 0, math.sin(math.radians(73)))); ST = V((X2, 0, Z2)) + st_dir * 450
    tube("seattube", [(X2, 0, Z2), tuple(V((X2, 0, Z2)) + st_dir * 1100)], 15.0, FRAME, DSO); tube("downtube", [(X2, 0, Z2), (X2 + 700, 0, Z2 + 450)], 17.0, FRAME, DSO)
    tube("seatstay", [(22, -70, 10), (ST.x, -24, ST.z)], 7.5, FRAME, DSO); tube("seatstay2", [(22, 70, 10), (ST.x, 24, ST.z)], 7.5, FRAME, DSO)
    CH = []
    stad = lambda rr: LineString([(0, 0), (P_CH, 0)]).buffer(rr, 16)
    for k in range(MLINK):
        inner = k % 2 == 0; grp = empty("lk", DSO); grp.rotation_mode = "XYZ"
        for s in (-1, 1): extrude("pl", stad(4.3 if inner else 4.0), (1.25 if inner else 2.15) * s - 0.4, (1.25 if inner else 2.15) * s + 0.4, CHM, grp, split=40)
        r = cyl(3.9, 1.6, (0, 0, 0), CHM, 20, parent=grp); cyl(1.9, 6.2, (0, 0, 0), STEEL, 12, parent=grp); CH.append(grp)
    # ------------------------------------------------------------ lights: soft, relative to the camera (same look at every scale)
    def Lt(en, col=(1, 1, 1)): L = bpy.data.lights.new("L", "AREA"); L.energy = 1; L.color = col; L.shape = "DISK"; o = link(bpy.data.objects.new("L", L)); o.visible_camera = False; return o, en
    LIGHTS = [Lt(11.0, (1.0, 0.985, 0.97)), Lt(4.0, (0.93, 0.96, 1.0)), Lt(6.0, (1, 1, 1))]
    DIRS = [(-0.62, -0.70, 0.52), (0.85, -0.45, 0.10), (0.15, 0.55, 0.85)]
    cam = rk.camera(sc, (0, -500, 0), (0, 0, 0), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.clip_start = 2; cam.data.clip_end = 20000; cam.data.dof.use_dof = True; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    TOP = V((14.2 * math.cos(math.radians(108)), Y_RF, 14.2 * math.sin(math.radians(108))))
    def camera(t):                                                                     # loc, target, f-stop
        if t < A_: k = smooth(t / A_); c = lerp(V((200, -30, -40)), V((185, -30, -35)), k); return polar(lerp(-36, -32, k), lerp(9, 8, k), lerp(1760, 1640, k), c), c, 11
        if XC <= t < B_: k = smooth((t - XC) / (B_ - XC)); c = V((0, Y_RF, 1.0)); return polar(lerp(-7, -10, k), lerp(5, 7, k), lerp(124, 116, k), c), c, 12
        if t < B_:
            k = seg(t, A_, 7.0); q = seg(t, 7.0, 9.0); c = lerp(lerp(V((10, -40, 0)), V((0, -48, 0)), k), V((0, -40, 2)), q)
            return polar(lerp(lerp(-30, -38, k), -50, q), lerp(lerp(16, 22, k), 24, q), lerp(lerp(480, 250, k), 165, q), c), c, 9
        if t < C_: k = smooth((t - B_) / (C_ - B_)); c = lerp(V((0, Y_RF, 1.0)), TOP + V((1.0, 0, -1.6)), k); return polar(lerp(-10, -14, k), lerp(7, 9, k), lerp(116, 56, k), c), c, 10
        if t < D_:
            pa = 102.0 - (state(t)[0] - 279.86); q = seg(t, 24.2, 25.6); tp = V((14.2 * math.cos(math.radians(pa)), Y_RF, 14.2 * math.sin(math.radians(pa)))) + V((1.0, 0, -1.6)) * 1.0
            c = lerp(tp, V((0, Y_RF, 1.0)), q); return polar(lerp(-14, -8, q), lerp(9, 6, q), lerp(56, 116, q), c), c, lerp(10, 12, q)
        if t < E_: k = smooth((t - D_) / (E_ - D_)); c = lerp(V((0, Y_RF, 6.0)), V((0, Y_RF, 7.0)), k); return polar(lerp(-6, -2, k), lerp(5, 4, k), lerp(118, 108, k), c), c, 12
        if t < F_: k = smooth((t - E_) / (F_ - E_)); c = lerp(V((170, -30, -10)), V((165, -30, -5)), k); return polar(lerp(-28, -31, k), lerp(8, 9, k), lerp(1850, 1880, k), c), c, 11
        k = smooth((t - F_) / (DUR - F_)); c = V((165, -30, -5)); return polar(lerp(-31, -36, k), lerp(9, 11, k), lerp(1880, 2050, k), c), c, 11
    def show(o, on):
        if o.type in ("MESH", "CURVE"): o.hide_render = not on
        for ch in o.children: show(ch, on)
    def update(t):
        pf, psi, en, wh = state(t); rf = pf + OFF_C; rh = rf - psi
        FH.rotation_euler.y = math.radians(rf); WH.rotation_euler.y = math.radians(rh)
        exploded = A_ <= t < XC; macro = XC <= t < E_
        cs = CS_OUT * seg(t, 6.45, 7.5) if exploded else 0.0; fo = FH_OUT * seg(t, 7.3, 8.3) if exploded else 0.0
        DSO.location.y = cs; FHO.location.y = fo; CSO.location.y = cs
        al = alpha_of(psi) if fo > -4.2 else 0.0                                       # out of the ring: springs push the pawls fully out
        for o, at in PAWLS: o.rotation_euler.y = -math.radians(G.SIGN * al + at)
        for sp, at in SPRINGS: set_spring(sp, at, al)
        rc = math.radians(rf * NC / NR); CR.rotation_euler.y = rc
        for arm, pe, side in PEDS: pe.rotation_euler.y = -rc - arm.rotation_euler.y          # pedals stay level
        s0 = math.radians(rf) * R1; pts = [PATH.at(s0 + k * P_CH) for k in range(MLINK + 1)]
        for k, g in enumerate(CH):
            a, b = pts[k], pts[k + 1]; d = b - a; g.location = (a[0], YCH, a[1]); g.rotation_euler.y = -math.atan2(d[1], d[0]); g.scale = (np.linalg.norm(d) / P_CH, 1, 1)
        for o in [DSO]: show(o, not macro)
        for o in SPL + [AXF]: o.hide_render = macro
        for o in CSO.children: show(o, not macro)
        loc, tgt, fs = camera(t); cam.location = loc; d = tgt - loc; z = -d.normalized(); x = V((0, 0, 1)).cross(z).normalized(); y = z.cross(x)
        cam.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); D = d.length; cam.data.dof.focus_distance = D; cam.data.dof.aperture_fstop = fs
        for (o, en_), dv in zip(LIGHTS, DIRS):
            dv = Matrix((x, y, z)).transposed() @ V(dv); o.location = tgt + dv * D * 1.1; o.rotation_quaternion = (tgt - o.location).to_track_quat("-Z", "Y") if o.rotation_mode == "QUATERNION" else o.rotation_quaternion
            o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (tgt - o.location).to_track_quat("-Z", "Y"); o.data.size = 0.9 * D; o.data.energy = en_ * D * D
    return sc, update




if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        step = int(sys.argv[6]) if len(sys.argv) > 6 else 1
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1, step):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
