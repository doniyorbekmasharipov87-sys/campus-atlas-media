"""CAN EMPTY BE STIFFER? — CAE-L-20261224-SHAFT — one master Blender Cycles scene for the whole 150 s film (9000 frames @ 60 fps).
Usage:  python3 shaft.py render <f0> <f1> <outdir> [spp]     (global frame numbers, skips frames that exist -> resumable)
        python3 shaft.py still <t1,t2,...> <outdir> [spp]
        python3 shaft.py anchors <out.json>                   (per-frame 2D screen positions of label anchors, no rendering)
Units: 1 BU = 10 mm.  Real numbers (verified): G = 80 GPa, L = 500 mm, solid r = 12 mm, tube Ro = 20 / Ri = 16 mm,
A = 144*pi mm^2 (both), m = 1.776 kg (rho 7850), Js = 32 572 mm^4, Jh = 148 384 mm^4 (x4.556), T = 50 N*m,
theta_s = TL/(G Js) = 0.5497 deg, theta_h = 0.1207 deg, tau_max 18.42 vs 6.74 MPa (tube inner 5.39 MPa).
Twist is shown EXAGGERATED x20 (SimpleDeform twist = linear theta(x) = T x/(G J), the exact elastic solution); numbers are never exaggerated."""
import sys, os, math, json, time
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
import realkit as rk

FPS = 60
RES = (960, 540)
EXAG = 20.0
TH_S, TH_H = math.radians(0.549702602), math.radians(0.120666425)
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.34, 0.077, 0.72), (0.0, 0.91, 0.35)   # linear sRGB of #00E5FF #9D4EDD #00F5A0
YS, YH, ZA = -7.0, 7.0, 6.0            # solid shaft axis y, hollow shaft axis y, axis height
X0, X1 = -25.0, 25.0                   # fixed end, free end
STAGE = {"s": Vector((-8.0, -30.0, 10.0)), "h": Vector((8.0, -30.0, 10.0))}
MAG = 3.0                              # magnified cross-sections on the stage
STAGE_DX = {"s": 2.0, "h": -0.5}       # after 25.1 s the solid slice lands 2 BU closer, so both slices clear the formula panel
BAL_X, BAL_Z, BAL_ARM = 0.75, 18.3, 6.75 # equal-arm balance (pivot x, beam height, arm) hanging over the stage slices

W = json.load(open(os.path.join(HERE, "..", "voice", "w.json")))


def WT(sec, tok, n=1):
    k = 0
    for w in W["words"]:
        if w["sec"] == sec and w["text"].lower().strip(".,;:?!") == tok.lower():
            k += 1
            if k == n: return w["start"]
    raise KeyError((sec, tok))


