"""SQUARE-HOLE DRILL — Campus Atlas Europe Instagram Reel, 22 Dec 2026 17:00. Real 3D, Blender Cycles; every part is placed per frame from geom.py / motion.py.
World unit = 2 mm. python3 scene.py still t1,t2 OUT [spp] [WxH] | python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "differential")]
from kit3d import *
import geom as G
from motion import *
from shapely.geometry import Polygon, box as sbox, Point, LineString
from shapely.ops import unary_union
from shapely.affinity import rotate as srot, translate as stra
def parts(p): return [q for q in getattr(p, "geoms", [p]) if q.geom_type == "Polygon" and q.area > 1e-3]
def prism_data(poly, z0, z1):
    vs, fs = [], []
    for p in parts(poly):
        loops = [list(p.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in p.interiors]; b = len(vs); n = sum(map(len, loops)); flat = [q for l in loops for q in l]
        vs += [(x, y, z0) for x, y in flat] + [(x, y, z1) for x, y in flat]; o = b
        for l in loops:
            m = len(l); fs += [(o + i, o + (i + 1) % m, o + n + (i + 1) % m, o + n + i) for i in range(m)]; o += m
        for tr in tessellate_polygon([[V((x, y, 0)) for x, y in l] for l in loops]): fs += [tuple(b + i for i in tr), tuple(b + n + i for i in reversed(tr))]
    return vs, fs
def prism(name, poly, z0, z1, m, parent=None): vs, fs = prism_data(poly, z0, z1); return mesh(name, vs, fs, m, parent, split=30)
def rsq(h, r=1.2): return sbox(-h + r, -h + r, h - r, h - r).buffer(r, 8)
HOLE = Polygon(G.hole(720)); SQ = sbox(-5, -5, 5, 5)
ZB = -14.0; GZ0, GZ1 = 13.0, 17.0
def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"; sc.cycles.glossy_bounces = 3
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.10); ST = brushed("steel", (0.74, 0.75, 0.78), 0.24, (0.4, 9, 9)); TI = brushed("titan", (0.36, 0.38, 0.43), 0.32, (0.5, 3, 3))
    SH = brushed("shank", (0.62, 0.64, 0.69), 0.22, (5, 5, 0.3)); AL = brushed("alu", (0.50, 0.52, 0.57), 0.30, (0.35, 7, 1)); SEC = brushed("sec", (0.34, 0.16, 0.66), 0.36, (0.5, 5, 5)); DK = rk.material("dark", (0.035, 0.035, 0.042), 0.85, 0.26)
    BOT = rk.material("bot", (0.16, 0.17, 0.20), 1, 0.34); CUT = brushed("cutm", (0.82, 0.83, 0.87), 0.24, (6, 0.6, 0.5))
    CM, VM, EMt = rk.material("cm", (0.0, 0.62, 0.85), 1, 0.2), rk.material("vm", (0.42, 0.14, 0.88), 1, 0.2), rk.material("em", (0.0, 0.70, 0.36), 1, 0.2)
    CE, VE, EE, WE = emis("ce", CYAN, 1.0), emis("ve", (0.36, 0.06, 0.95), 1.5), emis("ee", EMERALD, 1.0), emis("we", (0.75, 0.82, 1), 0.6)
    PAN = emis("pan", (0.0, 0.55, 0.30), 0.55)
    fl = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.10)); fl.scale = (30, 30, 1); fl.location.z = ZB
    # ------------------------------------------------ work piece: whole and cut open, hole = path of the drill tips
    WK, WC = empty("WK"), empty("WC"); out = rsq(12.5, 1.0); back = sbox(-20, 0, 20, 20)
    def edgef(p, z, m, par, w=0.16): return prism("edge", p.buffer(w / 2).difference(p.buffer(-w / 2)), z - 0.05, z + 0.05, m, par)
    prism("blk", out.difference(HOLE), ZB + 0.8, 0, AL, WK); prism("bc", out.buffer(-0.05).difference(HOLE), ZB + 0.02, ZB + 0.8, DK, WK); edgef(out.buffer(0.02), -0.6, CE, WK); edgef(out.buffer(0.02), ZB + 1.6, VE, WK)
    prism("blk2", out.difference(HOLE).intersection(back), ZB + 0.8, 0, AL, WC); prism("bc2", out.difference(HOLE).intersection(back), ZB + 0.02, ZB + 0.8, DK, WC)
    for q in parts(out.difference(HOLE).intersection(sbox(-20, 0, 20, 0.12))): prism("sec", stra(q, 0, -0.13), ZB + 0.8, -0.0, SEC, WC)
    PL, PC = prism("plug", HOLE.buffer(0.01), -1, 0, BOT), prism("plugc", HOLE.buffer(0.01).intersection(back), -1, 0, SEC)
    # ------------------------------------------------ drill: fluted cutter with three tips, Reuleaux shank, flange, tongue
    DR = empty("DR"); cut = G.fluted(); R0 = Polygon(G.outline(0, 40)); ins = [cut.intersection(Point(*p).buffer(1.35, 24)) for p in G.tips(0)]
    TIPS = empty("TIPS", DR); prism("cut", cut.difference(unary_union(ins).buffer(0.001)), 0.12, 10, CUT, TIPS)
    for q in ins: prism("ins", q, 0, 10, EMt, TIPS)
    SK = empty("SK", DR); prism("shank", R0, 10, 32, SH, SK)
    for k in range(3):
        a = math.radians(180 + 120 * k); prism("inl", R0.buffer(0.06).difference(R0.buffer(-0.1)).intersection(Point(4.23 * math.cos(a), 4.23 * math.sin(a)).buffer(0.55)), 11, 31, VE if k == 0 else WE, SK)
    lathe("flan", [(32, 0.01), (32, 3.9), (32.4, 4.1), (33.0, 4.1), (33.0, 0.01)], CH, "z", 80, SK); prism("tong", sbox(-3.95, -0.55, 3.95, 0.55), 33.0, 33.85, EMt, SK)      # tongue along local x
    MD = empty("MD"); d4 = Point(0, 0).buffer(4.2, 48); sx, sy = sbox(-9, -0.57, 9, 0.57), sbox(-0.57, -9, 0.57, 9)
    prism("m1", d4.difference(sx), 0, 0.9, VM, MD); prism("m2", d4, 0.9, 1.3, VM, MD); prism("m3", d4.difference(sy), 1.3, 2.2, VM, MD); edgef(d4, 1.1, VE, MD)
    SP = empty("SP"); prism("tong2", sbox(-0.55, -3.95, 0.55, 3.95), 0, 0.85, CM, SP); lathe("hub", [(0.85, 0.01), (0.85, 4.1), (1.9, 4.1), (2.3, 3.9), (2.3, 2.3), (22, 2.3), (22, 0.01)], CH, "z", 80, SP)
    lathe("sr", [(4.6, 2.28), (4.6, 2.6), (5.2, 2.6), (5.2, 2.28)], CE, "z", 80, SP); box((0.5, 0.3, 9), (0, -2.32, 11), CE, bev=0.05, parent=SP)
    # ------------------------------------------------ square guide on two rear columns
    GD, GC, GO = empty("GD"), empty("GC"), empty("GO"); go, gh = rsq(8.6, 1.4), SQ.buffer(0.03, join_style=2)
    prism("g", go.difference(gh), GZ0, GZ1, TI, GD); prism("g2", go.difference(gh).intersection(back), GZ0, GZ1, TI, GC)
    for q in parts(go.difference(gh).intersection(sbox(-20, 0, 20, .12))): prism("gs", stra(q, 0, -0.13), GZ0, GZ1, SEC, GC)
    ring = gh.buffer(0.35, join_style=2).difference(gh)
    for z in (GZ0 - 0.06, GZ1): prism("gr", ring, z, z + 0.06, CE, GD); prism("gr2", ring.intersection(back), z, z + 0.06, CE, GC)
    for s in (-1, 1): cyl(1.0, 34, (s * 9.4, 10.4, 3), CH, 40, (0, 0, 0), 0.1, GO); box((3.6, 5.2, 3.0), (s * 8.6, 9.2, (GZ0 + GZ1) / 2), TI, bev=0.3, parent=GO); torus(1.05, 0.13, (s * 9.4, 10.4, 5), VE, GO, (0, 0, 0), 48)
    # ------------------------------------------------ chips: ballistic flight in slow motion (g scaled by SLOW^2)
    rnd = random.Random(4); CHP = []; g = 9.81 * 1000 / G.MM * SLOW**2
    for i in range(54):
        m = lathe("chip", [(-0.16, 0.30), (0.16, 0.26), (0.16, 0.31), (-0.16, 0.35)], ST if i % 3 else CH, "x", 16, None, 0, rnd.uniform(2.6, 5.2)); m.rotation_mode = "XYZ"
        tb = F_ + 1.27 + (DUR - F_ - 1.27 + 0.92) * i / 54; p = phi(tb % DUR); c = G.centre(p); tp = G.tips(p)[i % 3]; x, y = c[0] + tp[0], c[1] + tp[1]; a = math.atan2(y, x) + rnd.uniform(-.7, .3); v = rnd.uniform(9, 30)
        CHP.append((m, tb, (x * 1.0, y * 1.0, 0.1), (v * math.cos(a), v * math.sin(a), rnd.uniform(26, 58)), [rnd.uniform(-14, 14) for _ in range(3)]))
    # ------------------------------------------------ B: three circles
    BG = empty("BG"); RG = []; T90 = G.tips(90)
    for k, m in enumerate((CE, VE, WE)):
        RG.append([lathe("ring", [(-0.16, 9.88), (0.16, 9.88), (0.16, 10.12), (-0.16, 10.12)], m, "z", 40, BG, 2 * PI * j / 48, 2 * PI * (j + 1) / 48) for j in range(48)])
        for o in RG[-1]: o.location = (*T90[k], 0.3); 
        cyl(0.42, 0.5, (*T90[k], 0.3), m, 32, (0, 0, 0), parent=BG)
    BP = empty("BP", BG); prism("rp", Polygon(G.outline(90, 40)).buffer(-0.14), 0, 5, CUT, BP); prism("rpe", Polygon(G.outline(90, 40)).buffer(-0.10).difference(Polygon(G.outline(90, 40)).buffer(-0.38)), 5.0, 5.08, EE, BP)
    # ------------------------------------------------ C: width test, straight triangle against Reuleaux triangle
    CG = empty("CG"); LN = []
    for y0, shp, m, e in ((10.5, Polygon(G.tips(0)), CM, CE), (-9.5, R0, EMt, EE)):
        L = empty("L", CG); L.location.y = y0; box((40, 2.4, 0.9), (4, 0, 0.45), TI, bev=0.15, parent=L)
        for k in range(29): box((0.10, 0.9 if k % 5 else 1.7, 0.05), (-10 + k, -1.2 + (0.45 if k % 5 else 0.85), 0.93), WE, bev=0.01, parent=L)
        j0 = empty("j0", L); j1 = empty("j1", L)
        for j, s in ((j0, -1), (j1, 1)):
            box((1.7, 12.5, 3.2), (s * 0.85, 0, 2.7), CH, bev=0.18, parent=j); box((3.4, 3.4, 1.5), (s * 1.9, 0, 2.0), ST, bev=0.2, parent=j); box((0.25, 12.0, 0.08), (s * 0.3, 0, 4.33), e, bev=0.02, parent=j)
        S_ = empty("S", L); prism("s", shp, 1.05, 4.0, m, S_); prism("s2", shp.buffer(-0.55).difference(shp.buffer(-0.85)), 4.0, 4.06, WE, S_); cyl(0.5, 0.5, (0, 0, 4.1), CH, 32, (0, 0, 0), parent=S_)
        LN.append((j0, j1, S_))
    # ------------------------------------------------ D: plate from above, light panel under it, growing hole, centre path
    DG = empty("DG"); do = rsq(8.2, 1.0); prism("pan", do.buffer(-0.4), -2.6, -2.5, PAN, DG); edgef(do, 0.02, VE, DG); prism("sqr", SQ.buffer(0.15, join_style=2).difference(SQ.buffer(0.03, join_style=2)), 0.0, 0.05, CE, DG)
    PLT = link(bpy.data.objects.new("plt", bpy.data.meshes.new("plt")), DG); PLT.data.materials.append(AL); cache = {"i": 0, "u": None}
    TRL = [bar(VE, 0.10) for _ in range(120)]
    for o in TRL: o.parent = DG
    CDOT = cyl(0.30, 0.3, (0, 0, 0), VE, 32, (0, 0, 0), parent=DG); full = do.difference(HOLE)
    def plate(t):
        n = min(240, int(-(phi(t) - phi(C_)) / 0.5)); at = lambda i: (lambda p: stra(Polygon(G.outline(p, 24)), *G.centre(p)))(phi(C_) - 0.5 * i)
        if n >= 240: p = full
        else:
            if cache["u"] is None or cache["i"] > n: cache["u"], cache["i"] = at(0), 0
            if n > cache["i"]: cache["u"] = unary_union([cache["u"]] + [at(i) for i in range(cache["i"] + 1, n + 1)]); cache["i"] = n
            p = do.difference(cache["u"].buffer(0.004))
        vs, fs = prism_data(p, -1.6, 0); PLT.data.clear_geometry(); PLT.data.from_pydata(vs, [], fs); PLT.data.update()
    # ------------------------------------------------ F: ideal square and the metal left in the corners
    FG = empty("FG"); prism("ideal", SQ.buffer(0.07, join_style=2).difference(SQ.buffer(-0.01, join_style=2)), 0.0, 0.05, CE, FG); prism("corn", SQ.difference(HOLE), 0.0, 0.04, VE, FG)
    # ------------------------------------------------ lights and camera
    def Lt(loc, en, size, col, tgt=(0, 0, 2)): o = rk.area_light(sc, loc, en, size, tgt); o.data.color = col; o.visible_camera = False; return o
    WS = [Lt((-46, -30, 36), 42000, 14, CYAN), Lt((48, -26, 30), 46000, 14, (0.60, 0.33, 1.0)), Lt((4, -58, 56), 52000, 30, (1, 1, 1)), Lt((0, 6, 78), 42000, 40, (0.95, 0.97, 1)), Lt((-24, 56, 40), 40000, 28, (0.85, 0.93, 1)), Lt((52, 36, 18), 26000, 18, EMERALD)]
    INH = Lt((0, 0, 9), 500, 5, (0.85, 0.95, 1), (0, 0, -5))
    KEY = Lt((0, 0, 0), 9000, 12, (1, 1, 1)); KEY.rotation_mode = "QUATERNION"; BASE = [o.data.energy for o in WS]
    lc = bpy.data.collections.new("nofloor")
    for o in sc.collection.objects:
        if o.type == "MESH" and o is not fl: lc.objects.link(o)
    for o in WS[2:6] + [KEY]: o.light_linking.receiver_collection = lc
    cam = rk.camera(sc, (0, -60, 0), (0, 0, 0), lens=40); cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.clip_end = 3000; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    H0 = (-34, 30, 58, 2.0)                                            # hook pose: azimuth, elevation, distance, target height
    def camera(t):                                                    # location, target, focus, f-stop
        if t < A_: k = seg(t, 0.25, A_ + .2); c = V((0, 0, lerp(H0[3], 0.2, k))); return polar(lerp(H0[0], -16, k), lerp(H0[1], 47, k), lerp(H0[2], 50, k), c), c, V((0, -4, 1)), 6
        if t < B_: k = (t - A_) / (B_ - A_); c = V((0, 0, lerp(0.5, 2, k))); return polar(lerp(-24, 16, smooth(k)), lerp(72, 52, smooth(k)), lerp(70, 63, smooth(k)), c), c, V((0, 0, 3)), 8
        if t < C_: k = (t - B_) / (C_ - B_); c = V((1.0, -0.6, 1)); return polar(lerp(-14, 10, smooth(k)), lerp(58, 68, k), lerp(65, 60.5, k), c), c, V((0, 0, 3)), 9
        if t < D_: k = (t - C_) / (D_ - C_); q = seg(t, C_ + 1.9, C_ + 3.1); c = V((0, 0, 0)); return polar(lerp(-26, 18, k), lerp(64, 76, k), lerp(lerp(45, 40, k), 27, q), c), c, V((0, 0, 0.6)), 8
        if t < E_: k = (t - D_) / (E_ - D_); q = seg(t, D_ + 1.0, D_ + 2.3); c = V((0, 0, lerp(33, 7.5, q))); return polar(lerp(-34, 14, k), lerp(20, 15, q), lerp(52, 66, q), c), c, V((0, -3, c.z)), 8
        if t < F_: k = (t - E_) / (F_ - E_); q = seg(t, E_ + 1.35, E_ + 2.5); c = V((lerp(0, 4.3, q), lerp(0, 4.3, q), lerp(-1.5, 0, q))); return polar(lerp(-22, 24, k), lerp(50, 62, k), lerp(lerp(50, 44, k), 12.5, q), c), c, V((lerp(0, 4.3, q), lerp(-4, 4.3, q), 0)), 8
        w = seg(t, F_, DUR); c = V((0, 0, lerp(6, H0[3], w))); return polar(lerp(26, H0[0], w), lerp(26, H0[1], w), lerp(72, H0[2], w), c), c, V((0, -4, 1)), 6
    def show(o, on):
        if o.type == "MESH": o.hide_render = not on
        for c in o.children: show(c, on)
    def update(t):
        p = phi(t); cx, cy = G.centre(p); drill = t < A_ or t >= F_; b, c_, d_, e_, f_ = A_ <= t < B_, B_ <= t < C_, C_ <= t < D_, D_ <= t < E_, E_ <= t < F_; r = math.radians(p); z = zd(t)
        for o, on in ((WK, drill or f_), (PL, drill or f_), (WC, e_), (PC, e_), (TIPS, drill or d_ or e_), (SK, drill or e_), (MD, drill or e_), (SP, drill or e_), (GD, drill), (GC, e_), (GO, drill or e_), (BG, b), (CG, c_), (DG, d_), (FG, f_)): show(o, on)
        fl.location.z = -4.0 if d_ else 0.0 if b or c_ else ZB
        h = depth(t); 
        for o in (PL, PC): o.location.z = -h; o.scale.z = (-ZB - 0.9 - h)
        DR.location = (cx, cy, 0.25 if d_ else z); DR.rotation_euler.z = r; TIPS.scale.z = 0.14 if d_ else 1
        ex = explode(t); u = V((-math.sin(r), math.cos(r), 0)); P = u * (cx * u.x + cy * u.y); MD.location = (P.x, P.y, z + 33.0 + 4.2 * ex); SP.location = (0, 0, z + 34.35 + 9.0 * ex); MD.rotation_euler.z = SP.rotation_euler.z = r
        tt = t if t < A_ else t if t >= F_ else None
        for m, tb, x0, v, w in CHP:
            tau = -1 if tt is None else (tt - tb if tt >= F_ else tt + DUR - tb); m.hide_render = tau <= 0 or (t < F_ and t >= A_)
            if m.hide_render: continue
            pos = lambda s: (x0[0] + v[0] * s, x0[1] + v[1] * s, x0[2] + v[2] * s - g * s * s / 2)
            s1 = (v[2] + math.sqrt(v[2]**2 + 2 * g * (x0[2] - 0.3))) / g if x0[2] > 0.3 else 2 * v[2] / g; X = pos(s1); over = max(abs(X[0]), abs(X[1])) < 12.4 and not (max(abs(X[0]), abs(X[1])) < 5.2)
            s2 = (v[2] + math.sqrt(v[2]**2 + 2 * g * (x0[2] - ZB - 0.35))) / g; end = s1 if over else s2; s = min(tau, end); X = pos(s); m.location = (X[0], X[1], max(X[2], 0.32) if over else X[2]); m.rotation_euler = [q * s for q in w]
        if b:
            for k in range(3):
                q = seg(t, A_ + 0.10 + 0.32 * k, A_ + 0.95 + 0.32 * k) * 48
                for j, o in enumerate(RG[k]): o.hide_render = j >= q
            q = seg(t, A_ + 1.75, A_ + 2.45); BP.location.z = -5.2 + 5.6 * q; show(BP, q > 0)
        if c_:
            a0, a1 = G.tri_width(p); L = LN[0]; L[0].location.x = -5; L[1].location.x = -5 + a1 - a0; L[2].location = (-5 - a0, 0, 0); L[2].rotation_euler.z = r
            L = LN[1]; L[0].location.x = -5; L[1].location.x = 5; L[2].location = (cx, 0, 0); L[2].rotation_euler.z = r
        if d_:
            plate(t); CDOT.location = (cx, cy, 1.95); n = int(min(120, (phi(C_) - p) / 1.0))
            for i, o in enumerate(TRL):
                o.hide_render = i >= n
                if i < n:
                    s0, s1 = V((*G.centre(phi(C_) - i), 1.9)), V((*G.centre(phi(C_) - i - 1), 1.9)); dd = s1 - s0; o.location = s0; o.rotation_quaternion = dd.to_track_quat("Z", "Y"); o.scale = (1, 1, dd.length * 1.15)
        INH.hide_render = not (f_ or 1.2 < t < A_); INH.data.energy = 260 * (1 if f_ else seg(t, 1.2, 2.0))
        loc, tgt, foc, fs = camera(t); cam.location = loc; q = -(tgt - loc).normalized(); x = V((0, 0, 1)).cross(q).normalized(); y = q.cross(x); cam.rotation_quaternion = Matrix((x, y, q)).transposed().to_quaternion()
        f = 0.33 if c_ else 0.45 if f_ else 0.55 if d_ else 0.8 if b else 1.0
        for o, q0 in zip(WS, BASE): o.data.energy = q0 * f
        KEY.hide_render = not (e_ or t >= F_ or t < A_); dl = (tgt - loc).length; KEY.location = loc + x * (-0.16 * dl) + y * 0.10 * dl; KEY.rotation_quaternion = (tgt - KEY.location).to_track_quat('-Z', 'Y'); KEY.data.energy = (dl / 60)**2 * (38000 if e_ else 9000 * (seg(t, F_, F_ + .1) if t >= F_ else 1))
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
