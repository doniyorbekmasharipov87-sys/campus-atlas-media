"""HELSINKIDA YANGI YIL KECHASI UYGA QANDAY QAYTASIZ? TikTok TT-001 (Uzbek). Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A generic elevated island metro platform on a snowy winter night
(granite-tile platform, warning line, canopy with steel columns and LED strips, benches, a hanging info screen and a station
clock), two tracks with sleepers, rails and a covered third rail, a concrete viaduct, a generic 4-car metro and a generic
commuter train, a snowy city with lit windows, and fireworks over the city. No brands, no logos, no people.
All motion comes from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy
import realkit as rk
from motion import *

BX = -4.5          # info screen x (between two canopy columns)
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal=0.0, r=0.55, bump=0.0, bscale=40.0, bdist=0.002, emit=None, estr=0.0):
    m = rk.material(n, hexcol(h), metal, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    if bump:
        nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 6
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*hexcol(emit), 1); b.inputs["Emission Strength"].default_value = estr
    return m


def emit_mat(n, rgb_lin, strength):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*rgb_lin, 1); e.inputs[1].default_value = strength; nt.links.new(e.outputs[0], o.inputs[0]); return m


def tiles_mat(n, h1, h2, sx, r=0.6):
    """granite tiles: brick texture joints + speckle noise (object coords)"""
    m = mat(n, h1, 0.0, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); L(tc.outputs["Object"], br.inputs["Vector"])
    br.inputs["Scale"].default_value = sx; br.inputs["Mortar Size"].default_value = 0.012; br.offset = 0.0
    br.inputs["Color1"].default_value = (*hexcol(h1), 1); br.inputs["Color2"].default_value = (*hexcol(h1), 1); br.inputs["Mortar"].default_value = (*hexcol(h2), 1)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 260; nz.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.35
    L(br.outputs["Color"], mx.inputs[6]); L(nz.outputs["Color"], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.002; bp.invert = True
    L(br.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def windows_mat(n, wall, seed):
    """facade: wall colour + a grid of windows, ~55 % lit warm (noise-picked), the rest dark glass"""
    m = mat(n, wall, 0.0, 0.7); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx_.inputs[0])
    xy = nt.nodes.new("ShaderNodeMath"); xy.operation = "ADD"; L(sx_.outputs["X"], xy.inputs[0]); L(sx_.outputs["Y"], xy.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(xy.outputs[0], cb.inputs["X"]); L(sx_.outputs["Z"], cb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick"); L(cb.outputs[0], br.inputs["Vector"]); br.offset = 0.0; br.offset_frequency = 1; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 3.2; br.inputs["Row Height"].default_value = 3.1; br.inputs["Mortar Size"].default_value = 1.3
    br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    # window id noise -> lit or not
    sn = nt.nodes.new("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (3.2, 3.1, 1.0); L(cb.outputs[0], sn.inputs[0])
    ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; ad.inputs[1].default_value = (seed * 7.1, seed * 3.3, seed * 1.7); L(sn.outputs[0], ad.inputs[0])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"; L(ad.outputs[0], wn.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.45; L(wn.outputs["Value"], gt.inputs[0])
    win = nt.nodes.new("ShaderNodeMath"); win.operation = "SUBTRACT"; win.inputs[0].default_value = 1.0; L(br.outputs["Fac"], win.inputs[1])   # 1 inside window
    lit = nt.nodes.new("ShaderNodeMath"); lit.operation = "MULTIPLY"; L(win.outputs[0], lit.inputs[0]); L(gt.outputs[0], lit.inputs[1])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; L(wn.outputs["Color"], tint.inputs[0])
    tint.inputs[6].default_value = (1.0, 0.62, 0.30, 1); tint.inputs[7].default_value = (1.0, 0.82, 0.55, 1)
    L(tint.outputs[2], b.inputs["Emission Color"]); sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = 2.2
    L(lit.outputs[0], sm.inputs[0]); L(sm.outputs[0], b.inputs["Emission Strength"])
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; L(win.outputs[0], col.inputs[0]); col.inputs[6].default_value = (*hexcol(wall), 1); col.inputs[7].default_value = (*hexcol("#20262C"), 1)
    L(col.outputs[2], b.inputs["Base Color"])
    return m


def interior_mat(n):
    """train window: semi-gloss dark glass with a lit interior suggested by height (Generated z of the window box):
    dark seat backs at the bottom, warm cabin glow in the middle, a bright ceiling light line at the top"""
    m = mat(n, "#22282E", 0.0, 0.16); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); L(sp.outputs["Z"], cr.inputs[0]); el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.0, 0.0, 0.0, 1); el[1].position = 1.0; el[1].color = (1.0, 0.86, 0.62, 1)
    el[0].color = (0.06, 0.045, 0.03, 1); el[1].color = (0.45, 0.36, 0.26, 1)
    for p, c in ((0.45, (0.30, 0.23, 0.15)), (0.90, (0.95, 0.82, 0.60))):
        e = el.new(p); e.color = (*c, 1)
    L(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    return m


def mesh_obj(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    o = link(bpy.data.objects.new(name, me))
    if m is not None: o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o


def box_vf(x0, x1, y0, y1, z0, z1):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def boxes(name, lst, m, bevel=0.0):
    V_, F_ = [], []
    for b in lst:
        v, f = box_vf(*b); o = len(V_); V_ += v; F_ += [tuple(o + q for q in ff) for ff in f]
    ob = mesh_obj(name, V_, F_, m)
    if bevel:
        md = ob.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    return ob


def prism(name, prof, x0, x1, m, smooth=False):
    """extrude a closed (y, z) profile along x"""
    n = len(prof); V_ = [(x0, y, z) for y, z in prof] + [(x1, y, z) for y, z in prof]
    F_ = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n))[::-1], tuple(n + j for j in range(n))]
    o = mesh_obj(name, V_, F_, m, smooth)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def cyl(name, r, z0, z1, x, y, m, n=24):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); V_ = [(x + r * math.cos(t), y + r * math.sin(t), z0) for t in a] + [(x + r * math.cos(t), y + r * math.sin(t), z1) for t in a]
    F_ = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n))[::-1], tuple(n + j for j in range(n))]
    return mesh_obj(name, V_, F_, m, True)


def text_obj(name, s, size, m, loc, rot, align="LEFT", extrude=0.0):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.extrude = extrude
    try: cu.font = bpy.data.fonts.load(FONT_B, check_existing=True)
    except Exception: pass
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m); o.location = loc; o.rotation_euler = rot; return o


def body_profile(w=3.2, z0=0.95, z1=3.65, r=0.55):
    """train body cross-section: slightly tumblehome sides, rounded roof"""
    h = w / 2; P = [(-h + 0.10, z0), (h - 0.10, z0), (h, z0 + 0.45), (h, z1 - r)]
    for k in range(1, 7): a = k / 7 * math.pi / 2; P.append((h - r + r * math.cos(a), z1 - r + r * math.sin(a)))
    P = P + [(-y, z) for y, z in P[::-1][:-2] if y > 0] if False else P
    Q = [(-y, z) for y, z in P[2:][::-1]]
    return P + Q


def build_train(prefix, yc, direction, ncar, car_l, cols, dest):
    """train with its FRONT at local x = 0, extending to x = -direction*length. direction +1 runs +x.
    Returns (root empty, door leaves [(obj, base_x, sign)])."""
    root = link(bpy.data.objects.new(prefix, None)); root.location = (0, yc, 0)
    mb = mat(prefix + "body", cols["body"], 0.0, 0.48); mband = mat(prefix + "band", cols["band"], 0.0, 0.5)
    mw = interior_mat(prefix + "win")
    mdoor = mat(prefix + "door", cols["door"], 0.0, 0.5); mskirt = mat(prefix + "skirt", "#3A4148", 0.2, 0.6)
    mroof = mat(prefix + "roof", "#A3A9AD", 0.6, 0.5); mbell = mat(prefix + "bell", "#2B3036", 0.0, 0.8)
    mhl = emit_mat(prefix + "hl", (1.0, 0.95, 0.85), 18.0); mdest = emit_mat(prefix + "dest", (1.0, 0.62, 0.18), 6.0)
    prof = body_profile(); doors = []; s = -direction
    parts = []
    for c in range(ncar):
        xa, xb = s * c * car_l, s * ((c + 1) * car_l - 0.7)
        x0, x1 = min(xa, xb), max(xa, xb)
        if c == 0:   # cab: front 1.4 m tapered nose
            if direction > 0: x1 -= 1.4
            else: x0 += 1.4
        o = prism(f"{prefix}car{c}", prof, x0, x1, mb, smooth=False); o.parent = root; parts.append(o)
        # window bands both sides, broken at the doors
        dl = [4.2, 11.0, 17.8]
        for side in (+1, -1):
            yy = side * 1.603
            segs = []; last = 0.9
            for dx in dl: segs.append((last, dx - 0.85)); last = dx + 0.85
            segs.append((last, car_l - 1.6))
            for a, b in segs:
                xa_, xb_ = s * a, s * b
                ob = boxes(f"{prefix}w{c}{side}{a}", [(min(xa_, xb_) + s * c * car_l if False else min(s * (c * car_l + a), s * (c * car_l + b)),
                                                  max(s * (c * car_l + a), s * (c * car_l + b)), yy - 0.012, yy + 0.012, 1.85, 2.78)], mw)
                ob.parent = root
            # colour band under the windows
            ob = boxes(f"{prefix}band{c}{side}", [(min(s * c * car_l, s * ((c + 1) * car_l - 0.7)), max(s * c * car_l, s * ((c + 1) * car_l - 0.7)), yy - 0.008, yy + 0.008, 1.35, 1.55)], mband); ob.parent = root
            for dx in dl:   # doors: two leaves, with a window each
                for sg in (-1, +1):
                    bx = s * (c * car_l + dx) + sg * 0.33
                    lf = boxes(f"{prefix}d{c}{side}{dx}{sg}", [(bx - 0.32, bx + 0.32, yy - 0.02 * side, yy + 0.03 * side, 1.0, 3.0)], mdoor)
                    wv = boxes(f"{prefix}dw{c}{side}{dx}{sg}", [(bx - 0.24, bx + 0.24, yy + 0.031 * side - 0.004, yy + 0.031 * side + 0.004, 1.85, 2.75)], mw)
                    wv.parent = lf; lf.parent = root
                    if side == +1: doors.append((lf, bx, sg))
        # skirt + bogies + roof gear + bellows
        sk = boxes(f"{prefix}sk{c}", [(x0, x1, -1.45, 1.45, 0.55, 0.97)], mskirt); sk.parent = root
        bg = []
        for bxx in (3.0, car_l - 3.7):
            cx = s * (c * car_l + bxx); bg.append((cx - 1.3, cx + 1.3, -1.25, 1.25, 0.12, 0.6))
        o2 = boxes(f"{prefix}bg{c}", bg, mbell); o2.parent = root
        rf = boxes(f"{prefix}rf{c}", [(min(s * (c * car_l + 6), s * (c * car_l + 9)), max(s * (c * car_l + 6), s * (c * car_l + 9)), -0.7, 0.7, 3.6, 3.85),
                                      (min(s * (c * car_l + 13), s * (c * car_l + 15)), max(s * (c * car_l + 13), s * (c * car_l + 15)), -0.5, 0.5, 3.6, 3.78)], mroof, bevel=0.03); rf.parent = root
        if c < ncar - 1:
            xe = s * ((c + 1) * car_l - 0.7); xf = s * (c + 1) * car_l
            be = boxes(f"{prefix}be{c}", [(min(xe, xf), max(xe, xf), -1.35, 1.35, 1.0, 3.3)], mbell); be.parent = root
    # cab nose (front at local 0): tapered prism along x, windscreen, headlights, destination display
    nose = []
    xf0, xf1 = (-1.4, 0.0) if direction > 0 else (0.0, 1.4)
    prof2 = [(y * 0.94, z if z < 3.4 else 3.4 - (3.4 - z) * 0.5 + 0.0) for y, z in prof]
    n = len(prof); V_ = [(xf0 if direction > 0 else xf1, y, z) for y, z in prof] + [(xf1 if direction > 0 else xf0, y * 0.9, min(z, 3.45)) for y, z in prof]
    F_ = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n))[::-1], tuple(n + j for j in range(n))]
    no = mesh_obj(prefix + "nose", V_, F_, mb); no.parent = root
    import bmesh
    bm = bmesh.new(); bm.from_mesh(no.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(no.data); bm.free()
    fx = 0.012 * direction
    ws = boxes(prefix + "ws", [(fx - 0.01, fx + 0.01, -1.25, 1.25, 1.95, 3.1)], mw); ws.parent = root
    for yy in (-1.0, 1.0):
        hl = boxes(prefix + f"hl{yy}", [(fx - 0.012, fx + 0.012, yy - 0.16, yy + 0.16, 1.18, 1.36)], mhl); hl.parent = root
    dd = boxes(prefix + "destbg", [(fx - 0.008, fx + 0.008, -0.85, 0.85, 3.13, 3.37)], mat(prefix + "dbg", "#15191D", 0.0, 0.5)); dd.parent = root
    rot = (math.pi / 2, 0, math.pi / 2) if direction > 0 else (math.pi / 2, 0, -math.pi / 2)
    tx = text_obj(prefix + "dtx", dest, 0.17, mdest, (fx + 0.012 * direction, 0.0, 3.19), rot, align="CENTER"); tx.parent = root
    return root, doors


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_prefilter = "FAST"; sc.cycles.denoising_quality = "HIGH" if spp > 2 else "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 1.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast" if False else "None"; sc.view_settings.exposure = 0.0
    # night sky (deep blue-grey, never black): gradient on the view direction, warm city glow at the horizon
    nt = sc.world.node_tree; bg = nt.nodes["Background"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); L(sp.outputs["Z"], cr.inputs[0])
    el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = (*hexcol("#5A5F68"), 1); el[1].position = 0.35; el[1].color = (*hexcol("#26354A"), 1)
    e2 = el.new(0.06); e2.color = (*hexcol("#6B5E58"), 1)
    L(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.8

    M = dict(
        tile=tiles_mat("tile", "#BFC2BE", "#8E9290", 0.8), edge=mat("edge", "#D9D9D2", 0.0, 0.6, bump=0.2, bscale=120), warn=mat("warn", "#D8A34A", 0.0, 0.55, bump=0.3, bscale=60),
        conc=mat("conc", "#9EA19D", 0.0, 0.7, bump=0.25, bscale=18), canopy=mat("canopy", "#C9CBC7", 0.2, 0.55), steel=mat("steel", "#A3A9AD", 0.8, 0.45),
        snow=mat("snow", "#E8EBEC", 0.0, 0.65, bump=0.35, bscale=7, bdist=0.03), rail=mat("rail", "#8C8F91", 0.9, 0.45), sleeper=mat("sleeper", "#8D8F8B", 0.0, 0.7, bump=0.2, bscale=30),
        cover=mat("cover", "#D8CFBF", 0.0, 0.6), wood=mat("wood", "#B08A62", 0.0, 0.55, bump=0.15, bscale=80), dark=mat("dark", "#34495E", 0.1, 0.5),
        ground=mat("ground", "#C9CED2", 0.0, 0.7, bump=0.3, bscale=1.5, bdist=0.05), led=emit_mat("led", (1.0, 0.92, 0.80), 3.0),
        amber=emit_mat("amber", (1.0, 0.70, 0.26), 5.0), white_e=emit_mat("whitee", (0.92, 0.95, 1.0), 4.0), teal_e=emit_mat("teale", hexcol("#5FC2B2"), 4.5),
        face=mat("face", "#EDEDE8", 0.0, 0.5), ink=mat("ink", "#262C32", 0.0, 0.5), red=mat("red", "#B94B42", 0.0, 0.5))
    # ---- viaduct + ground
    boxes("deck", [(-700, 900, -4.2, 13.4, -1.3, -0.32)], M["conc"])
    boxes("piers", [(x - 0.9, x + 0.9, -1.5, 10.7, -9.0, -1.3) for x in range(-690, 900, 32)], M["conc"])
    boxes("ground", [(-1500, 2500, -1500, 1500, -9.05, -9.0)], M["ground"])
    # ---- tracks A, B: snow-covered bed, sleepers, rails, covered third rail on the outer side
    for nm, yc, outer in (("A", YA, -1), ("B", YB, +1)):
        boxes(f"bed{nm}", [(-700, 900, yc - 1.55, yc + 1.55, -0.32, -0.21)], M["snow"])
        boxes(f"slp{nm}", [(x - 0.13, x + 0.13, yc - 1.3, yc + 1.3, -0.24, -0.17) for x in np.arange(-700, 900, 0.65)], M["sleeper"])
        boxes(f"rail{nm}", [(-700, 900, yc + sg * 0.7175 - 0.036, yc + sg * 0.7175 + 0.036, -0.17, 0.0) for sg in (-1, 1)], M["rail"])
        y3 = yc + outer * 1.45
        boxes(f"r3{nm}", [(-700, 900, y3 - 0.05, y3 + 0.05, -0.17, -0.02)], M["steel"])
        boxes(f"r3c{nm}", [(-700, 900, y3 - 0.16, y3 + 0.16, 0.04, 0.07)], M["cover"])
    # ---- platform (island, y 0..8), edges + warning lines, canopy, columns, LED strips, benches
    boxes("plat", [(-50, 50, 0.0, 8.0, -0.32, PLAT_Z)], M["conc"])
    boxes("tiles", [(-50, 50, 0.6, 7.4, PLAT_Z, PLAT_Z + 0.004)], M["tile"])
    boxes("edges", [(-50, 50, 0.0, 0.5, PLAT_Z, PLAT_Z + 0.006), (-50, 50, 7.5, 8.0, PLAT_Z, PLAT_Z + 0.006)], M["edge"])
    boxes("warn", [(-50, 50, 0.5, 0.6, PLAT_Z, PLAT_Z + 0.008), (-50, 50, 7.4, 7.5, PLAT_Z, PLAT_Z + 0.008)], M["warn"])
    rl = []
    for xe in (-50.2, 50.2):
        rl += [(xe - 0.03, xe + 0.03, y - 0.03, y + 0.03, PLAT_Z, PLAT_Z + 1.1) for y in np.arange(0.6, 7.5, 1.15)]
        rl += [(xe - 0.04, xe + 0.04, 0.55, 7.45, PLAT_Z + 1.06, PLAT_Z + 1.12), (xe - 0.015, xe + 0.015, 0.55, 7.45, PLAT_Z + 0.55, PLAT_Z + 0.58)]
    boxes("pends", rl, M["steel"])   # end railings: posts, handrail, mid rail
    boxes("platsnow", [(CAN[1] + 0.4, 50.0, 0.6, 7.4, PLAT_Z + 0.004, PLAT_Z + 0.02)], M["snow"])
    boxes("canopy", [(CAN[0], CAN[1], -0.9, 8.9, 4.72, 5.0)], M["canopy"], bevel=0.02)
    boxes("canopy_snow", [(CAN[0] + 0.1, CAN[1] - 0.1, -0.8, 8.8, 5.0, 5.13)], M["snow"])
    boxes("beams", [(CAN[0], CAN[1], 3.85, 4.15, 4.45, 4.72)] + [(x - 0.12, x + 0.12, -0.9, 8.9, 4.5, 4.72) for x in np.arange(CAN[0] + 3, CAN[1], 9.0)], M["steel"])
    for x in np.arange(CAN[0] + 3, CAN[1], 9.0): cyl(f"col{x}", 0.17, PLAT_Z, 4.5, x, 4.0, M["steel"])
    leds = boxes("leds", [(CAN[0] + 1, CAN[1] - 1, y - 0.07, y + 0.07, 4.69, 4.72) for y in (1.3, 6.7)], M["led"])
    leds.visible_diffuse = False; leds.visible_glossy = True; leds.visible_shadow = False
    bench = []
    for x in np.arange(CAN[0] + 7.5, CAN[1] - 3, 18.0):
        for k in range(4): bench.append((x - 1.0, x + 1.0, 4.45 + k * 0.11, 4.53 + k * 0.11, PLAT_Z + 0.44, PLAT_Z + 0.47))
        bench.append((x - 1.0, x + 1.0, 4.85, 4.88, PLAT_Z + 0.5, PLAT_Z + 0.9))
    boxes("bench", bench, M["wood"])
    boxes("benchleg", [(x + dx - 0.04, x + dx + 0.04, 4.45, 4.85, PLAT_Z, PLAT_Z + 0.44) for x in np.arange(CAN[0] + 7.5, CAN[1] - 3, 18.0) for dx in (-0.85, 0.85)], M["steel"])
    # ---- info screen (faces -x) at x = 0, hanging on two rods: last metros from Rautatientori, 31.12.
    boxes("scr", [(BX + 0.0, BX + 0.14, 2.65, 5.35, 3.15, 4.0)], M["dark"], bevel=0.02)
    boxes("scr_rods", [(BX + 0.05, BX + 0.09, y - 0.02, y + 0.02, 4.0, 4.5) for y in (2.9, 5.1)], M["steel"])
    rot = (math.pi / 2, 0, -math.pi / 2)
    rows = [("VIIMEISET METROT  31.12.", "white_e", 0.15, 3.80), ("Rautatientori →", "white_e", 0.13, 3.62),
            ("01.36    Kivenlahti", "amber", 0.20, 3.40), ("01.38    Mellunmäki", "amber", 0.20, 3.18)]
    for i, (s, mm, size, z) in enumerate(rows): text_obj(f"row{i}", s, size, M[mm], (BX - 0.006, 5.2, z), rot)
    text_obj("row4", "01.46    Vuosaari", 0.20, M["amber"], (BX - 0.006, 5.2, 2.96), rot)
    bpy.data.objects["scr"].scale = (1, 1, 1)
    boxes("scr_ext", [(BX + 0.0, BX + 0.14, 2.65, 5.35, 2.62, 3.16)], M["dark"])
    text_obj("row5", "15 min välein", 0.14, M["teal_e"], (BX - 0.006, 5.2, 2.72), rot)
    # ---- station clock (faces -x) at x = 4, y = 3.9, z = 3.88
    CX, CY, CZ, CR = 4.0, 3.9, 3.88, 0.38
    a = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    V_ = [(CX, CY + CR * math.cos(t), CZ + CR * math.sin(t)) for t in a]; mesh_obj("clockface", V_ + [(CX, CY, CZ)], [(64, i, (i + 1) % 64) for i in range(64)], M["face"])
    rim = []
    for i in range(64):
        t0, t1 = a[i], a[(i + 1) % 64]
        rim.append([(CX - 0.03, CY + (CR + 0.04) * math.cos(t0), CZ + (CR + 0.04) * math.sin(t0)), (CX - 0.03, CY + (CR + 0.04) * math.cos(t1), CZ + (CR + 0.04) * math.sin(t1)),
                    (CX - 0.03, CY + CR * math.cos(t1), CZ + CR * math.sin(t1)), (CX - 0.03, CY + CR * math.cos(t0), CZ + CR * math.sin(t0))])
    mesh_obj("rim", [p for q in rim for p in q], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(64)], M["steel"])
    cyl("clockbody", CR + 0.04, 0, 0.12, 0, 0, M["steel"], 64).rotation_euler = (0, math.pi / 2, 0)
    bpy.data.objects["clockbody"].location = (CX + 0.006, CY, CZ)
    boxes("clockrod", [(CX + 0.04, CX + 0.08, CY - 0.02, CY + 0.02, CZ + CR, 4.5)], M["steel"])
    ticks = []
    for k in range(60):
        th = k / 60 * 2 * np.pi; ln = 0.07 if k % 5 == 0 else 0.025; wd = 0.012 if k % 5 == 0 else 0.005
        cy_, cz_ = math.sin(th), math.cos(th); r1, r2 = CR - 0.03, CR - 0.03 - ln
        py, pz = -cz_, cy_
        q = [(CX - 0.004, CY - (r1 * cy_) + wd * py, CZ + r1 * cz_ + wd * pz), (CX - 0.004, CY - (r1 * cy_) - wd * py, CZ + r1 * cz_ - wd * pz),
             (CX - 0.004, CY - (r2 * cy_) - wd * py, CZ + r2 * cz_ - wd * pz), (CX - 0.004, CY - (r2 * cy_) + wd * py, CZ + r2 * cz_ + wd * pz)]
        ticks.append(q)
    mesh_obj("ticks", [p for q in ticks for p in q], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(60)], M["ink"])
    hands = {}
    for nm, ln, wd, mm, dx in (("hh", 0.20, 0.022, "ink", -0.012), ("mh", 0.31, 0.016, "ink", -0.018), ("sh", 0.30, 0.006, "red", -0.024)):
        piv = link(bpy.data.objects.new(nm + "piv", None)); piv.location = (CX + dx, CY, CZ)
        hv, hf = box_vf(-0.003, 0.003, -wd, wd, -0.06, ln); h = mesh_obj(nm, hv, hf, M[mm]); h.parent = piv; hands[nm] = piv
    cyl("hub", 0.022, 0, 0.03, 0, 0, M["red"]).rotation_euler = (0, math.pi / 2, 0); bpy.data.objects["hub"].location = (CX - 0.028, CY, CZ)
    # ---- city: snowy blocks with lit windows (both sides of the line and far ahead), a few towers
    r = np.random.default_rng(7); blocks = []
    for k in range(150):
        x = float(r.uniform(-300, 900)); y = float(r.choice([-1, 1]) * r.uniform(32, 420));
        if x > 140 and r.uniform() < 0.5: y = float(r.uniform(-420, 420))
        if abs(y - 4) < 30: continue
        w, d, h = float(r.uniform(14, 34)), float(r.uniform(12, 26)), float(r.choice([12.4, 15.5, 18.6, 21.7, 24.8, 31.0, 40.3]))
        blocks.append((x, y, w, d, h))
    walls = ["#D8CFBF", "#C9CBC7", "#B9A893", "#D2C3AE", "#A9AFB3"]
    for k, (x, y, w, d, h) in enumerate(blocks):
        o = boxes(f"blk{k}", [(x - w / 2, x + w / 2, y - d / 2, y + d / 2, -9.0, -9.0 + h)], None)
        o.data.materials.append(windows_mat(f"wm{k}", walls[k % 5], k)) if k < 12 else None
    shared = [windows_mat(f"ws{i}", walls[i], 50 + i) for i in range(5)]
    for k in range(12, len(blocks)): bpy.data.objects[f"blk{k}"].data.materials.append(shared[k % 5])
    # streets (cleared, lightly lit) + street lamps + snowy spruces on the ground
    st = [(-1500, 2500, y - 6, y + 6, -9.0, -8.98) for y in (-36, 30, 120, -140)] + [(x - 6, x + 6, -1500, 1500, -9.0, -8.98) for x in (-120, 130, 330, 560)]
    boxes("streets", st, mat("asphalt", "#7F858A", 0.0, 0.6, bump=0.2, bscale=3))
    lamps = [(x, y + sg * 7.5) for y in (-36, 30, 120, -140) for x in np.arange(-400, 900, 32) for sg in (-1, 1)] + [(x + sg * 7.5, y) for x in (-120, 130, 330, 560) for y in np.arange(-400, 420, 32) for sg in (-1, 1)]
    boxes("lamppoles", [(x - 0.08, x + 0.08, y - 0.08, y + 0.08, -9.0, -2.8) for x, y in lamps], M["steel"])
    lh = boxes("lampheads", [(x - 0.35, x + 0.35, y - 0.2, y + 0.2, -2.95, -2.75) for x, y in lamps], emit_mat("lamp", (1.0, 0.72, 0.42), 25.0))
    lh.visible_diffuse = False; lh.visible_shadow = False
    trees = []; rt = np.random.default_rng(11)
    for k in range(700):
        x, y = float(rt.uniform(-500, 900)), float(rt.uniform(-420, 420))
        if abs(y - 4) < 24 or any(abs(y - yy) < 9 for yy in (-36, 30, 120, -140)) or any(abs(x - xx) < 9 for xx in (-120, 130, 330, 560)): continue
        if any(abs(x - bx_) < w_ / 2 + 2 and abs(y - by_) < d_ / 2 + 2 for bx_, by_, w_, d_, h_ in blocks): continue
        trees.append((x, y, float(rt.uniform(5, 11))))
    tv, tf = [], []
    for x, y, h in trees:
        o = len(tv); r_ = h * 0.28; nseg = 7
        tv += [(x + r_ * math.cos(a_), y + r_ * math.sin(a_), -9.0 + h * 0.18) for a_ in np.linspace(0, 2 * np.pi, nseg, endpoint=False)] + [(x, y, -9.0 + h)]
        tf += [(o + i, o + (i + 1) % nseg, o + nseg) for i in range(nseg)] + [tuple(o + i for i in range(nseg))[::-1]]
    mesh_obj("spruces", tv, tf, mix_tree := mat("spruce", "#3F5A4D", 0.0, 0.7, bump=0.4, bscale=4, bdist=0.08))
    boxes("trunks", [(x - 0.15, x + 0.15, y - 0.15, y + 0.15, -9.0, -9.0 + h * 0.2) for x, y, h in trees], mat("bark", "#5B4A3C", 0.0, 0.7))
    roofs = boxes("roofs", [(x - w / 2, x + w / 2, y - d / 2, y + d / 2, -9.0 + h, -8.85 + h) for x, y, w, d, h in blocks], M["snow"])
    # ---- lights: two long warm area lights under the canopy + a soft cool fill from the sky side
    def alight(nm, loc, rot_, sx, sy, e, col):
        Ld = bpy.data.lights.new(nm, "AREA"); Ld.shape = "RECTANGLE"; Ld.size = sx; Ld.size_y = sy; Ld.energy = e; Ld.color = col
        o = link(bpy.data.objects.new(nm, Ld)); o.location = loc; o.rotation_euler = rot_; return o
    for y in (1.3, 6.7): alight(f"can{y}", (0, y, 4.66), (0, 0, 0), 94, 0.6, 2600, (1.0, 0.86, 0.70))
    alight("trackA", (0, -1.4, 6.0), (0, 0, 0), 120, 2.0, 900, (1.0, 0.86, 0.72))
    sunL = bpy.data.lights.new("moon", "SUN"); sunL.energy = 0.35; sunL.color = (0.75, 0.82, 1.0); sunL.angle = 0.2
    so = link(bpy.data.objects.new("moon", sunL)); so.rotation_euler = (math.radians(55), 0, math.radians(-30))
    # ---- trains
    metro, mdoors = build_train("metro", YA, +1, NCAR, CAR_L, dict(body="#D9822B", band="#34495E", door="#C9752A"), "KIVENLAHTI")
    comm, _ = build_train("comm", YB, -1, 3, 25.0, dict(body="#E8E8E3", band="#328F83", door="#DADBD6"), "LENTOASEMA")
    # ---- fireworks mesh (rebuilt per frame), emission from a colour attribute; does not light the scene (no noise)
    fm = bpy.data.materials.new("fw"); fm.use_nodes = True; nt2 = fm.node_tree; nt2.nodes.clear()
    o_ = nt2.nodes.new("ShaderNodeOutputMaterial"); em = nt2.nodes.new("ShaderNodeEmission"); at = nt2.nodes.new("ShaderNodeAttribute"); at.attribute_name = "C"; at.attribute_type = "GEOMETRY"
    nt2.links.new(at.outputs["Color"], em.inputs[0]); em.inputs[1].default_value = 60.0; nt2.links.new(em.outputs[0], o_.inputs[0])
    for m_ in bpy.data.materials:
        try: m_.cycles.emission_sampling = "NONE"
        except Exception: pass
    cam_ = rk.camera(sc, (0, 0, 2), (10, 0, 2), 26)
    cam_.data.sensor_fit = "VERTICAL"; cam_.data.sensor_height = 36.0; cam_.data.clip_end = 3000
    snm = mat("snowflake", "#F2F4F5", 0.0, 0.6, emit="#DCE4EA", estr=0.35)
    try: snm.cycles.emission_sampling = "NONE"
    except Exception: pass
    return dict(sc=sc, cam=cam_, snm=snm, sn=None, metro=metro, mdoors=mdoors, comm=comm, hands=hands, fm=fm, fw=None)


OCT_V = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
OCT_F = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])


def set_fireworks(S, t):
    if S["fw"] is not None:
        old = S["fw"]; me = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me)
    P, C, B = [], [], []
    for f in FW:
        p, c, b = fw_particles(t, f); P += p; C += c; B += b
    S["fw"] = None
    if not P: return
    P = np.array(P); C = np.array(C); B = np.array(B)
    keep = B > 0.01; P, C, B = P[keep], C[keep], B[keep]
    if len(P) == 0: return
    size = 0.55 + 0.25 * np.minimum(B, 2.0)
    n = len(P); V_ = (P[:, None, :] + OCT_V[None, :, :] * size[:, None, None]).reshape(-1, 3)
    F_ = (OCT_F[None, :, :] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3)
    me = bpy.data.meshes.new("fw"); me.vertices.add(len(V_)); me.vertices.foreach_set("co", V_.ravel())
    me.loops.add(len(F_) * 3); me.polygons.add(len(F_)); me.loops.foreach_set("vertex_index", F_.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, len(F_) * 3, 3)); me.polygons.foreach_set("loop_total", np.full(len(F_), 3))
    me.update(); me.validate()
    ca = me.color_attributes.new("C", "FLOAT_COLOR", "POINT")
    col = np.repeat(np.concatenate([C * B[:, None], np.ones((n, 1))], axis=1), 6, axis=0)
    ca.data.foreach_set("color", col.ravel())
    o = link(bpy.data.objects.new("fw", me)); o.data.materials.append(S["fm"])
    o.visible_diffuse = False; o.visible_glossy = True; o.visible_shadow = False; o.visible_transmission = False
    S["fw"] = o


SNOW_N = 2600
_rs = np.random.default_rng(5); SNOW0 = _rs.uniform(0, 1, size=(SNOW_N, 3)); SNOW_PH = _rs.uniform(0, 6.28, size=SNOW_N)
TET_V = np.array([(0, 0, 1), (0.94, 0, -0.33), (-0.47, 0.82, -0.33), (-0.47, -0.82, -0.33)]); TET_F = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)])


def set_snow(S, t, loc):
    """light snowfall in a 24 x 24 x 12 m box that follows the camera (wraps), flakes fall 0.9 m/s with a drift"""
    if S.get("sn") is not None:
        o = S["sn"]; me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    box = np.array([24.0, 24.0, 12.0]); base = np.array(loc) - box / 2
    p = SNOW0 * box + np.stack([0.35 * t + 0.25 * np.sin(SNOW_PH + t * 0.8), 0.15 * t + 0.2 * np.cos(SNOW_PH * 1.3 + t * 0.7), np.full(SNOW_N, -0.9 * t)], 1)
    p = base + np.mod(p - base, box)
    n = len(p); d_ = np.linalg.norm(p - np.array(loc), axis=1); p = p[d_ > 1.2]; n = len(p)
    V_ = (p[:, None, :] + TET_V[None] * 0.009).reshape(-1, 3); F_ = (TET_F[None] + 4 * np.arange(n)[:, None, None]).reshape(-1, 3)
    me = bpy.data.meshes.new("sn"); me.vertices.add(len(V_)); me.vertices.foreach_set("co", V_.ravel())
    me.loops.add(len(F_) * 3); me.polygons.add(len(F_)); me.loops.foreach_set("vertex_index", F_.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, len(F_) * 3, 3)); me.polygons.foreach_set("loop_total", np.full(len(F_), 3)); me.update()
    o = link(bpy.data.objects.new("sn", me)); o.data.materials.append(S["snm"]); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    S["sn"] = o


def update(S, t):
    S["metro"].location.x = metro_front(t)
    op = door_open(t)
    for lf, bx, sg in S["mdoors"]: lf.location.x = sg * 0.62 * op
    S["comm"].location.x = commuter_front(t)
    h = clock_h(t) % 12
    for nm, ang in (("hh", h / 12), ("mh", (h * 60 % 60) / 60), ("sh", (math.floor(h * 3600 % 60)) / 60)):
        S["hands"][nm].rotation_euler = (2 * math.pi * ang, 0, 0)
    loc, tgt, lens = cam(t); c = S["cam"]; c.location = loc; rk.look_at(c, tgt); c.data.lens = lens
    s = shot(t); c.data.dof.use_dof = s in (3, 4)
    if s == 3: c.data.dof.focus_distance = math.dist(loc, (BX, 4.0, 3.42)); c.data.dof.aperture_fstop = 4.0
    if s == 4: c.data.dof.focus_distance = math.dist(loc, (4.0, 3.9, 3.88)); c.data.dof.aperture_fstop = 2.8
    set_fireworks(S, t); set_snow(S, t, loc)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    S = build(res, spp); sc = S["sc"]
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(S, float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(S, fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