def smooth(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def vlerp(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def seg(t, t0, t1): return smooth((t - t0) / (t1 - t0))


# ---------------------------------------------------------------- key times (synced to the narration)
T_LOAD_ON1, T_LOAD_FULL1, T_LOAD_OFF1, T_LOAD_ZERO1 = 0.3, 2.6, 12.6, 14.2      # hook: load pulse
T_CUT = WT("section", "cut")                                                     # slices leave the shafts
T_EXPL0, T_EXPL1 = WT("polar", "material") - 0.2, WT("polar", "material") + 1.6  # exploded rings
T_REASM0 = WT("polar", "four", 2) - 0.6; T_REASM1 = T_REASM0 + 1.6
T_JS = WT("polar", "thirty-two"); T_JH = WT("polar", "forty-eight")
T_LOAD_ON2 = WT("twist", "fifty"); T_LOAD_FULL2 = T_LOAD_ON2 + 2.6
T_SOLID = WT("twist", "solid"); T_TUBE = WT("twist", "tube")
T_ENL = WT("twist", "enlarged") - 0.6
T_STRESS = WT("stress", "shear"); T_ST_TUBE = WT("stress", "six")
T_LIM = WT("limits", "two"); T_THIN = WT("limits", "thin")
T_CLOSE = WT("close", "same")


T_SW0, T_SW1 = WT("section", "twenty", 2), WT("section", "same") + 0.2          # area sweep: same angle -> same area
T_BAL = WT("section", "weigh") - 0.3                                             # slices hang on the balance


def sweep(t): return seg(t, T_SW0, T_SW1)
def bal_in(t): return seg(t, T_BAL - 1.3, T_BAL) * (1 - seg(t, 44.7, 45.9))
def bal_tilt(t):
    """Damped swing of a loaded equal-arm balance (small nudge at t = T_BAL); equal masses -> settles level. Radians."""
    u = t - T_BAL
    return 0.0 if u <= 0 else math.radians(3.4) * math.exp(-0.95 * u) * math.sin(2 * math.pi * 0.62 * u) * (1 - seg(t, 44.0, 44.7))


def load(t):
    if t < T_LOAD_ZERO1:
        return seg(t, T_LOAD_ON1, T_LOAD_FULL1) * (1 - seg(t, T_LOAD_OFF1, T_LOAD_ZERO1))
    return seg(t, T_LOAD_ON2, T_LOAD_FULL2)


# ---------------------------------------------------------------- materials
def emissive(name, col, strength=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.4
    return m


def radial_decal_mat(name, k, power, c0, c1, strength=2.5, alpha_floor=0.0):
    """Emission whose value = clamp((k*rho)^power) where rho = |object coords| (BU, before scaling)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "LENGTH"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = k
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power; pw.use_clamp = True
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*c0, 1); ramp.color_ramp.elements[1].color = (*c1, 1)
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY_ADD"; st.inputs[1].default_value = strength; st.inputs[2].default_value = 0.15
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    L = nt.links.new
    L(tc.outputs["Object"], vm.inputs[0]); L(vm.outputs["Value"], mul.inputs[0]); L(mul.outputs[0], pw.inputs[0])
    L(pw.outputs[0], ramp.inputs[0]); L(ramp.outputs["Color"], em.inputs["Color"]); L(pw.outputs[0], st.inputs[0]); L(st.outputs[0], em.inputs["Strength"])
    L(em.outputs[0], out.inputs["Surface"])
    return m


def sweep_mat(name, col, strength):
    """Emission shown only where the clockwise angle from the top is < phi (value node 'phi', radians); transparent elsewhere."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); at = N("ShaderNodeMath"); at.operation = "ARCTAN2"
    wr = N("ShaderNodeMath"); wr.operation = "WRAP"; wr.inputs[1].default_value = 2 * math.pi; wr.inputs[2].default_value = 0.0
    ph = N("ShaderNodeValue"); ph.name = "phi"; lt = N("ShaderNodeMath"); lt.operation = "LESS_THAN"
    em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); out = N("ShaderNodeOutputMaterial")
    L(tc.outputs["Object"], sp.inputs[0]); L(sp.outputs["X"], at.inputs[0]); L(sp.outputs["Z"], at.inputs[1]); L(at.outputs[0], wr.inputs[0])
    L(wr.outputs[0], lt.inputs[0]); L(ph.outputs[0], lt.inputs[1]); L(lt.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"]); return m


def mats():
    M = {}
    M["chrome"] = rk.material("chrome", (0.93, 0.93, 0.95), metal=1.0, rough=0.05)
    M["brushed"] = rk.material("brushed", (0.74, 0.75, 0.77), metal=1.0, rough=0.24)
    M["titan"] = rk.material("titan", (0.34, 0.35, 0.38), metal=1.0, rough=0.32)
    M["dark"] = rk.material("dark", (0.035, 0.035, 0.04), metal=0.85, rough=0.28)
    M["floor"] = rk.material("floor", (0.004, 0.004, 0.005), metal=0.0, rough=0.06)
    M["glass"] = rk.material("glass", (0.85, 0.97, 1.0), metal=0.0, rough=0.0, trans=1.0, ior=1.5)
    M["cyanE"] = emissive("cyE", CYAN, 4.0); M["violetE"] = emissive("viE", (0.55, 0.25, 1.0), 4.0); M["emerald"] = emissive("emE", EMERALD, 5.0)
    M["white"] = emissive("whE", (0.9, 0.95, 1.0), 3.0)
    M["cyanmet"] = rk.material("cyanmet", CYAN, metal=1.0, rough=0.22); M["violetmet"] = rk.material("violetmet", VIOLET, metal=1.0, rough=0.22)
    M["fill"] = sweep_mat("fill", EMERALD, 0.8)
    # r^2 weighting (both slices on one scale: rho/20 mm), tau = T rho / J on one scale (18.42 MPa = 1)
    M["r2"] = radial_decal_mat("r2", 1 / 2.0, 2.0, VIOLET, CYAN, 1.0)
    M["tau_s"] = radial_decal_mat("tau_s", 1 / 1.2, 1.0, (0.01, 0.01, 0.02), EMERALD, 1.1)
    M["tau_h"] = radial_decal_mat("tau_h", 6.7393 / 18.4207 / 2.0, 1.0, (0.01, 0.01, 0.02), EMERALD, 1.1)
    return M


# ---------------------------------------------------------------- geometry helpers
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mesh_obj(name, bm, mat, smooth_shade=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = smooth_shade
    return o


def shaft_mesh(name, r_out, r_in, length, mat, nx=60, nt=96):
    """Shaft along +X from x = 0 to length (origin = fixed end on the axis). r_in = 0 -> solid."""
    bm = bmesh.new()
    def ring(r, x): return [bm.verts.new((x, r * math.cos(2 * math.pi * i / nt), r * math.sin(2 * math.pi * i / nt))) for i in range(nt)]
    outer = [ring(r_out, length * k / nx) for k in range(nx + 1)]
    for k in range(nx):
        for i in range(nt):
            j = (i + 1) % nt; bm.faces.new((outer[k][i], outer[k][j], outer[k + 1][j], outer[k + 1][i]))
    if r_in > 0:
        inner = [ring(r_in, length * k / nx) for k in range(nx + 1)]
        for k in range(nx):
            for i in range(nt):
                j = (i + 1) % nt; bm.faces.new((inner[k][i], inner[k + 1][i], inner[k + 1][j], inner[k][j]))
        for k, s in ((0, 1), (nx, -1)):
            for i in range(nt):
                j = (i + 1) % nt
                f = (outer[k][i], inner[k][i], inner[k][j], outer[k][j]) if s > 0 else (outer[k][i], outer[k][j], inner[k][j], inner[k][i])
                bm.faces.new(f)
    else:
        for k, s in ((0, 1), (nx, -1)):
            c = bm.verts.new((length * k / nx, 0, 0))
            for i in range(nt):
                j = (i + 1) % nt
                bm.faces.new((c, outer[k][j], outer[k][i]) if s > 0 else (c, outer[k][i], outer[k][j]))
    o = mesh_obj(name, bm, mat)
    bm2 = None
    # flat end faces: mark non-cylindrical faces flat
    for p in o.data.polygons: p.use_smooth = abs(p.normal.x) < 0.5
    return o


def stripes_mesh(name, r, length, mat, n=6, width=0.11, nx=60, rings=11):
    """Emissive surface grid: n longitudinal stripes (become helices under twist) + circumferential rings."""
    bm = bmesh.new(); rr = r * 1.004
    for s in range(n):
        a0 = 2 * math.pi * s / n; da = width / r / 2
        row = []
        for k in range(nx + 1):
            x = length * k / nx
            row.append((bm.verts.new((x, rr * math.cos(a0 - da), rr * math.sin(a0 - da))), bm.verts.new((x, rr * math.cos(a0 + da), rr * math.sin(a0 + da)))))
        for k in range(nx):
            bm.faces.new((row[k][0], row[k + 1][0], row[k + 1][1], row[k][1]))
    nt = 96
    for q in range(rings):
        x = length * (q + 0.5) / rings; vv = []
        for i in range(nt):
            a = 2 * math.pi * i / nt
            vv.append((bm.verts.new((x - 0.04, rr * math.cos(a), rr * math.sin(a))), bm.verts.new((x + 0.04, rr * math.cos(a), rr * math.sin(a)))))
        for i in range(nt):
            j = (i + 1) % nt; bm.faces.new((vv[i][0], vv[j][0], vv[j][1], vv[i][1]))
    return mesh_obj(name, bm, mat, False)


def twist_mod(o, angle_ref):
    m = o.modifiers.new("tw", "SIMPLE_DEFORM"); m.deform_method = "TWIST"; m.deform_axis = "X"; m.angle = 0.0
    m.limits = (0.0, 1.0); return m


def disc(name, r_out, r_in, thick, mat, nt=128):
    """Disc / annulus with its axis along local Y (front face at -Y)."""
    bm = bmesh.new()
    def ring(r, y): return [bm.verts.new((r * math.cos(2 * math.pi * i / nt), y, r * math.sin(2 * math.pi * i / nt))) for i in range(nt)]
    o_f, o_b = ring(r_out, -thick / 2), ring(r_out, thick / 2)
    for i in range(nt):
        j = (i + 1) % nt; bm.faces.new((o_f[i], o_b[i], o_b[j], o_f[j]))
    if r_in > 0:
        i_f, i_b = ring(r_in, -thick / 2), ring(r_in, thick / 2)
        for i in range(nt):
            j = (i + 1) % nt
            bm.faces.new((i_f[i], i_f[j], i_b[j], i_b[i]))
            bm.faces.new((o_f[i], o_f[j], i_f[j], i_f[i])); bm.faces.new((o_b[i], i_b[i], i_b[j], o_b[j]))
    else:
        cf, cb = bm.verts.new((0, -thick / 2, 0)), bm.verts.new((0, thick / 2, 0))
        for i in range(nt):
            j = (i + 1) % nt; bm.faces.new((cf, o_f[j], o_f[i])); bm.faces.new((cb, o_b[i], o_b[j]))
    o = mesh_obj(name, bm, mat)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.y) < 0.5
    return o


def cyl(r, h, loc, m, v=64, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    return o


def box(sx, sy, sz, loc, m, bevel=0.15):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object
    o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o


def arrow(length, radius, m, name="arrow"):
    """Arrow along +Z from its origin (parent empty)."""
    e = link(bpy.data.objects.new(name, None))
    s = cyl(radius, length * 0.74, (0, 0, length * 0.37), m, v=24); s.parent = e
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=radius * 2.6, depth=length * 0.26, location=(0, 0, length * 0.87))
    c = bpy.context.active_object; c.data.materials.append(m); c.parent = e
    return e


def curved_arrow(R, a0, a1, r, m, name):
    """Torque arrow: arc in the local YZ plane (axis X) from angle a0 to a1 with a cone at a1."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); n = 40; sp.points.add(n - 1)
    for i in range(n):
        a = lerp(a0, a1, i / (n - 1)); sp.points[i].co = (0, R * math.cos(a), R * math.sin(a), 1)
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r * 2.8, depth=r * 7, location=(0, 0, 0))
    c = bpy.context.active_object; c.data.materials.append(m); c.parent = o
    # cone at a1 pointing along the tangent (direction of increasing angle)
    c.location = (0, R * math.cos(a1), R * math.sin(a1))
    tang = Vector((0, -math.sin(a1), math.cos(a1)))
    c.rotation_euler = tang.to_track_quat("Z", "X").to_euler()
    return o


def set_vis(objs, vis):
    for o in objs:
        o.hide_render = not vis
        for ch in o.children: ch.hide_render = not vis


# ---------------------------------------------------------------- lights
def lights(sc):
    def L(loc, e, size, col, tgt):
        o = rk.area_light(sc, loc, e, size, tgt); o.data.color = col; o.visible_camera = False; o.visible_transmission = False; return o
    tgt = (0, 0, 5)
    L((-40, -22, 26), 52000, 10, CYAN, tgt)               # cyan rim, left front
    L((40, -18, 22), 52000, 10, (0.62, 0.35, 1.0), tgt)   # violet rim, right front
    L((6, -44, 60), 30000, 22, (1, 1, 1), tgt)            # soft key from above front
    L((0, 40, 34), 36000, 26, (0.9, 0.95, 1.0), tgt)      # back light
    L((0, -46, 24), 22000, 14, (1, 1, 1), (0, -30, 10))    # stage key (cross-sections)


# ---------------------------------------------------------------- build
def build(spp):
    sc = rk.scene(res=RES, samples=spp, fps=FPS); M = mats()
    bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.active_object.data.materials.append(M["floor"])
    # bench
    box(31.5, 13.0, 0.5, (0.5, 0, 0.5), M["dark"], 0.25)                       # base plate (630 x 260 mm)
    box(2.4, 12.0, 5.2, (X0 - 2.4, 0, 6.2), M["titan"], 0.3)                    # fixed-end clamp block
    for y in (YS, YH):
        cyl(2.9, 0.8, (X0 - 0.1, y, ZA), M["chrome"], rot=(0, math.pi / 2, 0))   # clamp collars
        for dz in (-3.6, 3.6):
            cyl(0.45, 0.6, (X0 + 0.2, y + 2.4, ZA + dz * 0.0 + dz), M["chrome"], v=6, rot=(0, math.pi / 2, 0))
    for y in (YS, YH):                                                          # bearing pillow blocks near the free end
        box(1.2, 2.6, 2.3, (21.0, y, 2.3), M["titan"], 0.2)
        rr = 1.2 if y == YS else 2.0
        b = disc("bearing", rr + 1.3, rr + 0.05, 2.0, M["chrome"]); b.rotation_euler = (0, 0, math.pi / 2); b.location = (21.0, y, ZA)
        rg = disc("bring", rr + 1.45, rr + 1.25, 2.1, M["cyanmet"] if y == YS else M["violetmet"]); rg.rotation_euler = (0, 0, math.pi / 2); rg.location = (21.0, y, ZA)
    # shafts (origin at the fixed end)
    S = {}
    for key, y, ro, ri, smat in (("s", YS, 1.2, 0.0, M["cyanE"]), ("h", YH, 2.0, 1.6, M["violetE"])):
        sh = shaft_mesh("shaft_" + key, ro, ri, X1 - X0, M["brushed"]); sh.location = (X0, y, ZA)
        st = stripes_mesh("stripes_" + key, ro, X1 - X0, smat); st.location = (X0, y, ZA)
        mods = [twist_mod(sh, 0), twist_mod(st, 0)]
        # free-end hub + lever (100 mm) pointing to -Y, rotates with the end
        piv = link(bpy.data.objects.new("pivot_" + key, None)); piv.location = (X1, y, ZA)
        hub = disc("hub", ro + 1.0, ro + 0.02, 1.6, M["titan"]); hub.parent = piv; hub.rotation_euler = (0, 0, math.pi / 2); hub.location = (-0.9, 0, 0)
        hl = (10.0 - ro) / 2; lev = box(0.45, hl, 0.55, (-0.9, -(ro + hl), 0), M["chrome"], 0.12); lev.parent = piv
        tipb = cyl(0.55, 1.0, (-0.9, -10.0, 0), M["cyanmet"] if key == "s" else M["violetmet"], rot=(0, math.pi / 2, 0)); tipb.parent = piv
        # fixed angle scale near the lever tip (ticks every 2 deg of the EXAGGERATED angle)
        ticks = []
        for d in range(0, 16, 2):
            a = math.radians(d); rr = 11.0 if d % 10 else 11.25
            tk = box(0.05, 0.3 if d % 10 else 0.55, 0.05, (X1 - 0.9, y - rr * math.cos(a), ZA - rr * math.sin(a)), M["white"], 0)
            tk.rotation_euler = (a, 0, 0); ticks.append(tk)
        F = arrow(4.0, 0.16, M["emerald"], "F_" + key)                           # 500 N at the lever tip, downward
        TQ = curved_arrow(ro + 3.4, math.radians(200), math.radians(320), 0.16, M["emerald"], "TQ_" + key); TQ.location = (X1 + 1.8, y, ZA)
        S[key] = dict(shaft=sh, stripes=st, mods=mods, piv=piv, F=F, TQ=TQ, ticks=ticks, ro=ro, ri=ri, y=y)
    # --- cross-section slices (magnified x4 on the stage) and their decals
    for key, ro, ri, col in (("s", 1.2, 0.0, "cyanmet"), ("h", 2.0, 1.6, "violetmet")):
        root = link(bpy.data.objects.new("slice_" + key, None))
        body = disc("sbody_" + key, ro, ri, 0.3, M["brushed"]); body.parent = root
        edge = disc("sedge_" + key, ro + 0.06, ro, 0.32, M[col]); edge.parent = root
        dec = {}
        for dn in ("fill", "r2", "tau"):
            mat = M["fill"] if dn == "fill" else M["r2"] if dn == "r2" else M["tau_" + key]
            d = disc(f"dec_{dn}_{key}", ro - 0.005, ri + 0.005 if ri else 0.0, 0.02, mat); d.parent = root; d.location = (0, -0.165, 0)
            dec[dn] = d
        # exploded concentric rings (2 mm each) for the polar-moment explanation
        rings = []
        edges = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2] if key == "s" else [1.6, 1.8, 2.0]
        for a, b in zip(edges[:-1], edges[1:]):
            rg = disc(f"ring_{key}", b - 0.012, a + 0.012 if a > 0 else 0.0, 0.3, M["r2"]); rg.parent = root; rings.append(rg)
        # dimension arrows (white): solid r at 45 deg; tube Ro at 135 deg, Ri at -45 deg
        dims = []
        for (rad, ang) in ([(1.2, 45)] if key == "s" else [(2.0, 135), (1.6, 25)]):
            e = arrow(rad, 0.022, M["white"], "dim"); e.parent = root; e.location = (0, -0.2, 0)
            e.rotation_euler = (0, math.radians(90 - ang), 0); dims.append(e)
        # shear-stress arrows tau(rho) on two radial lines (up: +x direction, down: -x) — same scale: 18.42 MPa = 0.9 BU
        tarr = []
        rhos = [0.2, 0.4, 0.6, 0.8, 1.0, 1.2] if key == "s" else [1.6, 1.8, 2.0]
        J = 32572.03 if key == "s" else 148383.70
        for rho in rhos:
            tau = 50000 * rho * 10 / J                        # MPa (rho in BU -> mm)
            for sgn in (1, -1):
                a = arrow(max(0.05, tau / 18.4207 * 0.9), 0.02, M["emerald"], "tau"); a.parent = root
                a.location = (0, -0.22, sgn * rho); a.rotation_euler = (0, sgn * math.pi / 2, 0); tarr.append((a, tau, rho, sgn))
        # ring explanation: shear arrow (length ~ rho, equal twist rate) + lever arm rho on every 2-mm ring
        gam, arms = [], []
        for rg, b in zip(rings, edges[1:]):
            a = arrow(0.62 * b, 0.03, M["emerald"], "gam"); a.parent = rg; a.location = (0, -0.2, b - 0.1); a.rotation_euler = (0, math.pi / 2, 0); gam.append(a)
            c = link(bpy.data.objects.new("arm", None)); c.parent = rg; c.location = (0, -0.2, 0)
            cc = cyl(0.02, b - 0.1, (0, 0, (b - 0.1) / 2), M["white"], v=12); cc.parent = c; arms.append(c)
        S[key].update(gam=gam, arms=arms)
        if key == "h":
            wl = arrow(0.4, 0.03, M["emerald"], "wall"); wl.parent = root; wl.location = (1.6 * math.sin(math.radians(60)), -0.22, 1.6 * math.cos(math.radians(60))); wl.rotation_euler = (0, math.radians(60), 0)
            S[key]["wall"] = wl
        S[key]["width"] = []
        for sg in (1, -1):                                                     # outer-diameter arrows across the shaft (top view)
            a = arrow(ro, 0.1, M["emerald"], "width"); a.location = (-6.0, YS if key == "s" else YH, ZA + ro + 0.4); a.rotation_euler = (-sg * math.pi / 2, 0, 0); S[key]["width"].append(a)
        S[key].update(slice=root, body=body, edge=edge, dec=dec, rings=rings, dims=dims, tarr=tarr)
    # J bars (heights proportional to J: 32 572 vs 148 384 mm^4 -> 3.0 vs 13.667 BU)
    bars = {}
    for key, x, hgt, m in (("s", 16.0, 3.0, M["cyanE"]), ("h", 19.4, 3.0 * 148383.70 / 32572.03, M["violetE"])):
        bb = cyl(0.9, 1.0, (x, -30.0, 0.0), m, v=48); bb["H"] = hgt; bars[key] = bb
        gl = cyl(1.05, 1.0, (x, -30.0, 0.0), M["glass"], v=48); gl["H"] = hgt; bars[key + "g"] = gl
    bars["plinth"] = box(3.6, 1.4, 0.8, (17.7, -30.0, -1.0), M["titan"], 0.12)            # plinth rises first (keeps the bars above the captions)
    # equal-arm balance: column + beam (knife edge) + hangers down to the slice tops
    bal = dict(col=cyl(0.28, BAL_Z + 0.4, (BAL_X, -28.6, 0), M["titan"]), foot=cyl(1.3, 0.5, (BAL_X, -28.6, 0), M["chrome"]))
    beam = link(bpy.data.objects.new("beam", None)); bm_ = box(BAL_ARM + 0.4, 0.22, 0.3, (0, 0, 0), M["chrome"], 0.1); bm_.parent = beam
    hub = cyl(0.62, 1.0, (0, 0, 0), M["cyanmet"], rot=(math.pi / 2, 0, 0)); hub.parent = beam
    nd = cyl(0.07, 2.6, (0, -0.3, -1.6), M["white"], v=16); nd.parent = beam          # pointer (moves with the beam)
    bal["beam"] = beam; bal["hang"] = {}
    for key, ro in (("s", 1.2), ("h", 2.0)):
        bal["hang"][key] = (cyl(0.12, 1.0, (0, -30, 0), M["chrome"], v=16), cyl(0.3, 0.7, (0, -30, 0), M["cyanmet" if key == "s" else "violetmet"], rot=(math.pi / 2, 0, 0)))
    S["bal"] = bal
    lights(sc)
    cam = rk.camera(sc, (0, -60, 14), (0, 0, 5), lens=40); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 8.0
    cam.data.shift_x = 0.07; cam.data.clip_end = 2000
    return sc, cam, S, bars


# ---------------------------------------------------------------- camera system
def orbit(t, t0, t1, a0, a1, rad, z, tgt, lens=40):
    u = seg(t, t0, t1) if t1 > t0 else 1.0; a = math.radians(lerp(a0, a1, u))
    return (tgt[0] + rad * math.cos(a), tgt[1] + rad * math.sin(a), z), tgt, lens


CAM_ST0, CAM_ST1, TGT_ST = (1.5, -75.5, 13.0), (4.9, -72.5, 12.0), (4.5, -30, 10)      # stage (section) camera


def slice_pos(key, t):
    """Slice centre: free end of the shaft -> stage (arc), plus the small vertical swing while it hangs on the balance."""
    u = slice_out(t, key); home = Vector((X1 + 0.4, YS if key == "s" else YH, ZA))
    dest = STAGE[key] + Vector((STAGE_DX[key] * seg(t, 25.1, 27.2), 0, 0))
    p = home.lerp(dest, u) + Vector((0, 0, lerp(9.0, 5.0, seg(t, 25.02, 26.2)) * math.sin(math.pi * u)))
    p.z -= (-1 if key == "s" else 1) * BAL_ARM * math.sin(bal_tilt(t)); return p


TGT_T = (27.0, -3.0, 4.6)


def jcam(t):      # J comparison: slow side drift, never static
    w = max(0.0, min(1.0, (t - T_JS) / 12.0)); return (lerp(6.0, 13.5, w), lerp(-78.0, -76.5, w), lerp(17.0, 14.5, w))


def tcam(t):      # equal-torque test from the free ends: slow arc
    w = max(0.0, min(1.0, (t - 70.6) / (T_SOLID - 70.6))); a = math.radians(lerp(-72, -50, w)); return (TGT_T[0] + 47 * math.cos(a), TGT_T[1] + 47 * math.sin(a), lerp(17, 13, w))


def dr(t, t0, t1, a, b): return vlerp(a, b, max(0.0, min(1.0, (t - t0) / (t1 - t0))))      # constant-speed drift


# shot table after the torque test: (start, blend s, loc(t), target(t), lens, f-stop); every shot keeps drifting, blends start from the moving previous shot
SHOTS = [
    (70.6, 0.1, tcam, lambda t: TGT_T, 40, 11),
    (T_SOLID - 0.3, 1.2, lambda t: dr(t, 79, 84, (52, -32, 12), (49, -26, 9.5)), lambda t: (28.5, -9.5, 3.4), 48, 8),                    # MACRO solid lever + scale
    (T_TUBE - 0.3, 1.2, lambda t: dr(t, 82.5, 87, (50, -16, 18), (46, -11, 15)), lambda t: (28.0, 3.2, 4.2), 46, 8),                      # MACRO tube lever + scale
    (T_ENL, 1.2, lambda t: dr(t, 86, 92, (60, -34, 17), (56, -26, 15)), lambda t: (27.0, -4.8, 4.0), 41, 11),                             # both ends: x20 -> x1 -> x20
    (91.4, 2.0, lambda t: dr(t, 91.4, T_LIM, CAM_ST0, CAM_ST1), lambda t: TGT_ST, 40, 11),                                                 # SECTION: shear stress
    (T_LIM - 0.3, 1.8, lambda t: dr(t, 104, 113, (4, -7, 60), (9, -5, 52)), lambda t: dr(t, 104, 113, (6, 0, 6), (8, 0, 6)), 41, 16),     # TOP VIEW: 24 vs 40 mm
    (T_THIN - 0.6, 1.5, lambda t: dr(t, 112, 119, (18, -68, 14), (8, -65, 12)), lambda t: (11.8, -30, 9.4), 43, 11),                       # SECTION: 4 mm wall
]


def shots(t):
    k = max(i for i, s in enumerate(SHOTS) if t >= s[0]); ts, bl, L, G, lens, fs = SHOTS[k]
    u = seg(t, ts, ts + bl) if k else 1.0
    if u >= 1: return L(t), G(t), lens, fs
    _, _, L0, G0, l0, f0 = SHOTS[k - 1]; loc = vlerp(L0(t), L(t), u); tg = vlerp(G0(t), G(t), u)
    if k == 4: tg = vlerp(tg, tuple((slice_pos("s", t) + slice_pos("h", t)) / 2), seg(t, 91.4, 92.1) * (1 - seg(t, 92.6, 93.4)))
    return loc, tg, lerp(l0, lens, u), lerp(f0, fs, u)


def exag(t):
    """Display factor of the twist: x20, except the honesty check (88-90.5 s) where it runs down to the true x1 and back."""
    return EXAG - (EXAG - 1.0) * seg(t, 87.0, 88.2) * (1 - seg(t, 90.1, 91.4))


def ring_cam(t):
    """3/4 orbit of the exploded rings: fast swing to the side, then a slow continuous drift (never static)."""
    u = seg(t, 45.3, T_EXPL1 + 0.4); w = max(0.0, min(1.0, (t - 45.3) / (T_JS - 1.0 - 45.3)))
    a = math.radians(lerp(math.degrees(math.atan2(CAM_ST1[1] - TGT_ST[1], CAM_ST1[0] - TGT_ST[0])), -140, u) + 16 * w * u); r = lerp(42.0, 41.0, u)
    tgt = vlerp(TGT_ST, (4.5, -33, 9.5), u)
    return (tgt[0] + r * math.cos(a), tgt[1] + r * math.sin(a), lerp(CAM_ST1[2], 21.0, u)), tgt, 40, 11


def camera_at(t):
    """Returns (loc, target, lens, fstop). Shot list (labels mirrored in composite.py)."""
    sh = WT
    if t < 4.2:                                                     # MACRO: free end of the tube (bore) + levers
        u = seg(t, 0, 4.2); return vlerp((52, -24, 17), (44, -17, 12.5), u), vlerp((22, 0, 4.5), (23, 1.5, 5.0), u), 40, 5.6
    if t < 8.6:                                                     # MACRO TRACKING along the solid shaft
        u = (t - 4.2) / 4.4; x = lerp(18.5, -14.0, smooth(u)); return (x, -17.0, 8.5), (x - 3.0, -7.0, 6.0), 45, 5.6
    if t < 14.0:                                                    # SIDE VIEW: both shafts, levers at different angles
        u = seg(t, 8.6, 14.0); return vlerp((14, -56, 15), (6, -54, 12), u), (3, 0, 4.5), 40, 11
    if t < 23.4:                                                    # 360 ORBIT of the bench
        loc, tgt, lens = orbit(t, 14.0, 23.4, -80, 280, lerp(56, 52, seg(t, 14, 23.4)), 24.0, (0, 0, 4.5)); return loc, tgt, lens, 11
    if t < T_CUT + 3.8:                                             # CUTAWAY / SECTION: follow the slices to the stage
        u = seg(t, 23.4, T_CUT + 3.8)
        p0, q0 = orbit(23.4, 14.0, 23.4, -80, 280, 52, 24.0, (0, 0, 4.5))[:2]
        mid = (44, -40, 16)
        if u < 0.5:
            c = (slice_pos("s", t) + slice_pos("h", t)) / 2
            return vlerp(p0, mid, u * 2), vlerp(vlerp(q0, (22, -12, 6), u * 2), tuple(c), seg(t, 25.0, 25.9)), 40, 11
        v = (u - 0.5) * 2; q = vlerp((22, -12, 6), TGT_ST, smooth(v))
        c = (slice_pos("s", t) + slice_pos("h", t)) / 2; w = seg(t, 25.0, 25.9) * (1 - seg(t, 26.2, 27.4))        # keep both flying slices in frame
        return vlerp(mid, CAM_ST0, v), vlerp(q, tuple(c), w), 40, 11
    if t < 45.3:                                                    # SECTION VIEW (front, magnified)
        u = seg(t, T_CUT + 3.8, 45.3); return vlerp(CAM_ST0, CAM_ST1, u), TGT_ST, 40, 11
    if t < T_JS - 1.0:                                              # 3/4 ORBIT: exploded rings
        return ring_cam(t)
    if t < 70.6:                                                    # FRONT RAISED VIEW: J bars
        p0, q0, l0, _ = ring_cam(T_JS - 1.0)
        u = seg(t, T_JS - 1.0, T_JS + 0.8); return vlerp(p0, jcam(t), u), vlerp(q0, (9.4, -30, 9.4), u), lerp(l0, 35, u), 11
    if t < T_SOLID - 0.3:                                           # SIDE VIEW: load applied
        u = seg(t, 70.6, 72.8); return vlerp(jcam(t), tcam(t), u), vlerp((9.4, -30, 9.4), TGT_T, u), lerp(35, 40, u), 11
    if t < T_CLOSE - 0.4: return shots(t)
    # closing 360 ORBIT (loaded), title and end card on top
    u0 = seg(t, T_CLOSE - 0.4, T_CLOSE + 1.6)
    loc, tgt, lens = orbit(t, T_CLOSE - 0.4, 150.0, -40, 250, lerp(60, 66, seg(t, T_CLOSE, 150)), lerp(19, 27, seg(t, T_CLOSE, 150)), (0, 0, 4.5))
    if u0 < 1: loc = vlerp(SHOTS[-1][2](t), loc, u0); tgt = vlerp(SHOTS[-1][3](t), tgt, u0)
    return loc, tgt, lerp(SHOTS[-1][4], 40, u0), 11


# ---------------------------------------------------------------- per-frame update
def slice_out(t, key="s"):
    """0 = slice sits at the free end of its shaft, 1 = on the stage. Two trips: section (cut) and stress."""
    a = seg(t, T_CUT + 0.3, T_CUT + 3.3) * (1 - seg(t, 70.0, 71.4))
    b = seg(t, 91.2, 93.4) * (1 - (seg(t, T_LIM - 0.2, T_LIM + 1.0) if key == "s" else seg(t, T_CLOSE - 0.5, T_CLOSE + 1.0)))
    return max(a, b)


def make_update(sc, cam, S, bars):
    M_fill = bpy.data.materials["fill"].node_tree.nodes["phi"].outputs[0]
    def update(t):
        ld = load(t)
        for key, th in (("s", TH_S), ("h", TH_H)):
            d = S[key]; ang = th * exag(t) * ld                          # exaggerated x20 for display only
            for m in d["mods"]: m.angle = ang
            d["piv"].rotation_euler = (ang, 0, 0)
            shown = ld > 0.02
            set_vis([d["F"], d["TQ"]], shown)
            s = 0.4 + 0.6 * ld; d["F"].scale = (1, 1, s); d["TQ"].scale = (1, 1, 1)
            # F arrow: at the lever tip (moves with the lever), pointing down, tail above the tip
            tip = Vector((X1 - 0.9, d["y"] - 10.0 * math.cos(ang), ZA - 10.0 * math.sin(ang)))
            d["F"].location = tip + Vector((0, 0, 4.6 * s)); d["F"].rotation_euler = (math.pi, 0, 0)
            # slices
            u = slice_out(t, key); vis = u > 0.002
            set_vis([d["slice"]], vis)
            p = slice_pos(key, t)
            d["slice"].location = p
            d["slice"].rotation_euler = (0, 0, lerp(math.pi / 2, 0.0, u))      # face +X at the shaft end -> face -Y (camera) on stage
            sc_ = lerp(1.0, MAG, u); d["slice"].scale = (sc_, sc_, sc_)
            stress_phase = t >= 91.0
            ex = seg(t, T_EXPL0, T_EXPL1) * (1 - seg(t, T_REASM0, T_REASM1))
            on_rings = 0 < ex
            d["body"].hide_render = (not vis) or on_rings
            d["edge"].hide_render = (not vis) or on_rings
            d["dec"]["fill"].hide_render = not (vis and not stress_phase and T_SW0 <= t < T_EXPL0)
            d["dec"]["r2"].hide_render = not (vis and not stress_phase and t >= T_EXPL0 and not on_rings)
            d["dec"]["tau"].hide_render = not (vis and stress_phase and t < T_THIN - 1.2)
            for k, rg in enumerate(d["rings"]):
                rg.hide_render = not (vis and on_rings)
                n_ = len(d["rings"]); wave = 0.35 * math.exp(-((t - (WT("polar", "adds") + 0.33 * (k if key == "s" else k + 4))) / 0.28) ** 2)
                rg.location = (0, -ex * (0.62 * (n_ - 1 - k) + wave), 0)          # core comes forward, 2-mm rings separate along the axis
                g1 = seg(t, WT("polar", "shears") - 0.6 + 0.1 * k, WT("polar", "shears") + 0.5 + 0.1 * k) * (1 if t < T_REASM0 else 0)
                d["gam"][k].scale = (1, 1, max(1e-3, g1)); set_vis([d["gam"][k]], vis and on_rings and g1 > 0.01)
                g2 = seg(t, WT("polar", "longer") - 0.4, WT("polar", "longer") + 0.5) * (1 if t < T_REASM0 else 0)
                d["arms"][k].scale = (1, 1, max(1e-3, g2)); set_vis([d["arms"][k]], vis and on_rings and g2 > 0.01)
            # dimension arrows during the section narration
            tdim = {"s": [WT("section", "twelve")], "h": [WT("section", "twenty"), WT("section", "sixteen", 1)]}[key]
            for e, t0 in zip(d["dims"], tdim):
                g = seg(t, t0 - 0.2, t0 + 0.5) * (1 - seg(t, WT("section", "same") - 0.5, WT("section", "same")))
                e.scale = (1, 1, max(1e-3, g)); set_vis([e], vis and g > 0.01 and not stress_phase)
            # shear-stress arrows grow on the narration
            t_on = T_STRESS + 0.8 if key == "s" else T_ST_TUBE - 0.6
            ph = 2 * math.pi * (seg(t, 97.0, 101.8) if key == "s" else seg(t, T_ST_TUBE + 0.9, T_ST_TUBE + 3.9))      # axisymmetric field: same arrows at every angle
            for a, tau, rho, sg in d["tarr"]:
                g = seg(t, t_on, t_on + 1.4); a.scale = (1, 1, max(1e-3, g)); set_vis([a], vis and stress_phase and g > 0.01 and t < T_THIN - 1.2)
                a.location = (sg * rho * math.sin(ph), -0.22, sg * rho * math.cos(ph)); a.rotation_euler = (0, sg * math.pi / 2 + ph, 0)
            if key == "h":                                                     # 4 mm wall: thickness arrow + schematic ovalisation (n = 2)
                g = seg(t, T_THIN - 0.2, T_THIN + 0.4) * (1 - seg(t, 117.6, 118.2)); d["wall"].scale = (1, 1, max(1e-3, g)); set_vis([d["wall"]], vis and g > 0.01)
                ov = 0.13 * seg(t, WT("limits", "walls"), WT("limits", "buckle") + 0.6) * (1 - seg(t, 116.2, 117.4)); d["slice"].scale = (sc_ * (1 + ov), sc_, sc_ * (1 - ov))
            gw = seg(t, WT("limits", "forty") - 0.3, WT("limits", "forty") + 0.5) if key == "h" else seg(t, WT("limits", "twenty-four") - 0.3, WT("limits", "twenty-four") + 0.5)
            for a in d["width"]: a.scale = (1, 1, max(1e-3, gw)); set_vis([a], gw > 0.01 and t < T_THIN + 0.4)
        M_fill.default_value = sweep(t) * (2 * math.pi + 0.01)
        bi = bal_in(t); th = bal_tilt(t); bal = S["bal"]; on = bi > 0.002
        set_vis([bal["col"], bal["foot"], bal["beam"]] + [o for h in bal["hang"].values() for o in h], on)
        bal["col"].location.z = lerp(-(BAL_Z + 0.4) / 2 - 0.4, (BAL_Z + 0.4) / 2, bi); bal["foot"].location.z = lerp(-0.6, 0.25, min(1, bi * 4))
        top = lerp(27.0, BAL_Z, bi)                                       # beam comes down from above
        bal["beam"].location = (BAL_X, -30, top); bal["beam"].rotation_euler = (0, th, 0)
        for key, sg in (("s", -1), ("h", 1)):
            xe = BAL_X + sg * BAL_ARM * math.cos(th); ze = top - sg * BAL_ARM * math.sin(th)
            zs = S[key]["slice"].location.z + MAG * (S[key]["ro"] + 0.06) + lerp(9.0, 0.0, bi)
            rod, clip = bal["hang"][key]; h = max(0.05, ze - zs)
            rod.scale = (1, 1, h); rod.location = (xe, -30, zs + h / 2); clip.location = (xe, -30, zs + 0.1)
        # J bars rise with the numbers
        for key, t0 in (("s", T_JS), ("h", T_JH)):
            for kk in (key, key + "g"):
                b = bars[kk]; g = seg(t, t0 - 0.3, t0 + 1.2) * (1 - seg(t, 70.0, 71.0)); h = max(1e-3, b["H"] * g)
                b.scale = (1, 1, h); b.location.z = 1.6 + h / 2 + (0.02 if kk.endswith("g") else 0); b.hide_render = g < 0.005
        gp = seg(t, T_JS - 1.1, T_JS - 0.1) * (1 - seg(t, 70.8, 71.6)); bars["plinth"].location.z = lerp(-0.95, 0.8, gp); bars["plinth"].hide_render = gp < 0.005
        loc, tgt, lens, fs = camera_at(t)
        cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens; cam.data.dof.aperture_fstop = fs
        cam.data.dof.focus_distance = (Vector(loc) - Vector(tgt)).length
    return update


ANCHORS = {   # name -> function(S) giving a world point
    "r_s": lambda S: S["s"]["slice"].matrix_world @ Vector((0.6 * math.cos(math.radians(45)) + 0.25, -0.3, 0.6 * math.sin(math.radians(45)) + 0.25)),
    "ro_h": lambda S: S["h"]["slice"].matrix_world @ Vector((2.0 * math.cos(math.radians(135)) - 0.2, -0.3, 2.0 * math.sin(math.radians(135)) + 0.35)),
    "ri_h": lambda S: S["h"]["slice"].matrix_world @ Vector((0.75, -0.3, -0.45)),
    "slice_s": lambda S: S["s"]["slice"].matrix_world @ Vector((0, 0, -1.7)),
    "slice_h": lambda S: S["h"]["slice"].matrix_world @ Vector((0, 0, -2.5)),
    "hole_h": lambda S: S["h"]["slice"].matrix_world @ Vector((0, 0, -0.95)),
    "tip_s": lambda S: Vector((X1, YS - 10.0, ZA + 1.5)),
    "tip_h": lambda S: Vector((X1, YH - 10.0, ZA + 1.5)),
    "end_s": lambda S: Vector((-6.0, YS + 3.4, ZA)),
    "end_h": lambda S: Vector((-6.0, YH - 3.4, ZA)),
    "dig_s": lambda S: Vector((X1, YS - 6.5, ZA - 5.2)),
    "dig_h": lambda S: Vector((X1, YH - 6.5, ZA - 4.2)),
    "wall_h": lambda S: S["h"]["slice"].matrix_world @ Vector((0.55, -0.3, 0.72)),
    "mid_s": lambda S: Vector((0, YS, ZA - 2.2)),
    "mid_h": lambda S: Vector((0, YH, ZA - 3.0)),
    "fr_s": lambda S: Vector((9.0, YS, ZA - 2.4)),
    "fr_h": lambda S: Vector((13.0, YH, ZA + 3.4)),
    "bar_s": lambda S: Vector((16.0, -30, 5.3)),
    "bar_h": lambda S: Vector((19.4, -30, 15.9)),
}


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "anchors":
        from bpy_extras.object_utils import world_to_camera_view
        sc, cam, S, bars = build(1); update = make_update(sc, cam, S, bars); out = {}
        for f in range(0, 9000):
            t = f / FPS; update(t); bpy.context.view_layer.update(); row = {}
            for k, fn in ANCHORS.items():
                p = world_to_camera_view(sc, cam, fn(S)); row[k] = (round(p.x, 4), round(1 - p.y, 4), round(p.z, 2))
            out[f] = row
        json.dump(out, open(sys.argv[2], "w")); print("anchors", len(out))
        sys.exit()
    ia = 3 if mode == "still" else 4                     # still <ts> <out> [spp] | render <f0> <f1> <out> [spp]
    spp = int(sys.argv[ia + 1]) if len(sys.argv) > ia + 1 else 6
    sc, cam, S, bars = build(spp); update = make_update(sc, cam, S, bars)
    outd = sys.argv[ia]; os.makedirs(outd, exist_ok=True)
    if mode == "still":
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{outd}/still_{float(tt):06.2f}.jpg"; bpy.ops.render.render(write_still=True)
            print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for f in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            p = f"{outd}/f_{f:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
            print("frame", f, round(time.time() - t0, 2), flush=True)
