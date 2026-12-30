"""THE ESCALATOR CLIMBS - WHY DON'T THE STEPS TILT? Campus Atlas Instagram Reel IG-021. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A generic escalator (no brand) in a light studio: 55 cast-aluminium steps
(grooved tread, yellow demarcation, curved cleated riser, side yokes, step axle with 2 chain wheels, 2 trailer wheels), two step
chains (roller links, 3 per step), top drive + bottom return sprockets (24 teeth), chain-wheel tracks (teal) and trailer tracks
(gold) on both sides, skirt panels, glass balustrades with moving black handrails, comb plates and floor plates, a mug on a step.
All motion comes from motion.py.  python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as Vv, Matrix


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, trans=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if trans: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.5
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 6
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh_obj(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces); me.update()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    return o


class Builder:
    """collects boxes / prisms (per material) into one mesh"""
    def __init__(s): s.V = []; s.F = []; s.M = []

    def box(s, x0, x1, y0, y1, z0, z1, mi):
        b = len(s.V); s.V += [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): s.F.append(tuple(b + i for i in f)); s.M.append(mi)

    def prism(s, poly, y0, y1, mi):
        """xz polygon (counter-clockwise) extruded along y"""
        b = len(s.V); n = len(poly); s.V += [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
        s.F.append(tuple(b + i for i in range(n))[::-1]); s.M.append(mi); s.F.append(tuple(b + n + i for i in range(n))); s.M.append(mi)
        for i in range(n): j = (i + 1) % n; s.F.append((b + i, b + j, b + n + j, b + n + i)); s.M.append(mi)

    def obj(s, name, mats):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); me.update()
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", np.array(s.M, dtype=np.int32))
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me


def ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


RIB_P, RIB_W = 0.009, 0.0045
NRIB = int(WID / RIB_P)


def step_mesh(Mt):
    u0, u1, zt = TREAD; B = Builder()
    B.box(u0 + 0.003, u1 - 0.002, -0.497, 0.497, zt - 0.030, zt - 0.010, 0)                       # tread plate
    y_first = -WID / 2 + (WID - (NRIB - 1) * RIB_P) / 2
    for j in range(NRIB):
        y = y_first + j * RIB_P; side = abs(y) > 0.455
        if side: B.box(u0 + 0.003, u1 - 0.002, y - RIB_W / 2, y + RIB_W / 2, zt - 0.010, zt, 1)
        else:
            B.box(u0 + 0.003, u1 - 0.050, y - RIB_W / 2, y + RIB_W / 2, zt - 0.010, zt, 0)
            B.box(u1 - 0.050, u1 - 0.002, y - RIB_W / 2, y + RIB_W / 2, zt - 0.010, zt, 1)
    # curved riser: web (r 0.383..0.390 about the rear tread edge) + cleats (r 0.390..0.404) in the neighbour's grooves
    angs = np.linspace(-0.035, math.radians(33.5), 26)
    def arc(r): return [(E_REAR[0] - r * math.cos(a), E_REAR[1] - r * math.sin(a)) for a in angs]
    web = arc(0.390) + arc(0.383)[::-1]
    B.prism(ccw(web), -0.497, 0.497, 2)
    for j in range(NRIB - 1):
        y = y_first + (j + 0.5) * RIB_P
        B.prism(ccw(arc(0.404) + arc(0.390)[::-1]), y - 0.0015, y + 0.0015, 2)
    # side yokes (profile outline) + cross beams + axle bosses
    pr = [tuple(p) for p in profile()]
    for s_ in (-1, 1): B.prism(ccw(pr), s_ * 0.497 - 0.006, s_ * 0.497 + 0.006, 3) if s_ < 0 else B.prism(ccw(pr), 0.491, 0.503, 3)
    B.box(0.06, 0.26, -0.49, 0.49, zt - 0.060, zt - 0.030, 3)
    B.box(0.02, 0.06, -0.49, 0.49, 0.00, 0.05, 3)
    me = B.obj("step", [Mt["alu"], Mt["yellow"], Mt["alu2"], Mt["yoke"]])
    for p in me.polygons: p.use_smooth = False
    return me


def cyl_mesh(name, r, y0, y1, n=40):
    bm = bmesh.new(); a = [bm.verts.new((r * math.cos(2 * math.pi * k / n), y0, r * math.sin(2 * math.pi * k / n))) for k in range(n)]
    b = [bm.verts.new((v.co.x, y1, v.co.z)) for v in a]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for k in range(n): j = (k + 1) % n; bm.faces.new((a[k], a[j], b[j], b[k]))
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); return me


def wheel_mesh(name, hub_m, tire_m, Mt, width=0.026):
    """polyurethane tyre + coloured hub with 5 spoke windows (dark discs) -> rotation is visible"""
    bm = bmesh.new(); n = 48
    rings = [(WHR - 0.004, -width / 2), (WHR, -width / 2 + 0.004), (WHR, width / 2 - 0.004), (WHR - 0.004, width / 2), (0.030, width / 2), (0.030, -width / 2)]
    vs = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), y, r * math.sin(2 * math.pi * k / n))) for k in range(n)] for r, y in rings]
    for i in range(len(rings)):
        a, b = vs[i], vs[(i + 1) % len(rings)]
        for k in range(n): j = (k + 1) % n; bm.faces.new((a[k], a[j], b[j], b[k]))
    me = bpy.data.meshes.new(name + "_t"); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(tire_m)
    for p in me.polygons: p.use_smooth = True
    # hub disc + 5 dark windows + bearing cap
    hb = cyl_mesh(name + "_h", 0.030, -width / 2 + 0.003, width / 2 - 0.003, 40); hb.materials.append(hub_m)
    return me, hb


def sweep(name, pts, nrm, y0, y1, d0, d1, m, closed=False):
    """rectangular section swept along an xz polyline: offset d along the normal nrm, y from y0 to y1"""
    P = np.asarray(pts); N = np.asarray(nrm); n = len(P); verts = []
    for i in range(n):
        for (y, d) in ((y0, d0), (y1, d0), (y1, d1), (y0, d1)):
            q = P[i] + N[i] * d; verts.append((q[0], y, q[1]))
    faces = []; last = n if closed else n - 1
    for i in range(last):
        j = (i + 1) % n
        for k in range(4): faces.append((i * 4 + k, i * 4 + (k + 1) % 4, j * 4 + (k + 1) % 4, j * 4 + k))
    if not closed: faces += [(0, 1, 2, 3), ((n - 1) * 4 + 3, (n - 1) * 4 + 2, (n - 1) * 4 + 1, (n - 1) * 4)]
    return mesh_obj(name, verts, faces, m)


def down_normals(P, center=None):
    P = np.asarray(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    for i in range(len(P)):
        if center is not None and center[i] is not None:
            if N[i] @ (np.asarray(center[i]) - P[i]) < 0: N[i] = -N[i]
        elif N[i][1] > 0: N[i] = -N[i]
    for _ in range(6): N = (np.roll(N, 1, 0) + 2 * N + np.roll(N, -1, 0)) / 4; N /= np.linalg.norm(N, axis=1)[:, None]
    return N


def sprocket_mesh(name, n_t=24):
    """24-tooth sprocket in the xz plane: roller seat k at angle k * 15 deg clockwise from the top (pitch radius RS)"""
    pitch = 2 * math.pi / n_t; poly = []
    for i in range(n_t * 14):
        th = 2 * math.pi * i / (n_t * 14); f = (th / pitch) % 1.0
        r = RS - 0.017 + 0.037 * math.sin(math.pi * f) ** 1.6
        poly.append((r * math.sin(th), r * math.cos(th)))
    B = Builder(); B.prism(ccw(poly), -0.006, 0.006, 0)
    return B


SPP_SIDE = 2


def build(res, spp):
    global SPP_SIDE
    SPP_SIDE = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 1.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.9
    Mt = dict(alu=mat("alu", "#A3A9AD", 0.8, 0.50), alu2=mat("alu2", "#959BA0", 0.8, 0.52),
              yellow=mat("yellow", "#D8A34A", 0.0, 0.55), yoke=mat("yoke", "#6F767B", 0.7, 0.55),
              tire=mat("tire", "#262C32", 0.0, 0.62), hubT=mat("hubT", "#328F83", 0.0, 0.50), hubG=mat("hubG", "#D8A34A", 0.0, 0.50),
              steel=mat("steel", "#A3A9AD", 0.85, 0.48), dsteel=mat("dsteel", "#7D8388", 0.85, 0.5),
              trackT=mat("trackT", "#328F83", 0.2, 0.52), trackG=mat("trackG", "#D8A34A", 0.2, 0.52),
              skirt=mat("skirt", "#C9CBC7", 0.6, 0.50), clad=mat("clad", "#34495E", 0.0, 0.60, bump=0.05, bscale=200, bdist=0.0004),
              glass=mat("glass", "#F2F4F2", 0.0, 0.0, trans=1.0), rubber=mat("rubber", "#262C32", 0.0, 0.55),
              floorp=mat("floorp", "#A3A9AD", 0.75, 0.55, bump=0.25, bscale=60, bdist=0.001), comb=mat("comb", "#D8A34A", 0.0, 0.55),
              studio=mat("studio", "#D8CFBF", 0.0, 0.68, bump=0.05, bscale=40, bdist=0.0005), wall=mat("wall", "#E8E8E3", 0.0, 0.70),
              slab=mat("slab", "#C9CBC7", 0.0, 0.66), inner=mat("inner", "#BFC3C1", 0.0, 0.64), mug=mat("mug", "#34495E", 0.0, 0.45), coffee=mat("coffee", "#4A3326", 0.0, 0.30))
    # ---- steps (linked mesh) + wheels
    sme = step_mesh(Mt); axle = cyl_mesh("axle", 0.011, -0.64, 0.64, 24); axle.materials.append(Mt["dsteel"])
    tub = cyl_mesh("tstub", 0.010, -0.545, 0.545, 20); tub.materials.append(Mt["dsteel"])
    wT, hT = wheel_mesh("wT", Mt["hubT"], Mt["tire"], Mt); wG, hG = wheel_mesh("wG", Mt["hubG"], Mt["tire"], Mt)
    spoke = Builder()
    for k in range(5):
        a = 2 * math.pi * k / 5; cx, cz = 0.018 * math.cos(a), 0.018 * math.sin(a)
        spoke.prism(ccw([(cx + 0.006 * math.cos(b), cz + 0.006 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 14, endpoint=False)]), -0.0115, 0.0115, 0)
    spoke.box(-0.004, 0.004, -0.0125, 0.0125, -0.004, 0.004, 1)
    spm = spoke.obj("spokes", [Mt["tire"], Mt["steel"]])
    steps, wheels = [], []
    for k in range(NSTEP):
        st = link(bpy.data.objects.new(f"step{k}", sme)); steps.append(st)
        for me_ in (axle,): o = link(bpy.data.objects.new(f"ax{k}", me_)); o.parent = st
        o = link(bpy.data.objects.new(f"ts{k}", tub)); o.parent = st; o.location = (V[0], 0, V[1])
        ws = []
        for (ym, (wm, hm), (ux, uz)) in ((Y_CHAIN, (wT, hT), (0, 0)), (Y_TRAIL, (wG, hG), tuple(V))):
            for s_ in (-1, 1):
                e = link(bpy.data.objects.new(f"w{k}", None)); e.parent = st; e.location = (ux, s_ * ym, uz)
                for me_ in (wm, hm, spm): o = link(bpy.data.objects.new(f"wp{k}", me_)); o.parent = e
                ws.append(e)
        wheels.append(ws)
    # ---- tracks
    S = np.linspace(0, LOOP, 2200, endpoint=False)
    def locus(fn, s0, s1, n):
        ss = np.linspace(s0, s1, n); return np.array([fn(s) for s in ss]), ss
    for (s0, s1) in ((0.0, WORK_L), (WORK_L + math.pi * RS, 2 * WORK_L + math.pi * RS)):
        Pc, _ = locus(lambda s: chain(s)[0], s0 + 0.02, s1 - 0.02, 500); Nc = down_normals(Pc)
        for s_ in (-1, 1):
            y = s_ * Y_CHAIN; sweep("trackT", Pc, Nc, y - 0.022, y + 0.022, WHR + 0.001, WHR + 0.011, Mt["trackT"])
            sweep("trackTw", Pc, Nc, y - 0.003 + s_ * 0.019, y + 0.003 + s_ * 0.019, WHR + 0.011, WHR + 0.040, Mt["trackT"])
    def trail(s):
        A, h, ph = chain(s); return to_world(A, ph, V)
    Pt = np.array([trail(s) for s in S]); cen = []
    for s in S:
        ss = s % LOOP
        if WORK_L <= ss < WORK_L + math.pi * RS: cen.append((XT1, H - RS))
        elif ss >= 2 * WORK_L + math.pi * RS: cen.append((XB0, -RS))
        else: cen.append(None)
    Nt = down_normals(Pt, cen)
    for s_ in (-1, 1):
        y = s_ * Y_TRAIL; sweep("trackG", Pt, Nt, y - 0.020, y + 0.020, WHR + 0.001, WHR + 0.011, Mt["trackG"], closed=True)
        sweep("trackGw", Pt, Nt, y - 0.003 + s_ * 0.017, y + 0.003 + s_ * 0.017, WHR + 0.011, WHR + 0.040, Mt["trackG"], closed=True)
    # ---- chains (3 links per step) + sprockets
    NL = NSTEP * 3; links = []
    lk = Builder(); L_ = P / 3
    for yo, w_ in ((-0.011, 0.004), (0.011, 0.004)):
        poly = [(L_ / 2 * 0 + (L_ / 2 + 0.016) * math.cos(b) * (1 if math.cos(b) >= 0 else 1) + (L_ / 2 if math.cos(b) >= 0 else -L_ / 2) - 0 * b, 0.016 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        poly = [((L_ / 2 if math.cos(b) >= 0 else -L_ / 2) + 0.017 * math.cos(b), 0.017 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        lk.prism(ccw(poly), yo - w_ / 2, yo + w_ / 2, 0)
    lme = lk.obj("link", [Mt["steel"]])
    rme = cyl_mesh("roller", 0.0145, -0.009, 0.009, 24); rme.materials.append(Mt["dsteel"])
    pme = cyl_mesh("pin", 0.006, -0.016, 0.016, 12); pme.materials.append(Mt["steel"])
    for j in range(NL):
        for s_ in (-1, 1):
            e = link(bpy.data.objects.new("lk", None)); e.rotation_mode = "XYZ"
            o = link(bpy.data.objects.new("lkm", lme)); o.parent = e; o.location = (L_ / 2, 0, 0)
            if j % 2: o.scale = (1, 1.75, 1)
            for me_ in (rme, pme): o = link(bpy.data.objects.new("lr", me_)); o.parent = e
            links.append((j, s_, e))
    spk = sprocket_mesh("spk").obj("sprocket", [Mt["dsteel"]]); sprs = []; near_spr = []
    for (cx, cz, nm) in ((XT1, H - RS, "top"), (XB0, -RS, "bot")):
        for s_ in (-1, 1):
            o = link(bpy.data.objects.new("spr_" + nm, spk)); o.location = (cx, s_ * 0.625, cz); sprs.append((nm, o))
            hub = link(bpy.data.objects.new("sprhub", cyl_mesh("sh", 0.09, -0.03, 0.03, 32))); hub.data.materials.append(Mt["steel"]); hub.location = (cx, s_ * 0.625, cz)
            if s_ < 0: near_spr += [o, hub]
        sh = link(bpy.data.objects.new("shaft", cyl_mesh("shf", 0.045, -0.66, 0.66, 32))); sh.data.materials.append(Mt["steel"]); sh.location = (cx, 0, cz)
    # ---- balustrades, skirts, cladding, handrails (near side = y < 0)
    Pw, _ = locus(lambda s: chain(s)[0], COMB_B - XB0 - 0.25, WORK_L - (XT1 - COMB_T) + 0.25, 400)
    up = np.tile([0.0, 1.0], (len(Pw), 1))
    near = []
    for s_ in (-1, 1):
        sk = sweep("skirt", Pw, up, s_ * 0.507 - 0.003, s_ * 0.507 + 0.003, TREAD[2] - 0.12, TREAD[2] + 0.11, Mt["skirt"])
        dk = sweep("deck", Pw, up, min(s_ * 0.504, s_ * 0.66), max(s_ * 0.504, s_ * 0.66), TREAD[2] + 0.11, TREAD[2] + 0.135, Mt["skirt"])
        cl = sweep("clad", Pw, up, min(s_ * 0.66, s_ * 0.68), max(s_ * 0.66, s_ * 0.68), -1.45, TREAD[2] + 0.135, Mt["clad"] if s_ < 0 else Mt["inner"])
        gl = sweep("glass", Pw, up, s_ * HR_Y - 0.006, s_ * HR_Y + 0.006, TREAD[2] + 0.135, TREAD[2] + HR_H - 0.02, Mt["glass"])
        if s_ < 0: near += [sk, dk, cl, gl]
    HP = hr_path(); hn = down_normals(HP)
    hrs = []
    for s_ in (-1, 1):
        for (yy0, yy1, d0, d1) in ((-0.040, 0.040, -0.018, 0.012), (-0.040, -0.028, 0.012, 0.030), (0.028, 0.040, 0.012, 0.030)):
            o = sweep("hrail", HP, -hn, s_ * HR_Y + yy0, s_ * HR_Y + yy1, d0, d1, Mt["rubber"], closed=True); hrs.append(o)
            if s_ < 0: near.append(o)
    # handrail seam marks (move with the handrail at the step speed)
    hl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(HP, axis=0), axis=1))]); HRL = hl[-1]
    seams = []
    for s_ in (-1, 1):
        for j in range(int(HRL / 0.75)):
            o = link(bpy.data.objects.new("seam", None)); m_ = link(bpy.data.objects.new("seamm", cyl_mesh("sm", 0.004, -0.041, 0.041, 8))); m_.data.materials.append(Mt["dsteel"]); m_.parent = o
            seams.append((j, s_, o))
            if s_ < 0: near.append(m_)
    # ---- landings: floor plates, comb plates (teeth in the grooves), studio floor, upper slab, wall
    zb, zt_ = TREAD[2], H + TREAD[2]
    y_first = -WID / 2 + (WID - (NRIB - 1) * RIB_P) / 2
    for (x0, x1, z, sgn) in ((-9.0, COMB_B, zb, -1), (COMB_T, 16.0, zt_, 1)):
        fp = Builder()
        fp.box(min(x0, x1) if sgn > 0 else x0, x1 if sgn < 0 else x1, -0.66, 0.66, z + 0.001, z + 0.012, 0)
        cb = Builder(); xc = x1 if sgn < 0 else x0       # comb line
        cb.box(xc - 0.06 if sgn < 0 else xc, xc if sgn < 0 else xc + 0.06, -0.50, 0.50, z + 0.004, z + 0.016, 0)
        for j in range(NRIB - 1):
            y = y_first + (j + 0.5) * RIB_P; tip = xc + 0.045 if sgn < 0 else xc - 0.045
            cb.prism(ccw([(xc, z + 0.016), (xc, z + 0.004), (tip, z - 0.004), (tip, z + 0.001)]), y - 0.0017, y + 0.0017, 0)
        link(bpy.data.objects.new("floorp", fp.obj("floorp", [Mt["floorp"]]))); link(bpy.data.objects.new("comb", cb.obj("comb", [Mt["comb"]])))
    sf = Builder(); sf.box(-14, COMB_B - 0.30, -8, 8, zb - 0.05, zb + 0.012, 0); sf.box(COMB_B - 0.30, COMB_B, -8, -0.66, zb - 0.05, zb + 0.012, 0); sf.box(COMB_B - 0.30, COMB_B, 0.66, 8, zb - 0.05, zb + 0.012, 0)
    link(bpy.data.objects.new("studio", sf.obj("studio", [Mt["studio"]])))
    pit = Builder(); pit.box(XB0 - 1.0, COMB_B + 0.6, -0.70, 0.70, -1.6, -1.55, 0); link(bpy.data.objects.new("pit", pit.obj("pit", [Mt["slab"]])))
    up_far = Builder(); up_far.box(COMB_T, 16, 0.70, 8, zt_ - 0.45, zt_ + 0.012, 0); link(bpy.data.objects.new("upf", up_far.obj("upf", [Mt["slab"]])))
    up_near = Builder(); up_near.box(COMB_T, 16, -8, -0.70, zt_ - 0.45, zt_ + 0.012, 0); un = link(bpy.data.objects.new("upn", up_near.obj("upn", [Mt["slab"]])))
    tops = Builder(); tops.box(COMB_T, 16, -0.70, 0.70, zt_ + 0.001, zt_ + 0.012, 0)
    wl = Builder(); wl.box(-14, 16, 3.6, 3.7, zb - 0.05, 7.5, 0); link(bpy.data.objects.new("wall", wl.obj("wall", [Mt["wall"]])))
    # ---- mug on a step (parented to the step)
    mp = [(0.0, 0.0), (0.040, 0.0), (0.042, 0.004), (0.043, 0.095), (0.038, 0.095), (0.037, 0.010), (0.0, 0.010)]
    bm = bmesh.new(); nseg = 48; rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / nseg), r * math.sin(2 * math.pi * k / nseg), z)) for k in range(nseg)] for r, z in mp]
    for i in range(len(mp) - 1):
        for k in range(nseg): j = (k + 1) % nseg; bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
    mme = bpy.data.meshes.new("mug"); bm.normal_update(); bm.to_mesh(mme); bm.free(); mme.materials.append(Mt["mug"])
    for p in mme.polygons: p.use_smooth = True
    mug = link(bpy.data.objects.new("mug", mme)); mug.parent = steps[MUG_STEP]; mug.location = (0.17, 0.18, TREAD[2])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0065, location=(0, 0, 0)); hd = bpy.context.active_object; hd.data.materials.append(Mt["mug"])
    hd.rotation_euler = (math.pi / 2, 0, 0); hd.location = (0.047, 0, 0.05); hd.parent = mug; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0372, depth=0.002, location=(0, 0, 0.078)); cf = bpy.context.active_object; cf.data.materials.append(Mt["coffee"]); cf.parent = mug
    mug.rotation_euler = (0, 0, math.radians(-35)); mugs = [mug, hd, cf]
    # ---- lights + camera
    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.visible_camera = False; o.visible_glossy = False; return o
    LK = [(alight(60, 1.2, (1.0, 0.96, 0.91)), Vv((-0.9, -1.1, 1.0))), (alight(24, 1.5, (0.93, 0.96, 1.0)), Vv((1.2, -0.9, 0.3))),
          (alight(30, 0.8, (1.0, 1.0, 1.0)), Vv((0.3, 1.1, 0.9)))]
    cam = rk.camera(sc, (0, -1, 0.3), (0, 0, 0.05), 40); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.02; cam.data.clip_end = 60; cam.data.dof.use_dof = True
    for st in steps: st.rotation_mode = "XYZ"

    def aim(loc, tgt):
        d_ = Vv(tgt) - Vv(loc); zc_ = -d_.normalized(); xc = Vv((0, 0, 1)).cross(zc_).normalized(); yc_ = zc_.cross(xc)
        return Matrix((xc, yc_, zc_)).transposed().to_quaternion()

    def update(t, f):
        for k, st in enumerate(steps):
            A, ph = step_pts(k, t); st.location = (A[0], 0.0, A[1]); st.rotation_euler = (0, ph, 0)
            roll = (k * P + SPEED * t) / WHR
            for e in wheels[k]: e.rotation_euler = (0, roll, 0)
        for (j, s_, e) in links:
            s = j * P / 3 + SPEED * t + S0; a = chain(s)[0]; b = chain(s + P / 3)[0]
            e.location = (a[0], s_ * 0.625, a[1]); e.rotation_euler = (0, -math.atan2(b[1] - a[1], b[0] - a[0]), 0)
        for nm, o in sprs:
            o.rotation_euler = (0, (SPEED * t + S0 - WORK_L) / RS if nm == "top" else math.pi + (SPEED * t + S0 - 2 * WORK_L - math.pi * RS) / RS, 0)
        for (j, s_, o) in seams:
            u = (j * 0.75 + SPEED * t) % HRL; i = int(np.searchsorted(hl, u)) % len(HP); o.location = (HP[i][0], s_ * HR_Y, HP[i][1])
        cut = cutaway(t); sc.cycles.samples = SPP_SIDE if cut else 1     # side views 2 spp (fine tread ribs at grazing angles), front views 1 spp
        for o in near: o.hide_render = cut
        un.hide_render = cut
        for o in near_spr: o.hide_render = floor_cut(t)          # near-side sprocket cut away in the turnaround shot (far one stays)
        for o in mugs: o.hide_render = not mug_on(t)
        (loc, tgt), lens = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        dist = (Vv(tgt) - Vv(loc)).length; cam.data.dof.focus_distance = dist; cam.data.dof.aperture_fstop = 16.0
        for i_, (o, off) in enumerate(LK):
            k_ = max(0.25, dist / 0.55); o.location = Vv(tgt) + off * k_; rk.look_at(o, tgt)
            o.data.size = (1.2, 1.5, 0.8)[i_] * k_; o.data.energy = (85, 16, 38)[i_] * k_ * k_
        sc.frame_set(f)
    return sc, update, dict(cam=cam)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    t_b = time.time(); sc, update, _ = build(res, spp); print("build", round(time.time() - t_b, 1), "s", flush=True)
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
