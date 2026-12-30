"""HSL CHIPTASI YO'LDA TUGASA NIMA BO'LADI? TikTok TT-002 (Uzbek). Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920, 60 fps
(every frame rendered). A generic snowy city street at blue hour: an island tram stop with a glass shelter, bench and a phone on a
small stand showing a generic mobile ticket (zones AB, live countdown rendered into the screen texture every frame), two grooved
tram tracks with an overhead wire, a generic 3-car low-floor tram, a generic city bus, a generic metro entrance pavilion,
facades with lit windows, street lamps and light snowfall. No brands, no logos, no real app UI, no people.
All motion comes from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, mathutils
import realkit as rk
from PIL import Image, ImageDraw, ImageFont
from motion import *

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


def build_train(prefix, yc, direction, ncar, car_l, cols, dest, dl=(4.2, 11.0, 17.8)):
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
            for dx in dl:   # doorway: lit cabin panel hidden behind the closed leaves, revealed when they slide open
                dw_ = boxes(f"{prefix}dwy{c}{side}{dx}", [(s * (c * car_l + dx) - 0.64, s * (c * car_l + dx) + 0.64, yy + side * 0.004 - 0.002, yy + side * 0.004 + 0.002, 1.0, 3.0)], mw); dw_.parent = root
            for dx in dl:   # doors: two leaves, with a window each
                for sg in (-1, +1):
                    bx = s * (c * car_l + dx) + sg * 0.33
                    lf = boxes(f"{prefix}d{c}{side}{dx}{sg}", [(bx - 0.32, bx + 0.32, yy - 0.02 * side, yy + 0.03 * side, 1.0, 3.0)], mdoor)
                    wv = boxes(f"{prefix}dw{c}{side}{dx}{sg}", [(bx - 0.24, bx + 0.24, yy + 0.031 * side - 0.004, yy + 0.031 * side + 0.004, 1.85, 2.75)], mw)
                    wv.parent = lf; lf.parent = root
                    doors.append((lf, bx, sg))
        # skirt + bogies + roof gear + bellows
        sk = boxes(f"{prefix}sk{c}", [(x0, x1, -1.45, 1.45, 0.55, 0.97)], mskirt); sk.parent = root
        bg = []
        for bxx in (3.0, car_l - 3.7):
            cx = s * (c * car_l + bxx); bg.append((cx - 1.3, cx + 1.3, -1.25, 1.25, 0.12, 0.6))
        o2 = boxes(f"{prefix}bg{c}", bg, mbell); o2.parent = root
        rb = [(min(s * (c * car_l + 2.5), s * (c * car_l + 5.5)), max(s * (c * car_l + 2.5), s * (c * car_l + 5.5)), -0.7, 0.7, 3.6, 3.85)]
        if car_l > 16: rb.append((min(s * (c * car_l + 13), s * (c * car_l + 15)), max(s * (c * car_l + 13), s * (c * car_l + 15)), -0.5, 0.5, 3.6, 3.78))
        rf = boxes(f"{prefix}rf{c}", rb, mroof, bevel=0.03); rf.parent = root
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


def bar(name, p0, p1, r, m, n=8):
    """thin round bar from p0 to p1"""
    p0, p1 = mathutils.Vector(p0), mathutils.Vector(p1); d = p1 - p0; L_ = d.length
    o = cyl(name, r, 0, L_, 0, 0, m, n); q = d.to_track_quat("Z", "Y"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.location = p0
    return o


def glass_mat(n, h="#C9D6DA", a=0.14):
    m = rk.material(n, hexcol(h), 0.0, 0.08); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = a
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m


# ---------------- phone screen: generic mobile ticket (no real app), drawn with PIL each frame
SW, SH = 520, 1100
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
_fc = {}


def F(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FB, sz)
    return _fc[sz]


def screen_img(t):
    m = ticket_min(t); left = max(0.0, VALID - m) * 60; ok = left > 0
    im = Image.new("RGB", (SW, SH), (233, 233, 228)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SW, 70], fill=(38, 44, 50)); d.text((30, 18), "17:4" + str(int(t) % 10), font=F(30), fill=(232, 232, 227))
    d.text((SW - 120, 18), "▮▮▮ 86%", font=F(24), fill=(200, 200, 196))
    d.text((40, 110), "Mobil chipta", font=F(40), fill=(38, 44, 50)); d.text((40, 162), "Kattalar · bitta safar", font=F(28), fill=(110, 116, 120))
    col = (50, 143, 131) if ok else (185, 75, 66)
    # live band: a moving stripe (as on real mobile tickets, shows the ticket is live)
    y0 = 230; d.rounded_rectangle([30, y0, SW - 30, y0 + 360], 34, fill=col)
    if ok:
        ph = (t * 140) % (SW + 200) - 100; lay = Image.new("RGB", (SW, SH), col); dl_ = ImageDraw.Draw(lay)
        for k in range(6):
            x = ph + k * 14; dl_.polygon([(x, y0 + 4), (x + 60, y0 + 4), (x + 10, y0 + 356), (x - 50, y0 + 356)], fill=tuple(min(255, c + 18 - 3 * k) for c in col))
        mk = Image.new("L", (SW, SH), 0); ImageDraw.Draw(mk).rounded_rectangle([30, y0, SW - 30, y0 + 360], 34, fill=255); im.paste(lay, (0, 0), mk)
    d.text((SW / 2, y0 + 120), "AB", font=F(170), fill=(240, 240, 235), anchor="mm")
    d.text((SW / 2, y0 + 285), "zonalar" if ok else "MUDDATI TUGADI", font=F(36 if ok else 40), fill=(240, 240, 235), anchor="mm")
    d.text((40, 630), "Qolgan vaqt", font=F(30), fill=(110, 116, 120))
    mm_, ss_ = int(left // 60), int(left % 60)
    d.text((40, 672), f"{mm_:02d}:{ss_:02d}", font=F(132), fill=col)
    # progress bar of the 80 min validity
    fr = min(1.0, m / VALID); d.rounded_rectangle([40, 850, SW - 40, 880], 15, fill=(201, 203, 199))
    d.rounded_rectangle([40, 850, 40 + (SW - 80) * fr, 880], 15, fill=col)
    d.text((40, 900), f"{int(m)}-daqiqa", font=F(30), fill=(38, 44, 50)); d.text((SW - 40, 900), "80 daqiqa", font=F(30), fill=(110, 116, 120), anchor="ra")
    d.rounded_rectangle([140, 990, SW - 140, 1060], 35, fill=(52, 73, 94)); d.text((SW / 2, 1025), "Chipta", font=F(30), fill=(232, 232, 227), anchor="mm")
    return im


def set_screen(S, t):
    S["k"] = S.get("k", 0) + 1; p = S["scrpath"].replace(".png", f"_{S['k'] % 2}.png"); screen_img(t).save(p)
    S["scr"].filepath = p; S["scr"].reload()


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True; sc.cycles.denoising_prefilter = "FAST"; sc.cycles.denoising_quality = "HIGH" if spp > 2 else "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 1.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.3
    # blue-hour sky: never black; soft warm glow at the horizon
    nt = sc.world.node_tree; bg = nt.nodes["Background"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); L(sp.outputs["Z"], cr.inputs[0])
    el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = (*hexcol("#8A8E96"), 1); el[1].position = 0.4; el[1].color = (*hexcol("#3E5672"), 1)
    e2 = el.new(0.07); e2.color = (*hexcol("#A08A7C"), 1)
    L(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.4

    M = dict(
        tile=tiles_mat("tile", "#BFC2BE", "#8E9290", 1.6), edge=mat("edge", "#D9D9D2", 0.0, 0.6, bump=0.2, bscale=120), warn=mat("warn", "#D8A34A", 0.0, 0.55, bump=0.3, bscale=60),
        conc=mat("conc", "#A6A9A5", 0.0, 0.7, bump=0.25, bscale=18), steel=mat("steel", "#A3A9AD", 0.8, 0.45), darksteel=mat("dsteel", "#5B636A", 0.6, 0.5),
        snow=mat("snow", "#E8EBEC", 0.0, 0.62, bump=0.35, bscale=7, bdist=0.03), rail=mat("rail", "#8C8F91", 0.9, 0.42),
        asphalt=mat("asphalt", "#6F767C", 0.0, 0.55, bump=0.25, bscale=6, bdist=0.01), slush=mat("slush", "#8E959A", 0.0, 0.5, bump=0.4, bscale=3, bdist=0.02),
        cobble=tiles_mat("cobble", "#8E9290", "#6C7073", 6.0, 0.65), wood=mat("wood", "#B08A62", 0.0, 0.55, bump=0.15, bscale=80), dark=mat("dark", "#34495E", 0.1, 0.5),
        canopy=mat("canopy", "#C9CBC7", 0.2, 0.55), glass=glass_mat("glass"), led=emit_mat("led", (1.0, 0.92, 0.80), 4.0),
        ground=mat("ground", "#D5D9DC", 0.0, 0.66, bump=0.3, bscale=1.5, bdist=0.05), phone=mat("phone", "#262C32", 0.3, 0.35), bezel=mat("bezel", "#1E2328", 0.0, 0.25),
        stand=mat("stand", "#A3A9AD", 0.7, 0.45), orange=emit_mat("morange", hexcol("#D9822B"), 2.2), white_e=emit_mat("whitee", (0.95, 0.96, 1.0), 5.0),
        line=mat("yline", "#D8A34A", 0.0, 0.5))
    # ---- ground: street (asphalt + slush in the wheel paths), track bed (cobbles between the rails), sidewalks, snow banks
    X0, X1 = -260.0, 420.0
    boxes("street", [(X0, X1, -9.5, 9.5, -0.02, 0.0)], M["asphalt"])
    boxes("slushlanes", [(X0, X1, y - 0.32, y + 0.32, 0.0, 0.004) for y in (-7.0, -5.3, 5.3, 7.0)], M["slush"])
    for nm, yc in (("A", YA), ("B", YB)):
        boxes(f"bed{nm}", [(X0, X1, yc - 0.9, yc + 0.9, 0.0, 0.006)], M["cobble"])
        boxes(f"rail{nm}", [(X0, X1, yc + sg * 0.7175 - 0.036, yc + sg * 0.7175 + 0.036, 0.0, 0.012) for sg in (-1, 1)], M["rail"])
        boxes(f"groove{nm}", [(X0, X1, yc + sg * 0.7175 - 0.012 + sg * 0.02, yc + sg * 0.7175 + 0.012 + sg * 0.02, 0.012, 0.0125) for sg in (-1, 1)], M["dark"])
    boxes("walks", [(X0, X1, 9.5, 13.0, 0.0, 0.15), (X0, X1, -13.0, -9.5, 0.0, 0.15)], M["tile"])
    rb = np.random.default_rng(4); banks = []
    for x in np.arange(X0, X1, 3.0):
        for y in (9.3, -9.3): banks.append((x, x + float(rb.uniform(2.0, 3.2)), y - 0.35, y + 0.35, 0.0, float(rb.uniform(0.25, 0.5))))
    bk = boxes("banks", banks, M["snow"], bevel=0.12)
    boxes("ground", [(-1500, 2500, -1500, 1500, -0.06, -0.04)], M["ground"])
    # ---- island tram stop: platform, edges, warning lines, glass shelter, bench, LED, timetable frame
    y0, y1, pzt = PLAT
    boxes("plat", [(-16.0, 16.0, y0, y1, 0.0, pzt)], M["conc"], bevel=0.02)
    boxes("ptile", [(-15.8, 15.8, y0 + 0.4, y1 - 0.4, pzt, pzt + 0.004)], M["tile"])
    boxes("pwarn", [(-15.8, 15.8, y1 - 0.4, y1 - 0.3, pzt, pzt + 0.008), (-15.8, 15.8, y0 + 0.3, y0 + 0.4, pzt, pzt + 0.008)], M["warn"])
    boxes("pedge", [(-16.0, 16.0, y1 - 0.3, y1, pzt, pzt + 0.006), (-16.0, 16.0, y0, y0 + 0.3, pzt, pzt + 0.006)], M["edge"])
    boxes("ramps", [(-19.0, -16.0, y0, y1, 0.0, 0.0 + pzt * 0.5), (16.0, 19.0, y0, y1, 0.0, pzt * 0.5)], M["conc"])
    sx0, sx1 = SHELTER; wy = -4.88
    boxes("sh_posts", [(x - 0.05, x + 0.05, wy - 0.05, wy + 0.05, pzt, pzt + 2.55) for x in (sx0, 0.0, sx1)] + [(x - 0.05, x + 0.05, -3.55, -3.45, pzt, pzt + 2.55) for x in (sx0, sx1)], M["darksteel"])
    boxes("sh_glass", [(sx0 + 0.06, sx1 - 0.06, wy - 0.012, wy + 0.012, pzt + 0.12, pzt + 2.45), (sx0 - 0.012, sx0 + 0.012, -4.8, -3.6, pzt + 0.12, pzt + 2.45)], M["glass"])
    boxes("sh_roof", [(sx0 - 0.25, sx1 + 0.25, -5.05, -3.3, pzt + 2.55, pzt + 2.68)], M["canopy"], bevel=0.02)
    boxes("sh_snow", [(sx0 - 0.15, sx1 + 0.15, -4.95, -3.4, pzt + 2.68, pzt + 2.80)], M["snow"], bevel=0.05)
    led = boxes("sh_led", [(sx0 + 0.2, sx1 - 0.2, -4.25, -4.15, pzt + 2.53, pzt + 2.55)], M["led"]); led.visible_diffuse = False; led.visible_shadow = False
    bench = [(sx0 + 0.5, sx1 - 0.5, -4.78 + k * 0.105, -4.70 + k * 0.105, pzt + 0.43, pzt + 0.46) for k in range(4)]
    boxes("bench", bench, M["wood"], bevel=0.008)
    boxes("benchlegs", [(x - 0.03, x + 0.03, -4.75, -4.40, pzt, pzt + 0.43) for x in (sx0 + 0.8, 0.0, sx1 - 0.8)], M["darksteel"])
    # timetable frame on the left side wall (blank generic printed sheet + generic route number)
    boxes("tt_frame", [(sx0 + 0.02, sx0 + 0.05, -4.7, -4.0, pzt + 1.1, pzt + 2.0)], M["darksteel"])
    boxes("tt_sheet", [(sx0 + 0.05, sx0 + 0.055, -4.66, -4.04, pzt + 1.14, pzt + 1.96)], mat("paper", "#E8E8E3", 0.0, 0.6))
    # stop sign pole with a generic tram pictogram plate
    boxes("stoppole", [(sx1 + 1.5, sx1 + 1.58, -3.2, -3.12, pzt, pzt + 3.0)], M["steel"])
    boxes("stopplate", [(sx1 + 1.32, sx1 + 1.76, -3.18, -3.14, pzt + 2.4, pzt + 2.95)], mat("plate", "#E8E8E3", 0.0, 0.5))
    boxes("stopband", [(sx1 + 1.32, sx1 + 1.76, -3.19, -3.13, pzt + 2.42, pzt + 2.52)], mat("plateb", "#328F83", 0.0, 0.5))
    # ---- phone on a small stand on the bench, screen facing +x (towards the shelter opening / camera)
    px, py, pz = PHONE
    root = link(bpy.data.objects.new("phoneroot", None)); root.location = (px, py, pz); root.rotation_euler = (0, math.radians(-14), 0)
    ph = boxes("phone", [(-0.0045, 0.0045, -0.0375, 0.0375, 0.0, 0.155)], M["phone"], bevel=0.004); ph.parent = root
    bz = boxes("bezel", [(0.0045, 0.0050, -0.0360, 0.0360, 0.0015, 0.1535)], M["bezel"]); bz.parent = root
    scrpath = f"/tmp/tt2_scr_{os.getpid()}.png"; screen_img(0.0).save(scrpath); img = bpy.data.images.load(scrpath)
    sm = bpy.data.materials.new("screen"); sm.use_nodes = True; snt = sm.node_tree; snt.nodes.clear()
    so = snt.nodes.new("ShaderNodeOutputMaterial"); sb = snt.nodes.new("ShaderNodeBsdfPrincipled"); tx = snt.nodes.new("ShaderNodeTexImage"); tx.image = img
    snt.links.new(tx.outputs["Color"], sb.inputs["Emission Color"]); sb.inputs["Emission Strength"].default_value = 1.6
    sb.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1); sb.inputs["Roughness"].default_value = 0.12; snt.links.new(sb.outputs[0], so.inputs[0])
    me = bpy.data.meshes.new("scrm"); V_ = [(0.0052, -0.0340, 0.0035), (0.0052, 0.0340, 0.0035), (0.0052, 0.0340, 0.1515), (0.0052, -0.0340, 0.1515)]
    me.from_pydata(V_, [], [(0, 1, 2, 3)]); me.update(); uv = me.uv_layers.new(); 
    for i, (u_, v_) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = (u_, v_)
    scr = link(bpy.data.objects.new("screen", me)); scr.data.materials.append(sm); scr.parent = root
    st = boxes("standback", [(-0.05, -0.006, -0.03, 0.03, 0.0, 0.006), (-0.012, -0.004, -0.03, 0.03, 0.0, 0.06)], M["stand"], bevel=0.002); st.parent = root
    # ---- overhead wire + poles + span wires
    for yc in (YA, YB): bar(f"wire{yc}", (X0, yc, 6.2), (X1, yc, 6.2), 0.008, M["darksteel"], 6)
    poles = []
    for x in np.arange(X0 + 10, X1, 30.0):
        for sy in (-8.9, 8.9): poles.append((x - 0.11, x + 0.11, sy - 0.11, sy + 0.11, 0.0, 7.4))
        bar(f"span{x}", (x, -8.9, 6.6), (x, 8.9, 6.6), 0.007, M["darksteel"], 6)
    boxes("poles", poles, M["darksteel"])
    lh = boxes("lampheads", [(x - 0.5, x + 0.5, sy - 0.18 * (1 if sy > 0 else -1) - 0.2, sy + 0.2, 6.9, 7.05) for x in np.arange(X0 + 10, X1, 30.0) for sy in (-8.9, 8.9)],
               emit_mat("lamp", (1.0, 0.78, 0.50), 30.0))
    lh.visible_shadow = False
    # ---- facades both sides: blocks with lit windows, snowy roofs
    r = np.random.default_rng(9); blocks = []
    for side in (-1, 1):
        x = X0
        while x < X1:
            w = float(r.uniform(16, 30)); h = float(r.choice([15.5, 18.6, 21.7, 24.8])); blocks.append((x + w / 2, side * (13.0 + 8.0), w - 0.3, 16.0, h)); x += w
    for k in range(40):
        x = float(r.uniform(X0, X1 + 300)); y = float(r.choice([-1, 1]) * r.uniform(45, 200)); blocks.append((x, y, float(r.uniform(16, 30)), 16.0, float(r.choice([18.6, 24.8, 31.0]))))
    blocks.append((X1 + 60, 0.0, 40.0, 30.0, 27.9))   # street end
    walls = ["#D8CFBF", "#C9CBC7", "#B9A893", "#D2C3AE", "#A9AFB3", "#C7B7A0"]
    shared = [windows_mat(f"ws{i}", walls[i], 50 + i) for i in range(6)]
    for k, (x, y, w, d_, h) in enumerate(blocks):
        o = boxes(f"blk{k}", [(x - w / 2, x + w / 2, y - d_ / 2, y + d_ / 2, 0.0, h)], shared[k % 6])
    boxes("roofs", [(x - w / 2, x + w / 2, y - d_ / 2, y + d_ / 2, h, h + 0.18) for x, y, w, d_, h in blocks], M["snow"])
    boxes("plinths", [(x - w / 2, x + w / 2, y - d_ / 2 - 0.06, y + d_ / 2 + 0.06, 0.0, 1.0) for x, y, w, d_, h in blocks if abs(y) < 30], M["conc"])
    # ---- metro entrance pavilion (generic): glass box, steel frame, roof, stairs going down, a lit orange 'M' cube on a pillar
    mx, my = METRO
    boxes("m_floor", [(mx - 3.5, mx + 3.5, my - 2.0, my + 1.5, 0.15, 0.17)], M["tile"])
    boxes("m_frame", [(mx + dx - 0.06, mx + dx + 0.06, my + dy - 0.06, my + dy + 0.06, 0.17, 3.2) for dx in (-3.5, -1.2, 1.2, 3.5) for dy in (-2.0, 1.5)], M["darksteel"])
    boxes("m_roof", [(mx - 3.8, mx + 3.8, my - 2.3, my + 1.8, 3.2, 3.45)], M["canopy"], bevel=0.02)
    boxes("m_roofsnow", [(mx - 3.7, mx + 3.7, my - 2.2, my + 1.7, 3.45, 3.56)], M["snow"], bevel=0.04)
    boxes("m_glass", [(mx - 3.5, mx + 3.5, my + 1.49, my + 1.51, 0.17, 3.2), (mx - 3.51, mx - 3.49, my - 2.0, my + 1.5, 0.17, 3.2), (mx + 3.49, mx + 3.51, my - 2.0, my + 1.5, 0.17, 3.2)], M["glass"])
    steps = [(mx - 1.6, mx + 1.6, my - 1.2 + k * 0.3, my - 0.9 + k * 0.3, 0.17 - 0.18 * (k + 1), 0.17 - 0.18 * k) for k in range(8)]
    boxes("m_steps", steps, M["conc"])
    boxes("m_line", [(mx - 3.4, mx + 3.4, my - 1.55, my - 1.45, 0.17, 0.176)], M["line"])   # payment-area line on the floor
    boxes("m_val", [(mx + dx - 0.12, mx + dx + 0.12, my - 1.85, my - 1.65, 0.17, 1.25) for dx in (-2.6, 2.6)], mat("valid", "#E8E8E3", 0.2, 0.4))
    boxes("m_valscr", [(mx + dx - 0.09, mx + dx + 0.09, my - 1.86, my - 1.85, 0.95, 1.15) for dx in (-2.6, 2.6)], M["white_e"])
    boxes("m_pillar", [(mx - 4.8, mx - 4.6, my - 2.4, my - 2.2, 0.15, 3.6)], M["darksteel"])
    boxes("m_sign", [(mx - 5.15, mx - 4.25, my - 2.75, my - 1.85, 3.6, 4.5)], M["orange"])
    for sgn in (-1, 1):
        text_obj(f"m_M{sgn}", "M", 0.7, mat("mw", "#F4F4F0", 0.0, 0.5), (mx - 4.7, my - 2.3 + sgn * 0.452, 3.79), (math.pi / 2, 0, 0 if sgn < 0 else math.pi), align="CENTER")
    bpy.data.objects["m_M-1"].location = (mx - 4.7, my - 2.752, 3.79)
    bpy.data.objects["m_M1"].location = (mx - 4.7, my - 1.848, 3.79)
    ml = bpy.data.lights.new("m_in", "AREA"); ml.size = 5.0; ml.size_y = 2.5; ml.energy = 900; ml.color = (1.0, 0.9, 0.78)
    mo = link(bpy.data.objects.new("m_in", ml)); mo.location = (mx, my - 0.3, 3.1); mo.rotation_euler = (0, 0, 0)
    # ---- lights: shelter LED area light, street-lamp pools (area lights over the street near the action), cool sky fill
    def alight(nm, loc, sx, sy, e, col):
        Ld = bpy.data.lights.new(nm, "AREA"); Ld.shape = "RECTANGLE"; Ld.size = sx; Ld.size_y = sy; Ld.energy = e; Ld.color = col
        o = link(bpy.data.objects.new(nm, Ld)); o.location = loc; return o
    alight("sh", (0.0, -4.2, pzt + 2.5), 5.2, 0.5, 260, (1.0, 0.9, 0.76))
    for x in np.arange(X0 + 10, X1, 30.0):
        if -100 < x < 200:
            for sy in (-8.6, 8.6): alight(f"pool{x}{sy}", (x, sy, 6.85), 1.0, 0.4, 1500, (1.0, 0.78, 0.52))
    sunL = bpy.data.lights.new("sky", "SUN"); sunL.energy = 0.9; sunL.color = (0.72, 0.80, 1.0); sunL.angle = 0.5
    so_ = link(bpy.data.objects.new("sky", sunL)); so_.rotation_euler = (math.radians(50), 0, math.radians(-40))
    # ---- vehicles
    tram, tdoors = build_train("tram", YA, +1, TRAM_N, TRAM_CAR, dict(body="#E8E8E3", band="#328F83", door="#2F8478"), "7  KESKUSTA", dl=(4.6,))
    tram.scale = (1, 0.78, 1); tram.location.z = -0.62
    # pantograph on car 2, reaching the wire (local z: roof 3.85 -> wire 6.2 + 0.62)
    pm = M["darksteel"]; cx_ = -1.5 * TRAM_CAR
    for a_, b_ in (((cx_ - 1.0, 0, 3.9), (cx_ + 0.2, 0, 5.4)), ((cx_ + 0.2, 0, 5.4), (cx_ - 0.6, 0, 6.8)), ((cx_ - 1.0, -0.5, 6.8), (cx_ - 0.2, -0.5, 6.8))):
        bar("pan", a_, b_, 0.03, pm).parent = tram
    bar("panhead", (cx_ - 0.6, -0.8, 6.8), (cx_ - 0.6, 0.8, 6.8), 0.035, pm).parent = tram
    tramb, _ = build_train("tramb", YB, -1, TRAM_N, TRAM_CAR, dict(body="#E8E8E3", band="#328F83", door="#2F8478"), "4  MUNKKI", dl=(4.6,))
    tramb.scale = (1, 0.78, 1); tramb.location.z = -0.62
    bus, _ = build_train("bus", 6.0, -1, 1, 12.6, dict(body="#E8E8E3", band="#34495E", door="#C9CBC7"), "55  RAUTATIENTORI", dl=(3.2, 8.2))
    bus.scale = (1, 0.80, 0.92); bus.location.z = -0.70
    tyre = mat("tyre", "#262C32", 0.0, 0.8)
    for wx in (1.6 + 1.4, 12.6 - 3.0):
        for wy in (-1.25, 1.25):
            w = cyl(f"wh{wx}{wy}", 0.5, -0.16, 0.16, 0, 0, tyre, 24); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (wx, wy / 0.8, 0.5 / 0.92 + 0.70 / 0.92 * 0.0 + 0.55); w.parent = bus
    for m_ in bpy.data.materials:
        try: m_.cycles.emission_sampling = "NONE" if m_.name.startswith(("ws", "lamp", "snowflake", "screen", "whitee")) else m_.cycles.emission_sampling
        except Exception: pass
    cam_ = rk.camera(sc, (0, -10, 2), (0, 0, 1), 26)
    cam_.data.sensor_fit = "VERTICAL"; cam_.data.sensor_height = 36.0; cam_.data.clip_start = 0.01; cam_.data.clip_end = 3000
    snm = mat("snowflake", "#F2F4F5", 0.0, 0.6, emit="#DCE4EA", estr=0.35)
    return dict(sc=sc, cam=cam_, snm=snm, sn=None, tram=tram, tdoors=tdoors, tramb=tramb, bus=bus, scr=img, scrpath=scrpath)


def update(S, t):
    s = shot(t)
    S["tram"].location.x = tram_front(t) if t < TL[9] else tram2_front_all(t)
    op = door_open(t) if t < TL[9] else 0.0
    for lf, bx, sg in S["tdoors"]: lf.location.x = sg * 0.62 * op
    S["tramb"].location.x = tramb_front(t)
    S["bus"].location.x = bus_front(t)
    set_screen(S, t)
    loc, tgt, lens = cam(t); c = S["cam"]; c.location = loc; rk.look_at(c, tgt); c.data.lens = lens
    c.data.dof.use_dof = s in (0, 1, 6)
    if c.data.dof.use_dof:
        px, py, pz = PHONE; c.data.dof.focus_distance = math.dist(loc, (px + 0.005, py, pz + 0.078)); c.data.dof.aperture_fstop = {0: 2.8, 1: 4.0, 6: 2.4}[s]
    set_snow(S, t, loc)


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
