"""HOW DOES YOUR PHONE FEEL YOUR FINGER THROUGH GLASS? Campus Atlas Instagram Reel IG-025. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A generic smartphone on an oak desk (aluminium frame, cover glass, emissive
home screen); a fingertip, a wool-glove fingertip and a snack sausage tap the same icon. Exploded view: the diamond electrode
grid (TX rows teal, RX columns gold, tinted so they can be seen) on top of the display. Macro: a cut piece of the stack with model
field lines around one crossing; the fingertip lands and 'steals' the high field lines. Scan view: x-ray fingertip, row sweep.
All motion comes from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix, Euler

def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r)
    if bump:
        N, L, b = nodes(m); nz = N.new("ShaderNodeTexNoise"); bp = N.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def obj_r(m):
    """Object Info colour, red channel (per-object animated value)"""
    N, L, b = nodes(m); oi = N.new("ShaderNodeObjectInfo"); sp = N.new("ShaderNodeSeparateColor"); L.new(oi.outputs["Color"], sp.inputs[0]); return sp.outputs[0]


def glow_mat(name, h, base_rough=0.5, k=6.0, base=None):
    """matte electrode / line material whose emission strength = object colour R x k"""
    m = mat(name, base or h, 0.0, base_rough); N, L, b = nodes(m)
    b.inputs["Emission Color"].default_value = (*hexcol(h), 1)
    r = obj_r(m); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = k
    L.new(r, ml.inputs[0]); L.new(ml.outputs[0], b.inputs["Emission Strength"]); return m


def alpha_by_r(m, k=1.0):
    N, L, b = nodes(m); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = k; ml.use_clamp = True
    L.new(obj_r(m), ml.inputs[0]); L.new(ml.outputs[0], b.inputs["Alpha"]); return m


def wood_mat(name, c1, c2, rough, scale=6.0, ring=38.0, axis="X"):
    m = mat(name, c1, 0.0, rough); N, L, b = nodes(m)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); k = ring / 650.0
    mp.inputs["Scale"].default_value = (1.5 * k, 40.0 * k, 40.0 * k) if axis == "X" else (40.0 * k, 1.5 * k, 40.0 * k)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.0; n1.inputs["Detail"].default_value = 10; n1.inputs["Roughness"].default_value = 0.55
    L.new(mp.outputs[0], n1.inputs["Vector"])
    ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 9.0; L.new(n1.outputs["Fac"], ml.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(ml.outputs[0], fr.inputs[0])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0; L.new(fr.outputs[0], pw.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; L.new(pw.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0.65; L.new(nz.outputs["Fac"], mx.inputs[2])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.30; mr.inputs["From Max"].default_value = 1.20; L.new(mx.outputs[0], mr.inputs["Value"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs["A"].default_value = (*hexcol(c1), 1); cm.inputs["B"].default_value = (*hexcol(c2), 1)
    L.new(mr.outputs["Result"], cm.inputs["Factor"]); L.new(cm.outputs["Result"], b.inputs["Base Color"])
    return m


def rrect(w, l, r, n=12):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, l / 2 - r, 0), (-w / 2 + r, l / 2 - r, 90), (-w / 2 + r, -l / 2 + r, 180), (w / 2 - r, -l / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def prism(name, pts, z0, z1, m, bevel=0.0, seg=3):
    bm = bmesh.new(); B = [bm.verts.new((x, y, z0)) for x, y in pts]; T = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(B[::-1]); bm.faces.new(T)
    for k in range(len(pts)): bm.faces.new((B[k], B[(k + 1) % len(pts)], T[(k + 1) % len(pts)], T[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40)
    for p in me.polygons: p.use_smooth = True
    return o


def flat(name, pts, z, m, uv_box=None):
    bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, y in pts]; bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if uv_box:
        uvl = me.uv_layers.new(); (x0, y0, x1, y1) = uv_box
        for li, l in enumerate(me.loops):
            co = me.vertices[l.vertex_index].co; uvl.data[li].uv = ((co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0))
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); return o


def tex_emit_mat(name, path, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1); b.inputs["Roughness"].default_value = 0.4
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(path); ti.interpolation = "Cubic"
    L.new(ti.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    return m, b


# ---------------- fingertip / glove / sausage meshes (local: tip at x = 0, axis +x towards the hand, pad = -z)
def finger_mesh(name, m, extra=0.0, nail_m=None, length=0.16):
    bm = bmesh.new(); NS, NR = 90, 40; rt = 0.0075
    def sec(x):
        k = math.sqrt(max(0.0, 1 - (1 - x / rt) ** 2)) if x < rt else 1.0
        w = 0.0079 + 0.0011 * clamp((x - 0.01) / 0.08)            # widens slightly towards the hand
        crease = 1 - 0.025 * math.exp(-((x - 0.026) / 0.0018) ** 2) - 0.02 * math.exp(-((x - 0.058) / 0.0022) ** 2)
        return k * (w + extra) * crease, k * (0.0070 + extra) * crease, k * (0.0060 + extra) * crease
    xs = [length * (u ** 1.8) for u in np.linspace(0, 1, NS)]
    rings = []
    for x in xs:
        a, bt, bb = sec(max(x, 1e-5)); ring = []
        for v in np.linspace(0, 2 * math.pi, NR, endpoint=False):
            s, c = math.sin(v), math.cos(v)
            zz = bt * s if s > 0 else bb * s
            pad = -0.0009 * (1 - abs(c)) * (s < 0) * min(1.0, x / 0.01) * (1 if x < 0.022 else 0.4)   # flatter fingertip pad
            ring.append(bm.verts.new((x, a * c, zz - pad * 0 + (0.0 if s > 0 else 0.0))))
        rings.append(ring)
    tip = bm.verts.new((0.0, 0.0, 0.0))
    for j in range(NR): bm.faces.new((tip, rings[1][(j + 1) % NR], rings[1][j]))
    for i in range(1, NS - 1):
        for j in range(NR): bm.faces.new((rings[i][j], rings[i][(j + 1) % NR], rings[i + 1][(j + 1) % NR], rings[i + 1][j]))
    endc = bm.verts.new((length + 0.004, 0, 0))
    for j in range(NR): bm.faces.new((endc, rings[-1][j], rings[-1][(j + 1) % NR]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    parts = [o]
    if nail_m is not None:      # nail: a curved plate following the top of the fingertip, x = 2.5 .. 14 mm
        bm = bmesh.new(); nx, ny = 22, 16; G = []
        for ix in range(nx):
            x = 0.0028 + 0.0118 * ix / (nx - 1); a, bt, _ = sec(x); row = []
            for iy in range(ny):
                ux = (x - 0.0087) / 0.0059; hw_ = (1 - min(1.0, abs(ux)) ** 3.0) ** (1 / 3.0)
                yy = (-0.0054 + 0.0108 * iy / (ny - 1)) * min(1.0, a / 0.0079) * max(0.25, hw_)
                zz = bt * math.sqrt(max(0.0, 1 - (yy / (a + 1e-6)) ** 2)) + 0.00012
                row.append(bm.verts.new((x, yy, zz)))
            G.append(row)
        for ix in range(nx - 1):
            for iy in range(ny - 1): bm.faces.new((G[ix][iy], G[ix + 1][iy], G[ix + 1][iy + 1], G[ix][iy + 1]))
        me = bpy.data.meshes.new(name + "_nail"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        n = link(bpy.data.objects.new(name + "_nail", me)); n.data.materials.append(nail_m)
        sd = n.modifiers.new("s", "SOLIDIFY"); sd.thickness = 0.00045; sd.offset = -1
        n.parent = o; parts.append(n)
    return o, parts


def sausage_mesh(name, m, tie_m):
    bm = bmesh.new(); NS, NR, L0, R0 = 70, 36, 0.13, 0.0105; rings = []
    for u in np.linspace(0, 1, NS):
        x = L0 * u; k = math.sqrt(max(0.0, 1 - (1 - x / 0.009) ** 2)) if x < 0.009 else 1.0
        r = R0 * k * (1 - 0.06 * math.exp(-((x - 0.004) / 0.002) ** 2)); bend = 0.010 * (u - 0.5) ** 2 * 4 - 0.010   # gentle curve
        rings.append([bm.verts.new((x, r * math.cos(v), r * math.sin(v) + bend)) for v in np.linspace(0, 2 * math.pi, NR, endpoint=False)])
    tip = bm.verts.new((0, 0, rings[0][0].co.z))
    for j in range(NR): bm.faces.new((tip, rings[1][(j + 1) % NR], rings[1][j]))
    for i in range(1, NS - 1):
        for j in range(NR): bm.faces.new((rings[i][j], rings[i][(j + 1) % NR], rings[i + 1][(j + 1) % NR], rings[i + 1][j]))
    z_tip = rings[0][0].co.z
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    return o, [o]


def pose_matrix(pitch_deg, yaw_deg):
    return (Matrix.Rotation(math.radians(yaw_deg), 4, "Z") @ Matrix.Rotation(math.radians(-pitch_deg), 4, "Y"))


def lowest_local(o, R):
    vs = [R @ v.co for v in o.data.vertices]; k = min(range(len(vs)), key=lambda i: vs[i].z); return o.data.vertices[k].co.copy()


def diamond(cx, cy, r, ycut=None):
    pts = [(cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)]
    if ycut is None: return pts
    out = []
    for k in range(4):        # clip by y >= ycut (Sutherland-Hodgman, one edge)
        p, q = pts[k], pts[(k + 1) % 4]; ip, iq = p[1] >= ycut, q[1] >= ycut
        if ip: out.append(p)
        if ip != iq: u = (ycut - p[1]) / (q[1] - p[1]); out.append((p[0] + u * (q[0] - p[0]), ycut))
    return out if len(out) >= 3 else None


SSS = float(os.environ.get("SSS", "0.25"))


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 3
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05; sc.cycles.blur_glossy = 1.0
    try: sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception: pass
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.14
    # ---- oak desk
    desk = wood_mat("oak", "#B08A62", "#86613F", 0.58, scale=3, ring=650)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.3, 0.1, 0)); dk = bpy.context.active_object; dk.scale = (3, 2, 1); dk.data.materials.append(desk)
    # ---- phone
    alu = mat("alu", "#A3A9AD", 1.0, 0.48, bump=0.03, bscale=2000, bdist=0.00005)
    prism("body", rrect(PW, PL, 0.0098, 16), 0.0003, Z_DISP - 0.00004, alu, bevel=0.0016, seg=5)
    for (y0, l) in ((0.030, 0.016), (0.009, 0.012)):           # side buttons (+x edge), no brand
        bpy.ops.mesh.primitive_cube_add(size=1, location=(PW / 2 + 0.0003, y0, 0.0038)); bt = bpy.context.active_object; bt.scale = (0.0012, l, 0.0024); bt.data.materials.append(alu)
        bv = bt.modifiers.new("b", "BEVEL"); bv.width = 0.0004; bv.segments = 3
    blackg = mat("bezel", "#0B0D10", 0.0, 0.35)
    flat("bezel", rrect(PW - 0.0012, PL - 0.0012, 0.0092, 16), Z_DISP - 0.00001, blackg)
    m_disp, b_disp = tex_emit_mat("display", os.path.join(HERE, "tex", "home.png"), 1.0)
    disp = flat("disp", rrect(DW, DL, 0.0072, 16), Z_DISP, m_disp, uv_box=(-DW / 2, -DL / 2, DW / 2, DL / 2))
    m_app, b_app = tex_emit_mat("app", os.path.join(HERE, "tex", "app.png"), 1.0)
    app = flat("app", rrect(DW, DL, 0.0072, 16), Z_DISP + 0.00002, m_app, uv_box=(-DW / 2, -DL / 2, DW / 2, DL / 2))
    glass = bpy.data.materials.new("glass"); glass.use_nodes = True; GN = glass.node_tree.nodes; GL = glass.node_tree.links
    # thin cover glass: Fresnel-weighted clear reflection over a straight-through transparent layer (refraction through 0.7 mm is negligible)
    GN.remove(GN["Principled BSDF"]); tr_ = GN.new("ShaderNodeBsdfTransparent"); tr_.inputs[0].default_value = (0.96, 0.975, 0.98, 1)
    gl_ = GN.new("ShaderNodeBsdfGlossy"); gl_.inputs["Roughness"].default_value = 0.03; fr_ = GN.new("ShaderNodeFresnel"); fr_.inputs["IOR"].default_value = 1.5
    fk = GN.new("ShaderNodeMath"); fk.operation = "MULTIPLY"; fk.inputs[1].default_value = 0.25; GL.new(fr_.outputs[0], fk.inputs[0])
    mxg = GN.new("ShaderNodeMixShader"); GL.new(fk.outputs[0], mxg.inputs[0]); GL.new(tr_.outputs[0], mxg.inputs[1]); GL.new(gl_.outputs[0], mxg.inputs[2]); GL.new(mxg.outputs[0], GN["Material Output"].inputs["Surface"])
    cover = prism("cover", rrect(PW - 0.0007, PL - 0.0007, 0.0095, 16), Z_TOP - GLASS_T, Z_TOP, glass, bevel=0.00035, seg=3)
    # icon highlight + ripples (emissive, strength from object colour)
    hl = alpha_by_r(glow_mat("hl", "#F4F3EE", 0.4, 1.4, base="#F4F3EE"), 1.1)
    ic = flat("iconhl", [(C[0] + x, C[1] + y) for x, y in rrect(ICON_S / 1000 + 0.0006, ICON_S / 1000 + 0.0006, 0.0029, 6)], Z_DISP + 0.00003, hl)
    rp = alpha_by_r(glow_mat("rip", "#F4F3EE", 0.4, 2.0, base="#F4F3EE"), 1.0)
    RIP = []
    for k in range(4):
        bm = bmesh.new(); n = 64; O = [bm.verts.new((math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
        I = [bm.verts.new((0.86 * math.cos(2 * math.pi * i / n), 0.86 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
        for i in range(n): bm.faces.new((O[i], O[(i + 1) % n], I[(i + 1) % n], I[i]))
        me = bpy.data.meshes.new(f"rip{k}"); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(f"rip{k}", me)); o.data.materials.append(rp); RIP.append(o)
    # ---- electrode grid on the display (see-through ITO, tinted teal / gold so it can be seen)
    m_tx = glow_mat("tx", "#3FA796", 0.5, 2.5, base="#328F83"); m_rx = glow_mat("rx", "#E0AE55", 0.5, 2.5, base="#D8A34A")
    for m_ in (m_tx, m_rx): nodes(m_)[2].inputs["Alpha"].default_value = 0.72
    zg = Z_GRID
    def grid_obj(name, polys, z, m):
        bm = bmesh.new()
        for pts in polys: bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts])
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); return o
    ROWS, COLS_ = [], []
    hw = 0.00022
    for j in range(NROW):
        polys = [diamond(XC[i] + P / 2, YR[j], RD) for i in range(NCOL - 1)]
        polys += [[(XC[i] - 0.00036, YR[j] - hw), (XC[i] + 0.00036, YR[j] - hw), (XC[i] + 0.00036, YR[j] + hw), (XC[i] - 0.00036, YR[j] + hw)] for i in range(1, NCOL - 1)]
        ROWS.append(grid_obj(f"tx{j}", polys, zg, m_tx))
    for i in range(NCOL):
        polys = [diamond(XC[i], YR[j] + P / 2, RD) for j in range(NROW - 1)]
        polys += [[(XC[i] - 0.00018, YR[j] - 0.00040), (XC[i] + 0.00018, YR[j] - 0.00040), (XC[i] + 0.00018, YR[j] + 0.00040), (XC[i] - 0.00018, YR[j] + 0.00040)] for j in range(1, NROW - 1)]
        COLS_.append(grid_obj(f"rx{i}", polys, zg + 0.00001, m_rx))
    GRID = ROWS + COLS_
    # ---- macro stack (cut piece) at (MX, 0): display block, electrodes, glass; z = 0 is the electrode plane + Z0
    Z0 = 0.0012
    def mbox(name, x0, x1, y0, y1, z0, z1, m, bev=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(MX + (x0 + x1) / 2, (y0 + y1) / 2, Z0 + (z0 + z1) / 2)); o = bpy.context.active_object
        o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)
        if bev: bv = o.modifiers.new("b", "BEVEL"); bv.width = bev; bv.segments = 2
        return o
    oled = mat("oled", "#262C32", 0.0, 0.55)
    N_, L_, b_ = nodes(oled); br = N_.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.25
    tc = N_.new("ShaderNodeTexCoord"); mp = N_.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (12000, 12000, 12000); L_.new(tc.outputs["Object"], mp.inputs[0]); L_.new(mp.outputs[0], br.inputs["Vector"])
    br.inputs["Color1"].default_value = (*hexcol("#3B5B78"), 1); br.inputs["Color2"].default_value = (*hexcol("#5E8F86"), 1); br.inputs["Mortar"].default_value = (*hexcol("#1C2127"), 1)
    L_.new(br.outputs["Color"], b_.inputs["Base Color"])
    W2, YF = 0.0145, 0.022
    bd = mat("backdrop", "#D8CFBF", 0.0, 0.7)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(MX, 0.09, 0.05), rotation=(math.pi / 2, 0, 0)); b0 = bpy.context.active_object; b0.scale = (0.5, 0.2, 1); b0.data.materials.append(bd)
    mbox("m_back", -W2, W2, M_CUT, YF, -0.0012, -0.00085, mat("m_back", "#A3A9AD", 1.0, 0.5))
    mbox("m_oled", -W2, W2, M_CUT, YF, -0.00085, -0.00010, oled)
    mbox("m_oca", -W2, W2, M_CUT, YF, -0.00010, 0.0, mat("m_film", "#C9CBC7", 0.0, 0.6))
    mglass = bpy.data.materials.new("mglass"); mglass.use_nodes = True; mg = mglass.node_tree.nodes["Principled BSDF"]
    mg.inputs["Base Color"].default_value = (*hexcol("#DDE8EA"), 1); mg.inputs["Transmission Weight"].default_value = 1.0; mg.inputs["Roughness"].default_value = 0.06; mg.inputs["IOR"].default_value = 1.5
    mg.inputs["Specular IOR Level"].default_value = 0.08
    mbox("m_glass", -W2, W2, M_CUT, YF, M_GLASS0, M_GLASS1, mglass)
    m_txm = glow_mat("txm", "#3FA796", 0.5, 1.5, base="#328F83"); m_rxm = glow_mat("rxm", "#E0AE55", 0.5, 1.5, base="#D8A34A")
    TE = 0.00003
    def mpoly(name, polys, z0, z1, m):
        bm = bmesh.new()
        for pts in polys:
            if pts is None: continue
            B = [bm.verts.new((MX + x, y, Z0 + z0)) for x, y in pts]; T = [bm.verts.new((MX + x, y, Z0 + z1)) for x, y in pts]
            bm.faces.new(B[::-1]); bm.faces.new(T)
            for k in range(len(pts)): bm.faces.new((B[k], B[(k + 1) % len(pts)], T[(k + 1) % len(pts)], T[k]))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); return o
    txp, rxp = [], []
    for ii in range(-3, 4):
        for jj in range(-3, 6):
            txp.append(diamond(ii * P + P / 2, jj * P, RD, M_CUT)); rxp.append(diamond(ii * P, jj * P + P / 2, RD, M_CUT))
            if M_CUT < jj * P - 0.0003: txp.append([(ii * P - 0.00036, jj * P - hw), (ii * P + 0.00036, jj * P - hw), (ii * P + 0.00036, jj * P + hw), (ii * P - 0.00036, jj * P + hw)])
    keep = lambda pl: [p for p in pl if p is not None and max(abs(x) for x, _ in p) < W2 - 0.0002 and max(y for _, y in p) < YF - 0.0002]
    MTX = mpoly("m_tx", keep(txp), 0.0, TE, m_txm); MRX = mpoly("m_rx", keep(rxp), 0.0, TE, m_rxm)
    MBR = mpoly("m_bridge", keep([[(ii * P - 0.00018, jj * P - 0.00045), (ii * P + 0.00018, jj * P - 0.00045), (ii * P + 0.00018, jj * P + 0.00045), (ii * P - 0.00018, jj * P + 0.00045)]
                                  for ii in range(-3, 4) for jj in range(0, 5)]), TE + 0.000012, TE + 0.000030, m_rxm)
    mpoly("m_ins", keep([[(ii * P - 0.00030, jj * P - 0.00030), (ii * P + 0.00030, jj * P - 0.00030), (ii * P + 0.00030, jj * P + 0.00030), (ii * P - 0.00030, jj * P + 0.00030)]
                         for ii in range(-3, 4) for jj in range(0, 5)]), TE, TE + 0.000012, mat("ins", "#E8E8E3", 0.0, 0.6))
    # field lines (model): one poly curve per arc, points updated per frame; colour teal -> gold when stolen (object colour G)
    fl = mat("field", "#5FC2B1", 0.0, 0.5); N_, L_, b_ = nodes(fl)
    oi = N_.new("ShaderNodeObjectInfo"); sp = N_.new("ShaderNodeSeparateColor"); L_.new(oi.outputs["Color"], sp.inputs[0])
    cm = N_.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs["A"].default_value = (*hexcol("#5FC2B1"), 1); cm.inputs["B"].default_value = (*hexcol("#E9B25A"), 1)
    L_.new(sp.outputs[1], cm.inputs["Factor"]); L_.new(cm.outputs["Result"], b_.inputs["Base Color"]); L_.new(cm.outputs["Result"], b_.inputs["Emission Color"])
    b_.inputs["Emission Strength"].default_value = 1.6
    NPTS = 26; ARCO = []
    for A in ARCS:
        cu = bpy.data.curves.new(f"arc{A['k']}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.000028; cu.bevel_resolution = 2; cu.use_fill_caps = True
        spl = cu.splines.new("POLY"); spl.points.add(NPTS - 1)
        o = link(bpy.data.objects.new(f"arc{A['k']}", cu)); o.data.materials.append(fl); ARCO.append((o, spl, A))
    # ---- fingertip, glove, sausage
    skin = mat("skin", "#C4825F", 0.0, 0.52, bump=0.12, bscale=1800, bdist=0.00006); N_, L_, b_ = nodes(skin)
    b_.inputs["Subsurface Weight"].default_value = SSS; b_.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25); b_.inputs["Subsurface Scale"].default_value = 0.0025
    tc_ = N_.new("ShaderNodeTexCoord"); nzc = N_.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 140; nzc.inputs["Detail"].default_value = 3; L_.new(tc_.outputs["Object"], nzc.inputs["Vector"])
    cmx = N_.new("ShaderNodeMix"); cmx.data_type = "RGBA"; cmx.inputs["A"].default_value = (*hexcol("#C98A68"), 1); cmx.inputs["B"].default_value = (*hexcol("#B66E55"), 1)
    mrc = N_.new("ShaderNodeMapRange"); mrc.inputs["From Min"].default_value = 0.35; mrc.inputs["From Max"].default_value = 0.70; L_.new(nzc.outputs["Fac"], mrc.inputs["Value"])
    L_.new(mrc.outputs["Result"], cmx.inputs["Factor"]); L_.new(cmx.outputs["Result"], b_.inputs["Base Color"])
    # x-ray ghost: mix with a transparent BSDF by object colour R
    out = N_["Material Output"]; tr = N_.new("ShaderNodeBsdfTransparent"); mx_ = N_.new("ShaderNodeMixShader")
    L_.new(obj_r(skin), mx_.inputs[0]); L_.new(b_.outputs[0], mx_.inputs[1]); L_.new(tr.outputs[0], mx_.inputs[2]); L_.new(mx_.outputs[0], out.inputs["Surface"])
    nail = mat("nail", "#DDA89A", 0.0, 0.32, bump=0.05, bscale=900, bdist=0.00003); N2, L2, b2 = nodes(nail)
    o2 = N2["Material Output"]; tr2 = N2.new("ShaderNodeBsdfTransparent"); mx2 = N2.new("ShaderNodeMixShader")
    L2.new(obj_r(nail), mx2.inputs[0]); L2.new(b2.outputs[0], mx2.inputs[1]); L2.new(tr2.outputs[0], mx2.inputs[2]); L2.new(mx2.outputs[0], o2.inputs["Surface"])
    knit = mat("knit", "#56677A", 0.0, 0.85); N_, L_, b_ = nodes(knit)
    b_.inputs["Sheen Weight"].default_value = 0.6; b_.inputs["Sheen Roughness"].default_value = 0.4
    tc = N_.new("ShaderNodeTexCoord"); wv = N_.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 520; wv.inputs["Distortion"].default_value = 1.5; wv.inputs["Detail"].default_value = 3
    L_.new(tc.outputs["Object"], wv.inputs["Vector"]); nz = N_.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3000; L_.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = N_.new("ShaderNodeMath"); ad.operation = "ADD"; L_.new(wv.outputs["Fac"], ad.inputs[0]); L_.new(nz.outputs["Fac"], ad.inputs[1])
    bp = N_.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.0006; L_.new(ad.outputs[0], bp.inputs["Height"]); L_.new(bp.outputs["Normal"], b_.inputs["Normal"])
    cm = N_.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs["A"].default_value = (*hexcol("#4A5A6C"), 1); cm.inputs["B"].default_value = (*hexcol("#6E8093"), 1)
    L_.new(wv.outputs["Fac"], cm.inputs["Factor"]); L_.new(cm.outputs["Result"], b_.inputs["Base Color"])
    saus = mat("saus", "#9A4B33", 0.0, 0.42, bump=0.25, bscale=700, bdist=0.0001); N_, L_, b_ = nodes(saus)
    b_.inputs["Subsurface Weight"].default_value = SSS * 0.6; b_.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2); b_.inputs["Subsurface Scale"].default_value = 0.002
    tie = mat("tie", "#C9B9A0", 0.0, 0.7)
    TOOLS = {}
    for name, (o, parts), pitch, yaw in (("finger", finger_mesh("finger", skin, 0.0, nail), 34, 42), ("glove", finger_mesh("glove", knit, 0.0017, None), 34, 42),
                                         ("sausage", sausage_mesh("sausage", saus, tie), 28, 48), ("mfinger", finger_mesh("mfinger", skin, 0.0, nail), 30, 68)):
        R = pose_matrix(pitch, yaw); lo = lowest_local(o, R)
        axis = (R @ V((1, 0, 0, 0))).xyz if False else (R.to_3x3() @ V((1, 0, 0)))
        app_dir = (axis + V((0, 0, 0.55))).normalized()
        target = V((C[0], C[1], Z_TOP)) if name != "mfinger" else V((MX + 0.0, 0.0012, Z0 + M_GLASS1))
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = R.to_quaternion()
        TOOLS[name] = (o, parts, R, lo, app_dir, target)
        for p_ in parts: p_.color = (0, 0, 0, 1)
    # ---- rain drops
    water = bpy.data.materials.new("water"); water.use_nodes = True; wb = water.node_tree.nodes["Principled BSDF"]
    wb.inputs["Transmission Weight"].default_value = 1.0; wb.inputs["Roughness"].default_value = 0.02; wb.inputs["IOR"].default_value = 1.33
    DR = []
    for k in range(len(DROPS)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=DROP_R); o = bpy.context.active_object; o.data.materials.append(water)
        for p in o.data.polygons: p.use_smooth = True
        DR.append(o)
    # ---- lights: soft key / fill / rim (phone), smaller set for the macro piece
    def alight(energy, size, col, loc, tgt):
        L = bpy.data.lights.new("L", "AREA"); L.energy = energy; L.size = size; L.color = col
        o = link(bpy.data.objects.new("L", L)); o.location = loc; rk.look_at(o, tgt); return o
    for (cx, cy, s) in ((0.0, 0.0, 1.0), (MX, 0.0, 0.25)):
        alight(14 * s * s, 0.55 * s, (1.0, 0.95, 0.88), (cx - 0.30 * s, cy - 0.32 * s, 0.50 * s), (cx, cy, 0))
        alight(5 * s * s, 0.80 * s, (0.88, 0.93, 1.0), (cx + 0.42 * s, cy - 0.20 * s, 0.32 * s), (cx, cy, 0))
        rim = alight(8 * s * s, 0.40 * s, (1.0, 1.0, 1.0), (cx + 0.10 * s, cy + 0.45 * s, 0.35 * s), (cx, cy, 0))
        rim.visible_glossy = False          # rim light: no large mirror glare on the cover glass
    cam = rk.camera(sc, (0, -1, 2), (0, 0, 0), 50); cam.rotation_mode = "QUATERNION"; cam.data.clip_start = 0.002

    def aim(loc, tgt): return (V(tgt) - V(loc)).to_track_quat("-Z", "Y")

    def place(name, t):
        o, parts, R, lo, d, target = TOOLS[name]; vis = tool_visible(name, t); s = tool_s(name, t)
        for p in parts: p.hide_render = not vis
        o.location = target - R.to_3x3() @ lo + d * s

    def arc_pts(A, t, g, st):
        ax, ay = A["a"]; bx, by = A["b"]; z0 = Z0 + TE
        ex, ey = ax + (bx - ax) * 0.30, ay + (by - ay) * 0.30
        ez = Z0 + M_GLASS1 + 0.00012 + ((ex - 0.0) ** 2 / (2 * 0.0085) + (ey - 0.0012) ** 2 / (2 * 0.014))
        pts = []
        for k in range(NPTS):
            u = g * k / (NPTS - 1)
            p1 = (ax + (bx - ax) * u, ay + (by - ay) * u, z0 + A["h"] * math.sin(math.pi * u))
            # stolen: quadratic-ish path straight up from a into the fingertip pad
            w = u / max(g, 1e-6) if g > 0 else 0
            p2 = (lerp(ax, ex, smooth(w)), lerp(ay, ey, smooth(w)), z0 + (ez - z0) * math.sin(0.5 * math.pi * w))
            k_ = st if A["stolen"] else 0.0
            pts.append((MX + lerp(p1[0], p2[0], k_), lerp(p1[1], p2[1], k_), lerp(p1[2], p2[2], k_)))
        return pts

    def update(t, f):
        scn = scene_of(t)
        for nm in TOOLS: place(nm, t)
        for p_ in TOOLS["finger"][1]: p_.color = (ghost(t), 0, 0, 1)
        cover.location = (0, 0, glass_lift(t))
        # exploded view: the lifted sheet gets a visible tint + stronger reflection so it reads as a glass plate
        fk.inputs[1].default_value = 0.25 if scn != "cut" else 0.55
        tr_.inputs[0].default_value = (0.96, 0.975, 0.98, 1) if scn != "cut" else (0.88, 0.94, 0.96, 1)
        b_disp.inputs["Emission Strength"].default_value = 1.5 * disp_level(t); b_app.inputs["Emission Strength"].default_value = 1.5 * disp_level(t)
        ao = app_open(t); app.hide_render = ao < 0.002
        if ao >= 0.002:
            sx, sy = lerp(ICON_S / 1000 / DW, 1.0, ao), lerp(ICON_S / 1000 / DL, 1.0, ao)
            app.scale = (sx, sy, 1); app.location = (C[0] * (1 - ao), C[1] * (1 - ao), 0)
        g = icon_glow(t) * (1 - ao); ic.hide_render = g < 0.01; ic.color = (0.55 * g, 0, 0, 1)
        rs = ripples(t)
        for k, o in enumerate(RIP):
            if k < len(rs):
                x, y, r, s_ = rs[k]; o.hide_render = False; o.location = (x, y, Z_DISP + 0.00004); o.scale = (r, r, 1); o.color = (0.9 * s_, 0, 0, 1)
            else: o.hide_render = True
        show_grid = scn in ("cut", "scan")
        for j, o in enumerate(ROWS): o.hide_render = not show_grid; o.color = (0.08 + 0.9 * row_pulse(t, j), 0, 0, 1)
        cl = col_listen(t)
        for i, o in enumerate(COLS_): o.hide_render = not show_grid; o.color = (0.08 + 0.55 * cl * (0.6 + 0.4 * math.sin(t * 9 + i)), 0, 0, 1)
        st = steal(t)
        for o, spl, A in ARCO:
            gg = arc_grow(t, A["k"]); o.hide_render = gg < 0.01
            if gg >= 0.01:
                for k, p in enumerate(arc_pts(A, t, gg, st)): spl.points[k].co = (*p, 1)
                o.color = (0, st if A["stolen"] else 0.0, 0, 1)
        MTX.color = (0.45, 0, 0, 1); MRX.color = (0.45, 0, 0, 1); MBR.color = MRX.color
        for k, o in enumerate(DR):
            x, y, z, fl_, vis = drop_state(t, k); o.hide_render = not vis; o.location = (x, y, z)
            o.scale = (lerp(1, 1.55, fl_), lerp(1, 1.55, fl_), lerp(1, 0.38, fl_))
        loc, tgt, lens = camera(t); cam.location = loc; cam.rotation_quaternion = aim(loc, tgt); cam.data.lens = lens
        cam.data.dof.use_dof = False; cam.data.dof.focus_distance = (V(loc) - V(tgt)).length; cam.data.dof.aperture_fstop = 14.0
        sc.frame_set(f)
    return sc, update, dict(cam=cam, tools=TOOLS)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update, _ = build(res, spp)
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
