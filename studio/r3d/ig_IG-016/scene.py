"""TWO EQUAL COOKIES — WHY DOES ONE LOOK BIGGER? (Ebbinghaus illusion) Campus Atlas Instagram Reel IG-016. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A linen tablecloth; two identical golden butter cookies (60 mm, the SAME mesh);
the top one ringed by 5 big chocolate cookies (100 mm), the bottom one by 8 mini chocolate cookies (26 mm). Neighbours slide in/out,
the bottom cookie is lifted onto the top one (exact match, side macro with a steel ruler), then two ceramic plates (28 / 19 cm) with
one identical cookie each. Top-down shots: ORTHOGRAPHIC camera. Poses come from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal, r):
    return rk.material(n, hexcol(h), metal, r)


def add_bump(m, scale, strength, dist, kind="noise", detail=8, coord="Object"):
    N, L, b = nodes(m); tc = N.new("ShaderNodeTexCoord")
    tx = N.new("ShaderNodeTexNoise") if kind == "noise" else N.new("ShaderNodeTexVoronoi")
    tx.inputs["Scale"].default_value = scale
    if kind == "noise": tx.inputs["Detail"].default_value = detail
    else: tx.feature = "DISTANCE_TO_EDGE"
    L.new(tc.outputs[coord], tx.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist
    L.new(tx.outputs["Distance" if kind != "noise" else "Fac"], bp.inputs["Height"])
    old = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].is_linked else None
    if old is not None: L.new(old, bp.inputs["Normal"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"]); return tx


def cookie_mat(name, c_mid, c_edge, c_dark, chips=False, R=0.03, k=1.0, holes=False):
    """baked colour: lighter middle, browned rim (radial), mottled; chocolate chunks for the chocolate cookies"""
    m = mat(name, c_mid, 0.0, 0.62); N, L, b = nodes(m)
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs["Vector"])
    # radial distance / R
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; L.new(sep.outputs["X"], mx.inputs[0]); L.new(sep.outputs["X"], mx.inputs[1])
    my = N.new("ShaderNodeMath"); my.operation = "MULTIPLY"; L.new(sep.outputs["Y"], my.inputs[0]); L.new(sep.outputs["Y"], my.inputs[1])
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(mx.outputs[0], ad.inputs[0]); L.new(my.outputs[0], ad.inputs[1])
    sq = N.new("ShaderNodeMath"); sq.operation = "SQRT"; L.new(ad.outputs[0], sq.inputs[0])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.62 * R; rr.inputs["From Max"].default_value = 1.0 * R; L.new(sq.outputs[0], rr.inputs["Value"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 140 * k; nz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mot = N.new("ShaderNodeMapRange"); mot.inputs["From Min"].default_value = 0.35; mot.inputs["From Max"].default_value = 0.7; mot.inputs["To Min"].default_value = 0.0; mot.inputs["To Max"].default_value = 0.35
    L.new(nz.outputs["Fac"], mot.inputs["Value"])
    kk = N.new("ShaderNodeMath"); kk.operation = "ADD"; kk.use_clamp = True; L.new(rr.outputs["Result"], kk.inputs[0]); L.new(mot.outputs["Result"], kk.inputs[1])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["A"].default_value = (*hexcol(c_mid), 1); mix.inputs["B"].default_value = (*hexcol(c_edge), 1)
    L.new(kk.outputs[0], mix.inputs["Factor"]); col = mix.outputs["Result"]
    if chips:
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 60 * k; vo.inputs["Randomness"].default_value = 1.0; L.new(tc.outputs["Object"], vo.inputs["Vector"])
        th = N.new("ShaderNodeMath"); th.operation = "LESS_THAN"; th.inputs[1].default_value = 0.30; L.new(vo.outputs["Distance"], th.inputs[0])
        cl = N.new("ShaderNodeTexWhiteNoise"); L.new(vo.outputs["Position"], cl.inputs["Vector"])
        g2 = N.new("ShaderNodeMath"); g2.operation = "LESS_THAN"; g2.inputs[1].default_value = 0.45; L.new(cl.outputs["Value"], g2.inputs[0])
        both = N.new("ShaderNodeMath"); both.operation = "MULTIPLY"; L.new(th.outputs[0], both.inputs[0]); L.new(g2.outputs[0], both.inputs[1])
        m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; L.new(both.outputs[0], m2.inputs["Factor"]); L.new(col, m2.inputs["A"]); m2.inputs["B"].default_value = (*hexcol(c_dark), 1)
        col = m2.outputs["Result"]
        rgh = N.new("ShaderNodeMapRange"); rgh.inputs["To Min"].default_value = 0.66; rgh.inputs["To Max"].default_value = 0.48; L.new(both.outputs[0], rgh.inputs["Value"]); L.new(rgh.outputs["Result"], b.inputs["Roughness"])
    L.new(col, b.inputs["Base Color"])
    if chips:
        cb = N.new("ShaderNodeBump"); cb.inputs["Strength"].default_value = 0.8; cb.inputs["Distance"].default_value = 0.0012 / k; L.new(both.outputs[0], cb.inputs["Height"]); L.new(cb.outputs["Normal"], b.inputs["Normal"])
    if holes:
        hs = None
        for (hx, hy) in [(0, 0)] + [(0.52 * R * math.cos(a), 0.52 * R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1] + 0.3]:
            dx = N.new("ShaderNodeMath"); dx.operation = "SUBTRACT"; L.new(sep.outputs["X"], dx.inputs[0]); dx.inputs[1].default_value = hx
            dy = N.new("ShaderNodeMath"); dy.operation = "SUBTRACT"; L.new(sep.outputs["Y"], dy.inputs[0]); dy.inputs[1].default_value = hy
            v = N.new("ShaderNodeCombineXYZ"); L.new(dx.outputs[0], v.inputs["X"]); L.new(dy.outputs[0], v.inputs["Y"])
            ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(v.outputs[0], ln.inputs[0])
            mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0007; mr.inputs["From Max"].default_value = 0.0013; L.new(ln.outputs["Value"], mr.inputs["Value"])
            if hs is None: hs = mr.outputs["Result"]
            else: mn = N.new("ShaderNodeMath"); mn.operation = "MINIMUM"; L.new(hs, mn.inputs[0]); L.new(mr.outputs["Result"], mn.inputs[1]); hs = mn.outputs[0]
        hb = N.new("ShaderNodeBump"); hb.inputs["Strength"].default_value = 1.0; hb.inputs["Distance"].default_value = 0.0008; L.new(hs, hb.inputs["Height"])
        old = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].is_linked else None
        if old is not None: L.new(old, hb.inputs["Normal"])
        L.new(hb.outputs["Normal"], b.inputs["Normal"])
        dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; L.new(hs, dk.inputs["Factor"]); dk.inputs["A"].default_value = (*hexcol(c_edge), 1); L.new(b.inputs["Base Color"].links[0].from_socket, dk.inputs["B"]); L.new(dk.outputs["Result"], b.inputs["Base Color"])
    add_bump(m, 900 * k, 0.55, 0.0003 / k)                       # crumb
    if chips: add_bump(m, 38 * k, 0.45, 0.0008 / k, kind="voronoi")   # cracks
    return m


def cookie_mesh(name, R, H, seed, crack=False):
    """lathe: domed top, rounded rim; then displaced (cloud texture) for a hand-made surface"""
    prof = [(0.0, H), (0.45 * R, H - 0.04 * H), (0.80 * R, H - 0.13 * H)]
    rim = 0.22 * H
    for a in np.linspace(0, math.pi / 2, 7)[1:]: prof.append((0.80 * R + (R - 0.80 * R) * math.sin(a), H - 0.13 * H - (0.45 * H) * (1 - math.cos(a))))
    for a in np.linspace(0, math.pi / 2, 6)[1:]: prof.append((R - rim * (1 - math.cos(a)), 0.42 * H - 0.42 * H * math.sin(a) + rim * 0.0))
    prof += [(0.85 * R, 0.0), (0.4 * R, 0.0), (0.0, 0.0)]
    # densify radially
    P = []
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        n = max(1, int(abs(r1 - r0) / (R / 36)) + 1)
        for k in range(n): P.append((r0 + (r1 - r0) * k / n, z0 + (z1 - z0) * k / n))
    P.append(prof[-1])
    segs = 256; bm = bmesh.new(); rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; rings.append([bm.verts.new((max(r, 1e-5) * math.cos(a), max(r, 1e-5) * math.sin(a), z)) for r, z in P])
    n = len(P)
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % segs]
        for i in range(n - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    tex = bpy.data.textures.new(name + "_tx", "CLOUDS"); tex.noise_scale = (0.28 if not crack else 0.22) * R; tex.noise_depth = 2
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.texture_coords = "OBJECT"; d.strength = (0.036 if not crack else 0.045) * R; d.mid_level = 0.5
    # keep the bottom flat: displacement only on the upper part via a vertex group
    vg = o.vertex_groups.new(name="top")
    vg.add([v.index for v in me.vertices if v.co.z > 0.25 * H], 1.0, "REPLACE"); d.vertex_group = "top"
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier="disp"); o.select_set(False)
    return o


def instance(src, name, m):
    o = link(bpy.data.objects.new(name, src.data)); o.data.materials.clear() if False else None; o.active_material = m; return o


def lathe(name, prof, segs, m):
    bm = bmesh.new(); ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    n = len(prof)
    for k in range(segs):
        A, B = ring[k], ring[(k + 1) % segs]
        for i in range(n - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); return link(bpy.data.objects.new(name, me))


def plate(name, R, m):
    Rw = R * 0.64; z = PLATE_TOP
    top = [(0.0005, z), (Rw, z)] + [(Rw + (R * 0.30) * u, z + 0.0085 * math.sin(u * math.pi / 2) ** 1.2) for u in np.linspace(0.1, 1, 8)]
    lip = [(R - 0.003 + 0.003 * math.sin(a), z + 0.0085 + 0.0016 * math.cos(a)) for a in np.linspace(0, math.pi, 7)]
    under = [(R - 0.006, z + 0.0055), (Rw + 0.004, z - 0.0040), (Rw * 0.78, z - 0.0062), (Rw * 0.76, 0.0), (Rw * 0.71, 0.0), (Rw * 0.69, z - 0.0055), (0.0005, z - 0.0050)]
    return lathe(name, top + lip + under, 160, m)


def ruler_texture(path):
    W, H = 3200, 600; im = Image.new("RGB", (W, H), (172, 178, 182)); d = ImageDraw.Draw(im)
    ppm = W / 0.160; x0 = 0.005 * ppm; f = ImageFont.truetype(FONT, 78); fs = ImageFont.truetype(FONT, 40)
    for mm in range(0, 151):
        x = x0 + mm * 0.001 * ppm; L = 150 if mm % 10 == 0 else (100 if mm % 5 == 0 else 62); w = 7 if mm % 10 == 0 else 5
        d.rectangle([x - w / 2, 0, x + w / 2, L], fill=(38, 44, 50))
        if mm % 10 == 0 and mm < 150: tw = d.textlength(str(mm // 10), font=f); d.text((x - tw / 2, 165), str(mm // 10), font=f, fill=(38, 44, 50))
    d.text((W - 260, H - 70), "cm", font=fs, fill=(38, 44, 50))
    im.save(path)


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 1; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.25
    # tablecloth (linen weave)
    cloth = mat("cloth", "#D8CFBF", 0.0, 0.72); N, L, b = nodes(cloth); tc = N.new("ShaderNodeTexCoord")
    wx = N.new("ShaderNodeTexWave"); wx.wave_type = "BANDS"; wx.bands_direction = "X"; wx.inputs["Scale"].default_value = 1300; wx.inputs["Distortion"].default_value = 1.5
    wy = N.new("ShaderNodeTexWave"); wy.wave_type = "BANDS"; wy.bands_direction = "Y"; wy.inputs["Scale"].default_value = 1300; wy.inputs["Distortion"].default_value = 1.5
    for w in (wx, wy): L.new(tc.outputs["Object"], w.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; L.new(wx.outputs["Fac"], mx.inputs[0]); L.new(wy.outputs["Fac"], mx.inputs[1])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.0004; L.new(mx.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs["A"].default_value = (*hexcol("#D8CFBF"), 1); cm.inputs["B"].default_value = (*hexcol("#CFC4B2"), 1)
    L.new(nz.outputs["Fac"], cm.inputs["Factor"]); L.new(cm.outputs["Result"], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0.6, 0, 0)); bpy.context.active_object.data.materials.append(cloth)
    M_butter = cookie_mat("butter", "#D59A50", "#A2622A", "#000000", R=R_C, holes=True)
    M_choc = cookie_mat("choc", "#5A3824", "#472B1B", "#1E120C", chips=True, R=1.0, k=0.05)
    butter = cookie_mesh("c_mesh", R_C, H_C, 1)
    c1 = butter; c1.name = "centre1"; c1.data.materials.append(M_butter); c1.location = (G1[0], G1[1], 0)
    c2 = instance(butter, "centre2", M_butter); c2.location = (G2[0], G2[1], 0); c2.rotation_euler = (0, 0, 1.2)
    big = cookie_mesh("big_mesh", 1.0, 0.011 / R_BIG, 2, crack=True)      # unit radius, scaled per instance (keeps texture scale with size)
    mini = cookie_mesh("mini_mesh", 1.0, 0.0085 / R_MINI, 3, crack=True)
    # chocolate material in unit-radius object space: scale the texture scales accordingly via instance scale
    big.data.materials.append(M_choc); mini.data.materials.append(M_choc)
    NBO = []
    for (grp, k, rx, ry, r, a) in NB:
        src = big if grp == 1 else mini
        o = link(bpy.data.objects.new(f"nb{grp}_{k}", src.data)); o.scale = (r, r, r); o.rotation_euler = (0, 0, 0.7 * k + grp)
        NBO.append((o, grp, k, rx, ry, a))
    big.hide_render = True; big.hide_viewport = True; mini.hide_render = True; mini.hide_viewport = True
    # plates scene
    M_plate = mat("ceramic", "#EEECE6", 0.0, 0.45); add_bump(M_plate, 40, 0.03, 0.0003)
    plate("plate_big", PL_BIG, M_plate).location = (P1[0], P1[1], 0); plate("plate_small", PL_SMALL, M_plate).location = (P2[0], P2[1], 0)
    pc1 = instance(butter, "pcookie1", M_butter); pc1.location = (P1[0], P1[1], PLATE_TOP); pc1.rotation_euler = (0, 0, 2.1)
    pc2 = instance(butter, "pcookie2", M_butter); pc2.location = (P2[0], P2[1], PLATE_TOP); pc2.rotation_euler = (0, 0, 0.4)
    # steel ruler for the side macro
    tp = os.path.join(os.environ.get("TC", "/home/claude/ic16"), "ruler.png"); os.makedirs(os.path.dirname(tp), exist_ok=True); ruler_texture(tp)
    rm = mat("ruler", "#A3A9AD", 1.0, 0.48); N, L, b = nodes(rm); it = N.new("ShaderNodeTexImage"); it.image = bpy.data.images.load(tp)
    uv = N.new("ShaderNodeTexCoord"); L.new(uv.outputs["UV"], it.inputs["Vector"])
    ink = N.new("ShaderNodeMapRange"); ink.inputs["From Min"].default_value = 0.1; ink.inputs["From Max"].default_value = 0.5; L.new(it.outputs["Color"], ink.inputs["Value"])
    L.new(ink.outputs["Result"], b.inputs["Metallic"]); L.new(it.outputs["Color"], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_cube_add(size=1); ru = bpy.context.active_object; ru.name = "ruler"; ru.scale = (0.160, 0.030, 0.0010)
    bpy.ops.object.transform_apply(scale=True)
    me = ru.data; uvl = me.uv_layers.active if len(me.uv_layers) else me.uv_layers.new();
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (co.x / 0.160 + 0.5, (co.y / 0.030 + 0.5) if poly.normal.z > 0.5 else 0.02)
    me.materials.append(rm); bv = ru.modifiers.new("bv", "BEVEL"); bv.width = 0.0003; bv.segments = 2
    ru.location = (G1[0] - 0.030 - 0.005 + 0.080, G1[1] - 0.0465, 0.0005); ru.rotation_euler = (0, 0, 0)
    # lights: soft key (top-left), fill, rim
    def alight(energy, size, col, off, tgt):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.location = V(off); rk.look_at(o, tgt); return o
    for cx in (0.0, PX):
        alight(42, 1.0, (1.0, 0.96, 0.91), (cx - 1.0, 0.8, 1.25), (cx, 0, 0)); alight(14, 1.6, (0.92, 0.95, 1.0), (cx + 1.1, -0.6, 1.2), (cx, 0, 0))
        alight(14, 0.8, (1.0, 1.0, 1.0), (cx + 0.2, 1.3, 0.6), (cx, 0, 0))
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); link(cam); sc.camera = cam
    cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0; cam.data.clip_start = 0.005; cam.data.clip_end = 30
    cam.rotation_mode = "QUATERNION"

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def update(t, f):
        for (o, grp, k, rx, ry, a) in NBO: o.location = nb_pose(t, grp, k, rx, ry, a)
        c2.location = mover(t)
        pc1.location.z = plate_cookie_z(t, 1); pc2.location.z = plate_cookie_z(t, 2)
        ru.hide_render = not is_side(t)
        if is_side(t):
            loc, tgt, so = side_cam(t); cam.data.type = "ORTHO"; cam.data.ortho_scale = so; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
            cam.data.dof.use_dof = False
        else:
            cx, cy, s, psi = topdown(t); cam.data.type = "ORTHO"; cam.data.ortho_scale = s; cam.data.dof.use_dof = False
            cam.location = (cx, cy, 1.0); cam.rotation_quaternion = Matrix.Rotation(math.radians(psi), 4, "Z").to_quaternion()
        sc.frame_set(f)
    return sc, update, dict(cam=cam)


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
