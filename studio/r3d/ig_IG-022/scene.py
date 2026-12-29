"""23 PEOPLE: IS A SHARED BIRTHDAY MORE LIKELY THAN NOT? Campus Atlas Instagram Reel IG-022. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). An oak desk top; 23 stoneware mugs on a circle (one per person) with a brass pin
in front of each; teal cotton threads between pins = pairs of people (253). A beech day tray (12 months x 31 days, short-month
cells plugged with walnut) where one ceramic marble per person drops into its birthday cell, and a walnut gauge whose gold bar
shows the exact chance of a shared birthday. All motion comes from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r)
    if bump:
        N, L, b = nodes(m); nz = N.new("ShaderNodeTexNoise"); bp = N.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood_mat(name, c1, c2, rough, scale=6.0, ring=38.0, axis="X"):
    """procedural wood: stretched noise + wave rings along the board, colour between c1 (light) and c2 (dark grain), fine pores"""
    m = mat(name, c1, 0.0, rough); N, L, b = nodes(m)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    k = ring / 650.0                                     # grain density
    mp.inputs["Scale"].default_value = (1.5 * k, 40.0 * k, 40.0 * k) if axis == "X" else (40.0 * k, 1.5 * k, 40.0 * k)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.0; n1.inputs["Detail"].default_value = 10; n1.inputs["Roughness"].default_value = 0.55
    L.new(mp.outputs[0], n1.inputs["Vector"])
    ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 9.0; L.new(n1.outputs["Fac"], ml.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(ml.outputs[0], fr.inputs[0])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0; L.new(fr.outputs[0], pw.inputs[0])     # thin dark latewood lines
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; L.new(pw.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0.65; L.new(nz.outputs["Fac"], mx.inputs[2])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.30; mr.inputs["From Max"].default_value = 1.20; L.new(mx.outputs[0], mr.inputs["Value"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs["A"].default_value = (*hexcol(c1), 1); cm.inputs["B"].default_value = (*hexcol(c2), 1)
    L.new(mr.outputs["Result"], cm.inputs["Factor"]); L.new(cm.outputs["Result"], b.inputs["Base Color"])
    po = N.new("ShaderNodeTexNoise"); po.inputs["Scale"].default_value = 900; po.inputs["Detail"].default_value = 2; L.new(mp.outputs[0], po.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.18; bp.inputs["Distance"].default_value = 0.0003; L.new(po.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lathe(name, prof, segs, m):
    bm = bmesh.new(); rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; rings.append([bm.verts.new((max(r, 1e-5) * math.cos(a), max(r, 1e-5) * math.sin(a), z)) for r, z in prof])
    n = len(prof)
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % segs]
        for i in range(n - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); return o


def mug_mesh():
    """stoneware mug 82 mm x 95 mm: rounded rim, 4 mm wall, foot ring; handle = half torus whose ends sit in the wall"""
    R, H, w = MUG_R, MUG_H, 0.004
    prof = [(0.0, 0.0035), (R - 0.008, 0.0035), (R - 0.006, 0.0), (R - 0.0035, 0.0), (R - 0.0005, 0.0030), (R, 0.008)]
    prof += [(R + 0.0003, H * 0.5), (R, H - 0.003)]
    for a in np.linspace(0, math.pi, 9)[1:]: prof.append((R - w / 2 + (w / 2) * math.cos(a), H - 0.003 + (w / 2) * math.sin(a) * 1.2))
    prof += [(R - w, H * 0.5), (R - w - 0.0005, 0.012), (R - w - 0.006, 0.0085), (0.0, 0.0085)]
    me_o = lathe("mug_body", prof, 96, bpy.data.materials["tmp"]); me = me_o.data
    bm = bmesh.new(); bm.from_mesh(me)
    # handle: tube along a C arc in the x-z plane; both ends run straight into the middle of the 4 mm wall (no open tube end)
    ns, nr, rt = 40, 14, 0.0062
    cx, cz, ax, az_ = R + 0.004, 0.050, 0.030, 0.029
    path = [(V((R - 0.002, 0.0, cz + az_)), V((1, 0, 0)))]
    for i in range(ns + 1):
        u = -math.pi / 2 + math.pi * i / ns
        path.append((V((cx + ax * math.cos(u), 0.0, cz - az_ * math.sin(u))), V((-ax * math.sin(u), 0.0, -az_ * math.cos(u))).normalized()))
    path.append((V((R - 0.002, 0.0, cz - az_)), V((-1, 0, 0))))
    rings = []
    for i, (p, tg) in enumerate(path):
        nrm = V((0, 1, 0)); bi = tg.cross(nrm)
        rings.append([bm.verts.new(p + rt * (math.cos(v) * nrm * 1.25 + math.sin(v) * bi)) for v in np.linspace(0, 2 * math.pi, nr, endpoint=False)])
    ns = len(path) - 1
    for i in range(ns):
        for j in range(nr): bm.faces.new((rings[i][j], rings[i][(j + 1) % nr], rings[i + 1][(j + 1) % nr], rings[i + 1][j]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me_o


def text_obj(name, body, size, m, loc, rot=(0, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size
    cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = 0.00015
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m); o.location = loc; o.rotation_euler = rot; return o


def tray_mesh(m_top, m_plug):
    """beech tray: top lattice with 365 open cells (recess 9.5 mm) + walnut plugs in the cells that do not exist (e.g. 30 Feb)"""
    bm = bmesh.new(); ht, hb = PITCH / 2, HOLE / 2; zt, zf = TRAY_T, CELL_FLOOR
    plug_faces = []
    for m in range(1, 13):
        for d in range(1, 32):
            x, y = cell_xy(m, d)
            O = [bm.verts.new((x + sx * ht, y + sy * ht, zt)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if d > DAYS[m - 1]:
                plug_faces.append(bm.faces.new(O)); continue
            I = [bm.verts.new((x + sx * hb, y + sy * hb, zt)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            F = [bm.verts.new((x + sx * hb, y + sy * hb, zf)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for k in range(4):
                bm.faces.new((O[k], O[(k + 1) % 4], I[(k + 1) % 4], I[k]))
                bm.faces.new((I[k], I[(k + 1) % 4], F[(k + 1) % 4], F[k]))
            bm.faces.new(F[::-1])
    # border ring around the grid + outer sides down to the desk
    gx0, gx1 = CX - 6 * PITCH, CX + 6 * PITCH; gy0, gy1 = CY + (16 - 31.5) * PITCH, CY + (16 - 0.5) * PITCH
    ox0, ox1, oy0, oy1 = gx0 - BORDER, gx1 + BORDER, gy0 - BORDER, gy1 + BORDER + 0.030
    Ig = [bm.verts.new(v) for v in ((gx0, gy0, zt), (gx1, gy0, zt), (gx1, gy1, zt), (gx0, gy1, zt))]
    Og = [bm.verts.new(v) for v in ((ox0, oy0, zt), (ox1, oy0, zt), (ox1, oy1, zt), (ox0, oy1, zt))]
    Ob = [bm.verts.new(v) for v in ((ox0, oy0, 0), (ox1, oy0, 0), (ox1, oy1, 0), (ox0, oy1, 0))]
    for k in range(4):
        bm.faces.new((Og[k], Og[(k + 1) % 4], Ig[(k + 1) % 4], Ig[k])); bm.faces.new((Ob[k], Ob[(k + 1) % 4], Og[(k + 1) % 4], Og[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    me = bpy.data.meshes.new("tray"); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new("tray", me)); o.data.materials.append(m_top); o.data.materials.append(m_plug)
    # plugs = faces whose 4 corners are cell corners of a non-existing day: find by centre
    nonday = {(round(cell_xy(m, d)[0], 5), round(cell_xy(m, d)[1], 5)) for m in range(1, 13) for d in range(DAYS[m - 1] + 1, 32)}
    for p in me.polygons:
        c = p.center
        if len(p.vertices) == 4 and abs(c.z - TRAY_T) < 1e-6 and (round(c.x, 5), round(c.y, 5)) in nonday and p.area > (PITCH * 0.9) ** 2: p.material_index = 1
    bev = o.modifiers.new("bev", "BEVEL"); bev.width = 0.0008; bev.segments = 2; bev.limit_method = "ANGLE"
    return o


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    try: sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception: pass
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.12
    rk.material("tmp", (0.5, 0.5, 0.5), 0, 0.5)
    # ---- oak desk top
    desk = wood_mat("oak", "#A57C55", "#7A5638", 0.55, scale=3, ring=650)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(1.5, 0, 0)); dk = bpy.context.active_object; dk.scale = (16, 12, 1); dk.data.materials.append(desk)
    # ---- mugs (stoneware glazes, satin)
    GLAZE = ["#E8E8E3", "#34495E", "#C9CBC7", "#9C6B4E", "#6F8F86", "#D8CFBF", "#A3A9AD", "#7C8A9A", "#B5A38A", "#55606B", "#C9B9A0", "#8E7F75"]
    gl = [mat(f"glaze{i}", h, 0.0, 0.42, bump=0.08, bscale=160, bdist=0.0002) for i, h in enumerate(GLAZE)]
    coffee = mat("coffee", "#2A1A12", 0.0, 0.22)
    body = mug_mesh(); body.hide_render = True; body.hide_viewport = True
    MUGS = []
    for k in range(NP):
        a = ANG[k]; o = link(bpy.data.objects.new(f"mug{k}", body.data.copy())); o.data.materials.clear(); o.data.materials.append(gl[(k * 5) % len(GLAZE)])
        o.location = (R_MUG_RING * math.cos(a), R_MUG_RING * math.sin(a), 0.0)
        o.rotation_euler = (0, 0, a + math.radians(((k * 37) % 50) - 25))       # handle points outwards, +-25 deg
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=MUG_R - 0.0047, depth=0.001, location=(o.location.x, o.location.y, 0.078)); cf = bpy.context.active_object; cf.data.materials.append(coffee)
        MUGS.append(o)
    # ---- brass pins
    brass = mat("brass", "#B8955A", 1.0, 0.45, bump=0.05)
    for k in range(NP):
        x, y = PIN[k]
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0026, depth=PIN_H, location=(x, y, PIN_H / 2)); bpy.context.active_object.data.materials.append(brass)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0072, depth=0.0030, location=(x, y, PIN_H)); h = bpy.context.active_object; h.data.materials.append(brass)
        bev = h.modifiers.new("b", "BEVEL"); bev.width = 0.0008; bev.segments = 2
    # ---- threads (unit cylinder along z, scaled per frame)
    teal = mat("thread_teal", "#328F83", 0.0, 0.70, bump=0.2, bscale=4000, bdist=0.0002)
    gold = mat("thread_gold", "#D8A34A", 0.0, 0.62, bump=0.2, bscale=4000, bdist=0.0002)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.0, depth=1.0); tmpl = bpy.context.active_object; tmpl.hide_render = True; tmpl.hide_viewport = True
    for p in tmpl.data.polygons: p.use_smooth = True
    TH = []
    for idx, (i, j) in enumerate(PAIRS):
        for setname, m_ in (("t", teal), ("g", gold)):
            if setname == "g" and i != YOU: continue
            o = link(bpy.data.objects.new(f"th{setname}{idx}", tmpl.data.copy())); o.data.materials.append(m_); o.rotation_mode = "QUATERNION"
            TH.append((o, setname, idx, i, j, 0.0128 + 0.0022 * ((idx * 7919) % 101) / 100))
    # ---- calendar tray, labels, gauge, marbles
    beech = wood_mat("beech", "#D8C3A0", "#BFA37C", 0.60, scale=4, ring=900, axis="Y")
    walnut = wood_mat("walnut", "#6B4A35", "#4A3223", 0.55, scale=4, ring=900, axis="Y")
    tray_mesh(beech, walnut)
    ink = mat("ink", "#262C32", 0.0, 0.6)
    yl = CY + (16 - 0.5) * PITCH + BORDER * 0.5 + 0.015
    for m in range(1, 13): text_obj(f"mon{m}", MON[m - 1], 0.0080, ink, (cell_xy(m, 1)[0], yl, TRAY_T + 0.00005))
    for d in (1, 5, 10, 15, 20, 25, 31): text_obj(f"day{d}", str(d), 0.0085, ink, (CX - 6 * PITCH - BORDER / 2, cell_xy(1, d)[1], TRAY_T + 0.00005))
    # gauge: walnut strip, recessed groove, gold bar, teal 50 % inlay, engraved 0 / 50 / 100 %
    bpy.ops.mesh.primitive_cube_add(size=1, location=(G_X, CY, 0.009)); gs = bpy.context.active_object; gs.scale = (0.046, G_LEN + 0.07, 0.018); gs.data.materials.append(walnut)
    bv = gs.modifiers.new("b", "BEVEL"); bv.width = 0.002; bv.segments = 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(G_X, CY, 0.0181)); gg = bpy.context.active_object; gg.scale = (0.020, G_LEN + 0.004, 0.0004); gg.data.materials.append(mat("groove", "#2C2018", 0.0, 0.7))
    goldbar = mat("goldbar", "#C98F2E", 0.0, 0.48, bump=0.05)
    bpy.ops.mesh.primitive_cube_add(size=1); bar = bpy.context.active_object; bar.data.materials.append(goldbar)
    bv = bar.modifiers.new("b", "BEVEL"); bv.width = 0.0012; bv.segments = 2
    tealin = mat("teal_inlay", "#328F83", 0.0, 0.5)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(G_X, G_Y0 + 0.5 * G_LEN, 0.0183)); tk = bpy.context.active_object; tk.scale = (0.040, 0.0016, 0.0005); tk.data.materials.append(tealin)
    for v, lbl in ((0.0, "0%"), (0.5, "50%"), (1.0, "100%")):
        text_obj(f"g{lbl}", lbl, 0.0075, mat("cream", "#E8E8E3", 0.0, 0.6) if lbl != "50%" else tealin, (G_X + 0.0, G_Y0 + v * G_LEN + (-0.012 if v == 0 else 0.012) * (1 if v else 1), 0.01815), rot=(0, 0, 0))
    MAR = []
    for k in range(NB):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=BALL_R); o = bpy.context.active_object
        for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(gl[(k * 5) % len(GLAZE)] if k < NP else gl[(k * 7 + 3) % len(GLAZE)]); MAR.append(o)
    # ---- lights: soft key / fill / rim for each scene (warm key, cool fill)
    def alight(energy, size, col, loc, tgt):
        L = bpy.data.lights.new("L", "AREA"); L.energy = energy; L.size = size; L.color = col
        o = link(bpy.data.objects.new("L", L)); o.location = loc; rk.look_at(o, tgt); return o
    for (cx, cy, s) in ((0.0, 0.0, 1.0), (CX, CY, 0.62)):
        alight(150 * s, 2.2 * s, (1.0, 0.95, 0.88), (cx - 1.4 * s, cy - 1.2 * s, 2.4 * s), (cx, cy, 0))
        alight(55 * s, 3.0 * s, (0.88, 0.93, 1.0), (cx + 1.8 * s, cy - 0.6 * s, 1.6 * s), (cx, cy, 0))
        alight(85 * s, 1.6 * s, (1.0, 1.0, 1.0), (cx + 0.4 * s, cy + 1.9 * s, 1.5 * s), (cx, cy, 0))
    cam = rk.camera(sc, (0, -1, 2), (0, 0, 0), 24); cam.rotation_mode = "QUATERNION"; cam.data.clip_start = 0.01

    def aim(loc, tgt):
        return (V(tgt) - V(loc)).to_track_quat("-Z", "Y")

    def update(t, f):
        for (o, setname, idx, i, j, z) in TH:
            g = thread_grow(t, idx) if ((setname == "g") == (t >= T_BACK)) else 0.0
            if setname == "t" and t >= T_BACK: g = 0.0
            if g < 0.002: o.hide_render = True; continue
            o.hide_render = False
            a, b = V((*PIN[i], z)), V((*PIN[j], z)); d = b - a; Lg = d.length * g
            o.location = a + d.normalized() * (Lg / 2); o.rotation_quaternion = d.normalized().to_track_quat("Z", "Y"); o.scale = (0.0015, 0.0015, Lg)
        for k, o in enumerate(MAR):
            x, y, z, vis = marble(t, k); o.location = (x, y, z); o.hide_render = not vis
        p = gauge(t); Lb = max(0.0005, p * G_LEN); bar.location = (G_X, G_Y0 + Lb / 2, 0.0188); bar.scale = (0.016, Lb, 0.0022); bar.hide_render = p < 0.0005
        loc, tgt, lens = camera(t); cam.location = loc; cam.rotation_quaternion = aim(loc, tgt); cam.data.lens = lens
        sc.frame_set(f)
    return sc, update, dict(cam=cam)


def project(t, p):
    """world point -> pixel (x, y) in the 1080x1920 frame for the camera at time t (pinhole, sensor fit vertical 36 mm)"""
    loc, tgt, lens = camera(t)
    loc = np.array(loc); fw = np.array(tgt) - loc; fw /= np.linalg.norm(fw)
    up0 = np.array((0, 0, 1.0)) if abs(fw[2]) < 0.999 else np.array((0, 1.0, 0))
    rt = np.cross(fw, up0); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    v = np.array(p) - loc; zc = v @ fw
    if zc <= 1e-4: return None
    f_px = lens / 36.0 * 1920
    return (540 + f_px * (v @ rt) / zc, 960 - f_px * (v @ up) / zc)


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
