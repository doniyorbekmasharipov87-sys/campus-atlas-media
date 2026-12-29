"""WOBBLY SHELF — WHY DOES ONE DIAGONAL MAKE IT RIGID? Campus Atlas Instagram Reel IG-017. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A pine utility shelf (4 posts 40x40 mm on glide feet, front/back rails screwed to the
posts with ONE screw per joint = a hinge, 18 mm birch-ply boards) in a light room against a warm plaster wall. Posts tilt by theta(t)
about their feet (pin-jointed model), rails/boards/objects translate. Option A = one more shelf at 0.94 m; option B = a 30x3 mm flat
steel strap on the back, screwed at the bottom-left and top-right joints. Teal/gold translucent previews of A and B in shot 2.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, alpha=1.0, emit=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*hexcol(h), 1); b.inputs["Emission Strength"].default_value = emit
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood(n, c1, c2, r, scale=9.0, axis="Z", ring=False, bdir="X", dist=6.0):
    """wood: two tones mixed by a distorted band texture along the grain + fine bump"""
    m = mat(n, c1, 0.0, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 1) if axis == "Z" else ((1, 1, 1))
    if axis == "X": mp.inputs["Rotation"].default_value = (0, math.pi / 2, 0)
    if axis == "Y": mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS" if ring else "BANDS"; wv.bands_direction = bdir
    wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = dist; wv.inputs["Detail"].default_value = 3.0; wv.inputs["Detail Scale"].default_value = 1.5
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*hexcol(c1), 1); ramp.color_ramp.elements[1].color = (*hexcol(c2), 1)
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.95
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.0002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def box(name, sx, sy, sz, m, loc=(0, 0, 0), bev=0.002, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: b = o.modifiers.new("bv", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"
    o.data.materials.append(m); return o


def cyl(name, r, d, m, loc=(0, 0, 0), rot=(0, 0, 0), v=48, bev=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=v, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if bev: b = o.modifiers.new("bv", "BEVEL"); b.width = bev; b.segments = 2; b.limit_method = "ANGLE"
    return o


def screw(name, m, mk, loc, face="-y", r=0.0055):
    """pan-head screw with a cross recess; face = direction the head faces"""
    rot = {"-y": (math.pi / 2, 0, 0), "+y": (-math.pi / 2, 0, 0)}[face]; s = -1 if face == "-y" else 1
    h = cyl(name, r, 0.0028, m, (loc[0], loc[1] + s * 0.0014, loc[2]), rot, v=32, bev=0.0012)
    for k, (a, b_) in enumerate(((0.0062, 0.0012), (0.0012, 0.0062))):
        x = box(name + f"x{k}", a, 0.0016, b_, mk, (loc[0], loc[1] + s * 0.0028, loc[2]), bev=0.0); x.parent = h; x.matrix_parent_inverse = h.matrix_world.inverted()
    return h


def parent_keep(o, p): o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); return o


def strap(name, L, m, mk, holes=True):
    """30 x 3 mm flat steel bar along local +x from 0 to L (rounded ends), lying in the local x-z plane (thickness along y)"""
    w, th = 0.030, 0.003; pts = []
    for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 12): pts.append((w / 2 * math.cos(a), w / 2 * math.sin(a)))
    for a in np.linspace(-math.pi / 2, math.pi / 2, 12): pts.append((L + w / 2 * math.cos(a), w / 2 * math.sin(a)))
    bm = bmesh.new(); lo = [bm.verts.new((x, -th / 2, z)) for x, z in pts]; hi = [bm.verts.new((x, th / 2, z)) for x, z in pts]; n = len(pts)
    for i in range(n): j = (i + 1) % n; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    caps = [bm.faces.new(list(reversed(hi))), bm.faces.new(lo)]; bmesh.ops.triangulate(bm, faces=caps)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = link(bpy.data.objects.new(name, me))
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.0006; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = os.environ.get("DNQ", "BALANCED"); sc.cycles.denoising_prefilter = os.environ.get("DNP", "FAST")
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.32
    M = dict(wall=mat("wall", "#D8CFBF", 0.0, 0.70, bump=0.25, bscale=90, bdist=0.0008), floor=wood("floor", "#CDBDA3", "#C2AF92", 0.62, scale=14.0, bdir="Y", dist=3.0),
             skirt=mat("skirt", "#E8E8E3", 0.0, 0.55), pine=wood("pine", "#D9BA88", "#C79F6A", 0.58, scale=38.0, bdir="X", dist=2.5), pineh=wood("pineh", "#D9BA88", "#C79F6A", 0.58, scale=38.0, bdir="Z", dist=2.5), ply=wood("ply", "#E0C79E", "#D0B286", 0.56, scale=22.0, bdir="Y", dist=4.0),
             steel=mat("steel", "#A3A9AD", 1.0, 0.45, bump=0.05, bscale=500), zinc=mat("zinc", "#B9BEC0", 1.0, 0.42), recess=mat("recess", "#3A3F44", 0.6, 0.6),
             glide=mat("glide", "#34495E", 0.0, 0.6), book1=mat("b1", "#34495E", 0.0, 0.62), book2=mat("b2", "#B94B42", 0.0, 0.62), book3=mat("b3", "#E8E8E3", 0.0, 0.6),
             book4=mat("b4", "#328F83", 0.0, 0.62), book5=mat("b5", "#D8A34A", 0.0, 0.62), pages=mat("pg", "#EFEADB", 0.0, 0.7), card=mat("card", "#B89466", 0.0, 0.7, bump=0.1, bscale=200),
             ceramic=mat("cer", "#C9CBC7", 0.0, 0.45), basket=mat("bask", "#A88A62", 0.0, 0.68, bump=0.4, bscale=60, bdist=0.002),
             ghA=mat("ghA", "#328F83", 0.0, 0.5, alpha=0.85, emit=0.35), ghB=mat("ghB", "#D8A34A", 0.0, 0.5, alpha=1.0, emit=0.6))
    # room
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); bpy.context.active_object.data.materials.append(M["floor"])
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, WALL_Y, 3.0), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(M["wall"])
    for (lx, ly, rz) in ((0, -9.0, 0.0), (-3.5, 0.0, math.pi / 2), (3.5, 0.0, math.pi / 2)):
        bpy.ops.mesh.primitive_plane_add(size=14, location=(lx, ly, 3.0), rotation=(math.pi / 2, 0, rz)); bpy.context.active_object.data.materials.append(M["wall"])
    box("skirting", 12, 0.014, 0.08, M["skirt"], (0, WALL_Y - 0.007, 0.04), bev=0.003)
    yF, yB = -D / 2, D / 2                                  # post centre lines (front/back rows)
    rails_y = {"F": yF - POST / 2 - 0.010, "B": yB + POST / 2 + 0.010}   # rails on the outer faces of the posts (20 mm thick)
    # posts: an empty per post at the foot pivot (x0, y, 0); everything of the post is parented to it
    posts = []
    for x0 in (XL, XR):
        for y0 in (yF, yB):
            e = link(bpy.data.objects.new(f"pv{x0:+.1f}{y0:+.2f}", None)); e.location = (x0, y0, 0)
            p = box("post", POST, POST, POST_L - GLIDE, M["pine"], (x0, y0, GLIDE + (POST_L - GLIDE) / 2), bev=0.003, seg=3)
            g = cyl("glide", 0.017, GLIDE, M["glide"], (x0, y0, GLIDE / 2), v=40, bev=0.002)
            parent_keep(p, e); parent_keep(g, e); posts.append(e)
    # levels: front + back rail (45 x 20 mm), board 18 mm on top; each level parented to one empty at (0, 0, h) that translates
    levels = {}

    def make_level(h, key, dresses=()):
        e = link(bpy.data.objects.new("lv" + key, None)); e.location = (0, 0, h); objs = []
        for side, y in rails_y.items():
            r = box(f"rail{key}{side}", W + POST, 0.020, 0.045, M["pineh"], (0, y, h), bev=0.002, seg=2); objs.append(r)
            for x0 in (XL, XR):
                face = "-y" if side == "F" else "+y"; yy = y - 0.010 if side == "F" else y + 0.010
                objs.append(screw(f"sc{key}{side}{x0:+.1f}", M["zinc"], M["recess"], (x0, yy, h), face))
        bt = h + 0.0225; b = box("board" + key, W - POST - 0.012, D + POST + 0.040, 0.018, M["ply"], (0, 0, bt + 0.009), bev=0.0015); objs.append(b)
        for o in objs: parent_keep(o, e)
        for f in dresses: [parent_keep(o, e) for o in f(bt + 0.018)]
        levels[key] = e; return e

    def books(z):
        out, x = [], -0.335
        for k, (w_, hgt, mk) in enumerate(((0.032, 0.235, "book1"), (0.026, 0.215, "book3"), (0.040, 0.250, "book2"), (0.022, 0.205, "book4"), (0.030, 0.228, "book5"), (0.028, 0.240, "book1"))):
            out.append(box(f"bk{k}", w_, 0.165, hgt, M[mk], (x + w_ / 2, -0.02, z + hgt / 2), bev=0.003, seg=3))
            out.append(box(f"bp{k}", w_ - 0.004, 0.006, hgt - 0.012, M["pages"], (x + w_ / 2, -0.02 + 0.083, z + hgt / 2), bev=0.0))
            x += w_ + 0.002
        tb = box("bkLean", 0.030, 0.17, 0.225, M["book4"], (x + 0.06, -0.02, z + 0.111), bev=0.003, seg=3); tb.rotation_euler = (0, math.radians(-14), 0); out.append(tb)
        return out

    def boxcard(z):
        o = box("cbox", 0.26, 0.24, 0.19, M["card"], (0.215, 0.0, z + 0.095), bev=0.004, seg=3)
        l = box("cboxlid", 0.265, 0.245, 0.012, M["card"], (0.215, 0.0, z + 0.196), bev=0.003); return [o, l]

    def vase(z):
        prof = [(0.0, 0.0), (0.045, 0.0), (0.060, 0.05), (0.064, 0.10), (0.052, 0.16), (0.034, 0.20), (0.036, 0.215), (0.030, 0.22), (0.0, 0.22)]
        bm = bmesh.new(); segs = 64; ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs; ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), zz)) for r, zz in prof])
        for k in range(segs):
            A, B = ring[k], ring[(k + 1) % segs]
            for i in range(len(prof) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        me = bpy.data.meshes.new("vase"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(M["ceramic"]); o = link(bpy.data.objects.new("vase", me)); o.location = (-0.24, 0.02, z)
        b2 = box("bkflat", 0.20, 0.15, 0.030, M["book2"], (0.05, 0.0, z + 0.015), bev=0.003, seg=3)
        b3 = box("bkflat2", 0.18, 0.14, 0.026, M["book3"], (0.055, 0.0, z + 0.043), bev=0.003, seg=3)
        return [o, b2, b3]

    def basket(z):
        o = box("basket", 0.28, 0.26, 0.15, M["basket"], (0.21, -0.005, z + 0.075), bev=0.012, seg=3); return [o]

    make_level(LEVELS[0], "0", (basket,)); make_level(LEVELS[1], "1", (boxcard,)); make_level(LEVELS[2], "2", (books,)); make_level(LEVELS[3], "3", (vase,))
    make_level(H_A, "A")
    # option B: steel diagonal on the back, from the bottom-left joint (XL, H0) to the top-right joint (XR, HTOP), screwed through the rails
    yS = rails_y["B"] + 0.010 + 0.0016
    L_d = math.hypot(W, H); ang = math.atan2(H, W)
    st = strap("diag", L_d, M["steel"], M["recess"]); st.location = (XL, yS, H0); st.rotation_euler = (0, -ang, 0)
    dscrews = [screw("dsc0", M["zinc"], M["recess"], (XL, yS + 0.0016, H0), "+y"), screw("dsc1", M["zinc"], M["recess"], (XR, yS + 0.0016, HTOP), "+y")]
    # previews (shot 2): teal shelf A and gold diagonal B, hovering in front of the shelf
    gA = box("ghostA", W + POST + 0.02, 0.05, 0.05, M["ghA"], (0, 0, 0), bev=0.006, seg=3)
    gB = strap("ghostB", L_d, M["ghB"], M["ghB"]); gB.scale = (1, 6, 1.2)
    # soft 3-point light: key upper left, fill right, rim behind/top
    def alight(energy, size, col, off, tgt):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.location = V(off); rk.look_at(o, tgt); return o
    alight(400, 2.2, (1.0, 0.97, 0.93), (-2.2, -2.6, 3.0), (0, 0, 1.0)); alight(150, 3.0, (0.93, 0.96, 1.0), (2.6, -2.2, 1.6), (0, 0, 0.9))
    alight(140, 1.6, (1.0, 1.0, 1.0), (0.6, 0.35, 2.9), (0, 0, 1.2))
    cam = rk.camera(sc, (0, -4, 1.2), (0, 0, 1.0), 35); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 40; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def set_hide(objs, h):
        for o in objs:
            o.hide_render = h
            for c in o.children_recursive: c.hide_render = h

    def update(t, f):
        th = theta(t)
        for e in posts: e.rotation_euler = (0, th, 0)
        for key, e in levels.items():
            hh = H_A if key == "A" else LEVELS[int(key)]; e.location = (hh * math.sin(th), 0, hh * math.cos(th))
        set_hide([levels["A"]], not opt_A(t)); set_hide([st] + dscrews, not diag_on(t))
        g = ghosts(t); set_hide([gA, gB], not g)
        if g:
            pa = smooth((t - GA_T + 0.05) / 0.30); pb = smooth((t - GB_T + 0.05) / 0.30)
            gA.location = (0, -D / 2 - 0.10, H_A + th * 0); gA.scale = (max(1e-3, pa), 1, 1)
            x0, z0 = post_pt(XL, H0, th); x1, z1 = post_pt(XR, HTOP, th)
            Lc = math.hypot(x1 - x0, z1 - z0); gB.location = (x0, -D / 2 - 0.085, z0); gB.rotation_euler = (0, -math.atan2(z1 - z0, x1 - x0), 0); gB.scale = (max(1e-3, pb) * Lc / L_d, 6, 1.2)
            gA.hide_render = pa <= 0.001; gB.hide_render = pb <= 0.001
        loc, tgt, lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = fs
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
