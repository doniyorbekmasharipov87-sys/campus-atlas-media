"""FINLYANDIYADA ISH QIDIRISHDA 3 TA FILTR — TikTok TT-003 (Uzbek). Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920, 60 fps
(every frame rendered). A wooden desk at a winter window in a Helsinki flat (blue hour outside, warm desk lamp inside):
22 paper job-ad cards (generic Finnish job titles, no employers, no logos) rain onto a pile, then pass three wooden filter
gates (JOYLASHUV / KASB / TIL) — rejected cards drop behind each gate, matches land in a tray; one good ad with an EMPTY
language field is rejected and later rescued. A phone on a stand shows a GENERIC job-search screen (illustration, not the real
site), wooden letter tiles spell SIIVO*, an envelope flies out for the job alert. All motion comes from motion.py.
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


INK = (38, 44, 50); GREY = (120, 126, 130); PAPER = (232, 230, 222)
JOBCOL = {"siiv": (50, 143, 131), "kokki": (216, 163, 74), "rak": (185, 75, 66), "myyja": (52, 73, 94), "var": (163, 169, 173), "hoit": (150, 110, 160)}
JOBUZ = {"siiv": "tozalovchi", "kokki": "oshpaz", "rak": "qurilish ishchisi", "myyja": "sotuvchi", "var": "ombor ishchisi", "hoit": "hamshira"}
LANGUZ = {"en": "ingliz", "fi": "fin", None: "—"}


def card_img(i, path):
    c = CARDS[i]; W, H = 420, 590
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(100 + i)
    # paper fibre speckle
    a = np.asarray(im).astype(np.int16); a += rng.integers(-5, 6, size=(H, W, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    col = JOBCOL[c["job"]]; d.rectangle([0, 0, W, 92], fill=col)
    d.text((26, 18), "ISH E'LONI", font=F(26), fill=(245, 245, 240)); d.text((W - 26, 20), "illyustratsiya", font=F(20, FR), fill=(235, 235, 228), anchor="ra")
    d.text((26, 52), "", font=F(20), fill=(245, 245, 240))
    t = JOB[c["job"]]; sz = 46
    while d.textlength(t, font=F(sz)) > W - 52: sz -= 2
    d.text((26, 116), t, font=F(sz), fill=INK); d.text((26, 116 + sz + 8), "(" + JOBUZ[c["job"]] + ")", font=F(26, FR), fill=GREY)
    y = 250
    for lab, val, hl in (("Joy:", c["city"], False), ("Kasb:", JOBUZ[c["job"]], False), ("Til:", LANGUZ[c["lang"]], c["lang"] is None)):
        d.text((26, y), lab, font=F(30), fill=GREY); d.text((128, y), val, font=F(34), fill=INK)
        y += 62
    for k in range(4):   # body text placeholder lines
        w = int(rng.uniform(0.55, 0.92) * (W - 52)); d.rounded_rectangle([26, 452 + k * 30, 26 + w, 464 + k * 30], 6, fill=(205, 205, 198))
    im.save(path)


SW, SH = 540, 1140


def chip(d, x, y, label, val, on, col):
    f = F(28); txt = f"{label}: {val}" if on else label; tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x + tw + 36, y + 54], 27, fill=col if on else (222, 222, 216), outline=None)
    d.text((x + 18, y + 11), txt, font=f, fill=(245, 245, 240) if on else (90, 96, 100)); return x + tw + 48


def screen_img(t):
    s = shot(t); im = Image.new("RGB", (SW, SH), (236, 236, 230)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SW, 64], fill=(38, 44, 50)); d.text((28, 16), "08:1" + str(int(t / 6) % 10), font=F(28), fill=(232, 232, 227))
    d.text((SW - 28, 18), "86%", font=F(24), fill=(200, 200, 196), anchor="ra")
    d.text((28, 92), "Ish e'lonlari", font=F(44), fill=INK); d.text((28, 146), "rasmiy sayt · umumiy illyustratsiya", font=F(22, FR), fill=GREY)
    # search field
    typed = ""
    if t >= T_SIIVO - 0.1 and s >= 9:
        n = int((t - (T_SIIVO - 0.1)) / 0.09); typed = "siivo*"[:max(0, min(6, n))]
    d.rounded_rectangle([24, 190, SW - 24, 258], 34, fill=(250, 250, 246), outline=(201, 203, 199), width=3)
    d.text((54, 207), typed if typed else "Qidiruv…", font=F(32), fill=INK if typed else GREY)
    if typed and int(t * 2.4) % 2 == 0: d.rectangle([54 + d.textlength(typed, font=F(32)) + 3, 206, 57 + d.textlength(typed, font=F(32)) + 3, 246], fill=INK)
    # filter chips
    nofilt = s in (8,) and t >= T_FSIZ - 0.1
    f1 = t >= T_HEL - 0.2 and not nofilt; f2 = t >= T_TOZ - 0.2 and not nofilt; f3 = t >= T_ING - 0.2 and not nofilt
    if s >= 9: f1 = f2 = f3 = False
    x = 24; y = 282
    x = chip(d, x, y, "Joylashuv", "Helsinki", f1, (50, 143, 131)); chip(d, x, y, "Kasb", "tozalash", f2, (50, 143, 131))
    chip(d, 24, y + 66, "Ishlash tili", "ingliz", f3, (50, 143, 131))
    if s in (7, 8):   # toggle with / without filters
        on = t >= T_FSIZ - 0.1
        d.rounded_rectangle([290, y + 66, SW - 24, y + 120], 27, fill=(216, 163, 74) if on else (222, 222, 216))
        d.text((SW / 2 + 132, y + 93), "filtrsiz ham" if on else "faqat filtr", font=F(26), fill=(245, 245, 240) if on else (90, 96, 100), anchor="mm")
    # results list
    y0 = 432
    if s >= 9 and s < 10 and typed.endswith("*"):
        items = [("Siivooja", True), ("Siivous, toimisto", True), ("Siivooja, hotelli", True), ("Siivoustyö, ilta", True)]
    elif s >= 10:
        items = [("Siivooja", True), ("Siivous, toimisto", True), ("Siivooja, hotelli", True)]
    else:
        nf = f1 + f2 + f3
        pool = [JOB[CARDS[i]["job"]] + " · " + CARDS[i]["city"] for i in range(NC)]
        keep = [i for i in range(NC) if (not f1 or CARDS[i]["city"] == "Helsinki") and (not f2 or CARDS[i]["job"] == "siiv") and (not f3 or CARDS[i]["lang"] == "en")]
        if nofilt: keep = [i for i in range(NC) if CARDS[i]["city"] == "Helsinki" and CARDS[i]["job"] == "siiv"]
        items = [(pool[i], nf == 3 or nofilt) for i in keep]
    scroll = 0.0
    if s <= 1: scroll = (t * 160) % (len(items) * 104)
    li = Image.new("RGB", (SW, SH - y0), (236, 236, 230)); dl = ImageDraw.Draw(li)
    for k in range(len(items) * (2 if s <= 1 else 1)):
        it, hl = items[k % len(items)]; yy = k * 104 - scroll
        if yy < -100 or yy > SH - y0: continue
        dl.rounded_rectangle([24, yy, SW - 24, yy + 90], 18, fill=(250, 250, 246), outline=(50, 143, 131) if hl else (214, 214, 208), width=3 if hl else 2)
        dl.rectangle([24, yy + 14, 32, yy + 76], fill=(50, 143, 131) if hl else (201, 203, 199))
        dl.text((50, yy + 14), it[:28], font=F(28), fill=INK); dl.rounded_rectangle([50, yy + 56, 50 + 150 + (k * 37) % 120, yy + 68], 6, fill=(214, 214, 208))
    im.paste(li, (0, y0)); d = ImageDraw.Draw(im)
    if s == 10:   # job alert sheet
        a = smooth((t - (T_OGOH - 0.3)) / 0.4)
        yb = int(SH - 330 * a)
        d.rounded_rectangle([12, yb, SW - 12, SH + 40], 36, fill=(52, 73, 94))
        d.text((40, yb + 30), "Ish ogohlantirishi", font=F(36), fill=(240, 240, 235)); d.text((40, yb + 82), "yangi e'lon → e-pochtangizga", font=F(26, FR), fill=(205, 210, 212))
        on = t >= T_LOGIN - 0.3
        d.rounded_rectangle([40, yb + 140, SW - 40, yb + 210], 35, fill=(50, 143, 131) if on else (90, 104, 118))
        d.text((SW / 2, yb + 175), "Obuna bo'lindi ✓" if on else "Obuna bo'lish", font=F(30), fill=(245, 245, 240), anchor="mm")
        d.text((SW / 2, yb + 250), "login kerak emas", font=F(26), fill=(216, 163, 74), anchor="mm")
    return im


def set_screen(S, t):
    S["k"] = S.get("k", 0) + 1; p = S["scrpath"].replace(".png", f"_{S['k'] % 2}.png"); screen_img(t).save(p)
    S["scr"].filepath = p; S["scr"].reload()


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True; sc.cycles.denoising_prefilter = "FAST"; sc.cycles.denoising_quality = "HIGH" if spp > 2 else "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 1.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.3
    for lk in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try: sc.view_settings.look = lk; break
        except Exception: pass
    nt = sc.world.node_tree; bg = nt.nodes["Background"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); L(sp.outputs["Z"], cr.inputs[0])
    el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = (*hexcol("#8A8E96"), 1); el[1].position = 0.4; el[1].color = (*hexcol("#3E5672"), 1)
    e2 = el.new(0.06); e2.color = (*hexcol("#A08A7C"), 1)
    L(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.3

    M = dict(oak=wood_mat("oak", "#C9A57C", "#9C7A55"), oak2=wood_mat("oak2", "#B89268", "#8A6A48", scale=(2.0, 2.0, 10.0)),
             birch=wood_mat("birch", "#D8C3A0", "#B9A07C", scale=(1.0, 1.0, 12.0), r=0.6), floor=mat("floor", "#8C6A48", 0.0, 0.6, bump=0.1, bscale=20),
             wall=mat("wall", "#E8E8E3", 0.0, 0.7, bump=0.08, bscale=60), frame=mat("frame", "#F0F0EC", 0.0, 0.45), paper=mat("paperedge", "#E4E2DA", 0.0, 0.7),
             dark=mat("dark", "#34495E", 0.1, 0.5), ink=mat("ink", "#1A1E22", 0.0, 0.6), steel=mat("steel", "#A3A9AD", 0.8, 0.45),
             snow=mat("snow", "#E8EBEC", 0.0, 0.62, bump=0.35, bscale=12, bdist=0.01), ceramic=mat("ceramic", "#328F83", 0.0, 0.35),
             phone=mat("phone", "#262C32", 0.3, 0.35), bezel=mat("bezel", "#1E2328", 0.0, 0.25), felt=mat("felt", "#4A5866", 0.0, 0.85, bump=0.2, bscale=300),
             plate=mat("plate", "#E8E8E3", 0.0, 0.5), tray=wood_mat("traywood", "#B08A62", "#8C6A48", scale=(12.0, 1.0, 1.0)), gold=mat("goldm", "#D8A34A", 0.0, 0.5),
             red=mat("redm", "#B94B42", 0.0, 0.5), teal=mat("tealm", "#328F83", 0.0, 0.5), lampshade=mat("shade", "#D8CFBF", 0.0, 0.6), envelope=mat("env", "#F2EFE6", 0.0, 0.7))
    # ---- room: floor (desk top z = 0, floor z = -0.75), back wall with a window, side wall
    FZ = -0.75; WY = 0.62
    boxes("floor", [(-4, 4, -4, WY, FZ - 0.02, FZ)], M["floor"])
    wx0, wx1, wz0, wz1 = -0.62, 0.62, 0.10, 1.12
    boxes("wall", [(-4, wx0, WY, WY + 0.25, FZ, 2.0), (wx1, 4, WY, WY + 0.25, FZ, 2.0), (wx0, wx1, WY, WY + 0.25, FZ, wz0), (wx0, wx1, WY, WY + 0.25, wz1, 2.0)], M["wall"])
    boxes("sidewall", [(-1.6, -1.55, -4, WY, FZ, 2.0)], M["wall"])
    # window: frame, mullion, sill (inside wood, outside snow)
    fw = 0.045
    boxes("wframe", [(wx0, wx1, WY + 0.08, WY + 0.14, wz0, wz0 + fw), (wx0, wx1, WY + 0.08, WY + 0.14, wz1 - fw, wz1), (wx0, wx0 + fw, WY + 0.08, WY + 0.14, wz0, wz1),
                     (wx1 - fw, wx1, WY + 0.08, WY + 0.14, wz0, wz1), (-0.02, 0.02, WY + 0.08, WY + 0.14, wz0, wz1), (wx0, wx1, WY + 0.08, WY + 0.14, 0.66, 0.69)], M["frame"], bevel=0.004)
    boxes("sill", [(wx0 - 0.04, wx1 + 0.04, WY - 0.06, WY + 0.09, wz0 - 0.03, wz0)], M["frame"], bevel=0.005)
    boxes("osill", [(wx0, wx1, WY + 0.25, WY + 0.42, wz0 - 0.05, wz0 - 0.02)], M["steel"])
    snowsill = boxes("snowsill", [(wx0 + 0.01, wx1 - 0.01, WY + 0.27, WY + 0.41, wz0 - 0.02, wz0 + 0.03)], M["snow"], bevel=0.02)
    # outside: courtyard with snowy ground and blocks of flats with lit windows
    boxes("oground", [(-60, 60, WY + 0.5, 120, -12.0, -11.9)], M["snow"])
    walls = ["#D8CFBF", "#C9CBC7", "#B9A893", "#D2C3AE", "#A9AFB3"]
    shared = [windows_mat(f"ws{i}", walls[i], 30 + i) for i in range(5)]
    r = np.random.default_rng(9); k = 0
    for row, (y, h) in enumerate(((55.0, 18.6), (85.0, 24.8), (130.0, 27.9))):
        x = -45.0 + row * 6
        while x < 45:
            w = float(r.uniform(14, 24)); hh = h + float(r.choice([0, 3.1, -3.1]))
            boxes(f"blk{k}", [(x, x + w - 0.5, y, y + 14, -12.0, -12.0 + hh)], shared[k % 5]); boxes(f"roof{k}", [(x, x + w - 0.5, y, y + 14, -12 + hh, -12 + hh + 0.3)], M["snow"])
            x += w; k += 1
    # ---- desk: oak top 1.9 x 0.9 x 0.035, legs, felt desk mat under the gates
    boxes("desktop", [(-0.95, 0.95, -0.45, 0.45, -0.035, 0.0)], M["oak"], bevel=0.006)
    boxes("desklegs", [(x - 0.03, x + 0.03, y - 0.03, y + 0.03, FZ, -0.035) for x in (-0.9, 0.9) for y in (-0.4, 0.4)], M["steel"])
    boxes("mat", [(-0.56, 0.36, -0.30, 0.30, 0.0, 0.002)], M["felt"], bevel=0.002)
    # ---- desk lamp (back left): base, arm, shade, warm area light inside
    lx, ly = -0.86, 0.40
    cyl("lampbase", 0.075, 0.0, 0.018, lx, ly, M["ink"], 40)
    bar("lamparm1", (lx, ly, 0.018), (lx + 0.06, ly - 0.02, 0.36), 0.008, M["ink"]); bar("lamparm2", (lx + 0.06, ly - 0.02, 0.36), (lx + 0.22, ly - 0.12, 0.40), 0.008, M["ink"])
    sh = cyl("lampshade", 0.045, 0.0, 0.11, 0, 0, M["lampshade"], 40, r1=0.02); sh.location = (lx + 0.24, ly - 0.14, 0.33); sh.rotation_euler = (math.radians(-30), math.radians(20), 0)
    Ld = bpy.data.lights.new("lamp", "AREA"); Ld.shape = "DISK"; Ld.size = 0.08; Ld.energy = 14; Ld.color = (1.0, 0.80, 0.58)
    lo = link(bpy.data.objects.new("lamp", Ld)); lo.location = (lx + 0.25, ly - 0.15, 0.32); rk.look_at(lo, (-0.25, -0.08, 0.0))
    # mug, notebook, pen (back middle)
    cyl("mug", 0.04, 0.0, 0.095, -0.62, 0.20, M["ceramic"], 40); cyl("mugin", 0.034, 0.08, 0.0955, -0.62, 0.20, mat("coffee", "#3B2A1E", 0.0, 0.2), 40)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.007, location=(-0.62, 0.245, 0.05), rotation=(0, math.radians(90), math.radians(90)))
    hd = bpy.context.active_object; hd.data.materials.append(M["ceramic"]); hd.location = (-0.62, 0.245, 0.05)
    boxes("notebook", [(-0.48, -0.30, 0.16, 0.40, 0.0, 0.012)], M["dark"], bevel=0.003); boxes("nbpages", [(-0.478, -0.302, 0.162, 0.398, 0.012, 0.016)], M["paper"])
    pen = bar("pen", (-0.46, 0.22, 0.021), (-0.33, 0.33, 0.021), 0.004, M["gold"])
    # ---- three filter gates: oak posts + beam, label plate with letters, lamp ball on top
    labels = ["JOYLASHUV", "KASB", "TIL"]; S_lamps = []
    for k, gx in enumerate(GATES):
        gw = 0.16; gh = 0.21
        boxes(f"g{k}posts", [(gx - 0.011, gx + 0.011, GY - gw / 2 - 0.022, GY - gw / 2, 0.0, gh), (gx - 0.011, gx + 0.011, GY + gw / 2, GY + gw / 2 + 0.022, 0.0, gh)], M["oak2"], bevel=0.002)
        boxes(f"g{k}feet", [(gx - 0.035, gx + 0.035, GY - gw / 2 - 0.026, GY - gw / 2 + 0.008, 0.0, 0.010), (gx - 0.035, gx + 0.035, GY + gw / 2 - 0.008, GY + gw / 2 + 0.026, 0.0, 0.010)], M["oak2"], bevel=0.002)
        boxes(f"g{k}beam", [(gx - 0.012, gx + 0.012, GY - gw / 2 - 0.023, GY + gw / 2 + 0.024, gh, gh + 0.022)], M["oak2"], bevel=0.003)
        yf = GY - gw / 2 - 0.022
        pl = boxes(f"g{k}plate", [(gx - 0.062, gx + 0.062, yf - 0.006, yf - 0.002, gh - 0.004, gh + 0.040)], M["plate"], bevel=0.0015)
        tx = text_obj(f"g{k}txt", labels[k], 0.017 if len(labels[k]) > 5 else 0.024, M["ink"], (gx + 0.006, yf - 0.0062, gh + 0.018), (math.pi / 2, 0, 0), extrude=0.0003)
        nb = boxes(f"g{k}num", [(gx - 0.058, gx - 0.046, yf - 0.0064, yf - 0.0058, gh + 0.006, gh + 0.030)], M["teal"])
        text_obj(f"g{k}n", str(k + 1), 0.016, M["plate"], (gx - 0.052, yf - 0.0068, gh + 0.018), (math.pi / 2, 0, 0), extrude=0.0002)
        lm = bpy.data.materials.new(f"glamp{k}"); lm.use_nodes = True; lnt = lm.node_tree; lb = lnt.nodes["Principled BSDF"]
        lb.inputs["Base Color"].default_value = (0.9, 0.9, 0.88, 1); lb.inputs["Roughness"].default_value = 0.3; lb.inputs["Emission Strength"].default_value = 0.0
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=(gx, GY, gh + 0.034), segments=24, ring_count=12)
        ball = bpy.context.active_object; ball.data.materials.append(lm); bpy.ops.object.shade_smooth()
        S_lamps.append(lb)
    # result tray (right)
    tx_, ty_ = WAY[3], GY
    boxes("tray", [(tx_ - 0.075, tx_ + 0.075, ty_ - 0.085, ty_ + 0.085, 0.0, 0.006), (tx_ - 0.075, tx_ + 0.075, ty_ - 0.085, ty_ - 0.077, 0.0, 0.022), (tx_ - 0.075, tx_ + 0.075, ty_ + 0.077, ty_ + 0.085, 0.0, 0.022),
                   (tx_ - 0.075, tx_ - 0.067, ty_ - 0.085, ty_ + 0.085, 0.0, 0.022), (tx_ + 0.067, tx_ + 0.075, ty_ - 0.085, ty_ + 0.085, 0.0, 0.022)], M["tray"], bevel=0.002)
    # ---- cards
    tdir = f"/tmp/tt3_cards"; os.makedirs(tdir, exist_ok=True); S_cards = []
    for i in range(NC):
        p = f"{tdir}/c{i:02d}.png"
        if not os.path.exists(p): card_img(i, p)
        m_, _ = img_mat(f"card{i}", p, 0.62)
        root = link(bpy.data.objects.new(f"card{i}", None))
        ed = boxes(f"cardedge{i}", [(-CW / 2, CW / 2, -CL / 2, CL / 2, -CT / 2, CT / 2 - 0.00005)], M["paper"]); ed.parent = root
        q = quad(f"cardface{i}", CW, CL, m_, CT / 2); q.parent = root
        S_cards.append(root)
    # ---- phone on a stand (back right), screen facing the desk front
    px, py, pz = PHONE
    root = link(bpy.data.objects.new("phoneroot", None)); root.location = (px, py, 0.012); root.rotation_euler = (math.radians(-12), 0, math.radians(-28))
    boxes("stand", [(-0.045, 0.045, -0.04, 0.03, -0.012, 0.0)], M["steel"], bevel=0.003).location = (px, py, 0.012)
    ph = boxes("phone", [(-0.0375, 0.0375, -0.0045, 0.0045, 0.0, 0.155)], M["phone"], bevel=0.004); ph.parent = root
    scrpath = f"/tmp/tt3_scr_{os.getpid()}.png"; screen_img(0.0).save(scrpath); img = bpy.data.images.load(scrpath)
    sm = bpy.data.materials.new("screen"); sm.use_nodes = True; snt = sm.node_tree; snt.nodes.clear()
    so = snt.nodes.new("ShaderNodeOutputMaterial"); sb = snt.nodes.new("ShaderNodeBsdfPrincipled"); tx = snt.nodes.new("ShaderNodeTexImage"); tx.image = img
    snt.links.new(tx.outputs["Color"], sb.inputs["Emission Color"]); sb.inputs["Emission Strength"].default_value = 1.3
    sb.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1); sb.inputs["Roughness"].default_value = 0.14; snt.links.new(sb.outputs[0], so.inputs[0])
    V_ = [(-0.0340, -0.0052, 0.0035), (0.0340, -0.0052, 0.0035), (0.0340, -0.0052, 0.1515), (-0.0340, -0.0052, 0.1515)]
    scr = mesh_obj("screen", V_, [(0, 1, 2, 3)], sm, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)]); scr.parent = root
    st = boxes("standback", [(-0.03, 0.03, 0.006, 0.05, 0.0, 0.006), (-0.03, 0.03, 0.004, 0.012, 0.0, 0.06)], M["steel"], bevel=0.002); st.parent = root
    # ---- letter tiles (birch, dark letters): S I I V O * + O J A + U S
    S_tiles = []
    def tile(name, ch):
        rt = link(bpy.data.objects.new(name, None))
        b_ = boxes(name + "b", [(-TILE_S / 2, TILE_S / 2, -TILE_S / 2, TILE_S / 2, 0.0, TILE_S * 0.24)], M["birch"], bevel=0.003, seg=3); b_.parent = rt
        t_ = text_obj(name + "t", ch, TILE_S * (0.95 if ch == "*" else 0.66), M["ink"] if ch != "*" else M["red"], (0.0, -0.001 if ch != "*" else 0.0, TILE_S * 0.24 + 0.0006), (0, 0, -0.98), extrude=0.0008); t_.parent = rt
        return rt
    for j, ch in enumerate(TILES): S_tiles.append(tile(f"tile{j}", ch))
    S_suf = {"OJA": [tile(f"oja{j}", c) for j, c in enumerate("OJA")], "US": [tile(f"us{j}", c) for j, c in enumerate("US")]}
    # ---- envelope (job alert)
    envr = link(bpy.data.objects.new("env", None))
    e1 = boxes("envb", [(-0.045, 0.045, -0.03, 0.03, -0.002, 0.002)], M["envelope"], bevel=0.0015); e1.parent = envr
    fl = mesh_obj("envflap", [(-0.045, 0.03, 0.0024), (0.045, 0.03, 0.0024), (0.0, -0.006, 0.0034)], [(0, 1, 2)], mat("envflap", "#DCD5C4", 0.0, 0.7)); fl.parent = envr
    seal = cyl("seal", 0.008, 0.0021, 0.0032, 0.0, 0.0, M["red"], 24); seal.parent = envr
    # ---- lights: window (cool sky), lamp (above), soft front fill, rim from the window side
    def alight(nm, loc, sx, sy, e, col, tgt):
        Ld = bpy.data.lights.new(nm, "AREA"); Ld.shape = "RECTANGLE"; Ld.size = sx; Ld.size_y = sy; Ld.energy = e; Ld.color = col
        o = link(bpy.data.objects.new(nm, Ld)); o.location = loc; rk.look_at(o, tgt); return o
    alight("win", (0.0, WY + 0.02, 0.62), 1.2, 1.0, 120, (0.78, 0.86, 1.0), (0.0, -0.3, 0.0))
    alight("fill", (-0.2, -1.6, 0.9), 1.6, 1.0, 22, (1.0, 0.94, 0.86), (0.0, 0.0, 0.0))
    alight("key", (0.9, -0.6, 0.9), 0.8, 0.8, 45, (1.0, 0.90, 0.78), (0.0, 0.0, 0.05))
    alight("ceil", (0.0, -0.1, 1.6), 2.0, 1.2, 25, (1.0, 0.93, 0.85), (0.0, -0.1, 0.0))
    for m_ in bpy.data.materials:
        try: m_.cycles.emission_sampling = "NONE" if m_.name.startswith(("ws", "screen")) else m_.cycles.emission_sampling
        except Exception: pass
    cam_ = rk.camera(sc, (0, -1, 0.3), (0, 0, 0), 30)
    cam_.data.sensor_fit = "VERTICAL"; cam_.data.sensor_height = 36.0; cam_.data.clip_start = 0.005; cam_.data.clip_end = 400
    return dict(sc=sc, cam=cam_, cards=S_cards, lamps=S_lamps, tiles=S_tiles, suf=S_suf, env=envr, scr=img, scrpath=scrpath)


LAMPCOL = {"idle": ((0.9, 0.9, 0.88), 0.0), "on": ((1.0, 0.82, 0.55), 1.0), "ok": ((0.02, 0.62, 0.42), 0.8), "no": ((0.95, 0.06, 0.03), 0.45)}


def update(S, t):
    s = shot(t)
    for i, o in enumerate(S["cards"]):
        x, y, z, ro, pi_, ya = card_pose(i, t); o.location = (x, y, z); o.rotation_euler = (ro, pi_, ya)
    for k, lb in enumerate(S["lamps"]):
        key, st = gate_lamp(k, t); col, on = LAMPCOL[key]
        lb.inputs["Emission Color"].default_value = (*col, 1); lb.inputs["Emission Strength"].default_value = on * st * 4.0
        lb.inputs["Base Color"].default_value = (*col, 1) if key in ("ok", "no") else (0.9, 0.9, 0.88, 1)
    for j, o in enumerate(S["tiles"]):
        x, y, z, rz = tile_pos(j, t); o.location = (x, y, z); o.rotation_euler = (0, 0, rz)
        if j == 5:   # the star tile lifts away while a suffix is shown
            u = max(suffix_pos("OJA", t)[1], suffix_pos("US", t)[1]); o.location = (x, y + 0.075 * u, z)
    for w, lst in S["suf"].items():
        x0, u = suffix_pos(w, t)
        for j, o in enumerate(lst):
            o.location = (x0 + j * (TILE_S + 0.008), TILE_Y, 0.14 * (1 - u) ** 2 if u > 0.01 else -5.0); o.rotation_euler = (0.4 * (1 - u), 0, (1 - u) * 0.5)
    p, u, dt = env_pose(t); o = S["env"]
    if u <= 0.0 or s < 10: o.location = (0, 0, -5.0)
    else: o.location = (p[0] - 0.01 * max(0.0, dt - 1.2), p[1], p[2] + 0.006 * math.sin(dt * 2.4)); o.rotation_euler = (1.15 - 0.5 * (1 - u) + 0.10 * math.sin(dt * 2.0), -0.15 * math.sin(dt * 1.7), 0.5 - 0.4 * u + 0.08 * math.sin(dt * 2.6))
    set_screen(S, t)
    loc, tgt, lens = cam(t); c = S["cam"]; c.location = loc; rk.look_at(c, tgt); c.data.lens = lens
    fp = (PHONE[0] - 0.01, PHONE[1] - 0.01, 0.085) if s in (2, 10) else tgt
    c.data.dof.use_dof = True; c.data.dof.focus_distance = math.dist(loc, fp); c.data.dof.aperture_fstop = 4.0 if s in (2, 7, 9) else 5.6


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
