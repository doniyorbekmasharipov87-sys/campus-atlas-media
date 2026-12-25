"""CHAIN FOUNTAIN — Campus Atlas Europe YouTube Short (CAE-B50-DS001). Real 3D, Blender Cycles 5.3.1. World unit = 1 m, z up, floor z = 0.
A 4.5 mm ball chain lies coiled in a matte blue ceramic cup at the edge of a stone plinth; it leaps above the rim and falls 1 m to the
floor (kinematic steady-state model, chain.py). Beads/rods are instanced by geometry nodes from point clouds that carry a 'velocity'
attribute (Cycles motion blur for the fast shots). Shot S4 is a separate model set: one stiff 3-bead link pulled up in free space
versus resting on the pile (rigid-body equations of Biggins & Warner).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
import numpy as np
from kit3d import *
from chain import *
from motion import *
import chain as _ch
VEL = _ch.V; from mathutils import Vector as V
TCD = os.environ.get("TC", "/home/claude/cf")
def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
M4 = V((3.0, 0.0, 0.40))                     # model set (S4) origin, far from the fountain
LB = 0.030                                   # model link length b (3 beads: ends + middle), drawn enlarged
VIO, TEAL, GBLUE = hexcol("#7D70B4"), hexcol("#5F95A3"), hexcol("#6F86A8")


def gn_instancer(name, inst_obj):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes.new; L = ng.links.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    oi = N("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = inst_obj
    iop = N("GeometryNodeInstanceOnPoints"); rz = N("GeometryNodeRealizeInstances")
    ax = N("GeometryNodeInputNamedAttribute"); ax.data_type = "FLOAT_VECTOR"; ax.inputs["Name"].default_value = "rax"
    an = N("GeometryNodeInputNamedAttribute"); an.data_type = "FLOAT"; an.inputs["Name"].default_value = "rang"
    sc_ = N("GeometryNodeInputNamedAttribute"); sc_.data_type = "FLOAT_VECTOR"; sc_.inputs["Name"].default_value = "scl"
    aa = N("FunctionNodeAxisAngleToRotation")
    L(gi.outputs[0], iop.inputs["Points"]); L(oi.outputs["Geometry"], iop.inputs["Instance"])
    L(ax.outputs["Attribute"], aa.inputs["Axis"]); L(an.outputs["Attribute"], aa.inputs["Angle"]); L(aa.outputs[0], iop.inputs["Rotation"])
    L(sc_.outputs["Attribute"], iop.inputs["Scale"]); L(iop.outputs[0], rz.inputs[0]); L(rz.outputs[0], go.inputs[0])
    return ng


class Cloud:
    """point cloud object instanced with a mesh; per-frame positions, rotations (axis-angle), scale, highlight, velocity"""
    def __init__(self, name, inst, n, mat):
        me = bpy.data.meshes.new(name); me.vertices.add(n)
        for nm, tp in (("rax", "FLOAT_VECTOR"), ("rang", "FLOAT"), ("scl", "FLOAT_VECTOR"), ("hl", "FLOAT"), ("velocity", "FLOAT_VECTOR")):
            me.attributes.new(nm, tp, "POINT")
        self.o = link(bpy.data.objects.new(name, me)); self.n = n; self.me = me
        md = self.o.modifiers.new("gn", "NODES"); md.node_group = gn_instancer(name + "_gn", inst)
        self.o.data.materials.append(mat); self.o.cycles.use_motion_blur = True; self.o.cycles.use_deform_motion = True
    def set(self, P, ax=None, ang=None, scl=None, hl=None, vel=None):
        n = self.n; P = np.asarray(P, np.float32).reshape(-1, 3)
        if len(P) < n: P = np.vstack([P, np.full((n - len(P), 3), -50.0, np.float32)])   # unused points parked far away (hidden)
        self.me.vertices.foreach_set("co", P.ravel())
        def put_(nm, arr, w):
            a = np.zeros((n, w), np.float32)
            if arr is not None: arr = np.asarray(arr, np.float32).reshape(-1, w); a[:len(arr)] = arr
            self.me.attributes[nm].data.foreach_set("vector" if w == 3 else "value", a.ravel())
        put_("rax", ax if ax is not None else np.tile([0, 0, 1.0], (n, 1)), 3); put_("rang", ang, 1)
        put_("scl", scl if scl is not None else np.ones((n, 3)), 3); put_("hl", hl, 1); put_("velocity", vel, 3); self.me.update()


def axis_angle_to(d):
    """axis-angle rotating +z onto unit vectors d (N,3)"""
    z = np.array([0, 0, 1.0]); ax = np.cross(np.tile(z, (len(d), 1)), d); s = np.linalg.norm(ax, axis=1); c = d[:, 2]
    ang = np.arctan2(s, c); ax[s < 1e-9] = [1, 0, 0]; ax /= np.maximum(1e-12, np.linalg.norm(ax, axis=1))[:, None]; return ax, ang


def arrow(m, rad=0.0016, head=0.007):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1, depth=1, location=(0, 0, 0.5)); s = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True); bpy.ops.object.shade_smooth(); s.data.materials.append(m); s.rotation_mode = "QUATERNION"
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=1, depth=1, location=(0, 0, -0.5)); h = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True); bpy.ops.object.shade_smooth(); h.data.materials.append(m); h.rotation_mode = "QUATERNION"
    def place(a, b, r=rad, hd=head):
        d = V(b) - V(a); L = d.length; on = L > hd * 0.6; s.hide_render = h.hide_render = not on
        if on:
            q = d.to_track_quat("Z", "Y"); hh = min(hd, L * 0.6)
            s.location = a; s.rotation_quaternion = q; s.scale = (r, r, L - hh * 0.9); h.location = b; h.rotation_quaternion = q; h.scale = (r * 2.6, r * 2.6, hh)
    place.hide = lambda: (setattr(s, "hide_render", True), setattr(h, "hide_render", True))
    place.hide(); return place


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E4DA"), 1); bg.inputs[1].default_value = 0.12

    def mat(n, h, metal, r, bump=0.0, bscale=300.0, sheen=0.0):
        m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = sheen
        if bump:
            nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
            bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0004; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        return m
    FLOORM = mat("floor", "#D6D1C6", 0.0, 0.66, bump=0.15, bscale=60)
    STONE = mat("stone", "#ADA597", 0.0, 0.62, bump=0.25, bscale=140)
    CUPM = mat("glaze", "#2C4566", 0.0, 0.50, bump=0.04, bscale=400)                 # dark blue matte-satin ceramic
    CUPIN = mat("glazein", "#2A4060", 0.0, 0.55)
    PADM = mat("pad", "#A9A294", 0.0, 0.64, bump=0.15, bscale=120)
    VIOM, TEALM, GBM = mat("vio", "#7D70B4", 0.0, 0.48), mat("teal", "#5F95A3", 0.0, 0.48), mat("gblue", "#6F86A8", 0.0, 0.5)
    # ball-chain metal: nickel-plated brass, satin; highlighted link -> muted violet (attribute 'hl')
    CH = bpy.data.materials.new("chain"); CH.use_nodes = True; nt = CH.node_tree; cb = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "hl"; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    ci = [i for i in mx.inputs if i.type == 'RGBA']; ci[0].default_value = (0.34, 0.335, 0.32, 1); ci[1].default_value = (*hexcol('#8E7ED0'), 1)
    nt.links.new(at.outputs["Fac"], [i for i in mx.inputs if i.name == 'Factor' and i.type == 'VALUE'][0]); nt.links.new([o for o in mx.outputs if o.type == 'RGBA'][0], cb.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0
    nt.links.new(at.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], cb.inputs["Metallic"])
    cb.inputs["Roughness"].default_value = 0.45
    # ---------------------------------------------------------------- set
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); fl = bpy.context.active_object; fl.scale = (40, 40, 1); fl.data.materials.append(FLOORM)
    BACK = mat("backdrop", "#E6E1D6", 0.0, 0.70, bump=0.05, bscale=20)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.6, 2.0), rotation=(math.pi / 2, 0, 0)); bk = bpy.context.active_object; bk.scale = (12, 4, 1); bk.data.materials.append(BACK)
    box((0.42, 2 * PL_HALF, PL_TOP), (PL_EDGE - 0.21, 0, PL_TOP / 2), STONE, bev=0.004)                       # plinth, front face x = 53 mm
    ro = CUP_R_IN + CUP_WALL; base = PL_TOP; rim = RIM_Z
    prof = [(base, 0.0), (base, ro - 0.004), (base + 0.0015, ro - 0.0008), (base + 0.004, ro), (rim - 0.002, ro), (rim, ro - 0.0012), (rim, CUP_R_IN + 0.0012),
            (rim - 0.002, CUP_R_IN), (CUP_BOT + 0.004, CUP_R_IN), (CUP_BOT, CUP_R_IN - 0.004), (CUP_BOT, 0.0)]
    cup = lathe("cup", prof, CUPM, ax="z", n=160)
    # ---------------------------------------------------------------- chain clouds
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=RB, location=(0, 0, -60)); ball = bpy.context.active_object; bpy.ops.object.shade_smooth(); ball.hide_render = True; ball.data.materials.append(CH)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.00045, depth=1.0, location=(0, 0, -60)); rod = bpy.context.active_object; bpy.ops.object.shade_smooth(); rod.hide_render = True; rod.data.materials.append(CH)
    NB = len(POT); balls = Cloud("balls", ball, NB, CH); rods = Cloud("rods", rod, NB, CH)
    # ---------------------------------------------------------------- model set (S4): pad, a small resting pile, two 3-bead links
    box((0.20, 0.10, 0.012), (M4.x, M4.y, M4.z - 0.006), PADM, bev=0.002)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.004, location=(0, 0, -60)); mball = bpy.context.active_object; bpy.ops.object.shade_smooth(); mball.hide_render = True; mball.data.materials.append(CH)
    pile_pts = []
    for row in range(2):
        for k in range(9): pile_pts.append((M4.x + (k - 4) * 0.0082 + row * 0.0041, M4.y + (row - 0.5) * 0.0072, M4.z + 0.004))
    mpile = Cloud("mpile", mball, len(pile_pts), CH); mpile.set(pile_pts)
    mlinks = Cloud("mlinks", mball, 6, CH); mrods = Cloud("mrods", rod, 2, CH)
    T_free, T_pile, R_pile, D_free = arrow(TEALM, 0.0011, 0.006), arrow(TEALM, 0.0011, 0.006), arrow(VIOM, 0.0013, 0.0045), arrow(GBM, 0.0011, 0.005)
    # arrows in the fountain shots
    A_R, A_T, A_G1, A_G2 = arrow(VIOM, 0.0024, 0.012), arrow(TEALM, 0.0024, 0.012), arrow(GBM, 0.006, 0.03), arrow(GBM, 0.006, 0.03)
    # ---------------------------------------------------------------- lights
    def alight(loc, energy, size, tgt, col=(1, 1, 1)):
        o = rk.area_light(sc, loc, energy, size, tgt); o.data.color = col; o.data.shape = "DISK"; return o
    KEY = alight((-0.9, -1.1, 2.0), 60, 1.4, (0.05, 0, 0.9), (1.0, 0.985, 0.96))
    FILL = alight((1.4, -0.9, 1.2), 9, 1.8, (0.05, 0, 0.8), (0.95, 0.97, 1.0))
    TOP = alight((-0.05, -0.12, 1.55), 7, 0.35, (0.0, 0.0, 0.98))
    RIM = alight((0.4, 1.3, 1.6), 28, 1.0, (0.05, 0, 1.0))
    MKEY = alight(tuple(M4 + V((-0.25, -0.35, 0.40))), 35, 0.5, tuple(M4), (1.0, 0.985, 0.96)); MFILL = alight(tuple(M4 + V((0.35, -0.3, 0.2))), 14, 0.6, tuple(M4))
    cam = rk.camera(sc, (0, -1, 1), (0, 0, 1), 50); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.005; cam.data.dof.use_dof = True
    state = {}

    def chain_at(D, dt_story):
        X = beads(D); X2 = beads(D + VEL * dt_story) if dt_story else X
        return X, X2

    def camera(t):
        k = shot(t); u = (t - shot_bounds[k]) / (shot_bounds[k + 1] - shot_bounds[k]); D = pulled(t); pt = pile_top(D)
        if k == 0: return V((lerp(-0.24, -0.20, u), lerp(-0.58, -0.50, u), lerp(1.16, 1.15, u))), V((0.05, 0, lerp(1.07, 1.068, u))), 4.0, 50
        if k == 1:
            e = smooth(u); return V((lerp(0.20, 0.45, e), lerp(-1.05, -2.35, e), lerp(1.05, 0.80, e))), V((0.06, 0, lerp(0.98, 0.57, e))), 8.0, lerp(50, 42, e)
        if k == 2: return V((lerp(-0.045, 0.01, u), lerp(-0.075, -0.08, u), pt + lerp(0.17, 0.155, u))), V((0.0, 0.004, pt + 0.008)), 5.6, 42
        if k == 3: return M4 + V((lerp(-0.03, 0.0, u), -0.58, 0.060)), M4 + V((0.0, 0, 0.036)), 11.0, 75
        if k == 4: return V((lerp(-0.12, -0.03, u), lerp(-0.56, -0.60, u), lerp(1.38, 1.36, u))), V((0.045, 0, lerp(1.02, 1.03, u))), 4.0, 50
        if k == 5:
            e = seg(t, 28.6, 31.4); return V((lerp(0.06, 0.40, e), lerp(-0.70, -2.30, e), lerp(1.26, 0.82, e))), V((0.05, 0, lerp(1.05, 0.57, e))), lerp(4.0, 8.0, e), lerp(50, 42, e)
        th = lerp(-0.55, -0.20, u); r = 0.70
        return V((0.05 + r * math.sin(th), -r * math.cos(th), 1.29)), V((0.05, 0, 1.045)), 4.0, 50

    def model_link(t):
        """S4: 3-bead stiff link (beads at -b/2, 0, +b/2). Constant pull T at the +x end. Free: a_c = T/m, w' = 3T/(m b) (I = m b^2/6).
        On the pile: far end held (pivot), w' = 3 T'/(m b)... from TT + R = m a_c, (TT-R) b/2 = I w', a_c = w' b/2 -> R = TT/5."""
        u = max(0.0, t - 15.0); a = 0.003                      # model centre acceleration (drawn units, slowed)
        zc_f = 0.5 * a * u * u; th_f = 0.5 * (3 * a / LB) * u * u                       # free link: a_c = T/m, w' = 3a/b
        up_ = max(0.0, t - 17.4); a2 = 0.002
        th_p = min(0.95, 0.5 * (2 * a2 / LB) * up_ * up_)                                # pile link: far end held, a_c = w' b/2
        th_f = min(th_f, 1.1)
        cf = M4 + V((0.0, 0, 0.068 + zc_f)); ef = V((math.cos(th_f), 0, math.sin(th_f))) * (LB / 2)
        fr = [cf - ef, cf, cf + ef]
        piv = M4 + V((-LB / 2, 0, 0.004 + 0.0070))                                       # link rests on top of the small pile; far end = pivot
        dp = V((math.cos(th_p), 0, math.sin(th_p)))
        pl = [piv, piv + dp * (LB / 2), piv + dp * LB]
        return fr, pl, th_f, th_p, u

    def update(t):
        k = shot(t); D = pulled(t); s = SLOW[k] or 24
        # chain: positions + velocity (m per second of VIDEO time) from a story step of 1/60 s / slow
        dts = (1.0 / FPS) / s; X = beads(D); X2 = beads(D + VEL * dts); vel = (X2 - X) * FPS
        vel[np.linalg.norm(vel, axis=1) > 6.0] = 0.0                                     # never blur a bead that jumps (pile/flight hand-over)
        hl = np.zeros(len(X)); hl[HL:HL + 3] = 1.0 if k in (2,) else 0.0
        balls.set(X, hl=hl, vel=vel)
        mid = 0.5 * (X[1:] + X[:-1]); dv = X[1:] - X[:-1]; ln = np.linalg.norm(dv, axis=1); d = dv / np.maximum(1e-9, ln)[:, None]
        ax, ang = axis_angle_to(d); scl = np.ones((len(mid), 3)); scl[:, 2] = np.maximum(0.0, ln - 0.0005)
        rhl = np.zeros(len(mid)); rhl[HL:HL + 2] = 1.0 if k == 2 else 0.0
        rods.set(mid, ax=ax, ang=ang, scl=scl, hl=rhl, vel=0.5 * (vel[1:] + vel[:-1]))
        # model links
        fr, pl, th_f, th_p, u = model_link(t)
        mlinks.set([tuple(p) for p in fr + pl], hl=[0, 0, 0, 0, 0, 0])
        rp = []; ra = []; rs = []
        for q in (fr, pl):
            dd = (q[2] - q[0]); L_ = dd.length; dn = np.array([dd.normalized()]); a_, g_ = axis_angle_to(dn); rp.append(tuple((q[0] + q[2]) / 2)); ra.append(a_[0]); rs.append((1, 1, L_ * 1.0))
        mrods.set(rp, ax=ra, ang=[0, 0] if False else [axis_angle_to(np.array([((fr[2] - fr[0]).normalized())]))[1][0], axis_angle_to(np.array([((pl[2] - pl[0]).normalized())]))[1][0]], scl=rs)
        show4 = k == 3
        for o in (mlinks.o, mrods.o, mpile.o): o.hide_render = not show4
        if show4 and t > 14.8:
            g = seg(t, 14.8, 15.1); g2 = seg(t, 17.2, 17.5); Tl = 0.040
            T_free(fr[2], fr[2] + V((0, 0, Tl * g)))
            T_pile(pl[2], pl[2] + V((0, 0, Tl * g2))) if g2 > 0.05 else T_pile.hide()
            if 16.0 < t < 17.3: D_free(fr[0] + V((0, 0, -0.0045)), fr[0] + V((0, 0, -0.0045 - 0.012 * seg(t, 16.0, 16.4))))
            else: D_free.hide()
            if t > 18.2: R_pile(pl[0] + V((0.0, -0.011, -0.0080 * seg(t, 18.2, 18.6))), pl[0] + V((0.0, -0.011, 0.0)))
            else: R_pile.hide()
        else:
            for f_ in (T_free, T_pile, R_pile, D_free): f_.hide()
        # fountain arrows: S5 pile push R (up, at the take-off) and pull T (along the chain); S6 gravity on the falling side
        if k == 4 and t > 21.6:
            path, cum, lam = flight_path(D); tk = path[0]; j = int(np.searchsorted(cum, 0.10)); dirc = path[j + 6] - path[j - 6]; dirc /= np.linalg.norm(dirc)
            gR = seg(t, 21.6, 22.0); gT = seg(t, 22.2, 22.6)
            A_R(V(tuple(tk + np.array([0.0, -0.012, 0.003]))), V(tuple(tk + np.array([0.0, -0.012, 0.003 + 0.045 * gR])))) if gR > 0.05 else A_R.hide()
            A_T(V(tuple(path[j] + np.array([-0.010, -0.008, 0]))), V(tuple(path[j] + dirc * 0.07 * gT + np.array([-0.010, -0.008, 0])))) if gT > 0.05 else A_T.hide()
        else: A_R.hide(); A_T.hide()
        if k == 5 and t > 30.4:
            gg = seg(t, 30.4, 30.9)
            for f_, zz in ((A_G1, 0.70), (A_G2, 0.42)):
                x = B + A * math.acosh((H + C - zz) / A); f_(V((x + 0.05, -0.02, zz)), V((x + 0.05, -0.02, zz - 0.16 * gg))) if gg > 0.05 else f_.hide()
        else: A_G1.hide(); A_G2.hide()
        for o in (KEY, FILL, RIM): o.data.energy = o.data.energy if not show4 else o.data.energy
        loc, tgt, Nf, fl_ = camera(t); cam.location = loc; cam.data.lens = fl_
        d_ = tgt - loc; zc = -d_.normalized(); up = V((0, 0, 1)); xc = up.cross(zc).normalized(); yc = zc.cross(xc)
        cam.rotation_quaternion = Matrix((xc, yc, zc)).transposed().to_quaternion(); cam.data.dof.focus_distance = (V(tuple(flight_path(pulled(t))[0][0])) - loc).length if shot(t) == 2 else d_.length; cam.data.dof.aperture_fstop = Nf
        sc.render.use_motion_blur = k in (0, 1); sc.render.motion_blur_shutter = 0.25 if k == 0 else 0.5
    return sc, update


if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.frame_set(int(round(float(tt) * FPS))); update(float(tt))
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); sc.frame_set(fr); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
