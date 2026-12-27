"""FOLD A SHEET 20 TIMES — Campus Atlas Instagram Reel IG-002. Real 3D, Blender Cycles 5.3.1. World unit = 1 m, z up.
Desk set: a 210 x 297 mm graph-paper sheet (0.1 mm) is a real subdivided mesh, folded recursively: in fold j the half on the moving
side wraps round the crease (layer at depth d below the stack top bends on radius d), so layers never pass through each other.
Model set: ideal doubling, the stack drawn as 2^n A4 sheets, beside a mug, a 1.75 m mannequin, a 4-storey house and a 30-storey tower.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix
def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
LX, LY = 0.210, 0.297                     # sheet: x short side, y long side
NX, NY = 290, 410                         # grid (0.72 mm spacing): crease arcs up to 6.4 mm radius stay smooth
T = T_SHEET
AX = [1, 0, 1, 0, 1, 0, 1, 0]             # fold j halves y (long side) when odd, x when even
SG = [1, 1, -1, -1, 1, 1, -1, -1]
LW = {}         # which half moves (alternating keeps the stack near the centre)


def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0003; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def paper_mat(grid):
    """matte off-white paper; grid=True: pale-blue 10 mm grid lines from the sheet's own UV (follow the folds)"""
    m = mat("paper_g" if grid else "paper", "#F2F1EC", 0.0, 0.62, bump=0.04, bscale=2500); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.08; b.inputs["Subsurface Radius"].default_value = (0.002, 0.002, 0.002)
    if not grid: return m
    N = nt.nodes.new; uv = N("ShaderNodeUVMap"); sp = N("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    def lines(out, scale, w):
        mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = scale; nt.links.new(out, mu.inputs[0])
        fr = N("ShaderNodeMath"); fr.operation = "PINGPONG"; fr.inputs[1].default_value = 0.5; nt.links.new(mu.outputs[0], fr.inputs[0])
        lt = N("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = w; nt.links.new(fr.outputs[0], lt.inputs[0]); return lt.outputs[0]
    gx = lines(sp.outputs[0], 1000 / 10, 0.055); gy = lines(sp.outputs[1], 1000 / 10, 0.055)
    LW[m.name] = [n_ for n_ in nt.nodes if n_.bl_idname == "ShaderNodeMath" and n_.operation == "LESS_THAN"]
    mx = N("ShaderNodeMath"); mx.operation = "MAXIMUM"; nt.links.new(gx, mx.inputs[0]); nt.links.new(gy, mx.inputs[1])
    mix = N("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (*hexcol("#F2F1EC"), 1); mix.inputs[7].default_value = (*hexcol("#7AA3CC"), 1)
    nt.links.new(mx.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def make_sheet(MG, MP):
    xs = np.linspace(-LX / 2, LX / 2, NX); ys = np.linspace(-LY / 2, LY / 2, NY)
    X, Y = np.meshgrid(xs, ys, indexing="ij"); n = NX * NY
    bot = np.stack([X.ravel(), Y.ravel(), np.full(n, 0.06 * T)], 1); top = bot.copy(); top[:, 2] = 0.94 * T
    P = np.concatenate([bot, top]); idx = np.arange(n).reshape(NX, NY)
    a, b_, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    ftop = np.stack([a, b_, c, d], 1) + n; fbot = np.stack([a, d, c, b_], 1)
    walls = []
    for e in (idx[:, 0], idx[-1, :], idx[::-1, -1], idx[0, ::-1]):
        for i in range(len(e) - 1): walls.append((e[i], e[i + 1], e[i + 1] + n, e[i] + n))
    F = np.concatenate([ftop, fbot, np.array(walls)])
    me = bpy.data.meshes.new("sheet"); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32))
    me.update(calc_edges=True)
    uvl = me.uv_layers.new(name="UVMap"); uvp = np.concatenate([bot[:, :2], bot[:, :2]]); uvl.data.foreach_set("uv", uvp[F.ravel()].ravel())
    me.materials.append(MG); me.materials.append(MP)
    mi = np.concatenate([np.zeros(len(ftop) + len(fbot), np.int32), np.ones(len(F) - len(ftop) - len(fbot), np.int32)]); me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    ob = link(bpy.data.objects.new("sheet", me)); return ob, P


def fold(P, j, theta):
    """fold j (0-based) of the current stack P by angle theta"""
    ax, sg = AX[j], SG[j]; h = T * 2 ** j; q = P[:, ax]; c = (q.min() + q.max()) / 2 if j else 0.0
    x = sg * (q - c); mv = x < 0
    if theta <= 0 or not mv.any(): return P
    Q = P.copy(); u = -x[mv]; rho = np.maximum(h - P[mv, 2], 1e-7)
    arc = u <= rho * theta; ph = u / rho
    px = np.where(arc, -rho * np.sin(ph), -rho * math.sin(theta) - (u - rho * theta) * math.cos(theta))
    pz = np.where(arc, h - rho * np.cos(ph), h - rho * math.cos(theta) + (u - rho * theta) * math.sin(theta))
    Q[mv, ax] = c + sg * px; Q[mv, 2] = pz; return Q


def brick_facade(name, wall, glass, storey, bay, frac_win):
    """concrete facade with a window grid in metres (object coords, x+y along the wall, z up)"""
    m = mat(name, wall, 0.0, 0.7, bump=0.05, bscale=3); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    ad = N("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sp.outputs[0], ad.inputs[0]); nt.links.new(sp.outputs[1], ad.inputs[1])
    def win(val, per, f):
        dv = N("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = per; nt.links.new(val, dv.inputs[0])
        fr = N("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(dv.outputs[0], fr.inputs[0])
        a1 = N("ShaderNodeMath"); a1.operation = "GREATER_THAN"; a1.inputs[1].default_value = (1 - f) / 2; nt.links.new(fr.outputs[0], a1.inputs[0])
        a2 = N("ShaderNodeMath"); a2.operation = "LESS_THAN"; a2.inputs[1].default_value = (1 + f) / 2; nt.links.new(fr.outputs[0], a2.inputs[0])
        mm = N("ShaderNodeMath"); mm.operation = "MULTIPLY"; nt.links.new(a1.outputs[0], mm.inputs[0]); nt.links.new(a2.outputs[0], mm.inputs[1]); return mm.outputs[0]
    wh = win(ad.outputs[0], bay, frac_win); zz = N("ShaderNodeMath"); zz.operation = "SUBTRACT"; zz.inputs[1].default_value = 0.6; nt.links.new(sp.outputs[2], zz.inputs[0])
    wv = win(zz.outputs[0], storey, 0.55); w = N("ShaderNodeMath"); w.operation = "MULTIPLY"; nt.links.new(wh, w.inputs[0]); nt.links.new(wv, w.inputs[1])
    nz = N("ShaderNodeVectorMath"); nz.operation = "ABSOLUTE"; nt.links.new(tc.outputs["Normal"], nz.inputs[0]); sz = N("ShaderNodeSeparateXYZ"); nt.links.new(nz.outputs[0], sz.inputs[0])
    vert = N("ShaderNodeMath"); vert.operation = "LESS_THAN"; vert.inputs[1].default_value = 0.5; nt.links.new(sz.outputs[2], vert.inputs[0])
    w2 = N("ShaderNodeMath"); w2.operation = "MULTIPLY"; nt.links.new(w.outputs[0], w2.inputs[0]); nt.links.new(vert.outputs[0], w2.inputs[1])
    mix = N("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = (*hexcol(wall), 1); mix.inputs[7].default_value = (*hexcol(glass), 1)
    nt.links.new(w2.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    mr = N("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.7; mr.inputs[4].default_value = 0.18; nt.links.new(w2.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    return m


def cube(size, loc, m, bev=0.0, apply=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.scale = size; o.data.materials.append(m)
    if apply: bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: bv = o.modifiers.new("b", "BEVEL"); bv.width = bev; bv.segments = 3; bv.affect = "EDGES"
    return o


def capsule(r, p0, p1, m):
    p0, p1 = V(p0), V(p1); d = p1 - p0; L = d.length
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, vertices=32, location=(p0 + p1) / 2); o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(m); bpy.ops.object.shade_smooth()
    res = [o]
    for p in (p0, p1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16, location=p); s = bpy.context.active_object; s.data.materials.append(m); bpy.ops.object.shade_smooth(); res.append(s)
    return res


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]
    MG, MP = paper_mat(True), paper_mat(False)
    # ---------------- desk set ----------------
    DESK = mat("desk", "#5D6B78", 0.0, 0.58, bump=0.10, bscale=60)          # muted slate-blue linoleum
    BACK = mat("back", "#9FA8B0", 0.0, 0.8)
    desk = []
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.00002)); o = bpy.context.active_object; o.scale = (3, 3, 1); o.data.materials.append(DESK); desk.append(o)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.9, 0.5), rotation=(math.pi / 2, 0, 0)); o = bpy.context.active_object; o.scale = (4, 2, 1); o.data.materials.append(BACK); desk.append(o)
    sheet, P0 = make_sheet(MG, MP); desk.append(sheet)
    S = [P0]
    for j in range(7): S.append(fold(S[-1], j, math.pi))
    CEN = [np.array([(s[:, 0].min() + s[:, 0].max()) / 2, (s[:, 1].min() + s[:, 1].max()) / 2, s[:, 2].max()]) for s in S]
    SZ = [max(s[:, 0].max() - s[:, 0].min(), s[:, 1].max() - s[:, 1].min()) for s in S]
    def alight(loc, energy, size, tgt, col=(1, 1, 1)):
        o = rk.area_light(sc, loc, energy, size, tgt); o.data.color = col; o.data.shape = "DISK"; return o
    dl = [alight((-0.6, -0.7, 0.9), 22, 1.0, (0, 0, 0), (1.0, 0.985, 0.965)), alight((0.8, -0.4, 0.5), 7, 1.0, (0, 0, 0), (0.95, 0.97, 1.0)),
          alight((0.1, 0.6, 0.7), 10, 0.8, (0, 0, 0))]
    desk += dl
    # ---------------- model set ----------------
    GROUND = mat("ground", "#A7A9A6", 0.0, 0.8, bump=0.10, bscale=0.8)      # light concrete plaza
    STACK = paper_mat(False)
    MUG = mat("mug", "#4F6E8C", 0.0, 0.45); MAN = mat("mannequin", "#C9CBCD", 0.0, 0.55)
    HOUSE = brick_facade("house", "#C8C2B6", "#3C4A57", 3.2, 3.0, 0.45); TOWER = brick_facade("tower", "#B9BEC4", "#34404C", 3.5, 3.2, 0.62)
    ROOF = mat("roof", "#7C8085", 0.0, 0.8)
    model = []
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.active_object; o.scale = (6000, 6000, 1); o.data.materials.append(GROUND); model.append(o)
    st = cube((LX, LY, 1.0), (0, 0, 0.5), STACK, bev=0.0006, apply=False); model.append(st)
    # mug Ø80 x 95 mm (hollow, with handle)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.040, depth=0.095, vertices=96, location=(0.20, -0.02, 0.0475)); mg = bpy.context.active_object
    bpy.ops.object.mode_set(mode="EDIT"); import bmesh; bmm = bmesh.from_edit_mesh(mg.data)
    for f in bmm.faces:
        if f.normal.z > 0.9: bmm.faces.remove(f); break
    bmesh.update_edit_mesh(mg.data); bpy.ops.object.mode_set(mode="OBJECT")
    so = mg.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.004; bv = mg.modifiers.new("b", "BEVEL"); bv.width = 0.0015; bv.segments = 2
    mg.data.materials.append(MUG); bpy.ops.object.shade_smooth(); model.append(mg)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0055, location=(0.244, -0.02, 0.050), rotation=(math.pi / 2, 0, 0)); hd = bpy.context.active_object
    hd.data.materials.append(MUG); bpy.ops.object.shade_smooth(); model.append(hd)
    # mannequin 1.75 m (matte grey capsules) facing the camera
    mx, my = -0.75, 0.25
    parts = capsule(0.075, (mx - 0.10, my, 0.08), (mx - 0.10, my, 0.85), MAN) + capsule(0.075, (mx + 0.10, my, 0.08), (mx + 0.10, my, 0.85), MAN)
    parts += capsule(0.17, (mx, my, 1.02), (mx, my, 1.36), MAN) + capsule(0.055, (mx - 0.25, my, 0.85), (mx - 0.24, my, 1.42), MAN) + capsule(0.055, (mx + 0.25, my, 0.85), (mx + 0.24, my, 1.42), MAN)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.105, segments=48, ring_count=24, location=(mx, my, 1.645)); hdm = bpy.context.active_object; hdm.scale = (0.9, 1, 1.0); hdm.data.materials.append(MAN); bpy.ops.object.shade_smooth()
    model += parts + [hdm]
    # 4-storey house (12.8 m) and 30-storey tower (105 m)
    model.append(cube((12, 10, 12.8), (9.0, 9.0, 6.4), HOUSE)); model.append(cube((12.2, 10.2, 0.4), (9.0, 9.0, 12.9), ROOF))
    model.append(cube((24, 24, 105.0), (-30.0, 34.0, 52.5), TOWER)); model.append(cube((24.4, 24.4, 0.6), (-30.0, 34.0, 105.3), ROOF))
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.angle = math.radians(8); sun.color = (1.0, 0.98, 0.95)
    so_ = link(bpy.data.objects.new("sun", sun)); so_.rotation_euler = (math.radians(50), 0, math.radians(-35)); model.append(so_)
    # camera
    cam = rk.camera(sc, (0, -1, 1), (0, 0, 0), 50); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.003; cam.data.clip_end = 20000; cam.data.dof.use_dof = True

    def orbit(az, el, dist, tgt):
        az, el = math.radians(az), math.radians(el); t = V(tgt)
        return t + V((dist * math.cos(el) * math.sin(az), -dist * math.cos(el) * math.cos(az), dist * math.sin(el))), t

    def desk_cam(t):
        """framing follows the stack centre/size, interpolated over the fold times (smooth)"""
        k, th = fold_state(t); w = th / math.pi if k < 7 else 0.0
        c = CEN[k] * (1 - w) + CEN[min(7, k + 1)] * w; s = SZ[k] * (1 - w) + SZ[min(7, k + 1)] * w
        if shot(t) == 0:
            u = t / shot_bounds[1]; dist = max(0.20, s * 2.95 + 0.06); return orbit(lerp(-14, 8, u), lerp(52, 44, u), dist, (c[0], c[1], c[2] * 0.5 + 0.30 * s)), 40, 8.0
        u = (t - shot_bounds[1]) / (shot_bounds[2] - shot_bounds[1])
        return orbit(lerp(28, 52, u), lerp(16, 11, u), lerp(0.150, 0.125, u), (c[0], c[1], 0.0060 + 0.0005 * u)), 55, 14.0

    REFX = {7: 0.06, 10: 0.06, 14: -0.30, 17: 5.0, 20: -13.5}
    FR = {7: 0.42, 10: 0.48, 14: 2.25, 17: 20.0, 20: 138.0}

    def framing(n):
        ks = sorted(FR); n = max(7, min(20, n))
        for a, b in zip(ks, ks[1:]):
            if n <= b: w = (n - a) / (b - a); return math.exp(lerp(math.log(FR[a]), math.log(FR[b]), w)), lerp(REFX[a], REFX[b], w)
        return FR[20], REFX[20]

    def model_cam(t):
        k = shot(t)
        if k == 2:
            F, cx = framing(ncam(t)); dist = F * 1.85; u = (t - shot_bounds[2]) / (shot_bounds[3] - shot_bounds[2])
            nn = ncam(t); el = lerp(30, 10, max(0.0, min(1.0, (nn - 7) / 6))) + 2 * u
            return orbit(lerp(-16, 6, u), el, dist, (cx, 0.0, F * (0.42 if nn > 11 else 0.25))), 35, 11.0
        if k == 3:
            u = smooth((t - shot_bounds[3]) / (shot_bounds[4] - shot_bounds[3]))
            return orbit(lerp(6, 70, u), lerp(12, 34, u), 260, (-12, 12, 46)), 35, 16.0
        u = smooth((t - shot_bounds[4]) / (DUR - shot_bounds[4]))       # end: look up along the column into the sky
        loc = V((0.0, -9.0, 1.6)) + V((0, 0, 4.0)) * u; tgt = V((0, 0, lerp(30, 104, u)))
        return (loc, tgt), 30, 16.0

    def update(t):
        k = shot(t); on_desk = k <= 1
        for o in desk: o.hide_render = not on_desk
        for o in model: o.hide_render = on_desk
        if on_desk:
            bg.inputs[0].default_value = (*hexcol("#D9DDE1"), 1); bg.inputs[1].default_value = 0.25
            for n_ in LW[MG.name]: n_.inputs[1].default_value = 0.055 if k == 0 else 0.014
            kk, th = fold_state(t); P = fold(S[kk], kk, th) if th > 0 else S[kk]
            sheet.data.vertices.foreach_set("co", P.ravel().astype(np.float32)); sheet.data.update()
            (loc, tgt), lens, Nf = desk_cam(t)
        else:
            bg.inputs[0].default_value = (*hexcol("#C9D8E6"), 1); bg.inputs[1].default_value = 0.9
            h = height(nfold(t)); st.scale = (LX, LY, h); st.location = (0, 0, h / 2)
            (loc, tgt), lens, Nf = model_cam(t)
        cam.location = loc; cam.data.lens = lens
        d_ = tgt - loc; zc_ = -d_.normalized(); upv = V((0, 0, 1)); xc = upv.cross(zc_).normalized(); yc = zc_.cross(xc)
        cam.rotation_quaternion = Matrix((xc, yc, zc_)).transposed().to_quaternion(); cam.data.dof.focus_distance = d_.length; cam.data.dof.aperture_fstop = Nf
    return sc, update, dict(S=S, CEN=CEN, st=st, cam=cam)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update, _ = build(res, spp)
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); sc.frame_set(int(round(float(tt) * FPS))); update(float(tt))
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); sc.frame_set(fr); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
