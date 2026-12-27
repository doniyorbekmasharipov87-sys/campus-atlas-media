"""TWO MIRRORS, ONE MUG — HOW MANY COPIES? — Campus Atlas Instagram Reel IG-007. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920.
World unit = 1 m, z up. Two framed plane mirrors (silvered glass, 300 x 340 mm) hinged on the z axis; a glazed mug with the word HELLO
printed on the side that faces the hinge stands on the bisector 0.13 m from the hinge. Every copy in the frame is real mirror ray tracing
(glossy bounces up to 24), nothing is painted in. Mirror reflectance 0.90 per bounce (silvered glass ~ 0.9), so deep copies are dimmer.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix
D = os.environ.get("TC", "/home/claude/ic7")


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lathe_z(name, prof, segs, m):
    """revolve a closed (r, z) profile about the z axis"""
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


def box(name, size, loc, m, parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 2
    if parent: o.parent = parent
    return o


def mug_texture():
    """HELLO printed round the mug (u = angle, text centred on the side facing the hinge), dark ink on transparent"""
    from PIL import Image, ImageDraw, ImageFont
    p = f"{D}/mug_text.png"
    if not os.path.exists(p):
        W, H = 4096, 1024; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 330); s = "HELLO"; tw = d.textlength(s, font=f)
        d.text((W / 2 - tw / 2, 330), s, font=f, fill=255)
        d.rectangle((W / 2 - tw / 2, 760, W / 2 + tw / 2, 800), fill=255)          # underline: shows the flip even at a glance
        im.save(p)
    return p


def mug_mat():
    m = bpy.data.materials.new("mug"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    b.inputs["Roughness"].default_value = 0.45; b.inputs["Coat Weight"].default_value = 0.0
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    at = N("ShaderNodeMath"); at.operation = "ARCTAN2"; nt.links.new(sp.outputs[0], at.inputs[0]); nt.links.new(sp.outputs[1], at.inputs[1])
    # u: angle measured from +y (towards the hinge), sign so that the text reads left-to-right from outside
    u1 = N("ShaderNodeMath"); u1.operation = "MULTIPLY"; u1.inputs[1].default_value = -1 / (2 * math.pi); nt.links.new(at.outputs[0], u1.inputs[0])
    u2 = N("ShaderNodeMath"); u2.operation = "ADD"; u2.inputs[1].default_value = 0.5; nt.links.new(u1.outputs[0], u2.inputs[0])
    v1 = N("ShaderNodeMath"); v1.operation = "MULTIPLY"; v1.inputs[1].default_value = 1 / MUG_H; nt.links.new(sp.outputs[2], v1.inputs[0])
    cm = N("ShaderNodeCombineXYZ"); nt.links.new(u2.outputs[0], cm.inputs[0]); nt.links.new(v1.outputs[0], cm.inputs[1])
    tx = N("ShaderNodeTexImage"); tx.image = bpy.data.images.load(mug_texture()); tx.extension = "CLIP"; nt.links.new(cm.outputs[0], tx.inputs[0])
    # only the outer wall gets the print (radius > 0.039)
    ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; cx = N("ShaderNodeCombineXYZ"); nt.links.new(sp.outputs[0], cx.inputs[0]); nt.links.new(sp.outputs[1], cx.inputs[1]); nt.links.new(cx.outputs[0], ln.inputs[0])
    gt = N("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.0395; nt.links.new(ln.outputs["Value"], gt.inputs[0])
    mk = N("ShaderNodeMath"); mk.operation = "MULTIPLY"; nt.links.new(tx.outputs["Color"], mk.inputs[0]); nt.links.new(gt.outputs[0], mk.inputs[1])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexcol("#D8A34A"), 1); mx.inputs[7].default_value = (*hexcol("#262C32"), 1)
    nt.links.new(mk.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def build_mug(M):
    r, h = MUG_R, MUG_H
    prof = [(0.0, 0.004), (0.030, 0.003), (0.034, 0.0), (0.0375, 0.0015), (0.0395, 0.006)]
    prof += [(r - 0.0012 * (1 - math.sin(math.pi * z / h)), z) for z in np.linspace(0.012, h - 0.004, 16)]
    prof += [(r - 0.0005, h - 0.0012), (r - 0.0022, h), (r - 0.0040, h - 0.0012), (r - 0.0042, h - 0.006), (r - 0.0045, 0.012), (r - 0.010, 0.0085), (0.0, 0.0085)]
    body = lathe_z("mug", prof, 160, M["mug"])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0058, major_segments=64, minor_segments=20, location=(r + 0.012, 0, 0.050), rotation=(math.pi / 2, 0, 0))
    hd = bpy.context.active_object; hd.scale = (0.80, 1.0, 1.15); hd.data.materials.append(M["mug"]); bpy.ops.object.shade_smooth()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    # keep only the outer half of the handle ring (x > r - 0.004)
    bm = bmesh.new(); bm.from_mesh(hd.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x + hd.location.x < r - 0.004], context="VERTS"); bm.to_mesh(hd.data); bm.free()
    bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); hd.select_set(True); bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
    body.location = (0, -R0, 0); return body


def build_mirror(name, M, side=1):
    """framed mirror in a local frame: x along the glass from the hinge, z up; the reflecting face is on the local side*y side. Returns the root empty."""
    root = bpy.data.objects.new(name, None); link(root)
    x0, x1 = 0.010, 0.010 + MW; z0, z1 = 0.012, 0.012 + MH; xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    box(name + "_glass", (MW, 0.004, MH), (xc, -0.002 * side, zc), M["mirror"], root)
    box(name + "_back", (MW + 0.024, 0.006, MH + 0.024), (xc, -0.007 * side, zc), M["frame"], root, 0.0015)
    for (sx, sz, lx, lz) in ((MW + 0.024, 0.012, xc, z0 - 0.006), (MW + 0.024, 0.012, xc, z1 + 0.006), (0.012, MH, x0 - 0.006, zc), (0.012, MH, x1 + 0.006, zc)):
        box(name + "_fr", (sx, 0.010, sz), (lx, -0.001 * side, lz), M["frame"], root, 0.002)
    return root


def place_mirror(root, u, loc=(0, 0, 0)):
    """right-handed frame: local x = u (along the glass), local y = z cross x, z up"""
    root.rotation_mode = "XYZ"; root.location = loc; root.rotation_euler = (0, 0, math.atan2(u[1], u[0]))


SPP = [4]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"
    sc.cycles.max_bounces = 18; sc.cycles.glossy_bounces = 16; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 0.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    sc.render.use_motion_blur = False; sc.render.motion_blur_shutter = 0.5; sc.render.motion_blur_position = "CENTER"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.75
    M = dict(mug=mug_mat(), mirror=mat("mirror", "#EDEFEC", 1.0, 0.0), frame=mat("frame", "#34495E", 0.0, 0.55, bump=0.05, bscale=900),
             hinge=mat("hinge", "#A3A9AD", 1.0, 0.45, bump=0.05, bscale=2000), table=mat("table", "#D8CFBF", 0.0, 0.62, bump=0.08, bscale=40, bdist=0.0006))
    M["mirror"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.90, 0.905, 0.90, 1)   # ~90 % reflectance per bounce
    # table: warm light wood with a soft grain
    nt = M["table"].node_tree; b = nt.nodes["Principled BSDF"]; wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 6; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol("#CDBFA8"), 1); cr.color_ramp.elements[1].color = (*hexcol("#DDD3C2"), 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); tb = bpy.context.active_object; tb.scale = (8, 8, 1); tb.data.materials.append(M["table"])
    mug = build_mug(M)
    mA, mB = build_mirror("mirA", M, 1), build_mirror("mirB", M, -1)
    hinge = []
    for k in range(5):
        z0 = 0.012 + k * MH / 5; bpy.ops.mesh.primitive_cylinder_add(radius=0.0055, depth=MH / 5 - 0.002, vertices=32, location=(0, 0, z0 + MH / 10)); o = bpy.context.active_object; o.data.materials.append(M["hinge"]); bpy.ops.object.shade_smooth(); hinge.append(o)
    # parallel set (shot 4): two mirrors facing each other across the mug, 0.34 m apart
    pA, pB = build_mirror("parA", M, -1), build_mirror("parB", M, 1)
    place_mirror(pA, (0, 1, 0), (-0.17, -R0 - 0.20, 0))          # z x (0,1) = (-1,0): side -1 -> reflecting face towards +x
    place_mirror(pB, (0, 1, 0), (0.17, -R0 - 0.20, 0))           # side +1 -> reflecting face towards -x
    wedge = [mA, mB] + hinge; par = [pA, pB]
    def setvis(root, hide):
        root.hide_render = hide
        for c in root.children: c.hide_render = hide
    # soft 3-point light (not seen in the mirrors: no light shapes in the glass)
    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.visible_glossy = False; return o
    KEY = alight(16, 0.9, (1.0, 0.975, 0.95)); FILL = alight(8, 1.2, (0.94, 0.97, 1.0)); RIM = alight(14, 0.8, (1.0, 1.0, 1.0))
    for o, loc in ((KEY, (-0.65, -0.95, 0.95)), (FILL, (0.95, -0.70, 0.45)), (RIM, (0.05, 0.10, 1.10))):
        o.location = loc; rk.look_at(o, (0, -0.05, 0.08))
    camo = rk.camera(sc, (0, -1, 0.4), (0, 0, 0.1), 24); camo.rotation_mode = "QUATERNION"; camo.data.sensor_fit = "VERTICAL"; camo.data.sensor_height = 24.0
    camo.data.clip_start = 0.005; camo.data.clip_end = 200; camo.data.dof.use_dof = False

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def set_wedge(th):
        uA, uB = mirror_dirs(th); place_mirror(mA, uA); place_mirror(mB, uB)

    def update(t, f):
        k = shot(t); par_on = k == 4
        for r in (mA, mB): setvis(r, par_on)
        for h in hinge: h.hide_render = par_on
        for r in par: setvis(r, not par_on)
        if not par_on:
            # mirror motion blur: keys at the true angles of t -/+ 1/240 s (half of a 180-degree shutter at 60 fps -> shutter 0.5 frame)
            for r in (mA, mB): r.animation_data_clear()
            for df, dt in ((-1, -1 / 120), (0, 0.0), (1, 1 / 120)):
                set_wedge(theta(t + dt))
                for r in (mA, mB): r.keyframe_insert("rotation_euler", frame=f + df)
        (loc, tgt), lens, Nf = cam(t)
        camo.animation_data_clear(); camo.data.lens = lens
        for df, dt in ((-1, -1 / 120), (0, 0.0), (1, 1 / 120)):
            (l_, t_), _, _ = cam(t + dt); camo.location = l_; camo.rotation_quaternion = aim(l_, t_); camo.keyframe_insert("location", frame=f + df); camo.keyframe_insert("rotation_quaternion", frame=f + df)
        camo.data.dof.focus_distance = (V(tgt) - V(loc)).length; camo.data.dof.aperture_fstop = Nf
        sc.cycles.samples = SPP[0]
        sc.frame_set(f)
    return sc, update, dict(cam=camo)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 4; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update, _ = build(res, spp)
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
