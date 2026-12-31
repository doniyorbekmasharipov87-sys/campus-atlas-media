"""OHJAAMO: YOSHLAR UCHUN BEPUL MASLAHAT — TikTok TT-004 (Uzbek). Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920, 60 fps
(every frame rendered). A long birch table in a bright guidance lounge (winter daylight window): paper forms swirl down onto
a pile, three plinths A/B/C (calendar = appointment, coins = money, empty), a model doorway 'OHJAAMO' rises and swings open,
an age ruler 15-29, a '0 EUR' coin, desk name plates of the specialists, passport + residence card, speech bubbles FI/SV/EN,
a map tile with the metro line and the Itis block at Itakeskus (pin, 2nd floor lit), city signs, a desk clock 12->16 with
day tiles, two pawns stepping onto the first step. Generic props only: no logos, no real people. Motion: motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, mathutils, bmesh
import realkit as rk
from PIL import Image, ImageDraw, ImageFont
from motion import *

FB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FR = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
if not os.path.exists(FR): FR = FB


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


def wood_mat(n, h1, h2, scale=(1.0, 14.0, 1.0), r=0.52, rot=0.0):
    """oak: stretched noise grain + fine bump, object coordinates"""
    m = mat(n, h1, 0.0, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = scale; mp.inputs["Rotation"].default_value = (0, 0, rot)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0; nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 0.6
    L(mp.outputs["Vector"], nz.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.inputs["Scale"].default_value = 3.0; wv.inputs["Distortion"].default_value = 1.2; wv.inputs["Detail"].default_value = 3
    L(mp.outputs["Vector"], wv.inputs["Vector"])
    mx0 = nt.nodes.new("ShaderNodeMath"); mx0.operation = "MULTIPLY_ADD"; L(wv.outputs["Fac"], mx0.inputs[0]); mx0.inputs[1].default_value = 0.18; L(nz.outputs["Fac"], mx0.inputs[2])
    cr = nt.nodes.new("ShaderNodeValToRGB"); L(mx0.outputs[0], cr.inputs[0]); el = cr.color_ramp.elements
    el[0].position = 0.30; el[0].color = (*hexcol(h2), 1); el[1].position = 0.75; el[1].color = (*hexcol(h1), 1)
    L(cr.outputs[0], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; bp.inputs["Distance"].default_value = 0.0008
    L(mx0.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def windows_mat(n, wall, seed):
    """facade: wall colour + a grid of windows, ~55 % lit warm, the rest dark glass (object coords, metres)"""
    m = mat(n, wall, 0.0, 0.7); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx_.inputs[0])
    xy = nt.nodes.new("ShaderNodeMath"); xy.operation = "ADD"; L(sx_.outputs["X"], xy.inputs[0]); L(sx_.outputs["Y"], xy.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(xy.outputs[0], cb.inputs["X"]); L(sx_.outputs["Z"], cb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick"); L(cb.outputs[0], br.inputs["Vector"]); br.offset = 0.0; br.offset_frequency = 1; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 3.2; br.inputs["Row Height"].default_value = 3.1; br.inputs["Mortar Size"].default_value = 1.3
    br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    sn = nt.nodes.new("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (3.2, 3.1, 1.0); L(cb.outputs[0], sn.inputs[0])
    ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; ad.inputs[1].default_value = (seed * 7.1, seed * 3.3, seed * 1.7); L(sn.outputs[0], ad.inputs[0])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"; L(ad.outputs[0], wn.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.45; L(wn.outputs["Value"], gt.inputs[0])
    win = nt.nodes.new("ShaderNodeMath"); win.operation = "SUBTRACT"; win.inputs[0].default_value = 1.0; L(br.outputs["Fac"], win.inputs[1])
    lit = nt.nodes.new("ShaderNodeMath"); lit.operation = "MULTIPLY"; L(win.outputs[0], lit.inputs[0]); L(gt.outputs[0], lit.inputs[1])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; L(wn.outputs["Color"], tint.inputs[0])
    tint.inputs[6].default_value = (1.0, 0.62, 0.30, 1); tint.inputs[7].default_value = (1.0, 0.82, 0.55, 1)
    L(tint.outputs[2], b.inputs["Emission Color"]); sm = nt.nodes.new("ShaderNodeMath"); sm.operation = "MULTIPLY"; sm.inputs[1].default_value = 2.2
    L(lit.outputs[0], sm.inputs[0]); L(sm.outputs[0], b.inputs["Emission Strength"])
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; L(win.outputs[0], col.inputs[0]); col.inputs[6].default_value = (*hexcol(wall), 1); col.inputs[7].default_value = (*hexcol("#20262C"), 1)
    L(col.outputs[2], b.inputs["Base Color"])
    return m


def mesh_obj(name, verts, faces, m, smooth=False, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    if uvs is not None:
        uv = me.uv_layers.new()
        for i, (u_, v_) in enumerate(uvs): uv.data[i].uv = (u_, v_)
    o = link(bpy.data.objects.new(name, me))
    if m is not None: o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o


def box_vf(x0, x1, y0, y1, z0, z1):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def boxes(name, lst, m, bevel=0.0, seg=2):
    V_, F_ = [], []
    for b in lst:
        v, f = box_vf(*b); o = len(V_); V_ += v; F_ += [tuple(o + q for q in ff) for ff in f]
    ob = mesh_obj(name, V_, F_, m)
    if bevel:
        md = ob.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = seg; md.limit_method = "ANGLE"
        for p in ob.data.polygons: p.use_smooth = True
        try: ob.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception: pass
    return ob


def cyl(name, r, z0, z1, x, y, m, n=32, r1=None):
    r1 = r if r1 is None else r1
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); V_ = [(x + r * math.cos(t), y + r * math.sin(t), z0) for t in a] + [(x + r1 * math.cos(t), y + r1 * math.sin(t), z1) for t in a]
    F_ = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n))[::-1], tuple(n + j for j in range(n))]
    return mesh_obj(name, V_, F_, m, True)


def text_obj(name, s, size, m, loc, rot, align="CENTER", extrude=0.0, font=FB):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = extrude
    try: cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m); o.location = loc; o.rotation_euler = rot; return o


def bar(name, p0, p1, r, m, n=12):
    p0, p1 = mathutils.Vector(p0), mathutils.Vector(p1); d = p1 - p0; L_ = d.length
    o = cyl(name, r, 0, L_, 0, 0, m, n); q = d.to_track_quat("Z", "Y"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.location = p0
    return o


def img_mat(n, path, rough=0.6, emis=0.0):
    img = bpy.data.images.load(path); m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Cubic"; nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emis: nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emis
    return m, img


def quad(name, w, l, m, z=0.0):
    V_ = [(-w / 2, -l / 2, z), (w / 2, -l / 2, z), (w / 2, l / 2, z), (-w / 2, l / 2, z)]
    return mesh_obj(name, V_, [(0, 1, 2, 3)], m, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


# ---------------- textures (PIL)
_fc = {}


def F(sz, f=FB):
    k = (sz, f)
    if k not in _fc: _fc[k] = ImageFont.truetype(f, sz)
    return _fc[k]




INK = (38, 44, 50); GREY = (120, 126, 130); PAPER = (234, 232, 224)
TEALc, GOLDc, REDc, NAVYc = (50, 143, 131), (216, 163, 74), (185, 75, 66), (52, 73, 94)
TD = "/tmp/tt4_tex"; os.makedirs(TD, exist_ok=True)
FORMS = [("CV", TEALc), ("ARIZA", NAVYc), ("HUJJATLAR", REDc), ("ISH", GOLDc), ("O'QISH", TEALc), ("LOMAKE", NAVYc), ("KVARTIRA", GOLDc)]


def speckle(im, seed, a=5):
    rng = np.random.default_rng(seed); x = np.asarray(im).astype(np.int16); x += rng.integers(-a, a + 1, size=(im.size[1], im.size[0], 1))
    return Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))


def form_img(i):
    p = f"{TD}/form{i:02d}.png"
    if os.path.exists(p): return p
    W, H = 420, 590; title, col = FORMS[i % len(FORMS)]
    im = speckle(Image.new("RGB", (W, H), PAPER), 50 + i); d = ImageDraw.Draw(im); rng = np.random.default_rng(i)
    d.rectangle([0, 0, W, 70], fill=col); d.text((24, 16), title, font=F(38), fill=(246, 246, 240))
    d.text((W - 24, 26), "namuna", font=F(20, FR), fill=(236, 236, 230), anchor="ra")
    y = 100
    for k in range(7):
        d.text((24, y), ["Ism", "Sana", "Manzil", "Telefon", "Tajriba", "Til", "Imzo"][k] + ":", font=F(22), fill=GREY)
        d.line([(140, y + 24), (W - 24, y + 24)], fill=(190, 190, 184), width=2)
        if rng.random() < 0.4: d.rounded_rectangle([150, y + 6, 150 + int(rng.uniform(60, 200)), y + 18], 5, fill=(150, 156, 160))
        y += 52
    for k in range(3): d.rounded_rectangle([24, 480 + k * 28, 24 + int(rng.uniform(200, 370)), 490 + k * 28], 5, fill=(208, 208, 200))
    im.save(p); return p


def plate_img(k):
    """desk name plate face: pictogram + word"""
    p = f"{TD}/plate{k}.png"
    if os.path.exists(p): return p
    W, H = 512, 256; im = speckle(Image.new("RGB", (W, H), (240, 238, 230)), 70 + k, 3); d = ImageDraw.Draw(im)
    col = [NAVYc, TEALc, REDc, GOLDc][k]; word = ["ISH", "O'QISH", "IJTIMOIY", "QARZ"][k]
    d.rectangle([0, 0, W, 18], fill=col); cx, cy = 104, 140
    if k == 0:   # briefcase
        d.rounded_rectangle([cx - 62, cy - 34, cx + 62, cy + 52], 12, fill=col); d.rounded_rectangle([cx - 24, cy - 56, cx + 24, cy - 30], 8, outline=col, width=9)
        d.rectangle([cx - 62, cy + 2, cx + 62, cy + 8], fill=(240, 238, 230))
    elif k == 1:  # open book
        d.polygon([(cx - 70, cy - 40), (cx - 4, cy - 28), (cx - 4, cy + 50), (cx - 70, cy + 38)], fill=col); d.polygon([(cx + 70, cy - 40), (cx + 4, cy - 28), (cx + 4, cy + 50), (cx + 70, cy + 38)], fill=col)
        for j in range(3): d.line([(cx - 58, cy - 18 + 18 * j), (cx - 16, cy - 9 + 18 * j)], fill=(240, 238, 230), width=4); d.line([(cx + 58, cy - 18 + 18 * j), (cx + 16, cy - 9 + 18 * j)], fill=(240, 238, 230), width=4)
    elif k == 2:  # heart in two hands
        s = 38; d.polygon([(cx + s * math.sin(u) ** 3, cy - 12 - s * (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) / 16) for u in np.linspace(0, 2 * math.pi, 80)], fill=col)
        d.arc([cx - 72, cy - 30, cx + 72, cy + 66], 20, 160, fill=col, width=12)
    else:         # coins
        for j, (dx, dy) in enumerate(((-28, 26), (24, 18), (-2, -14))):
            d.ellipse([cx + dx - 34, cy + dy - 34, cx + dx + 34, cy + dy + 34], fill=col, outline=(240, 238, 230), width=5); d.text((cx + dx, cy + dy), "€", font=F(38), fill=(240, 238, 230), anchor="mm")
    sz = 74
    while d.textlength(word, font=F(sz)) > 300: sz -= 4
    d.text((196, cy), word, font=F(sz), fill=INK, anchor="lm")
    im.save(p); return p


def ruler_img():
    p = f"{TD}/ruler.png"
    if os.path.exists(p): return p
    W, H = 2048, 192; im = speckle(Image.new("RGB", (W, H), (226, 206, 168)), 90, 4); d = ImageDraw.Draw(im)
    for a in range(0, 36):
        x = 40 + (W - 80) * a / 35; L_ = 70 if a % 5 == 0 else 36
        d.line([(x, 0), (x, L_)], fill=(60, 52, 44), width=5 if a % 5 == 0 else 3)
        if a % 5 == 0: d.text((x, 118), str(a), font=F(60), fill=(60, 52, 44), anchor="mm")
    d.text((W - 40, 170), "yosh", font=F(30, FR), fill=(90, 80, 66), anchor="rm")
    im.save(p); return p


def coin_img():
    p = f"{TD}/coin.png"
    if os.path.exists(p): return p
    W = 512; im = Image.new("RGB", (W, W), (216, 163, 74)); d = ImageDraw.Draw(im)
    d.ellipse([18, 18, W - 18, W - 18], outline=(170, 122, 50), width=14); d.ellipse([60, 60, W - 60, W - 60], outline=(190, 140, 60), width=5)
    d.text((W / 2, W / 2 - 10), "0 €", font=F(170), fill=(120, 84, 32), anchor="mm"); d.text((W / 2, W / 2 + 120), "BEPUL", font=F(52), fill=(120, 84, 32), anchor="mm")
    im = speckle(im, 91, 4).rotate(180); im.save(p); return p


def passport_img():
    p = f"{TD}/pass.png"
    if os.path.exists(p): return p
    W, H = 360, 500; im = speckle(Image.new("RGB", (W, H), (40, 56, 78)), 92, 4); d = ImageDraw.Draw(im)
    d.ellipse([W / 2 - 70, 150, W / 2 + 70, 290], outline=(206, 168, 92), width=6); d.ellipse([W / 2 - 40, 180, W / 2 + 40, 260], outline=(206, 168, 92), width=4)
    d.text((W / 2, 80), "PASSPORT", font=F(40), fill=(206, 168, 92), anchor="mm"); d.text((W / 2, 410), "namuna", font=F(26, FR), fill=(170, 150, 110), anchor="mm")
    im.save(p); return p


def card_img():
    p = f"{TD}/rcard.png"
    if os.path.exists(p): return p
    W, H = 512, 324; im = speckle(Image.new("RGB", (W, H), (236, 238, 234)), 93, 3); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 64], fill=TEALc); d.text((24, 14), "YASHASH RUXSATI", font=F(36), fill=(246, 246, 240))
    d.rounded_rectangle([28, 92, 168, 270], 10, fill=(190, 196, 198)); d.ellipse([68, 120, 128, 180], fill=(150, 156, 160)); d.pieslice([48, 180, 148, 290], 180, 360, fill=(150, 156, 160))
    for j in range(5): d.rounded_rectangle([196, 100 + j * 34, 196 + [260, 200, 230, 150, 190][j], 116 + j * 34], 6, fill=(170, 176, 178))
    d.text((W - 24, H - 30), "namuna", font=F(24, FR), fill=GREY, anchor="rm")
    im.save(p); return p


def clock_img():
    p = f"{TD}/clock.png"
    if os.path.exists(p): return p
    W = 1024; im = Image.new("RGB", (W, W), (240, 238, 232)); d = ImageDraw.Draw(im); c = W / 2
    for m in range(60):
        a = math.radians(m * 6); r0 = 0.44 * W if m % 5 else 0.40 * W
        d.line([(c + r0 * math.sin(a), c - r0 * math.cos(a)), (c + 0.47 * W * math.sin(a), c - 0.47 * W * math.cos(a))], fill=INK, width=12 if m % 5 == 0 else 5)
    for h in range(1, 13):
        a = math.radians(h * 30); r = 0.33 * W; d.text((c + r * math.sin(a), c - r * math.cos(a)), str(h), font=F(86), fill=INK, anchor="mm")
    im = speckle(im, 94, 2); im.save(p); return p


def map_img():
    """map base: snowy park/blocks texture with streets, Itakeskus label; 3D blocks and the metro line sit on top"""
    p = f"{TD}/map.png"
    if os.path.exists(p): return p
    W, H = 1360, 1040; im = speckle(Image.new("RGB", (W, H), (226, 228, 224)), 95, 3); d = ImageDraw.Draw(im); rng = np.random.default_rng(5)
    for k in range(9):
        x_, y_ = rng.uniform(0, W), rng.uniform(0, H); d.ellipse([x_, y_, x_ + rng.uniform(80, 260), y_ + rng.uniform(60, 200)], fill=(200, 212, 200))
    for x in (160, 430, 720, 1010, 1250): d.line([(x + rng.uniform(-30, 30), 0), (x + rng.uniform(-30, 30), H)], fill=(196, 198, 196), width=26)
    for y in (140, 520, 900): d.line([(0, y + rng.uniform(-30, 30)), (W, y + rng.uniform(-30, 30))], fill=(196, 198, 196), width=26)
    d.text((40, H - 70), "kartaning illyustratsiyasi", font=F(34, FR), fill=(140, 146, 150))
    im.save(p); return p


def pawn(name, m, s=1.0):
    """turned-wood game pawn (lathe profile) — abstract, not a person"""
    prof = [(0.0, 0.0), (0.0095, 0.0), (0.010, 0.002), (0.0085, 0.004), (0.006, 0.010), (0.0042, 0.020), (0.0040, 0.026), (0.0065, 0.028), (0.0062, 0.030), (0.0035, 0.031)]
    for k in range(9): a = math.pi * (k / 8.0); prof.append((0.0068 * math.sin(a) + 0.0001, 0.0375 - 0.0068 * math.cos(a)))
    prof = [(r * s, z * s) for r, z in prof]; n = 40; V_, F_ = [], []
    for r, z in prof:
        for j in range(n): a = 2 * math.pi * j / n; V_.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for j in range(n): F_.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    return mesh_obj(name, V_, F_, m, True)


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True; sc.cycles.denoising_prefilter = "FAST"; sc.cycles.denoising_quality = "HIGH" if spp > 2 else "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 1.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.75
    for lk in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try: sc.view_settings.look = lk; break
        except Exception: pass
    nt = sc.world.node_tree; bg = nt.nodes["Background"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); L(sp.outputs["Z"], cr.inputs[0])
    el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = (*hexcol("#C9CBC7"), 1); el[1].position = 0.45; el[1].color = (*hexcol("#9FB3C6"), 1)
    e2 = el.new(0.08); e2.color = (*hexcol("#E8E8E3"), 1)
    L(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.2

    M = dict(birch=wood_mat("birch", "#D8C3A0", "#B9A07C", scale=(1.0, 12.0, 1.0), r=0.58), oak=wood_mat("oak", "#C9A57C", "#9C7A55"),
             oak2=wood_mat("oak2", "#B89268", "#8A6A48", scale=(2.0, 2.0, 10.0)), floor=mat("floor", "#8C6A48", 0.0, 0.6, bump=0.1, bscale=20),
             wall=mat("wall", "#E8E8E3", 0.0, 0.7, bump=0.08, bscale=60), frame=mat("frame", "#F0F0EC", 0.0, 0.45), paper=mat("paperedge", "#E4E2DA", 0.0, 0.7),
             navy=mat("navy", "#34495E", 0.05, 0.5), ink=mat("ink", "#262C32", 0.0, 0.6), steel=mat("steel", "#A3A9AD", 0.8, 0.45),
             snow=mat("snow", "#E8EBEC", 0.0, 0.62, bump=0.35, bscale=12, bdist=0.01), teal=mat("tealm", "#328F83", 0.0, 0.5), gold=mat("goldm", "#D8A34A", 0.3, 0.45),
             silver=mat("silverm", "#B8BCBF", 0.7, 0.42, bump=0.05, bscale=200), red=mat("redm", "#B94B42", 0.0, 0.5), plate=mat("plate", "#E8E8E3", 0.0, 0.5),
             fabric=mat("fabric", "#4A5866", 0.0, 0.85, bump=0.25, bscale=260), sand=mat("sand", "#D8CFBF", 0.0, 0.6), leaf=mat("leaf", "#4F7A5A", 0.0, 0.55),
             pot=mat("pot", "#C9CBC7", 0.0, 0.5), block=mat("block", "#C9CBC7", 0.0, 0.62), block2=mat("block2", "#D8CFBF", 0.0, 0.62),
             orange=mat("orange", "#D9822B", 0.0, 0.45), pawn1=wood_mat("pawnw", "#328F83", "#2A7A70", scale=(1, 1, 8), r=0.5), pawn2=wood_mat("pawnw2", "#D8A34A", "#B8893A", scale=(1, 1, 8), r=0.5),
             slat=wood_mat("slat", "#B08A62", "#8C6A48", scale=(1.0, 1.0, 12.0)))
    FZ = -0.75; WY = 0.62
    boxes("floor", [(-5, 5, -5, WY, FZ - 0.02, FZ)], M["floor"])
    wx0, wx1, wz0, wz1 = -0.95, 0.95, 0.12, 1.30
    boxes("wall", [(-5, wx0, WY, WY + 0.25, FZ, 2.2), (wx1, 5, WY, WY + 0.25, FZ, 2.2), (wx0, wx1, WY, WY + 0.25, FZ, wz0), (wx0, wx1, WY, WY + 0.25, wz1, 2.2)], M["wall"])
    fw = 0.05
    boxes("wframe", [(wx0, wx1, WY + 0.08, WY + 0.14, wz0, wz0 + fw), (wx0, wx1, WY + 0.08, WY + 0.14, wz1 - fw, wz1), (wx0, wx0 + fw, WY + 0.08, WY + 0.14, wz0, wz1),
                     (wx1 - fw, wx1, WY + 0.08, WY + 0.14, wz0, wz1), (-0.02, 0.02, WY + 0.08, WY + 0.14, wz0, wz1), (-0.50, -0.47, WY + 0.08, WY + 0.14, wz0, wz1), (0.47, 0.50, WY + 0.08, WY + 0.14, wz0, wz1)], M["frame"], bevel=0.004)
    boxes("sill", [(wx0 - 0.04, wx1 + 0.04, WY - 0.07, WY + 0.09, wz0 - 0.03, wz0)], M["frame"], bevel=0.005)
    boxes("snowsill", [(wx0 + 0.01, wx1 - 0.01, WY + 0.27, WY + 0.41, wz0 - 0.03, wz0 + 0.02)], M["snow"], bevel=0.02)
    # outside: snowy square and buildings (winter daylight)
    boxes("oground", [(-80, 80, WY + 0.5, 160, -10.0, -9.9)], M["snow"])
    walls = ["#D8CFBF", "#C9CBC7", "#B9A893", "#D2C3AE", "#A9AFB3"]
    shared = [windows_mat(f"ws{i}", walls[i], 40 + i) for i in range(5)]
    for m_ in shared:
        bb = m_.node_tree.nodes["Principled BSDF"]
        for lk_ in list(bb.inputs["Emission Strength"].links): m_.node_tree.links.remove(lk_)
        bb.inputs["Emission Strength"].default_value = 0.15
    r = np.random.default_rng(12); k = 0
    for row, (y, h) in enumerate(((45.0, 15.5), (75.0, 21.7), (120.0, 27.9))):
        x = -55.0 + row * 7
        while x < 55:
            w = float(r.uniform(14, 24)); hh = h + float(r.choice([0, 3.1, -3.1]))
            boxes(f"blk{k}", [(x, x + w - 0.6, y, y + 14, -10.0, -10.0 + hh)], shared[k % 5]); boxes(f"roof{k}", [(x, x + w - 0.6, y, y + 14, -10 + hh, -10 + hh + 0.3)], M["snow"])
            x += w; k += 1
    for j in range(16):   # snowy spruces on the square
        tx_, ty_ = float(r.uniform(-30, 30)), float(r.uniform(12, 38)); hgt = float(r.uniform(3.5, 7))
        cyl(f"spr{j}", hgt * 0.30, -10.0 + 0.6, -10.0 + 0.6 + hgt, tx_, ty_, M["leaf"], 16, r1=0.05); cyl(f"sprs{j}", hgt * 0.26, -10.0 + 0.9, -10.0 + hgt * 0.8, tx_, ty_ - 0.05, M["snow"], 16, r1=0.04)
    # side: wooden slat wall (right), sofa + plant (left, back)
    boxes("slats", [(1.55 + 0.0, 1.58, -3 + 0.12 * j, -3 + 0.12 * j + 0.07, FZ, 2.2) for j in range(31)], M["slat"])
    boxes("sofa", [(-1.9, -1.2, 0.85, 1.45, FZ, FZ + 0.42), (-1.9, -1.2, 1.35, 1.5, FZ, FZ + 0.85)], M["fabric"], bevel=0.04, seg=3)
    cyl("pot", 0.12, FZ, FZ + 0.36, 1.85, 0.48, M["pot"], 32, r1=0.14)
    for j in range(22):
        a = j * 2.4; rr = 0.05 + 0.012 * j; bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(1.85 + rr * math.cos(a) * 0.9, 0.48 + rr * math.sin(a) * 0.6, FZ + 0.42 + 0.032 * j), segments=16, ring_count=8)
        lf = bpy.context.active_object; lf.scale = (1.0, 0.45, 0.22); lf.rotation_euler = (0.3 * math.sin(a), 0.5, a); lf.data.materials.append(M["leaf"]); bpy.ops.object.shade_smooth()
    # ---- table: birch top 2.4 x 0.9, legs
    boxes("table", [(-1.2, 1.2, -0.45, 0.45, -0.035, 0.0)], M["birch"], bevel=0.008)
    boxes("legs", [(x - 0.03, x + 0.03, y - 0.03, y + 0.03, FZ, -0.035) for x in (-1.12, 1.12) for y in (-0.38, 0.38)], M["steel"])
    # mug + notebook (dressing)
    cyl("mug", 0.04, 0.0, 0.095, -0.30, 0.30, M["teal"], 40); cyl("mugin", 0.034, 0.08, 0.0955, -0.30, 0.30, mat("coffee", "#3B2A1E", 0.0, 0.2), 40)
    boxes("notebook", [(0.26, 0.44, 0.22, 0.40, 0.0, 0.012)], M["navy"], bevel=0.003); boxes("nbpages", [(0.262, 0.438, 0.222, 0.398, 0.012, 0.016)], M["paper"])
    bar("pen", (0.29, 0.20, 0.004), (0.42, 0.25, 0.004), 0.004, M["gold"])
    S = {}
    # ---- S0 paper forms
    S["papers"] = []
    for i in range(NP):
        m_, _ = img_mat(f"form{i}", form_img(i), 0.65); root = link(bpy.data.objects.new(f"paper{i}", None))
        ed = boxes(f"pedge{i}", [(-PW / 2, PW / 2, -PL / 2, PL / 2, -PT / 2, PT / 2 - 0.00005)], M["paper"]); ed.parent = root
        q = quad(f"pface{i}", PW, PL, m_, PT / 2); q.parent = root; S["papers"].append(root)
    # ---- S1 plinths A/B/C with props
    S["plinth"] = []; S["cglow"] = None
    for k, (px, py) in enumerate(PLINTH):
        root = link(bpy.data.objects.new(f"pl{k}", None))
        b_ = boxes(f"plb{k}", [(-0.04, 0.04, -0.04, 0.04, 0.0, 0.055)], M["oak2"], bevel=0.004, seg=3); b_.parent = root
        lt = text_obj(f"plt{k}", "ABC"[k], 0.034, M["ink"], (0.0, -0.0405, 0.030), (math.pi / 2, 0, 0), extrude=0.0012); lt.parent = root
        if k == 0:   # desk calendar: wedge stand + paper page with 'YOZILISH'
            st = mesh_obj("calst", [(-0.03, -0.012, 0.055), (0.03, -0.012, 0.055), (0.03, 0.02, 0.055), (-0.03, 0.02, 0.055), (-0.03, 0.012, 0.105), (0.03, 0.012, 0.105)],
                          [(0, 1, 2, 3), (0, 4, 5, 1), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], M["navy"]); st.parent = root
            cm_, _ = img_mat("calpage", cal_img(), 0.6)
            pg = mesh_obj("calpg", [(-0.028, -0.0135, 0.057), (0.028, -0.0135, 0.057), (0.028, 0.0105, 0.103), (-0.028, 0.0105, 0.103)], [(0, 1, 2, 3)], cm_, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]); pg.parent = root
            for j in range(4): rg = cyl(f"ring{j}", 0.0025, 0.0, 0.006, 0, 0, M["steel"], 12); rg.rotation_euler = (0, math.pi / 2, 0); rg.location = (-0.018 + 0.012 * j, 0.0115, 0.104); rg.parent = root
        elif k == 1:  # coin stack
            for j in range(7):
                c = cyl(f"cn{j}", 0.0118, 0.055 + j * 0.0024, 0.055 + j * 0.0024 + 0.0022, 0.004 * math.sin(j * 1.7), 0.004 * math.cos(j * 2.3), M["gold"] if j % 2 else M["silver"], 40); c.parent = root
            for j in range(4):
                c = cyl(f"cm{j}", 0.0118, 0.055 + j * 0.0024, 0.055 + j * 0.0024 + 0.0022, 0.026 + 0.003 * math.sin(j), -0.012, M["silver"] if j % 2 else M["gold"], 40); c.parent = root
        else:         # empty top with a teal glow inlay (lights on the answer)
            gm = bpy.data.materials.new("cglow"); gm.use_nodes = True; gb = gm.node_tree.nodes["Principled BSDF"]
            gb.inputs["Base Color"].default_value = (*hexcol("#328F83"), 1); gb.inputs["Roughness"].default_value = 0.4; gb.inputs["Emission Color"].default_value = (0.05, 0.75, 0.6, 1)
            ring = boxes("cinlay", [(-0.032, 0.032, -0.032, 0.032, 0.055, 0.0565)], gm); ring.parent = root; S["cglow"] = gb
        S["plinth"].append(root)
    # ---- model doorway 'OHJAAMO' (rises behind C, door swings open)
    droot = link(bpy.data.objects.new("door", None))
    fr = boxes("dfr", [(-0.065, -0.050, -0.012, 0.012, 0.0, 0.145), (0.050, 0.065, -0.012, 0.012, 0.0, 0.145), (-0.065, 0.065, -0.012, 0.012, 0.145, 0.16)], M["frame"], bevel=0.0012); fr.parent = droot
    fw2 = boxes("dwall", [(-0.11, -0.0655, -0.008, 0.008, 0.0, 0.20), (0.0655, 0.11, -0.008, 0.008, 0.0, 0.20), (-0.0655, 0.0655, -0.008, 0.008, 0.1605, 0.20)], M["sand"]); fw2.parent = droot
    sg = boxes("dsign", [(-0.06, 0.06, -0.0125, -0.009, 0.166, 0.192)], M["teal"], bevel=0.001); sg.parent = droot
    st_ = text_obj("dsignt", "OHJAAMO", 0.017, M["plate"], (0.0, -0.0128, 0.179), (math.pi / 2, 0, 0), extrude=0.0004); st_.parent = droot
    em = emit_mat("dinside", hexcol("#F2D7A8"), 2.2)
    ins = boxes("dinside", [(-0.05, 0.05, 0.01, 0.014, 0.0, 0.145)], em); ins.parent = droot
    hinge = link(bpy.data.objects.new("dhinge", None)); hinge.parent = droot; hinge.location = (-0.050, -0.004, 0.0)
    dl = boxes("dleaf", [(0.0, 0.100, -0.004, 0.004, 0.002, 0.143)], M["oak"], bevel=0.0012); dl.parent = hinge
    gl = boxes("dglass", [(0.02, 0.08, -0.0045, -0.0040, 0.07, 0.13)], mat("dglass", "#A9C6CC", 0.0, 0.2)); gl.parent = hinge
    hd = bar("dhandle", (0.088, -0.006, 0.07), (0.088, -0.006, 0.09), 0.0018, M["steel"]); hd.parent = hinge
    boxes("dstep", [(-0.12, 0.12, -0.05, 0.02, 0.0, 0.004)], M["sand"], bevel=0.001).parent = droot
    S["door"] = droot; S["hinge"] = hinge
    # ---- S2 age ruler, band, number blocks, pawn; 0 EUR coin
    rm_, _ = img_mat("ruler", ruler_img(), 0.55)
    rroot = link(bpy.data.objects.new("ruler", None))
    rb = boxes("rbody", [(RULER_X0 - 0.012, RULER_X1 + 0.012, -0.014, 0.014, 0.0, 0.006)], M["birch"], bevel=0.0015); rb.parent = rroot
    rq = quad("rface", RULER_X1 - RULER_X0 + 0.024, 0.028, rm_, 0.0061); rq.location = ((RULER_X0 + RULER_X1) / 2, 0, 0); rq.parent = rroot
    bm = bpy.data.materials.new("band"); bm.use_nodes = True; bb_ = bm.node_tree.nodes["Principled BSDF"]
    bb_.inputs["Base Color"].default_value = (*hexcol("#328F83"), 1); bb_.inputs["Roughness"].default_value = 0.45; bb_.inputs["Emission Color"].default_value = (0.1, 0.7, 0.58, 1)
    band = boxes("band", [(age_x(15), age_x(29), 0.0145, 0.022, 0.0, 0.004)], bm, bevel=0.001); band.parent = rroot
    S["ruler"] = rroot; S["band"] = band; S["bandm"] = bb_
    S["ablk"] = []
    for a in (15, 29):
        root = link(bpy.data.objects.new(f"ab{a}", None))
        b_ = boxes(f"abb{a}", [(-0.022, 0.022, -0.016, 0.016, 0.0, 0.036)], M["oak2"], bevel=0.003, seg=3); b_.parent = root
        t_ = text_obj(f"abt{a}", str(a), 0.021, M["ink"], (0.0, -0.0165, 0.018), (math.pi / 2, 0, 0), extrude=0.0008); t_.parent = root
        S["ablk"].append(root)
    S["apawn"] = pawn("apawn", M["pawn1"])
    cm2, _ = img_mat("coin", coin_img(), 0.45)
    croot = link(bpy.data.objects.new("coin", None))
    cb = cyl("coinb", 0.032, -0.003, 0.003, 0, 0, M["gold"], 64); cb.parent = croot
    for z_, fl in ((0.0031, False), (-0.0031, True)):
        V_ = [(0.0318 * math.cos(a), 0.0318 * math.sin(a), z_) for a in np.linspace(0, 2 * np.pi, 64, endpoint=False)]
        uvs = [(0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 64, endpoint=False)]
        if fl: uvs = [(u_, 1.0 - v_) for u_, v_ in uvs]   # back face: mirrored v so it reads right after the half flip
        f_ = tuple(range(64)) if not fl else tuple(range(63, -1, -1)); uv_ = uvs if not fl else uvs[::-1]
        cf = mesh_obj(f"coinf{int(fl)}", V_, [f_], cm2, uvs=uv_); cf.parent = croot
    S["coin"] = croot
    # ---- S3 plates, passport + card, speech bubbles
    S["plates"] = []
    for k in range(4):
        root = link(bpy.data.objects.new(f"plate{k}", None))
        V_ = [(-0.05, -0.016, 0.0), (0.05, -0.016, 0.0), (0.05, 0.016, 0.0), (-0.05, 0.016, 0.0), (-0.05, -0.002, 0.042), (0.05, -0.002, 0.042), (-0.05, 0.002, 0.042), (0.05, 0.002, 0.042)]
        pb = mesh_obj(f"plb{k}", V_, [(0, 3, 2, 1), (0, 1, 5, 4), (3, 6, 7, 2), (4, 5, 7, 6), (0, 4, 6, 3), (1, 2, 7, 5)], M["birch"]); pb.parent = root
        pm_, _ = img_mat(f"platef{k}", plate_img(k), 0.55)
        fq = mesh_obj(f"plf{k}", [(-0.047, -0.0163, 0.003), (0.047, -0.0163, 0.003), (0.047, -0.0025, 0.0395), (-0.047, -0.0025, 0.0395)], [(0, 1, 2, 3)], pm_, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]); fq.parent = root
        S["plates"].append(root)
    pm2, _ = img_mat("passc", passport_img(), 0.55)
    proot = link(bpy.data.objects.new("pass", None))
    back = boxes("pback", [(0.0, 0.088, -0.0625, 0.0625, 0.0, 0.0022)], M["navy"], bevel=0.0008); back.parent = proot
    pages = boxes("ppages", [(0.002, 0.085, -0.060, 0.060, 0.0022, 0.0048)], M["paper"]); pages.parent = proot
    cvh = link(bpy.data.objects.new("pcovh", None)); cvh.parent = proot; cvh.location = (0.0, 0.0, 0.0048)
    cv = boxes("pcov", [(0.0, 0.088, -0.0625, 0.0625, 0.0, 0.0018)], M["navy"], bevel=0.0006); cv.parent = cvh
    cq = mesh_obj("pcovf", [(0.0, -0.0625, 0.00185), (0.088, -0.0625, 0.00185), (0.088, 0.0625, 0.00185), (0.0, 0.0625, 0.00185)], [(0, 1, 2, 3)], pm2, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]); cq.parent = cvh
    S["pass"] = proot; S["pcov"] = cvh
    km_, _ = img_mat("rcard", card_img(), 0.5)
    kroot = link(bpy.data.objects.new("rcard", None))
    kb = boxes("rcb", [(-0.043, 0.043, -0.027, 0.027, -0.0004, 0.0004)], M["plate"], bevel=0.0003); kb.parent = kroot
    kq = quad("rcf", 0.086, 0.054, km_, 0.00042); kq.parent = kroot; S["rcard"] = kroot
    S["bub"] = []
    for k, lab in enumerate(("FI", "SV", "EN")):
        root = link(bpy.data.objects.new(f"bub{k}", None))
        disc = cyl(f"bubd{k}", 0.034, -0.006, 0.006, 0, 0, [M["plate"], M["sand"], M["plate"]][k], 48); disc.rotation_euler = (math.pi / 2, 0, 0); disc.location = (0, 0, 0.034); disc.parent = root
        tail = cyl(f"bubt{k}", 0.009, 0.0, 0.022, 0, 0, [M["plate"], M["sand"], M["plate"]][k], 16, r1=0.0008); tail.rotation_euler = (0, math.radians(-145), 0); tail.location = (-0.016, 0, 0.016); tail.parent = root
        tt_ = text_obj(f"bubtx{k}", lab, 0.026, [M["navy"], M["teal"], M["red"]][k], (0.0, -0.0062, 0.034), (math.pi / 2, 0, 0), extrude=0.0008); tt_.parent = root
        S["bub"].append(root)
    # ---- S4 map tile
    mm_, _ = img_mat("map", map_img(), 0.6)
    mx, my = S4
    boxes("mapbase", [(mx - MAPW / 2, mx + MAPW / 2, my - MAPL / 2, my + MAPL / 2, 0.0, 0.010)], M["birch"], bevel=0.002)
    q = quad("mapface", MAPW - 0.006, MAPL - 0.006, mm_, 0.0101); q.location = (mx, my, 0)
    rr_ = np.random.default_rng(21); bl = []
    for j in range(26):
        bx, by = float(rr_.uniform(mx - 0.15, mx + 0.15)), float(rr_.uniform(my - 0.11, my + 0.11))
        if abs(by - (my - 0.02 + 0.25 * (bx - mx))) < 0.025 or math.dist((bx, by), ITIS) < 0.05: continue
        w_, l_, h_ = float(rr_.uniform(0.014, 0.03)), float(rr_.uniform(0.012, 0.026)), float(rr_.uniform(0.01, 0.035))
        bl.append((bx - w_ / 2, bx + w_ / 2, by - l_ / 2, by + l_ / 2, 0.010, 0.010 + h_))
    boxes("mapblocks", bl[: len(bl) // 2], M["block"], bevel=0.001); boxes("mapblocks2", bl[len(bl) // 2:], M["block2"], bevel=0.001)
    # metro line: raised orange strip across the map (slope 0.25), station discs
    xs = np.linspace(mx - MAPW / 2 + 0.01, mx + MAPW / 2 - 0.01, 2)
    S["mline"] = (xs[0], my - 0.02 + 0.25 * (xs[0] - mx), xs[1], my - 0.02 + 0.25 * (xs[1] - mx))
    ln = bar("mline", (xs[0], S["mline"][1], 0.0125), (xs[1], S["mline"][3], 0.0125), 0.0028, M["orange"], 12)
    for sx in (mx - 0.12, mx - 0.04, ITIS[0] - 0.015, mx + 0.14):
        cyl(f"stn{sx:.2f}", 0.0065, 0.010, 0.0165, sx, my - 0.02 + 0.25 * (sx - mx), M["plate"] if abs(sx - (ITIS[0] - 0.015)) > 1e-6 else M["teal"], 24)
    text_obj("itak", "Itäkeskus", 0.0105, M["ink"], (ITIS[0] - 0.015, my - 0.02 + 0.25 * (ITIS[0] - 0.015 - mx) - 0.022, 0.0103), (0, 0, 0), extrude=0.0002)
    # Itis block: 3 floors, the 2nd floor band glows teal
    ix, iy = ITIS
    boxes("itis1", [(ix - 0.04, ix + 0.04, iy - 0.002, iy + 0.05, 0.010, 0.026)], M["plate"], bevel=0.001)
    fm = bpy.data.materials.new("floor2"); fm.use_nodes = True; fb_ = fm.node_tree.nodes["Principled BSDF"]
    fb_.inputs["Base Color"].default_value = (*hexcol("#E8E8E3"), 1); fb_.inputs["Roughness"].default_value = 0.5; fb_.inputs["Emission Color"].default_value = (0.08, 0.72, 0.6, 1)
    boxes("itis2", [(ix - 0.04, ix + 0.04, iy - 0.002, iy + 0.05, 0.026, 0.042)], fm, bevel=0.001); S["floor2"] = fb_
    boxes("itis3", [(ix - 0.04, ix + 0.04, iy - 0.002, iy + 0.05, 0.042, 0.050)], M["plate"], bevel=0.001)
    text_obj("itist", "ITIS", 0.013, M["ink"], (ix, iy - 0.0028, 0.034), (math.pi / 2, 0, 0), extrude=0.0003)
    text_obj("itis2t", "2-qavat", 0.0075, M["ink"], (ix + 0.024, iy - 0.0028, 0.0295), (math.pi / 2, 0, 0), extrude=0.0002)
    # pin
    proot2 = link(bpy.data.objects.new("pin", None))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=(0, 0, 0.042), segments=32, ring_count=16); hb = bpy.context.active_object; hb.data.materials.append(M["red"]); bpy.ops.object.shade_smooth(); hb.parent = proot2
    cn = cyl("pinc", 0.0105, 0.0, 0.038, 0, 0, M["red"], 32, r1=0.0005); cn.rotation_euler = (math.pi, 0, 0); cn.location = (0, 0, 0.038); cn.parent = proot2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0045, location=(0, -0.0085, 0.043), segments=16, ring_count=8); hw = bpy.context.active_object; hw.data.materials.append(M["plate"]); hw.parent = proot2
    S["pin"] = proot2
    # mini train on the line
    S["train"] = boxes("train", [(-0.012, 0.012, -0.004, 0.004, 0.0, 0.006)], M["orange"], bevel=0.0015)
    # city signs
    S["city"] = []
    for k, nm in enumerate(("Vantaa", "Tampere", "Turku")):
        root = link(bpy.data.objects.new(f"city{k}", None))
        post = bar(f"cpost{k}", (0, 0, 0), (0, 0, 0.06), 0.0022, M["steel"]); post.parent = root
        bs = cyl(f"cbase{k}", 0.012, 0.0, 0.004, 0, 0, M["ink"], 24); bs.parent = root
        pl_ = boxes(f"cpl{k}", [(-0.042, 0.042, -0.003, 0.0, 0.050, 0.074)], M["navy"], bevel=0.0012); pl_.parent = root
        tx_ = text_obj(f"ctx{k}", nm, 0.0135, M["plate"], (0.0, -0.0033, 0.062), (math.pi / 2, 0, 0), extrude=0.0003); tx_.parent = root
        S["city"].append(root)
    # ---- S5 desk clock + day tiles
    cx, cy = CLOCK
    ck = link(bpy.data.objects.new("clock", None)); ck.location = (cx, cy, 0.0)
    body = cyl("ckbody", 0.065, -0.012, 0.012, 0, 0, M["navy"], 64); body.rotation_euler = (math.pi / 2, 0, 0); body.location = (0, 0, 0.075); body.parent = ck
    fm2, _ = img_mat("ckface", clock_img(), 0.5)
    V_ = [(0.056 * math.cos(a), -0.0122, 0.075 + 0.056 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 64, endpoint=False)]
    uvs = [(0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 64, endpoint=False)]
    fc = mesh_obj("ckf", V_, [tuple(range(64))[::-1]], fm2, uvs=uvs[::-1]); fc.parent = ck
    feet = boxes("ckfeet", [(-0.05, -0.03, -0.01, 0.01, 0.0, 0.016), (0.03, 0.05, -0.01, 0.01, 0.0, 0.016)], M["steel"], bevel=0.002); feet.parent = ck
    S["hh"] = link(bpy.data.objects.new("hh", None)); S["hh"].parent = ck; S["hh"].location = (0, -0.0135, 0.075)
    h1 = boxes("hhand", [(-0.0022, 0.0022, -0.0006, 0.0006, -0.006, 0.030)], M["ink"], bevel=0.0005); h1.parent = S["hh"]
    S["mh"] = link(bpy.data.objects.new("mh", None)); S["mh"].parent = ck; S["mh"].location = (0, -0.0148, 0.075)
    m1 = boxes("mhand", [(-0.0015, 0.0015, -0.0006, 0.0006, -0.008, 0.045)], M["ink"], bevel=0.0004); m1.parent = S["mh"]
    cp_ = cyl("ckpin", 0.003, 0, 0.004, 0, 0, M["gold"], 16); cp_.parent = ck; cp_.rotation_euler = (math.pi / 2, 0, 0); cp_.location = (0, -0.0148, 0.075)
    S["days"] = []
    for k, dn in enumerate(("DU", "SE", "CH", "PA", "JU", "SH", "YA")):
        root = link(bpy.data.objects.new(f"day{k}", None)); root.location = (cx - 0.105 + 0.035 * k, cy - 0.10, 0.0)
        dm = bpy.data.materials.new(f"daym{k}"); dm.use_nodes = True; db = dm.node_tree.nodes["Principled BSDF"]
        db.inputs["Base Color"].default_value = (*hexcol("#C9CBC7"), 1); db.inputs["Roughness"].default_value = 0.55; db.inputs["Emission Color"].default_value = (0.08, 0.7, 0.58, 1)
        b_ = boxes(f"dayb{k}", [(-0.015, 0.015, -0.012, 0.012, 0.0, 0.022)], dm, bevel=0.002, seg=3); b_.parent = root
        t_ = text_obj(f"dayt{k}", dn, 0.0125, M["ink"], (0.0, -0.0122, 0.011), (math.pi / 2, 0, 0), extrude=0.0004); t_.parent = root
        S["days"].append(db)
    # ---- S6 steps + pawns
    sx, sy = STAIRS
    for j in range(4): boxes(f"step{j}", [(sx - 0.05 + 0.03 * j, sx - 0.05 + 0.03 * (j + 1) if j < 3 else sx + 0.09, sy - 0.05, sy + 0.07, 0.0, 0.022 * (j + 1))], M["oak"], bevel=0.0015)
    S["pawns"] = [pawn("pawnA", M["pawn1"], 0.9), pawn("pawnB", M["pawn2"], 0.9)]
    # ---- lights: window daylight, soft front fill, warm key, ceiling
    def alight(nm, loc, sx_, sy_, e, col, tgt):
        Ld = bpy.data.lights.new(nm, "AREA"); Ld.shape = "RECTANGLE"; Ld.size = sx_; Ld.size_y = sy_; Ld.energy = e; Ld.color = col
        o = link(bpy.data.objects.new(nm, Ld)); o.location = loc; rk.look_at(o, tgt); return o
    alight("win", (0.0, WY + 0.02, 0.70), 1.9, 1.1, 160, (0.86, 0.92, 1.0), (0.0, -0.3, 0.0))
    alight("fill", (-0.2, -1.8, 1.0), 2.4, 1.2, 38, (1.0, 0.95, 0.88), (0.0, 0.0, 0.0))
    alight("key", (1.2, -0.7, 1.0), 1.0, 1.0, 55, (1.0, 0.90, 0.78), (0.3, 0.0, 0.05))
    alight("ceil", (0.0, -0.1, 1.7), 2.8, 1.4, 45, (1.0, 0.95, 0.88), (0.0, -0.1, 0.0))
    for m_ in bpy.data.materials:
        try: m_.cycles.emission_sampling = "NONE" if m_.name.startswith(("ws", "dinside")) else m_.cycles.emission_sampling
        except Exception: pass
    cam_ = rk.camera(sc, (0, -1, 0.3), (0, 0, 0), 30)
    cam_.data.sensor_fit = "VERTICAL"; cam_.data.sensor_height = 36.0; cam_.data.clip_start = 0.005; cam_.data.clip_end = 400
    S["sc"] = sc; S["cam"] = cam_
    return S


def cal_img():
    p = f"{TD}/cal.png"
    if os.path.exists(p): return p
    W, H = 400, 340; im = speckle(Image.new("RGB", (W, H), (244, 242, 236)), 96, 3); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 70], fill=REDc); d.text((W / 2, 36), "YOZILISH", font=F(44), fill=(248, 246, 240), anchor="mm")
    for r_ in range(4):
        for c_ in range(6):
            x, y = 30 + c_ * 58, 100 + r_ * 56; d.rounded_rectangle([x, y, x + 44, y + 40], 6, outline=(180, 182, 178), width=3)
            if (r_ * 6 + c_) % 7 == 3: d.line([(x + 6, y + 6), (x + 38, y + 34)], fill=REDc, width=5); d.line([(x + 38, y + 6), (x + 6, y + 34)], fill=REDc, width=5)
    im.save(p); return p


HIDE = (0, 0, -5.0)


def update(S, t):
    s = shot(t)
    for i, o in enumerate(S["papers"]):
        x, y, z, ro, pi_, ya = paper_pose(i, t); o.location = (x, y, z); o.rotation_euler = (ro, pi_, ya)
    for k, o in enumerate(S["plinth"]):
        rise, sink, glow = plinth_state(k, t); px, py = PLINTH[k]
        if rise <= 0.001: o.location = HIDE; continue
        o.location = (px, py + 0.30 * sink, 0.30 * max(0.0, 1 - rise) ** 2 + 0.03 * max(0.0, rise - 1) + 0.22 * sink); o.scale = (1, 1, 1)
        o.rotation_euler = (-0.5 * sink, 0, 0.3 * (1 - min(1.0, rise)))
    S["cglow"].inputs["Emission Strength"].default_value = 2.5 * plinth_state(2, t)[2] * (1 + 0.15 * math.sin(t * 5))
    rise, ang = door_state(t)
    S["door"].location = (DOOR[0], DOOR[1], 0.40 * max(0.0, 1 - rise) ** 2) if rise > 0.001 else HIDE
    S["hinge"].rotation_euler = (0, 0, -ang)
    r_, b15, b29, band, a = age_state(t)
    S["ruler"].location = (0, RULER_Y, 0.30 * max(0.0, 1 - r_) ** 2) if r_ > 0.001 else HIDE
    S["ruler"].scale = (1, 1, 1)
    S["band"].scale = (1, 1, max(0.01, band)); S["bandm"].inputs["Emission Strength"].default_value = 1.2 * band
    for o, b, ag in ((S["ablk"][0], b15, 15), (S["ablk"][1], b29, 29)):
        o.location = (age_x(ag), RULER_Y + 0.04, 0.30 * max(0.0, 1 - b) ** 2) if b > 0.001 else HIDE
        o.rotation_euler = (0, 0, 0.5 * (1 - min(1, b)))
    pw = S["apawn"]
    if b15 > 0.001: pw.location = (age_x(a), RULER_Y - 0.0, 0.006 + 0.006 * abs(math.sin((a - 15) * math.pi * 1.2)) + 0.30 * max(0.0, 1 - b15) ** 2)
    else: pw.location = HIDE
    cs = coin_state(t)
    if cs is None: S["coin"].location = HIDE
    else: S["coin"].location = (COIN[0], COIN[1], 0.0032 + cs[0]); S["coin"].rotation_euler = (cs[1], 0, math.pi + 0.3)
    for k, o in enumerate(S["plates"]):
        u = plate_rise(k, t); x, y = PLATES[k]
        o.location = (x, y, 0.30 * max(0.0, 1 - u) ** 2) if u > 0.001 else HIDE; o.rotation_euler = (0, 0, 0.4 * (1 - min(1, u)) * (1 if k % 2 else -1))
    sl, cov, card = passport_state(t)
    if sl <= 0.001: S["pass"].location = HIDE; S["rcard"].location = HIDE
    else:
        S["pass"].location = (PASS[0] - 0.044 + 0.45 * (1 - sl), PASS[1], 0.0); S["pass"].rotation_euler = (0, 0, 0.12 * (1 - sl))
        S["pcov"].rotation_euler = (0, -cov, 0)
        if card <= 0.001: S["rcard"].location = HIDE
        else: S["rcard"].location = (PASS[0] + 0.044, PASS[1], 0.0055 + 0.30 * (1 - card) ** 2); S["rcard"].rotation_euler = (0.4 * (1 - card), 0, 0.5 * (1 - card) - 0.06)
    for k, o in enumerate(S["bub"]):
        u = bubble_rise(k, t); x, y = BUBBLES[k]
        o.location = (x, y, 0.08 * (1 - min(u, 1.0)) + 0.004 * math.sin(t * 2.1 + k)) if u > 0.001 else HIDE
        o.scale = (max(0.01, u),) * 3
    pz = pin_z(t)
    S["pin"].location = (ITIS[0] - 0.015, ITIS[1] - 0.04, 0.0103 + pz) if pz is not None else HIDE
    S["floor2"].inputs["Emission Strength"].default_value = 2.0 * floor_glow(t) * (1 + 0.1 * math.sin(t * 4))
    x0, y0, x1, y1 = S["mline"]; u = metro_train_x(t)
    S["train"].location = (lerp(x0, x1, u), lerp(y0, y1, u), 0.0125); S["train"].rotation_euler = (0, 0, math.atan2(y1 - y0, x1 - x0))
    for k, o in enumerate(S["city"]):
        u = city_rise(k, t); x, y = CITIES[k]
        o.location = (x, y, 0.30 * max(0.0, 1 - u) ** 2) if u > 0.001 else HIDE
    hrs = clock_hours(t)
    S["hh"].rotation_euler = (0, math.radians(hrs * 30.0), 0); S["mh"].rotation_euler = (0, math.radians((hrs % 1.0) * 360.0), 0)
    for k, db in enumerate(S["days"]):
        on = day_on(k, t); db.inputs["Emission Strength"].default_value = 1.6 * on
        db.inputs["Base Color"].default_value = (*hexcol("#328F83" if on > 0.5 else "#C9CBC7"), 1)
    for k, o in enumerate(S["pawns"]): o.location = pawn_pos(k, t)
    loc, tgt, lens = cam(t); c = S["cam"]; c.location = loc; rk.look_at(c, tgt); c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.focus_distance = math.dist(loc, tgt); c.data.dof.aperture_fstop = 4.5 if s < 12 else 8.0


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
