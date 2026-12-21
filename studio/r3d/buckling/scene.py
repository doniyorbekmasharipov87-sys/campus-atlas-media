"""Buckling Short: Blender Cycles scene (cm). python3 scene.py still t,t OUT [spp] [WxH] | python3 scene.py f0 f1 OUT [spp] [WxH] [step]"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "differential")]
from kit3d import *
import geom as G
from motion import *
RR, Z0, LL = G.DIA * 50, 16.0, 100.0                              # rod radius, height of the lower ball centre, long rod
NR, NA = 121, 28; PH_ = np.linspace(0, 2 * PI, NA, endpoint=False)
def build(res, spp):
    sc = rk.scene(res, spp, FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.cycles.glossy_bounces = 3; sc.cycles.seed = 0; sc.cycles.use_animated_seed = True
    CH = rk.material("ch", (0.86, 0.87, 0.90), 1, 0.09); ST = brushed("st", (0.62, 0.63, 0.66), 0.24, (1, 1, 30)); TI = brushed("ti", (0.33, 0.34, 0.37), 0.30, (0.6, 14, 14)); DK = rk.material("dk", (0.05, 0.052, 0.06), 1, 0.30)
    VM, EM_, CM = rk.material("vm", (0.30, 0.10, 0.62), 1, 0.20), rk.material("em", (0.02, 0.62, 0.34), 1, 0.20), rk.material("cm", (0.03, 0.52, 0.66), 1, 0.20)
    CO = rk.material("co", (0.10, 0.105, 0.125), 1, 0.16)
    CE, VE, EE = emis("ce", CYAN, 5), emis("ve", VIOLET, 7), emis("ee", EMERALD, 5)
    fl = rk.floor(rk.material("fl", (0.012, 0.012, 0.015), 0.0, 0.10)); fl.scale = (60, 60, 1)
    # rod material: bright ground steel + stress colour from the vertex attribute (only used in the "why" shot)
    RM = rk.material("rod", (0.92, 0.93, 0.96), 1, 0.20); nt = RM.node_tree; b = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "sig"
    nt.links.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    def rod(name, l):
        me = bpy.data.meshes.new(name); fs = [(i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j) for i in range(NR - 1) for j in range(NA)] + [tuple(range(NA)), tuple((NR - 1) * NA + j for j in range(NA))]
        me.from_pydata([(0, 0, i) for i in range(NR * NA)], [], fs); me.materials.append(RM); me.attributes.new("sig", "FLOAT_COLOR", "POINT")
        for p in me.polygons: p.use_smooth = len(p.vertices) == 4
        o = link(bpy.data.objects.new(name, me)); o["l"] = l; return o
    def shape(o, X, Z, TH, glow=0.0):
        """Tube along the centre line (X, Z) with tangent angle TH from vertical; glow = colour gain of the bending stress."""
        c, s = np.cos(PH_), np.sin(PH_); n = np.stack([np.cos(TH), 0 * TH, -np.sin(TH)], 1)               # sideways normal in the bending plane
        P = np.stack([X, 0 * X, Z], 1)[:, None, :] + RR * (c[None, :, None] * n[:, None, :] + s[None, :, None] * np.array([0, 1.0, 0])[None, None, :])
        o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); sg = X[:, None] * c[None, :] / (G.AL * 100) * glow; col = np.zeros((NR, NA, 4), np.float32); col[..., 3] = 1
        col[..., :3] = np.clip(sg, 0, None)[..., None] * np.array((0.0, 0.55, 1.0)) * 1.6 + np.clip(-sg, 0, None)[..., None] * np.array((0.45, 0.02, 1.0)) * 2.6
        o.data.attributes["sig"].data.foreach_set("color", col.ravel()); o.data.update()
    # ---------------------------------------------------------------- one press; everything hangs on root R, moving head on H
    def press(x0, l, accent, acc_m):
        R = empty("R"); R.location.x = x0; H = empty("H", R); ztop = Z0 + 100 + 30
        box((50, 36, 5), (0, 4, 2.6), DK, bev=0.7, parent=R); box((44, 30, 2.2), (0, 4, 6.0), TI, bev=0.4, parent=R); box((44.2, 0.4, 0.45), (0, -14.1, 2.7), accent, bev=0.1, parent=R)
        for sx in (-1, 1):
            for y in (-8, 16): cyl(1.3, 1.1, (sx * 19.5, y, 7.5), CH, 6, (0, 0, 0), 0.14, R); cyl(0.6, 1.2, (sx * 19.5, y, 8.1), ST, 20, (0, 0, 0), 0.08, R)
            cyl(2.0, ztop - 5, (sx * 17, 13, 5 + (ztop - 5) / 2), CO, 48, (0, 0, 0), parent=R); cyl(3.3, 4.5, (sx * 17, 13, 9), ST, 48, (0, 0, 0), 0.4, R)
            for k in range(1, 10): torus(2.03, 0.10, (sx * 17, 13, Z0 + 10 * k), VM if k != 5 else EM_, R, (0, 0, 0), 48)
        cyl(6.0, 3.0, (0, 0, 8.4), ST, 64, (0, 0, 0), 0.4, R); cyl(6.05, 0.35, (0, 0, 9.0), accent, 64, (0, 0, 0), parent=R); cyl(3.6, 4.6, (0, 0, 11.6), CH, 64, (0, 0, 0), 0.5, R)
        cup = lambda s: [(s * 2.6, 0.01), (s * 2.6, 3.0), (s * 0.3, 2.55), (s * 0.1, 2.0), (s * 1.0, 1.5), (s * 1.85, 0.01)]
        lathe("cup", cup(-1), TI, "z", 64, R).location.z = Z0; lathe("cup2", cup(1), TI, "z", 64, H)
        # moving head: z = 0 at the upper ball centre
        cyl(3.4, 3.0, (0, 0, 4.0), CH, 64, (0, 0, 0), 0.4, H); cyl(5.4, 4.6, (0, 0, 7.6), ST, 64, (0, 0, 0), 0.4, H); cyl(5.46, 0.5, (0, 0, 7.6), accent, 64, (0, 0, 0), parent=H)
        box((44, 26, 6.5), (0, 6.5, 13.2), TI, bev=0.6, parent=H); box((38, 0.4, 0.5), (0, -6.6, 13.2), accent, bev=0.1, parent=H)
        for sx in (-1, 1):
            cyl(3.5, 9.5, (sx * 17, 13, 13.2), ST, 48, (0, 0, 0), 0.4, H)
            for y in (-3, 4): cyl(0.95, 0.9, (sx * 12, y, 16.7), CH, 6, (0, 0, 0), 0.1, H)
        cyl(3.0, 110, (0, 3, 16 + 55), CH, 64, (0, 0, 0), parent=H)                       # ram (slides through the top beam)
        box((48, 30, 8), (0, 6, ztop + 4), DK, bev=0.8, parent=R); cyl(6.5, 100, (0, 3, ztop + 58), TI, 64, (0, 0, 0), 0.5, R); cyl(7.4, 3, (0, 3, ztop + 9.5), CH, 64, (0, 0, 0), 0.4, R)
        o = rod("rod", l); o.parent = R; B = []
        for w in (0, 1):                                                                   # ball + ferrule turn with the rod end
            e = empty("end", R); bpy.ops.mesh.primitive_uv_sphere_add(radius=1.6, segments=40, ring_count=24); q = bpy.context.active_object; bpy.ops.object.shade_smooth(); q.data.materials.append(CH); q.parent = e
            d = 1 if w == 0 else -1; cyl(1.05, 3.6, (0, 0, d * 3.0), acc_m, 40, (0, 0, 0), 0.15, e); cyl(1.12, 0.5, (0, 0, d * 4.2), CH, 40, (0, 0, 0), 0.1, e); B.append(e)
        def pose(a, S=0.0, glow=0.0):                                                      # a, S in m
            if S > 0:                                                                      # held in the middle: two exact half rods, mirrored, pinned at the ring
                s, x, z, th = G.curve(l / 100, 0) if S < 1e-6 else (None,) * 4; s2, x2, z2, t2 = G.curve(l / 200, S, NR // 2 + 1); X = np.concatenate([x2, -x2[1:]]) * 100; Z = np.concatenate([z2, z2[-1] + z2[1:]]) * 100; TH = np.concatenate([t2, -t2[1:]])
            else: s, x, z, TH = G.curve(l / 100, a, NR); X, Z = x * 100, z * 100
            shape(o, X, Z + Z0, TH, glow); B[0].location = (0, 0, Z0); B[1].location = (0, 0, Z0 + Z[-1]); B[0].rotation_euler.y = TH[0]; B[1].rotation_euler.y = TH[-1]; H.location.z = Z0 + Z[-1]; return Z[NR // 2] + Z0, Z[-1] + Z0
        return R, pose
    P1, pose1 = press(0, LL, CE, CM); P2, pose2 = press(56, LL / 2, EE, EM_)
    # ---------------------------------------------------------------- load line + lever arm
    LINE = bar(emis("ll", CYAN, 3.0), 0.16); AR = bar(emis("ar", (0.62, 0.25, 1.0), 4), 0.26); AT = cone(AR.data.materials[0], 0.85, 2.2)
    # ---------------------------------------------------------------- ring: two half rings on arms, closing round the middle
    RG = []
    for sx in (-1, 1):
        e = empty("jaw"); a0 = 0 if sx > 0 else PI; lathe("half", [(-1.1, 0.62), (-1.1, 2.0), (1.1, 2.0), (1.1, 0.62)], EM_, "z", 48, e, -PI / 2 + a0, PI / 2 + a0); lathe("glow", [(-0.28, 1.9), (-0.28, 2.12), (0.28, 2.12), (0.28, 1.9)], EE, "z", 48, e, -PI / 2 + a0 + .02, PI / 2 + a0 - .02)
        box((13.5, 1.5, 1.5), (sx * 8.6, 0, 0), TI, bev=0.2, parent=e); cyl(0.55, 9, (sx * 14.5, 5.5, 0), CH, 24, FY, 0, e); RG.append(e)
    CLP = [cyl(3.0, 3.4, (sx * 17, 13, 0), ST, 48, (0, 0, 0), 0.35) for sx in (-1, 1)]
    # ---------------------------------------------------------------- crane mast (generic): 4 legs, a brace between every pair of nodes
    CR = empty("CR"); W, HN, NL = 7.0, 11.0, 14; BM = []
    def tube(p, q, r, m, par): o = bar(m, r); d = V(q) - V(p); o.location = p; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (1, 1, d.length); o.parent = par; return o
    cor = [(-W, -W), (W, -W), (W, W), (-W, W)]
    for x, y in cor: tube((x, y, 0), (x, y, HN * NL), 0.75, ST, CR); box((4, 4, 1.4), (x, y, 0.8), DK, bev=0.2, parent=CR)
    for k in range(NL):
        m = rk.material(f"br{k}", (0.03, 0.55, 0.32), 1, 0.25); bb = m.node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Color"].default_value = (*EMERALD, 1); BM.append(bb)
        for i in range(4):
            (x, y), (u, v) = cor[i], cor[(i + 1) % 4]; a, c = ((x, y), (u, v)) if (k + i) % 2 else ((u, v), (x, y)); tube((*a, HN * k), (*c, HN * (k + 1)), 0.38, m, CR); tube((x, y, HN * (k + 1)), (u, v, HN * (k + 1)), 0.36, CH, CR)
    top = HN * NL; box((17, 17, 3), (0, 0, top + 1.5), DK, bev=0.4, parent=CR); cyl(7, 3, (0, 0, top + 4.5), CH, 64, (0, 0, 0), 0.3, CR); box((9, 8, 11), (-4, -9, top + 11), TI, bev=0.6, parent=CR); box((7.4, 0.3, 5), (-4, -13.1, top + 12.5), CE, bev=0.05, parent=CR)
    zj = top + 8
    for y in (-3.5, 3.5): tube((-42, y, zj), (110, y, zj), 0.5, ST, CR)
    tube((-10, 0, zj + 8), (108, 0, zj + 7), 0.5, ST, CR); nj = 14
    for i in range(nj):
        x = -4 + 8 * i
        for y in (-3.5, 3.5): tube((x, y, zj), (x + 4, 0, zj + 7.8), 0.26, EM_, CR); tube((x + 4, 0, zj + 7.8), (x + 8, y, zj), 0.26, EM_, CR)
    tube((0, 0, zj), (0, 0, zj + 24), 0.8, ST, CR); tube((0, 0, zj + 24), (70, 0, zj + 7.4), 0.2, CH, CR); tube((0, 0, zj + 24), (-38, 0, zj + 1), 0.2, CH, CR); box((10, 8, 12), (-36, 0, zj - 6), DK, bev=0.5, parent=CR)
    HK = empty("HK", CR); box((5, 8, 2), (0, 0, zj - 1.6), DK, bev=0.3, parent=HK); tube((0, 0, zj - 60), (0, 0, zj), 0.16, CH, HK); box((16, 9, 5), (0, 0, zj - 63), VM, bev=0.3, parent=HK)
    # ---------------------------------------------------------------- lights
    def Lt(loc, en, size, col, tgt=(0, 0, 62), sy=None):
        o = rk.area_light(sc, loc, en, size, tgt); o.data.color = col; o.visible_camera = False
        if sy: o.data.shape = "RECTANGLE"; o.data.size_y = sy
        return o
    WS = [Lt((-95, -60, 70), 300000, 26, CYAN, sy=130), Lt((120, -50, 75), 330000, 26, (0.60, 0.33, 1.0), (20, 0, 60), 130), Lt((-20, -150, 120), 420000, 60, (1, 1, 1), (10, 0, 60)), Lt((20, 90, 150), 300000, 70, (0.95, 0.97, 1), (10, 0, 70)), Lt((34, -90, 30), 110000, 10, (1, 1, 1), (8, 0, 60), 150)]
    CL = [Lt((-120, -90, 120), 620000, 40, CYAN, (0, 0, 100), 200), Lt((130, -80, 130), 620000, 40, (0.60, 0.33, 1.0), (0, 0, 110), 200), Lt((10, -170, 200), 800000, 80, (1, 1, 1), (10, 0, 110)), Lt((0, 120, 260), 500000, 90, (0.95, 0.97, 1), (0, 0, 120))]
    lc = bpy.data.collections.new("nofloor")
    for o in sc.collection.objects:
        if o.type == "MESH" and o is not fl: lc.objects.link(o)
    for o in WS + CL: o.light_linking.receiver_collection = lc
    cam = rk.camera(sc, (0, -160, 60), (0, 0, 60), lens=40); cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.clip_end = 3000; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    K0 = (34, -9, 84, (5, 0, 97))                                                         # loop pose
    def camera(t):                                                                         # location, target, focus, f-stop
        if t < A_:
            k = seg(t, -0.6, A_ + .6); k0 = seg(0, -0.6, A_ + .6); k = (k - k0) / (1 - k0); c = V((lerp(K0[3][0], 5, k), 0, lerp(K0[3][2], 62, k))); return polar(lerp(K0[0], 4, k), lerp(K0[1], 7, k), lerp(K0[2], 146, k), c), c, V((4, 0, c.z)), 6
        if t < B_: k = seg(t, A_ - .3, B_ + .3); c = V((29, 0, 70)); return polar(lerp(30, 5, k), lerp(14, 6, k), lerp(214, 200, k), c), c, V((28, 0, 60)), 8
        if t < C_: k = seg(t, B_ - .4, C_ + .3); c = V((lerp(3, 6, k), 0, lerp(66, 65, k))); return polar(lerp(-22, 24, k), lerp(1, 5, k), lerp(98, 134, k), c), c, V((5, 0, 64)), 5
        if t < D_:
            k = seg(t, C_ - .2, TR + .5); q = seg(t, TR + .3, D_ + .4); c = V((lerp(3, 0, k), 0, 65)); return polar(lerp(lerp(34, 16, k), -14, q), lerp(lerp(10, 3, k), 2, q), lerp(lerp(116, 74, k), 128, q), c), c, V((0, 0, 65)), 5
        if t < E_: k = seg(t, D_ - .3, E_ + .5); c = V((lerp(0, 14, k), 0, lerp(52, 118, k))); return polar(lerp(-38, 14, k), lerp(4, -8, k), lerp(92, 205, k), c), c, c, 8
        k = seg(t, E_ - .3, DUR); c = V((lerp(5, K0[3][0], k), 0, lerp(64, K0[3][2], k))); return polar(lerp(12, K0[0], k), lerp(8, K0[1], k), lerp(140, K0[2], k), c), c, V((4, 0, c.z)), 6
    def show(o, on):
        if o.type in ("MESH",): o.hide_render = not on
        for c in o.children: show(c, on)
    def update(t):
        s = state(t); crane = D_ <= t < E_; two = A_ <= t < B_; why = B_ <= t < C_; mid = C_ <= t < D_
        show(P1, not crane); show(P2, two); show(CR, crane)
        zm, zt = pose1(s["aL"], s["S"], 1.0 * seg(t, B_ + .2, B_ + 1.2) if why else 0)
        if two: pose2(s["aH"])
        b.inputs["Base Color"].default_value = (*[lerp(v, 0.10, seg(t, B_ + .2, B_ + 1.2) if why else 0) for v in (0.92, 0.93, 0.96)], 1)
        LINE.hide_render = AR.hide_render = AT.hide_render = not why
        if why:
            LINE.location = (0, 0, Z0); LINE.rotation_quaternion = (1, 0, 0, 0); LINE.scale = (1, 1, zt - Z0); x = s["aL"] * 100 - RR
            if x > 0.6: put(AR, AT, (0, 0, zm), (x, 0, zm), 2.2)
            else: AR.hide_render = AT.hide_render = True
        gap = max(20.0 * (1 - seg(t, TR - .75, TR)) , 0) if t < TR else 0
        for sx, e, c in zip((-1, 1), RG, CLP): show(e, mid and gap < 19.9); e.location = (sx * gap, 0, zm); c.hide_render = not mid; c.location.z = zm
        if crane:
            for k, b_ in enumerate(BM): u = (t - D_) * 11 - k + 2; b_.inputs["Emission Strength"].default_value = 0.10 + 1.6 * max(0, 1 - abs(u - 1.2) / 2.2)
            HK.location.x = lerp(30, 48, (t - D_) / (E_ - D_))
        for L_, on in ((WS, not crane), (CL, crane)):
            for o in L_: o.hide_render = not on
        loc, tgt, foc, fs = camera(t); loc = loc.copy(); cam.location = loc; z = (loc - tgt).normalized(); x = V((0, 0, 1)).cross(z).normalized(); y = z.cross(x); cam.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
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
