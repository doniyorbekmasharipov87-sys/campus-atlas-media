"""A LIGHT BALL ON A HEAVY BALL — CAN IT BOUNCE HIGHER THAN IT FELL? Campus Atlas Instagram Reel IG-015. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A size-7 basketball (pebbled leather-look rubber, 8 panels, black seams) with a tennis ball
(felt, white rubber seam) stacked on top, dropped from 1 m onto a matte maple sports-hall floor, in front of a plaster wall with an 8 m height
board. Ball heights and contact squash come from motion.py (ideal spring contacts, measured from the simulation, never hand-keyed).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix

FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, coat=0.0, sheen=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.45
    if sheen: b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.6
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def node(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k == "op": n.operation = v
        elif k == "dt": n.data_type = v
        else: n.inputs[k].default_value = v
    return n


def basketball_mat():
    """orange-brown pebbled rubber; seams = black grooves on the equator, one meridian and two 'C' curves (small circles at |y| = 0.64 R)"""
    m = mat("bball", "#B65A2B", 0.0, 0.62); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); nrm = node(nt, "ShaderNodeVectorMath", op="NORMALIZE"); L(tc.outputs["Object"], nrm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(nrm.outputs["Vector"], sep.inputs[0])
    ax = node(nt, "ShaderNodeMath", op="ABSOLUTE"); L(sep.outputs["X"], ax.inputs[0])
    az = node(nt, "ShaderNodeMath", op="ABSOLUTE"); L(sep.outputs["Z"], az.inputs[0])
    ay = node(nt, "ShaderNodeMath", op="ABSOLUTE"); L(sep.outputs["Y"], ay.inputs[0])
    cy = node(nt, "ShaderNodeMath", op="SUBTRACT"); L(ay.outputs[0], cy.inputs[0]); cy.inputs[1].default_value = 0.64
    acy = node(nt, "ShaderNodeMath", op="ABSOLUTE"); L(cy.outputs[0], acy.inputs[0])
    # the C seams only exist away from the meridian band they meet (keep them as rings around +-y)
    m1 = node(nt, "ShaderNodeMath", op="MINIMUM"); L(ax.outputs[0], m1.inputs[0]); L(az.outputs[0], m1.inputs[1])
    m2 = node(nt, "ShaderNodeMath", op="MINIMUM"); L(m1.outputs[0], m2.inputs[0]); L(acy.outputs[0], m2.inputs[1])
    seam = node(nt, "ShaderNodeMapRange"); L(m2.outputs[0], seam.inputs["Value"]); seam.inputs["From Min"].default_value = 0.020; seam.inputs["From Max"].default_value = 0.030
    seam.inputs["To Min"].default_value = 1.0; seam.inputs["To Max"].default_value = 0.0
    # pebble texture
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "SMOOTH_F1"; vo.inputs["Scale"].default_value = 330.0; L(tc.outputs["Object"], vo.inputs["Vector"])
    hv = node(nt, "ShaderNodeMath", op="MULTIPLY"); L(vo.outputs["Distance"], hv.inputs[0]); hv.inputs[1].default_value = 1.0
    nseam = node(nt, "ShaderNodeMath", op="SUBTRACT"); nseam.inputs[0].default_value = 1.0; L(seam.outputs[0], nseam.inputs[1])
    hh = node(nt, "ShaderNodeMath", op="MULTIPLY"); L(hv.outputs[0], hh.inputs[0]); L(nseam.outputs[0], hh.inputs[1])
    groove = node(nt, "ShaderNodeMath", op="MULTIPLY"); L(seam.outputs[0], groove.inputs[0]); groove.inputs[1].default_value = -1.2
    hsum = node(nt, "ShaderNodeMath", op="ADD"); L(hh.outputs[0], hsum.inputs[0]); L(groove.outputs[0], hsum.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.0012; L(hsum.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    # colour: slight panel-to-panel tone variation + black seams
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; L(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol("#A54F25"), 1); cr.color_ramp.elements[1].color = (*hexcol("#C0652F"), 1); L(nz.outputs["Fac"], cr.inputs[0])
    mix = node(nt, "ShaderNodeMix", dt="RGBA"); L(seam.outputs[0], mix.inputs["Factor"]); L(cr.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = (*hexcol("#1E1F21"), 1)
    L(mix.outputs[2], b.inputs["Base Color"])
    rr = node(nt, "ShaderNodeMapRange"); L(seam.outputs[0], rr.inputs["Value"]); rr.inputs["To Min"].default_value = 0.60; rr.inputs["To Max"].default_value = 0.50; L(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def wood_mat():
    """matte maple planks (sports-hall floor), plank seams and grain"""
    m = mat("floor", "#C9A57A", 0.0, 0.5); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0); L(tc.outputs["Object"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.0012; br.offset = 0.37; br.inputs["Brick Width"].default_value = 1.6; br.inputs["Row Height"].default_value = 0.075
    br.inputs["Color1"].default_value = (*hexcol("#CFA978"), 1); br.inputs["Color2"].default_value = (*hexcol("#C49E6E"), 1); br.inputs["Mortar"].default_value = (*hexcol("#8E6E4C"), 1)
    L(mp.outputs["Vector"], br.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3.0; wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], wv.inputs["Vector"])
    mx = node(nt, "ShaderNodeMix", dt="RGBA", Factor=0.12); mx.blend_type = "MULTIPLY"; L(br.outputs["Color"], mx.inputs[6]); L(wv.outputs["Color"], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.001; L(br.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.12; b.inputs["Coat Roughness"].default_value = 0.35
    return m


def sphere(name, r, m, segs=128, rings=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=segs, ring_count=rings); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def tennis_seam(r, m, a=0.72):
    """classic tennis-ball seam curve on a sphere: x = a cos t + b cos 3t, y = a sin t - b sin 3t, z = 2 sqrt(ab) sin 2t (a + b = 1)"""
    b_ = 1 - a; cu = bpy.data.curves.new("seam", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * 0.055; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); N = 400; sp.points.add(N - 1)
    for i in range(N):
        t = 2 * math.pi * i / N; p = V((a * math.cos(t) + b_ * math.cos(3 * t), a * math.sin(t) - b_ * math.sin(3 * t), 2 * math.sqrt(a * b_) * math.sin(2 * t))) * (r * 0.985)
        sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = True; o = link(bpy.data.objects.new("seam", cu)); o.data.materials.append(m); return o


def text_obj(name, s, size, m, loc):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = "LEFT"; cu.align_y = "CENTER"; cu.extrude = 0.0015
    try: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(m); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); return o


def box(name, cx, cy, cz, sx, sy, sz, m, bev=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz)); o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, sz)
    o.data.materials.append(m)
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2
    return o


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.75
    Mt = dict(wall=mat("wall", "#E8E8E3", 0.0, 0.68, bump=0.2, bscale=60, bdist=0.0009), board=mat("board", "#D8CFBF", 0.0, 0.62, bump=0.05, bscale=200),
              ink=mat("ink", "#262C32", 0.0, 0.55), blue=mat("blue", "#34495E", 0.0, 0.6), skirt=mat("skirt", "#C9CBC7", 0.0, 0.6),
              felt=mat("felt", "#9DBB12", 0.0, 0.70, bump=0.9, bscale=900, bdist=0.0006, sheen=0.35), seam=mat("tseam", "#ECEBE4", 0.0, 0.6),
              pp=mat("ppball", "#F1EFE8", 0.0, 0.5), gold=mat("goldm", "#D8A34A", 0.0, 0.55))
    # floor + court line + wall + skirting
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0)); fl = bpy.context.active_object; fl.data.materials.append(wood_mat())
    box("line", 0, 0.32, 0.0004, 8, 0.05, 0.0008, Mt["blue"])
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, WALL_Y, 7.0), rotation=(math.pi / 2, 0, 0)); w = bpy.context.active_object; w.data.materials.append(Mt["wall"])
    box("skirt", 0, WALL_Y - 0.008, 0.05, 8, 0.016, 0.10, Mt["skirt"], 0.002)
    # height board: 0 .. 8.2 m, ticks every 0.1 m, numbers every 1 m (also a 0.5 m mark)
    bx = BOARD_X; by = WALL_Y - 0.012
    box("board", bx, by, 4.1, 0.26, 0.018, 8.2, Mt["board"], 0.003)
    for k in range(0, 83):
        z = k * 0.1; big = k % 10 == 0; mid = k % 5 == 0
        L_ = 0.13 if big else (0.085 if mid else 0.05); h_ = 0.012 if big else 0.006
        box(f"tk{k}", bx + 0.13 - L_ / 2, by - 0.011, max(z, h_ / 2 + 0.11 if k == 0 else z), L_, 0.004, h_, Mt["ink"])
    for k in range(1, 9):
        text_obj(f"n{k}", f"{k} m", 0.085, Mt["ink"], (bx - 0.115, by - 0.011, k * 1.0 + 0.055))
    # balls
    BB = sphere("basketball", RB, basketball_mat()); BB.rotation_mode = "XYZ"
    TB = bpy.data.objects.new("tennis", None); link(TB)
    tb = sphere("tennis_body", RT, Mt["felt"], 96, 48); tb.parent = TB
    ts = tennis_seam(RT, Mt["seam"]); ts.parent = TB
    TB.rotation_euler = (0.5, 0.25, 0.9)
    PP = sphere("pingpong", RP, Mt["pp"], 64, 32)
    BB.rotation_euler = (0.35, 0.0, 0.55)
    # soft 3-point light that follows the camera target height (key upper left, fill right, rim top-back)
    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.visible_camera = False; o.visible_glossy = False; return o
    LK = [(alight(420, 3.0, (1.0, 0.96, 0.91)), (-2.2, -3.0, 2.2)), (alight(170, 3.6, (0.93, 0.96, 1.0)), (2.8, -2.6, 0.7)),
          (alight(70, 1.4, (1.0, 1.0, 1.0)), (0.6, 0.30, 2.0))]
    cam = rk.camera(sc, (0, -2, 1.0), (0, 0, 0.5), 50); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 40; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def place(o, c, r, sq, base):
        """sphere of radius r with contact compression sq against a support at height base (below): flattened, volume kept"""
        s = (r - sq / 2) / r if sq > 0 else 1.0; q = 1 / math.sqrt(s)
        o.scale = (q, q, s); o.location = (c[0], c[1], (base + r * s) if sq > 0 else c[2])

    def update(t, f):
        st = balls(t)
        BB.hide_render = not st["show_bb"]
        place(BB, st["bb"], RB, st["sq_b"], 0.0)
        top_b = BB.location.z + RB * BB.scale.z
        if st["sq_t"] > 0 and st["show_bb"]: place(TB, st["tb"], RT, st["sq_t"], top_b)
        elif st["sq_t"] > 0: place(TB, st["tb"], RT, st["sq_t"], 0.0)
        else: TB.scale = (1, 1, 1); TB.location = st["tb"]
        PP.hide_render = st["pp"] is None
        if st["pp"] is not None: PP.location = st["pp"]
        (loc, tgt), lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = fs
        zt = max(0.5, tgt[2]); wide = shot(t) == 5
        for i_, (o, off) in enumerate(LK):
            k_ = 2.2 if wide else 1.0; o.location = V((off[0] * k_, off[1] * k_, off[2] * (1.6 if wide else 1.0) + zt)); rk.look_at(o, (0, 0, zt))
            o.data.size = (3.0, 3.6, 1.4)[i_] * (2.5 if wide else 1.0); o.data.energy = (420, 170, 70)[i_] * (4.0 if wide else 1.0) * (0.0 if (wide and i_ == 2) else 1.0)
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
