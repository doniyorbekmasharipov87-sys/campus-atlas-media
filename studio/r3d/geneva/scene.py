"""GENEVA DRIVE inside a film projector — Campus Atlas Europe YouTube Short, 24 Dec 2026 09:00.
Real 3D, Blender Cycles; every part is driven per frame by update(t) from motion.py / geom.py. World unit = 2 mm.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from kit3d import *
import geom as G
from motion import *
from shapely.geometry import Point
TCD = os.environ.get("TC", "/home/claude/gv"); ZD = 14.0; ZW = ZD + G.C; ZG = 41.0        # heights: drive, wheel, film gate
FY0, FY1 = 6.0, 23.5; YM = (FY0 + FY1) / 2; RS = G.RS; PERF = 1.705                       # film edges, centre, sprocket radius, perforation row from the edge
FEED, TAKE = (-8.0, 60.0), (-20.0, 4.0)                                                  # feed / take-up sprocket centres (x, z)
ZTOP = 50.0; XS = 300.0                                                                  # top end of the film gate; screens stand far away
def loops(p): return [(u, v) for u, v in list(p.exterior.coords)[:-1]], [[(u, v) for u, v in list(r.coords)[:-1]] for r in p.interiors]
def bez(P0, T0, P1, T1, h, n): s = np.linspace(0, 1, n)[:, None]; A, B, C_2, D = map(np.array, (P0, (P0[0] + T0[0] * h, P0[1] + T0[1] * h), (P1[0] - T1[0] * h, P1[1] - T1[1] * h), P1)); return (1 - s) ** 3 * A + 3 * s * (1 - s) ** 2 * B + 3 * s * s * (1 - s) * C_2 + s ** 3 * D
plen = lambda p: float(np.hypot(*np.diff(p, axis=0).T).sum())
def loop_of(P0, T0, P1, T1, L, n=64):                    # film loop of exact length L
    a, b = 2.0, 60.0
    for _ in range(26):
        h = (a + b) / 2; a, b = (h, b) if plen(bez(P0, T0, P1, T1, h, n)) < L else (a, h)
    return bez(P0, T0, P1, T1, h, n)
UP0, UP1 = (FEED[0], FEED[1] + RS), (RS, ZTOP); LO0, LO1 = (0.0, ZW - RS), (TAKE[0] + RS, TAKE[1])
LU0, LL0 = 34.0, 31.0                                    # mean loop lengths
def filmpath(t):
    """(x, z, m) along the film, upstream to downstream; m = film coordinate, grows upstream; picture i covers m = 9.5 i .. 9.5 (i+1)."""
    si, sc_ = film(t); slack = sc_ - si; up = loop_of(UP0, (1, 0), UP1, (0, -1), LU0 + slack); lo = loop_of(LO0, (-1, 0), LO1, (0, -1), LL0 - slack)
    a = np.linspace(PI / 2, PI, 22); wrap = np.stack([RS * np.sin(a), ZW + RS * np.cos(a)], 1); tk = np.stack([TAKE[0] + RS * np.sin(a), TAKE[1] + RS * np.cos(a)], 1)
    P = np.concatenate([[(-70, FEED[1] + RS)], [(-20, FEED[1] + RS)], up, np.stack([np.full(24, RS), np.linspace(ZTOP, ZW, 24)], 1)[1:], wrap[1:], lo[1:], tk[1:], [(-34, TAKE[1] - RS)], [(-70, TAKE[1] - RS)]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); i0 = 2 + 63; s_gate = s[i0] + (ZTOP - ZG)
    return P, si + G.FRAME / 2 - (s - s_gate)
def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 10; sc.cycles.max_bounces = 5
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.11); ST = brushed("steel", (0.78, 0.79, 0.82), 0.22, (0.5, 0.5, 6)); LT = lathed("lathed", (0.62, 0.63, 0.67), 0.26)
    TI = brushed("titan", (0.33, 0.345, 0.38), 0.32, (0.15, 0.15, 1.2)); DK = rk.material("dark", (0.04, 0.04, 0.05), 0.85, 0.28); PL = brushed("plate", (0.07, 0.074, 0.09), 0.36, (0.05, 0.05, 1.2))
    VM, EMt, CM = rk.material("vm", (0.42, 0.14, 0.88), 1, 0.2), rk.material("em", (0.0, 0.66, 0.34), 1, 0.2), rk.material("cm", (0.0, 0.62, 0.85), 1, 0.2); RB = rk.material("rubber", (0.03, 0.03, 0.035), 0, 0.5)
    CE, VE, EE, WE = emis("ce", CYAN, 1.8), emis("ve", (0.42, 0.10, 0.98), 2.0), emis("ee", EMERALD, 2.0), emis("we", (0.75, 0.82, 1), 0.7)
    fl = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.10)); fl.scale = (60, 60, 1); fl.location.z = -12
    circle = lambda r: circ(r, 128)
    # ---------------------------------------------------------------- drive: disc + pin, locking disc, shaft, pulley, motor
    DR, LK, GW, SP = empty("DR"), empty("LK"), empty("GW"), empty("SP"); DR.location = LK.location = (0, 0, ZD); GW.location = SP.location = (0, 0, ZW)
    L, H = loops(G.lock()); W, _ = loops(G.wheel())
    slab("disc", circle(12.15), [circ(2.0, 24, (-6.6 * math.cos(a), 6.6 * math.sin(a))) for a in (-0.75, 0, 0.75)], 1.35, 2.7, TI, DR); lathe("rim", [(1.55, 12.12), (1.55, 12.3), (2.5, 12.3), (2.5, 12.12)], VE, "y", 128, DR)
    cyl(G.RP, 3.3, (0, -0.2, G.R), CH, 48, bev=0.12, parent=DR); cyl(0.85, 0.2, (0, -1.9, G.R), EE, 40, parent=DR); torus(G.RP + .25, 0.28, (0, 1.25, G.R), EMt, DR, seg_=48)
    slab("lock", L, H, -0.95, 0.95, VM, LK)
    li = G.lock().buffer(-0.45); ring = li.difference(li.buffer(-0.28)); a_, b_ = loops(ring); slab("lockglow", a_, b_, -1.03, -0.93, VE, LK)
    cyl(2.3, 0.9, (0, -1.2, 0), LT, 6, bev=0.1, parent=LK); cyl(1.45, 25.5, (0, 14.0, 0), CH, 40, parent=DR)
    cyl(3.9, 1.7, (0, 4.6, 0), LT, 64, bev=0.1, parent=DR)
    for s in (-1, 1): cyl(4.3, 0.25, (0, 4.6 + s * 0.95, 0), ST, 64, parent=DR)
    MX, MZ = -19.5, 1.0; MO = empty("MO"); MO.location = (MX, 0, MZ); PU = empty("PU", MO)
    cyl(3.9, 1.7, (0, 4.6, 0), LT, 64, bev=0.1, parent=PU); [cyl(4.3, 0.25, (0, 4.6 + s * 0.95, 0), ST, 64, parent=PU) for s in (-1, 1)]
    lathe("mot", [(3.2, 0.01), (3.2, 5.4), (2.6, 6.0), (-7.4, 6.0), (-8.2, 5.2), (-8.2, 0.01)], TI, "y", 72, MO)
    for k in range(20): box((0.42, 7.6, 0.8), (6.2 * math.sin(2 * PI * k / 20), -2.4, 6.2 * math.cos(2 * PI * k / 20)), DK, (0, 2 * PI * k / 20, 0), 0.08, MO)
    lathe("mg", [(2.0, 5.95), (2.0, 6.15), (2.5, 6.15), (2.5, 5.95)], CE, "y", 72, MO); FAN = empty("FAN", MO); lathe("mr", [(-8.2, 4.4), (-8.45, 4.4), (-8.45, 4.75), (-8.2, 4.75)], CE, "y", 72, MO)
    cyl(1.3, 1.6, (0, -8.8, 0), CH, 40, bev=0.15, parent=FAN); [box((0.6, 0.35, 2.3), (2.4 * math.sin(2 * PI * k / 3), -8.5, 2.4 * math.cos(2 * PI * k / 3)), CH if k else EE, (0, 2 * PI * k / 3, 0), 0.05, FAN) for k in range(3)]
    dx, dz = -MX, ZD - MZ; BL = math.hypot(dx, dz); ba = math.atan2(dx, dz); RBELT = 4.0; per = 2 * BL + 2 * PI * RBELT      # belt: motor -> drive, 1:1
    BE = empty("BE"); BE.location = (MX, 0, MZ); BE.rotation_euler.y = ba                                                # local z along the belt
    st_o = [(RBELT * math.cos(a) + BL, RBELT * math.sin(a)) for a in np.linspace(-PI / 2, PI / 2, 40)] + [(RBELT * math.cos(a), RBELT * math.sin(a)) for a in np.linspace(PI / 2, 1.5 * PI, 40)]
    st_i = [(u if False else (0.93 * RBELT * math.cos(a) + BL), 0.93 * RBELT * math.sin(a)) for a in np.linspace(-PI / 2, PI / 2, 40)] + [(0.93 * RBELT * math.cos(a), 0.93 * RBELT * math.sin(a)) for a in np.linspace(PI / 2, 1.5 * PI, 40)]
    slab("belt", st_o, [st_i], 3.85, 5.35, RB, BE); NM = 14; MK = [box((1.52, 0.10, 1.1), (0, 0, 0), CE, bev=0.03, parent=BE) for _ in range(NM)]
    def beltpos(s):                                      # point (z, x) and direction angle on the belt, running anticlockwise seen from the front
        s %= per
        if s < BL: return s, RBELT, 0.0                  # +x side, away from the motor (drive turns anticlockwise)
        s -= BL
        if s < PI * RBELT: a = PI / 2 - s / RBELT; return BL + RBELT * math.cos(a), RBELT * math.sin(a), a - PI / 2
        s -= PI * RBELT
        if s < BL: return BL - s, -RBELT, PI
        a = -PI / 2 - (s - BL) / RBELT; return RBELT * math.cos(a), RBELT * math.sin(a), a - PI / 2
    # ---------------------------------------------------------------- Geneva wheel, shaft, 16-tooth sprocket
    slab("cross", W, [], -0.95, 0.95, ST, GW); wi = G.wheel().buffer(-0.40); ring = wi.difference(wi.buffer(-0.24)); a_, b_ = loops(ring); slab("crossglow", a_, b_, -1.02, -0.93, CE, GW)
    cyl(2.05, 0.8, (0, -1.25, 0), LT, 6, bev=0.1, parent=GW); a = PI; o = cyl(0.62, 0.25, (4.3 * math.sin(a), -1.0, 4.3 * math.cos(a)), EE, 32, parent=GW)
    cyl(1.45, 27.0, (0, 13.5, 0), CH, 40, parent=SP)
    def sprocket(parent, phase):
        for y in (FY0 + PERF, FY1 - PERF):
            cyl(RS - 0.06, 2.6, (0, y, 0), LT, 72, bev=0.08, parent=parent)
            for k in range(16):
                a = phase + 2 * PI * k / 16; bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.66, radius2=0.30, depth=1.1, location=((RS + .42) * math.sin(a), y, (RS + .42) * math.cos(a))); o = bpy.context.active_object
                o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Matrix.Rotation(a, 3, "Y") @ Matrix.Rotation(PI / 4, 3, "Z")).to_quaternion(); o.data.materials.append(CH); o.parent = parent
        cyl(3.4, FY1 - FY0 - 3, (0, YM, 0), ST, 64, parent=parent)
    pA = ZG - ZW; half = G.PITCH / 2; ph = PI / 2 + (G.FRAME / 2 - pA - half) / RS; sprocket(SP, ph)
    FD, TK = empty("FD"), empty("TK"); FD.location = (FEED[0], 0, FEED[1]); TK.location = (TAKE[0], 0, TAKE[1])
    P, m = filmpath(0.0); s0 = film(0.0)[1]; sprocket(FD, (m[2] - s0 - half) / RS); i1 = len(P) - 2 - 21; sprocket(TK, PI / 2 + (m[i1 - 1] - s0 - half) / RS)
    for o in (FD, TK): cyl(1.45, 24, (0, 14.5, 0), CH, 40, parent=o); cyl(2.4, 0.8, (0, 2.6, 0), CH, 6, bev=0.1, parent=o)
    # ---------------------------------------------------------------- film strip: mesh is rebuilt from filmpath(t); texture coordinate = film coordinate
    nP = len(P); fm = bpy.data.meshes.new("film"); fm.from_pydata([(0, 0, 0)] * (2 * nP), [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(nP - 1)]); fm.uv_layers.new(name="UVMap"); FILM = link(bpy.data.objects.new("film", fm))
    fm.polygons.foreach_set("use_smooth", [True] * (nP - 1)); li_ = np.zeros(len(fm.loops), int); fm.loops.foreach_get("vertex_index", li_)
    FMt = bpy.data.materials.new("filmmat"); FMt.use_nodes = True; nt = FMt.node_tree; N_ = nt.nodes.new; b = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
    tex = N_("ShaderNodeTexImage"); tex.image = bpy.data.images.load(f"{TCD}/strip.png"); tex.interpolation = "Linear"; geo = N_("ShaderNodeNewGeometry"); sep = N_("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    def mth(op, a, b_=None, c=None):
        n = N_("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b_, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    dz_ = mth("ABSOLUTE", mth("SUBTRACT", sep.outputs[2], ZG)); inz = mth("LESS_THAN", dz_, 4.1); inx = mth("GREATER_THAN", sep.outputs[0], RS - 0.1); LAMP = N_("ShaderNodeValue"); LAMP.outputs[0].default_value = 1.0
    stg = mth("ADD", 0.55, mth("MULTIPLY", mth("MULTIPLY", inz, inx), mth("MULTIPLY", LAMP.outputs[0], 2.6)))
    b.inputs["Base Color"].default_value = (0.012, 0.010, 0.018, 1); b.inputs["Roughness"].default_value = 0.16; nt.links.new(tex.outputs[0], b.inputs["Emission Color"]); nt.links.new(stg, b.inputs["Emission Strength"])
    tr = N_("ShaderNodeBsdfTransparent"); mx = N_("ShaderNodeMixShader"); nt.links.new(tex.outputs[1], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); fm.materials.append(FMt)
    EDGE = []
    # ---------------------------------------------------------------- gate, lens, lamp house, shutter, back plate
    def yz(name, y0, y1, z0, z1, x0, x1, m): return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev=0.12)
    for y0, y1 in ((FY0 - 1.5, FY0 - 0.12), (FY1 + 0.12, FY1 + 1.5)): yz("rail", y0, y1, 33.5, 49.5, 4.6, 7.0, CH)
    hy, hz = 5.6, 4.1
    for a in ((FY0, FY1, 34.5, ZG - hz - .1), (FY0, FY1, ZG + hz + .1, 48.5), (FY0, YM - hy - .1, ZG - hz - .1, ZG + hz + .1), (YM + hy + .1, FY1, ZG - hz - .1, ZG + hz + .1)): yz("ap", *a, 4.7, 5.6, DK)
    w_ = 0.30
    for a in ((YM - hy - w_, YM + hy + w_, ZG - hz - w_, ZG - hz), (YM - hy - w_, YM + hy + w_, ZG + hz, ZG + hz + w_), (YM - hy - w_, YM - hy, ZG - hz, ZG + hz), (YM + hy, YM + hy + w_, ZG - hz, ZG + hz)): yz("fr", *a, RS + 0.12, RS + 0.36, CE)
    LN = empty("LN"); LN.location = (0, YM, ZG)
    lathe("lens", [(17, 4.6), (17, 5.9), (19, 6.2), (30, 6.2), (32, 7.0), (36, 7.0), (36, 5.7), (31, 4.9), (24, 4.6)], TI, "x", 96, LN); lathe("lr", [(20, 6.15), (20, 6.4), (20.8, 6.4), (20.8, 6.15)], VE, "x", 96, LN); lathe("lk", [(24, 6.2), (24, 6.7), (28, 6.7), (28, 6.2)], LT, "x", 96, LN)
    GL = rk.material("glass", (0.9, 0.95, 1), 0, 0.0, 1, 1.45); lathe("gl", [(33.6, 0.001), (33.4, 3), (32.8, 5.3), (32.4, 5.3), (32.2, 0.001)], GL, "x", 64, LN)
    lathe("lh", [(-46, 0.01), (-46, 7.5), (-31, 7.5), (-29, 5.0), (-25, 4.2), (-25, 3.4), (-30, 4.0), (-32, 0.01)], TI, "x", 72, LN); lathe("lhg", [(-27, 4.2), (-27, 4.85), (-27.6, 4.95), (-27.6, 4.2)], CE, "x", 72, LN)
    for k in range(6): lathe("fin", [(-44 + 2.1 * k, 7.4), (-44 + 2.1 * k, 8.5), (-43.3 + 2.1 * k, 8.5), (-43.3 + 2.1 * k, 7.4)], DK, "x", 72, LN)
    SH = empty("SH"); SHX, SHZ, ARM = -22.0, 28.0, ZG - 28.0; SH.location = (SHX, YM, SHZ); BW = 54.0      # shutter: two blades, one covers the film move
    for c0 in (0, PI): lathe("blade", [(-0.18, 3.0), (-0.18, 16.5), (0.18, 16.5), (0.18, 3.0)], TI, "x", 60, SH, c0 - math.radians(BW), c0 + math.radians(BW)); lathe("bl", [(-0.25, 16.4), (-0.25, 16.75), (0.25, 16.75), (0.25, 16.4)], VE, "x", 60, SH, c0 - math.radians(BW), c0 + math.radians(BW))
    lathe("shh", [(-0.9, 0.01), (-0.9, 3.4), (0.9, 3.4), (0.9, 0.01)], CH, "x", 48, SH); cyl(1.0, 12, (SHX - 6, YM, SHZ), CH, 32, (0, PI / 2, 0))
    pl = slab("back", [(-9, -30), (62, -30), (66, -26), (66, 22), (62, 26), (-9, 26), (-12, 23), (-12, -27)], [], 26.5, 28.5, PL); slab("plg", [(-9, -30.3), (62, -30.3), (66.3, -26), (66.3, 22), (62, 26.3), (-9, 26.3), (-12, 23), (-12, -27)], [[(-8.6, -29.6), (61.8, -29.6), (65.6, -25.8), (65.6, 21.8), (61.8, 25.6), (-8.6, 25.6), (-11.5, 22.8), (-11.5, -26.8)]], 26.3, 26.6, VE)
    for x, z in ((0, ZD), (0, ZW), FEED, TAKE): cyl(3.6, 1.6, (x, 25.8, z), LT, 64, bev=0.15); [cyl(0.5, 0.4, (x + 2.7 * math.sin(k * PI / 2 + .78), 24.9, z + 2.7 * math.cos(k * PI / 2 + .78)), DK, 6) for k in range(4)]
    for x, z in ((-26, 62), (22, 62), (-26, -8), (22, -8)): cyl(1.3, 1.0, (x, 26.1, z), CH, 6, bev=0.12)
    # light beam: additive glow cones (lamp -> gate, gate -> lens -> room)
    BM = bpy.data.materials.new("beam"); BM.use_nodes = True; nb = BM.node_tree; e = nb.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (0.72, 0.88, 1, 1); tb = nb.nodes.new("ShaderNodeBsdfTransparent"); ad = nb.nodes.new("ShaderNodeAddShader"); nb.links.new(e.outputs[0], ad.inputs[0]); nb.links.new(tb.outputs[0], ad.inputs[1]); nb.links.new(ad.outputs[0], nb.nodes["Material Output"].inputs[0])
    def frus(x0, a0, b0, x1, a1, b1): vs = [(x, YM + sy * a, ZG + sz * b) for x, a, b in ((x0, a0, b0), (x1, a1, b1)) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return mesh("beam", vs, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], BM, smooth_=False)
    BEAM1 = [frus(-25, 2.4, 2.0, SHX - .3, 2.0, 1.7)]; BEAM2 = [frus(SHX + .3, 2.0, 1.7, 4.6, hy, hz), frus(RS + .4, hy, hz, 17, 4.0, 3.2), frus(33.5, 4.4, 3.6, 120, 22, 16)]
    # ---------------------------------------------------------------- two screens (upper: with stops, lower: film running without stops)
    SCR = []; IM = [[bpy.data.images.load(f"{TCD}/pic/{n}_{i:02d}.png") for i in range(12)] for n in ("p", "smear")]
    for q, (z, e_) in enumerate(((30.6, EE), (2.6, VE))):
        m_ = bpy.data.materials.new(f"scr{q}"); m_.use_nodes = True; n = m_.node_tree; bb = n.nodes["Principled BSDF"]; ti = n.nodes.new("ShaderNodeTexImage"); ti.image = IM[q][0]; n.links.new(ti.outputs[0], bb.inputs["Emission Color"]); bb.inputs["Emission Strength"].default_value = 1.15; bb.inputs["Base Color"].default_value = (0, 0, 0, 1); bb.inputs["Roughness"].default_value = 0.35
        w2, h2 = 16.5, 12.0; me = bpy.data.meshes.new("scr"); me.from_pydata([(XS - w2, 0, z - h2), (XS + w2, 0, z - h2), (XS + w2, 0, z + h2), (XS - w2, 0, z + h2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap"); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m_); link(bpy.data.objects.new("scr", me)); SCR.append(ti)
        for k in (1, -1):
            box((2 * w2 + 2.4, 1.6, 1.0), (XS, 0, z + k * (h2 + .6)), CH, bev=0.2); box((1.0, 1.6, 2 * h2 + 2.2), (XS + k * (w2 + .7), 0, z), CH, bev=0.2)
            box((2 * w2, 0.2, 0.28), (XS, -0.85, z + k * (h2 + .6)), e_, bev=0.03); box((0.28, 0.2, 2 * h2), (XS + k * (w2 + .7), -0.85, z), e_, bev=0.03)
    # ---------------------------------------------------------------- lights
    def Lt(loc, en, size, col, tgt=(0, 6, 26)): o = rk.area_light(sc, loc, en, size, tgt); o.data.color = col; o.visible_camera = False; return o
    LG = [Lt((-52, -40, 58), 60000, 16, CYAN), Lt((56, -36, 30), 52000, 16, (0.62, 0.36, 1)), Lt((6, -72, 70), 80000, 36, (1, 1, 1)), Lt((-6, -20, 96), 46000, 34, (0.95, 0.97, 1)), Lt((62, 10, 66), 40000, 18, (0.85, 0.95, 1), (4, 14, 38))]
    pw = Lt((0, 6, -6), 5000, 26, (0.55, 0.45, 1), (0, 28, 26)); LG.append(pw); st = Lt((20, -62, 14), 16000, 6, (1, 1, 1)); st.data.shape = "RECTANGLE"; st.data.size_y = 60; LG.append(st)
    LS_ = [Lt((XS - 40, -50, 50), 40000, 24, CYAN, (XS, 0, 16)), Lt((XS + 40, -50, 40), 40000, 24, (0.6, .35, 1), (XS, 0, 16))]
    lc = bpy.data.collections.new("nofloor")
    for o in sc.collection.objects:
        if o.type == "MESH" and o is not fl: lc.objects.link(o)
    for o in LG[2:] + LS_: o.light_linking.receiver_collection = lc
    KEY = Lt((0, 0, 0), 9000, 8, (1, 1, 1)); KEY.rotation_mode = "QUATERNION"
    cam = rk.camera(sc, (0, -60, 0), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.clip_end = 3000; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    WH = V((0, 0, ZW)); DC = V((0, 0, ZD)); FC = V((RS, YM, ZG)); L0 = (44, 6, 56, V((3.5, 3, 27.5)))
    def camera(t):                                        # location, target, focus, f-stop
        if t < A_:
            k = seg(t, 0, A_ + .3); c = lerp(L0[3], V((-1.5, 6, 30)), k); return polar(lerp(L0[0], 24, k), lerp(L0[1], 13, k), lerp(L0[2], 82, k), c), c, V((0, 0, 24)), 5.6
        if t < B_: k = (t - A_) / (B_ - A_); c = V((lerp(1, 1.5, k), lerp(-3, 0, k), 23)); return polar(lerp(60, 40, smooth(k)), lerp(18, 11, k), lerp(74, 62, k), c), c, V((0, -4, 22)), 8
        if t < D_:
            k = smooth((t - B_) / (C_ - B_)); q = seg(t, C_ - .15, D_); c = lerp(lerp(V((0, 0, 24)), V((0, 0, 25.5)), k), V((0, 0, 25)), q); return polar(lerp(lerp(24, -8, k), -22, q), lerp(lerp(16, 6, k), 10, q), lerp(lerp(62, 53, k), 51, q), c), c, V((0, -1, 23)), 5.6
        if t < E_: u = (t - D_) / (E_ - D_); k = smooth(u); c = lerp(V((5, 10, 36)), V((6, 12, 38.5)), k); return polar(lerp(52, 38, k), lerp(17, 7, k), lerp(54, 43, k), c), c, V((RS, YM - 4, 38)), 5.6
        if t < F_: u = (t - E_) / (F_ - E_); k = smooth(u); c = V((XS, 0, 19.5)); return polar(lerp(22, -10, k), lerp(6, 3, k), lerp(98, 92, k), c), c, c, 8
        w = seg(t, F_, DUR); c = lerp(V((-2, 6, 30)), L0[3], w); return polar(lerp(-28, L0[0], w), lerp(14, L0[1], w), lerp(88, L0[2], w), c), c, V((0, 0, 24)), 5.6
    f = math.radians(1); vb = np.zeros((2 * nP, 3), np.float32); uvb = np.zeros((2 * nP, 2), np.float32); KIT = [o for o in (DR, LK, GW)]
    def show(o, on):
        if o.type == "MESH": o.hide_render = not on
        for c in o.children: show(c, on)
    def update(t):
        th = theta(t); ph_ = wheel_angle(th); si, scn = film(t); B = A_ <= t < B_; E = E_ <= t < F_; mac = B_ <= t < D_
        DR.rotation_euler.y = LK.rotation_euler.y = PU.rotation_euler.y = FAN.rotation_euler.y = -th * f; GW.rotation_euler.y = SP.rotation_euler.y = ph_ * f
        FD.rotation_euler.y = TK.rotation_euler.y = (scn - s0) / RS; SH.rotation_euler.x = th * f
        for k, o in enumerate(MK): z, x, a = beltpos(k * per / NM + th * f * RBELT); o.location = (x + 0.05 * math.sin(a + PI / 2), 4.6, z + 0.05 * math.cos(a + PI / 2)); o.rotation_euler = (0, a, 0); o.scale = (0.12, 14, 0.5)
        P, m = filmpath(t); v = m / G.FRAME / 12; v = v - math.floor(v[len(v) // 2])
        for j, y in enumerate((FY0, FY1)): vb[j::2, 0] = P[:, 0]; vb[j::2, 1] = y; vb[j::2, 2] = P[:, 1]; uvb[j::2, 0] = 1 - j if False else j; uvb[j::2, 1] = v
        fm.vertices.foreach_set("co", vb.ravel()); fm.uv_layers[0].data.foreach_set("uv", uvb[li_].ravel()); fm.update()
        a = (th + 90) % 180 - 90; op = smooth((abs(a) - (BW - 8)) / 16); LAMP.outputs[0].default_value = op; e.inputs[1].default_value = 0.055
        for o in BEAM2: o.hide_render = op < 0.5 or mac or E
        for o in BEAM1: o.hide_render = mac or E
        q = 0.0
        if B: q = 1 - seg(t, 6.05, 6.95) if t > 5.2 else seg(t, A_ - .5, A_ + .55)
        GW.location.y = -11 * q; LK.location.y = -14 * q; DR.location.y = -5 * q; SP.location.y = 0
        for o in (MO, BE): show(o, not B)
        sc_i = int(max(0, t - E_) * 24) % 12
        SCR[0].image, SCR[1].image = IM[0][sc_i], IM[1][sc_i]
        for o in LG: o.hide_render = E
        for o in LS_: o.hide_render = not E
        fl.location.z = -13.0 if E else -12.0
        loc, tgt, foc, fs = camera(t); cam.location = loc; d = tgt - loc; z = -d.normalized(); x = V((0, 0, 1)).cross(z).normalized(); y = z.cross(x); cam.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
        KEY.hide_render = E; KEY.location = loc + x * -10 + y * 14 + z * 2; KEY.rotation_quaternion = (tgt - KEY.location).to_track_quat("-Z", "Y"); KEY.data.energy = 9000 * (d.length / 50) ** 2 * (0.6 if D_ <= t < E_ else 0.75 - 0.35 * seg(t, B_, B_ + 1.6) if B_ <= t < D_ else 0.4 + 0.6 * seg(t, F_, DUR) if t >= F_ else 1.0)
        cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = fs / 10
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
