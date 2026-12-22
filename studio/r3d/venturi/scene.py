"""VENTURI TUBE — Campus Atlas Europe Instagram Reel, 24 Dec 2026 17:00.
Real 3D, Blender Cycles; tracer beads move by exact 1D continuity, piezometer columns by Bernoulli (motion.py). World unit = 1 mm.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from kit3d import *
from motion import *
TCD = os.environ.get("TC", "/home/claude/vt")
ZP = 150.0                       # pipe axis height
WALL = 3.0
ZTOP = ZP + 420.0                # top of the glass columns
NP = 230                         # tracer beads
def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 8; sc.cycles.max_bounces = 10; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.07); LT = lathed("lathed", (0.74, 0.75, 0.78), 0.16)
    TI = brushed("titan", (0.33, 0.345, 0.38), 0.30, (0.02, 0.02, 0.12)); DK = rk.material("dark", (0.03, 0.03, 0.035), 0.6, 0.35)
    GL = rk.material("glass", (0.96, 0.99, 1.0), 0.0, 0.0, 1.0, 1.5)
    WA = rk.material("water", (0.62, 0.93, 1.0), 0.0, 0.0, 1.0, 1.333)
    WC = rk.material("wcol", (0.35, 0.88, 1.0), 0.0, 0.03, 0.85, 1.333); b = WC.node_tree.nodes["Principled BSDF"]   # column water: slightly glowing cyan so the level reads on a phone
    b.inputs["Emission Color"].default_value = (0.0, 0.62, 0.95, 1); b.inputs["Emission Strength"].default_value = 1.1
    CE, VE, EE, WE_ = emis("ce", CYAN, 6.0), emis("ve", (0.42, 0.10, 0.98), 3.0), emis("ee", EMERALD, 6.0), emis("we", (0.85, 0.95, 1.0), 5.0)
    LV = emis("level", (0.55, 0.2, 1.0), 9.0); RG = emis("ring", (0.42, 0.10, 0.98), 4.0)
    TK = emis("tick", (0.55, 0.62, 0.70), 1.4); TKM = emis("tickm", CYAN, 2.2)
    fl = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.10)); fl.scale = (200, 200, 1)
    # ---------------------------------------------------------------- glass Venturi tube + water body (lathe about x)
    xs = sorted(set([XL, XC0, XC1, XT1, XD1, XR] + [XC0 + (XC1 - XC0) * k / 6 for k in range(7)] + [XT1 + (XD1 - XT1) * k / 8 for k in range(9)]))
    prof = [(x, R(x)) for x in xs] + [(x, R(x) + WALL) for x in reversed(xs)]
    lathe("venturi", prof, GL, "x", 128)
    lathe("vwater", [(XL, 0.02)] + [(x, R(x) - 0.06) for x in xs] + [(XR, 0.02)], WA, "x", 128)
    for o in bpy.data.objects:
        if o.name in ("venturi", "vwater"): o.location.z = ZP
    for xr in (XC0, XC1, XT1, XD1):                                         # thin violet marks where the cones start and end
        lathe("mark", [(-0.9, R(xr) + WALL - 0.1), (0.9, R(xr) + WALL - 0.1), (0.9, R(xr) + WALL + 0.5), (-0.9, R(xr) + WALL + 0.5)], RG, "x", 96).location = (xr, 0, ZP)
    for s in (-1, 1):                                                       # chrome flanges, bolts, pipe stubs into the dark
        x = s * (XR + 8)
        cyl(46, 16, (x, 0, ZP), CH, 96, rot=(0, PI / 2, 0), bev=1.2)
        for k in range(6):
            a = 2 * PI * k / 6 + PI / 6; cyl(4.2, 24, (x, 36 * math.cos(a), ZP + 36 * math.sin(a)), CH, 6, rot=(0, PI / 2, 0), bev=0.6)
        cyl(26, 900, (s * (XR + 16 + 450), 0, ZP), LT, 96, rot=(0, PI / 2, 0), bev=0.8)
        lathe("fring", [(-0.2, 40), (0.2, 40), (0.2, 42), (-0.2, 42)], CE, "x", 96).location = (x - s * 8.4, 0, ZP)
    for x in (-250.0, 265.0):                                               # titanium stands with chrome saddles
        box((44, 60, ZP - R1 - WALL - 6), (x, 0, (ZP - R1 - WALL - 6) / 2), TI, bev=1.5)
        lathe("saddle", [(-20, R1 + WALL), (20, R1 + WALL), (20, R1 + WALL + 6), (-20, R1 + WALL + 6)], LT, "x", 64, None, PI * 0.62, PI * 1.38).location = (x, 0, ZP)
        box((70, 80, 6), (x, 0, 3), TI, bev=1.0)
    # ---------------------------------------------------------------- piezometer columns + scale board
    COLS = []
    for i, x in enumerate(TAPS):
        z0 = ZP + R(x) + 0.5
        lathe("col", [(z0, 4.0), (ZTOP, 4.0), (ZTOP, 6.5), (z0, 6.5)], GL, "z", 64).location.x = x
        lathe("collar", [(ZP + R(x) + WALL - 1, 6.6), (ZP + R(x) + WALL + 12, 6.6), (ZP + R(x) + WALL + 12, 10), (ZP + R(x) + WALL - 1, 10)], CH, "z", 64).location.x = x
        lathe("cap", [(ZTOP - 6, 6.6), (ZTOP + 2, 6.6), (ZTOP + 2, 9), (ZTOP - 6, 9)], CH, "z", 64).location.x = x
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.92, depth=1, location=(0, 0, 0.5)); w = bpy.context.active_object
        bpy.ops.object.transform_apply(location=True); bpy.ops.object.shade_smooth(); w.data.materials.append(WC); w.location = (x, 0, z0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=6.9, depth=1.8, location=(x, 0, z0)); lv = bpy.context.active_object; lv.data.materials.append(LV)
        COLS.append((w, z0, lv))
        box((34, 4, ZTOP - ZP - 34), (x, 24, (ZTOP + ZP + 34) / 2), DK, bev=0.8)                # dark board behind each column
        for k in range(0, 9):
            zz = ZP + 50 * k
            if zz < ZP + R(x) + 14: continue
            box((14 if k % 2 == 0 else 8, 1.0, 1.4), (x - 11 if k % 2 == 0 else x - 14, 21.6, zz), TKM if k % 2 == 0 else TK, bev=0.0)
    # ---------------------------------------------------------------- tracer beads (exact transport by the volume coordinate)
    rnd = random.Random(11); VL0, VL1 = 0.0, 0.0
    from motion import _VOL, _XS
    import bisect
    def vol(x): return _VOL[max(0, min(len(_VOL) - 1, int(round((x - _XS[0]) / 0.5))))]
    VL0, VL1 = vol(XL - 70), vol(XR + 70); SPAN = VL1 - VL0
    PM = [CE] * 7 + [EE] * 2 + [WE_]
    BEADS = []
    for n in range(NP):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.25); o = bpy.context.active_object; bpy.ops.object.shade_smooth(); o.data.materials.append(rnd.choice(PM))
        BEADS.append((o, rnd.uniform(0, SPAN), 0.88 * math.sqrt(rnd.uniform(0.02, 1.0)), rnd.uniform(0, 2 * PI)))
    # ---------------------------------------------------------------- backdrop and lights
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1500, 700), rotation=(PI / 2, 0, 0)); bd = bpy.context.active_object; bd.scale = (5200, 2400, 1)
    BM = bpy.data.materials.new("backdrop"); BM.use_nodes = True; nt = BM.node_tree; N_ = nt.nodes.new
    tc, gr, ramp, em = N_("ShaderNodeTexCoord"), N_("ShaderNodeTexGradient"), N_("ShaderNodeValToRGB"), N_("ShaderNodeEmission"); gr.gradient_type = "SPHERICAL"
    mp = N_("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0, 0, 0); mp.inputs["Scale"].default_value = (1.6, 2.6, 1)
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1); ramp.color_ramp.elements[1].color = (0.10, 0.11, 0.15, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0]); nt.links.new(gr.outputs[1], ramp.inputs[0]); nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0]); bd.data.materials.append(BM)
    STR = []
    def Lt(loc, k, size, col, tgt):
        d = (V(loc) - V(tgt)).length; o = rk.area_light(sc, loc, k * d * d, size, tgt); o.data.color = col; o.visible_camera = False; return o
    c0 = V((0, 0, 260)); s = 11.0; P = lambda dx, dy, dz: tuple(c0 + V((dx, dy, dz)) * s)
    LR = [Lt(P(-52, -46, 32), 9, 16 * s, CYAN, c0), Lt(P(56, -42, 4), 9, 16 * s, (0.62, 0.36, 1), c0), Lt(P(6, -78, 44), 6, 36 * s, (1, 1, 1), c0), Lt(P(-6, -26, 70), 7, 34 * s, (0.95, 0.97, 1), c0),
          Lt(P(62, 30, 40), 10, 18 * s, (0.85, 0.95, 1), c0), Lt(P(0, 40, 30), 9, 20 * s, (0.6, 0.4, 1), c0)]
    for xx, col in ((-260, (0.7, 0.95, 1)), (0, (0.85, 0.8, 1)), (260, (0.7, 1, 0.92))):                # tall strips seen only through/in the glass -> crisp glass edges
        st = Lt((xx, 520, 300), 30, 30, col, (xx, 0, 300)); st.data.shape = "RECTANGLE"; st.data.size = 26; st.data.size_y = 900; st.visible_diffuse = False; STR.append(st)
    gc = bpy.data.collections.new("glassonly")
    for o in sc.collection.objects:
        if o.type == "MESH" and o.active_material is not None and o.active_material.name in ("glass", "water", "wcol"): gc.objects.link(o)
    for o in STR: o.light_linking.receiver_collection = gc
    lc = bpy.data.collections.new("nofloor")
    for o in sc.collection.objects:
        if o.type == "MESH" and o is not fl and o is not bd: lc.objects.link(o)
    for o in LR: o.light_linking.receiver_collection = lc
    KEY = rk.area_light(sc, (0, 0, 0), 1000, 8, (0, 0, 0)); KEY.data.color = (1, 1, 1); KEY.visible_camera = False; KEY.rotation_mode = "QUATERNION"; KEY.light_linking.receiver_collection = lc
    cam = rk.camera(sc, (0, -1000, 0), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 1; cam.data.clip_end = 30000; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    def camera(t):                                        # location, target, focus point, real f-number
        if t < A_:
            k = seg(t, -0.4, A_ + .3); c = V((lerp(-105, 0, k), 0, ZP + lerp(10, 16, k))); return polar(lerp(40, 20, k), lerp(16, 20, k), lerp(300, 240, k), c), c, c, 45
        if t < B_:
            k = seg(t, A_, B_); c = V((lerp(20, 12, k), 0, ZP + lerp(150, 165, k))); return polar(lerp(9, -5, k), lerp(6, 9, k), lerp(960, 900, k), c), c, V((0, 0, ZP + 120)), 90
        if t < C_:
            k = seg(t, B_, C_); c = V((lerp(-62, 28, k), 0, ZP + 2)); return polar(lerp(30, 14, k), lerp(18, 11, k), lerp(190, 165, k), c), c, c, 45
        if t < D_:
            k = seg(t, C_, D_); c = V((lerp(-20, 5, k), 0, ZP + lerp(80, 110, k))); return polar(lerp(-38, -18, k), lerp(3, 7, k), lerp(720, 660, k), c), c, V((0, 0, ZP + 60)), 70
        if t < E_:
            k = seg(t, D_, E_); c = V((lerp(15, 18, k), 0, ZP + 160)); return polar(lerp(-8, 6, k), lerp(10, 12, k), lerp(950, 910, k), c), c, V((0, 0, ZP + 120)), 90
        w = seg(t, E_, DUR); c = V((18, 0, ZP + 170)); return polar(lerp(6, 14, w), lerp(12, 16, w), lerp(980, 1120, w), c), c, V((0, 0, ZP + 120)), 90
    def update(t):
        tt = tau(t); trav = travel(tt)
        for (w, z0, lv), x in zip(COLS, TAPS): hz = max(0.5, ZP + head(x, tt) - z0); w.scale.z = hz; lv.location.z = z0 + hz
        for o, v0, fr_, an in BEADS:
            vv = VL0 + (v0 + trav * R1 ** 2) % SPAN; x = x_of_vol(vv); r = fr_ * R(x)
            o.location = (x, r * math.cos(an), ZP + r * math.sin(an))
        loc, tgt, foc, N = camera(t); cam.location = loc; d = tgt - loc; z = -d.normalized(); x_ = V((0, 0, 1)).cross(z).normalized(); y = z.cross(x_); cam.rotation_quaternion = Matrix((x_, y, z)).transposed().to_quaternion()
        KEY.location = loc + (x_ * -10 + y * 14 + z * 2) * (d.length / 50); KEY.rotation_quaternion = (tgt - KEY.location).to_track_quat("-Z", "Y"); KEY.data.size = 8 * d.length / 50; KEY.data.energy = 3800 * (d.length / 50) ** 2
        cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = N / 1000.0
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
