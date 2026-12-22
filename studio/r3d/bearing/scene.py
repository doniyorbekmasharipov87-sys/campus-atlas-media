"""WHY BALL BEARINGS? — Campus Atlas Europe YouTube Short, 23 Dec 2026 09:00.
Real 3D, Blender Cycles; every part is placed per frame by update(t) from motion.py. World unit = 1 mm.
Two rigs (dry steel sleeve | 6204 ball bearing) carrying the same steel disc, and a hero 6204 bearing for the exploded / cutaway shots.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from kit3d import *
from motion import *
TCD = os.environ.get("TC", "/home/claude/bb")
XL, XR, ZS = -132.0, 132.0, 170.0                       # rig shaft centres
H = V((2000.0, 0.0, 30.0))                               # hero bearing centre
PHM = math.acos((16.75 - 14.4) / 4.09)                   # groove half angle (shoulder radius 14.4 / 19.1 mm, groove radius 4.09 = 0.515 D)
def arc(sign, n=28): return [(4.09 * math.sin(p), 16.75 + sign * 4.09 * math.cos(p)) for p in np.linspace(PHM, -PHM, n)]
P_IN = [(-7, 10.0), (7, 10.0), (7, 14.0), (6.6, 14.4)] + arc(-1) + [(-6.6, 14.4), (-7, 14.0)]
P_OUT = [(-7, 23.1), (-6.6, 23.5), (6.6, 23.5), (7, 23.1), (7, 19.5), (6.6, 19.1)] + arc(+1) + [(-6.6, 19.1), (-7, 19.5)]
def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"; sc.cycles.glossy_bounces = 3; sc.cycles.max_bounces = 5
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.08); LT = lathed("lathed", (0.74, 0.75, 0.78), 0.16); ST = brushed("steel", (0.78, 0.79, 0.82), 0.22, (0.05, 0.05, 0.6))
    TI = brushed("titan", (0.33, 0.345, 0.38), 0.32, (0.02, 0.02, 0.12)); VM = rk.material("cage", (0.40, 0.16, 0.86), 1, 0.22); DK = rk.material("dark", (0.04, 0.04, 0.05), 0.85, 0.28)
    CE, VE, EE = emis("ce", CYAN, 2.2), emis("ve", (0.42, 0.10, 0.98), 2.4), emis("ee", EMERALD, 2.4); HOT = emis("hot", (0.48, 0.12, 1.0), 6.0)
    BA = bpy.data.materials.new("ball"); BA.use_nodes = True; nt = BA.node_tree; N_ = nt.nodes.new; b = nt.nodes["Principled BSDF"]   # chrome ball with a thin emerald band on its local x = 0 plane
    b.inputs["Base Color"].default_value = (0.96, 0.96, 0.98, 1); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.05
    tc, sp, ab, lt_, em, mx = N_("ShaderNodeTexCoord"), N_("ShaderNodeSeparateXYZ"), N_("ShaderNodeMath"), N_("ShaderNodeMath"), N_("ShaderNodeEmission"), N_("ShaderNodeMixShader")
    ab.operation = "ABSOLUTE"; lt_.operation = "LESS_THAN"; lt_.inputs[1].default_value = 0.42; em.inputs[0].default_value = (*EMERALD, 1); em.inputs[1].default_value = 3.0
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs[0], ab.inputs[0]); nt.links.new(ab.outputs[0], lt_.inputs[0]); nt.links.new(lt_.outputs[0], mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    fl = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.10)); fl.scale = (200, 200, 1)
    def bearing(root, cut=False):
        """6204 at root (axis y). Returns (inner empty, cage empty, balls, outer objects)."""
        IN, CG = empty("IN", root), empty("CG", root)
        lathe("inner", P_IN, LT, "y", 128, IN)
        if cut: OUT = [lathe("outerF", P_OUT, LT, "y", 128, root), lathe("outerC", P_OUT, LT, "y", 104, root, math.radians(58), math.radians(302))]
        else: OUT = [lathe("outer", P_OUT, LT, "y", 128, root)]
        lathe("og", [(-7.05, 22.0), (-7.05, 22.6), (-7.2, 22.6), (-7.2, 22.0)], CE, "y", 128, root) if not cut else None
        for s in (-1, 1):
            lathe("cr", [(s * 4.45, 15.0), (s * 4.45, 18.5), (s * 5.05, 18.5), (s * 5.05, 15.0)], VM, "y", 128, CG)
        BL = []
        for j in range(NB):
            a = 2 * PI * j / NB; e = empty("bp", CG); e.location = (DM / 2 * math.sin(a), 0, DM / 2 * math.cos(a))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=DB / 2); o = bpy.context.active_object; bpy.ops.object.shade_smooth(); o.data.materials.append(BA); o.parent = e; BL.append(o)
            a2 = a + PI / NB; br = box((2.9, 9.0, 1.3), (DM / 2 * math.sin(a2), 0, DM / 2 * math.cos(a2)), VM, (0, a2, 0), 0.25, CG)
            for s in (-1, 1): cyl(0.75, 0.5, ((DM / 2) * math.sin(a2), s * 5.3, (DM / 2) * math.cos(a2)), CH, 16, parent=CG)
        return IN, CG, BL, OUT
    # ---------------------------------------------------------------- the two rigs: base, upright, half housing (cutaway), shaft + disc on a rotating empty
    RIG = {}
    for side, x in (("L", XL), ("R", XR)):
        root = empty("rig" + side); root.location = (x, 0, ZS - (0.1 if side == "L" else 0))
        box((130, 80, 10), (x, 10, 5), TI, bev=1.5); box((64, 22, ZS - 30), (x, 14, 5 + (ZS - 30) / 2), TI, bev=1.5)
        for k in (-1, 1): cyl(4, 2, (x + 50 * k, -24, 10.5), CH, 6, rot=(0, 0, 0), bev=0.5)
        lathe("hous", [(-12, 23.5), (12, 23.5), (12, 38), (-12, 38)], TI, "y", 64, root, PI / 2, 3 * PI / 2)
        lathe("hg", [(-12.1, 36.2), (-12.1, 37.2), (-12.4, 37.2), (-12.4, 36.2)], CE if side == "R" else VE, "y", 64, root, PI / 2, 3 * PI / 2)
        WE = empty("W" + side, root)
        cyl(10.0, 79, (0, 26.5, 0), LT, 64, bev=0.6, parent=WE); cyl(1.6, 0.4, (5.5, -13.1, 0), EE, 24, parent=WE); cyl(3.2, 0.3, (0, -13.05, 0), DK, 6, parent=WE)
        lathe("hub", [(28, 10), (28, 24), (30, 26), (70, 26), (72, 24), (72, 10)], LT, "y", 96, WE)
        holes = [circ(21, 64, (70 * math.cos(math.radians(36 + 72 * k)), 70 * math.sin(math.radians(36 + 72 * k)))) for k in range(5)]
        slab("disc", circ(120, 192), holes, 40, 60, ST, WE, smooth_wall=True)
        lathe("rim", [(39.5, 112.5), (39.5, 116.5), (39.9, 116.5), (39.9, 112.5)], CE if side == "R" else VE, "y", 192, WE)
        box((7, 1.2, 82), (0, 39.4, 71), EE, bev=0.3, parent=WE)
        if side == "L":
            lathe("sleeve", [(-12, 10.1), (12, 10.1), (12, 23.5), (-12, 23.5)], LT, "y", 64, root, PI / 2, 3 * PI / 2)
            lathe("hot", [(-12.3, 10.1), (-12.3, 13.6), (-12.1, 13.6), (-12.1, 10.1)], HOT, "y", 40, root, math.radians(142), math.radians(218))
        else:
            RIG["b"] = bearing(root)
        RIG[side] = WE
    # ---------------------------------------------------------------- hero bearing on a titanium cradle
    HB = empty("HB"); HB.location = H; HIN, HCG, HBL, HOUT = bearing(HB, cut=True); HSH = empty("HSH", HIN)
    cyl(9.98, 30, (0, 0, 0), LT, 64, bev=0.5, parent=HSH); cyl(1.2, 0.4, (5.0, -15.1, 0), EE, 24, parent=HSH); cyl(2.6, 0.3, (0, -15.05, 0), DK, 6, parent=HSH); box((3, 32, 2.2), (0, 0, 10.6), DK, bev=0.3, parent=HSH)
    box((40, 22, H.z - 23.5 + 0.2), (H.x, 0, (H.z - 23.5 + 0.2) / 2), TI, bev=1.0)
    # ---------------------------------------------------------------- lights (Geneva rig scaled), floor excluded from the big white sources
    def Lt(loc, k, size, col, tgt):
        d = (V(loc) - V(tgt)).length; o = rk.area_light(sc, loc, k * d * d, size, tgt); o.data.color = col; o.visible_camera = False; return o
    def rig_lights(c, s):
        P = lambda dx, dy, dz: tuple(V(c) + V((dx, dy, dz)) * s); T = V(c)
        L = [Lt(P(-52, -46, 32), 9, 16 * s, CYAN, T), Lt(P(56, -42, 4), 9, 16 * s, (0.62, 0.36, 1), T), Lt(P(6, -78, 44), 7, 36 * s, (1, 1, 1), T), Lt(P(-6, -26, 70), 8, 34 * s, (0.95, 0.97, 1), T),
             Lt(P(62, 30, 40), 10, 18 * s, (0.85, 0.95, 1), T), Lt(P(0, 40, 30), 9, 20 * s, (0.6, 0.4, 1), T)]
        st = Lt(P(20, -68, -12), 4, 6 * s, (1, 1, 1), T); st.data.shape = "RECTANGLE"; st.data.size_y = 60 * s; L.append(st); return L
    LR = rig_lights((0, 0, 140), 11.0); LH = rig_lights(tuple(H + V((0, 0, 4))), 1.9)
    lc = bpy.data.collections.new("nofloor")
    for o in sc.collection.objects:
        if o.type == "MESH" and o is not fl: lc.objects.link(o)
    for o in LR + LH[:4] + LH[6:]: o.light_linking.receiver_collection = lc
    KEY = rk.area_light(sc, (0, 0, 0), 1000, 8, (0, 0, 0)); KEY.data.color = (1, 1, 1); KEY.visible_camera = False; KEY.rotation_mode = "QUATERNION"
    cam = rk.camera(sc, (0, -1000, 0), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 1; cam.data.clip_end = 30000; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    L0 = (36, 12, 990, V((0, 10, 150)))
    def camera(t):                                        # location, target, focus point, real f-number
        if t < A_: k = seg(t, 0, A_ + .4); c = lerp(L0[3], V((0, 10, 146)), k); return polar(lerp(L0[0], 28, k), lerp(L0[1], 16, k), lerp(L0[2], 930, k), c), c, V((XR, 0, ZS)), 16
        if t < B_: k = seg(t, A_, B_); c = H + V((-4, -14, 3)); return polar(lerp(40, 26, k), lerp(24, 17, k), lerp(205, 178, k), c), c, H + V((0, -14, 0)), 11
        if t < C_: k = seg(t, B_, C_); c = H + V((0, 0, lerp(12, 15, k))); return polar(lerp(16, -14, k), lerp(42, 31, k), lerp(118, 100, k), c), c, H + V((0, -3, 16)), 11
        if t < D_:
            k = seg(t, 12.75, 13.55); c = V((lerp(XL, XR, k), 0, ZS - 12)); return polar(lerp(10, 6, seg(t, C_, D_)) * (1 - 2 * k), 19, lerp(330, 300, seg(t, C_, D_)), c), c, c + V((0, -14, 0)), 16
        if t < E_: k = seg(t, D_, E_); c = V((0, 10, 146)); return polar(lerp(-26, -32, k), lerp(13, 15, k), lerp(930, 990, k), c), c, V((XR, 0, ZS)), 16
        w = seg(t, E_, DUR); c = lerp(V((0, 10, 146)), L0[3], w); return polar(lerp(-32, L0[0], w), lerp(15, L0[1], w), lerp(990, L0[2], w), c), c, V((XR, 0, ZS)), 16
    BIN, BCG, BBL, _ = RIG["b"]; hotv = HOT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    def spinset(IN, CG, BL, psi):
        c, s = parts(psi); IN.rotation_euler.y = psi; CG.rotation_euler.y = c
        for o in BL: o.rotation_euler.y = s - c
    def update(t):
        thL, wL = wheel(MU_SLIDE, t); thR, _ = wheel(MU_ROLL, t)
        RIG["L"].rotation_euler.y = thL; RIG["R"].rotation_euler.y = thR; spinset(BIN, BCG, BBL, thR)
        hotv.default_value = 0.6 + 7.0 * (wL / W0)
        hero = A_ <= t < C_; ps = hero_psi(t) if hero else 0.0; spinset(HIN, HCG, HBL, ps)
        q = seg(t, A_ + .15, A_ + 1.05) * (1 - seg(t, 5.55, 6.35)) if t < B_ else 0.0
        HIN.location.y = -40 * q; HCG.location.y = -20 * q
        cut = t >= B_; HOUT[0].hide_render = cut; HOUT[1].hide_render = not cut
        for o in LR: o.hide_render = hero
        for o in LH: o.hide_render = not hero
        loc, tgt, foc, N = camera(t); cam.location = loc; d = tgt - loc; z = -d.normalized(); x = V((0, 0, 1)).cross(z).normalized(); y = z.cross(x); cam.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
        KEY.location = loc + (x * -10 + y * 14 + z * 2) * (d.length / 50); KEY.rotation_quaternion = (tgt - KEY.location).to_track_quat("-Z", "Y"); KEY.data.size = 8 * d.length / 50; KEY.data.energy = 5000 * (d.length / 50) ** 2 * (0.8 if hero else 0.6)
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
