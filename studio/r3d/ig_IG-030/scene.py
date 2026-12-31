"""THE POOL LOOKS SHALLOW — HOW DEEP IS IT REALLY? — Campus Atlas Instagram Reel IG-030. Real 3D, Blender Cycles 5.3.1, NATIVE 1080x1920.
A tiled outdoor pool (7 x 4 m, water 2.0 m deep) with a stone coping, a steel ladder, a dark-blue floor lane line and a striped measuring
pole (25 cm stripes). The water surface is a real refracting interface (IOR 1.333) with gentle travelling ripples, so every 'squashed'
or 'raised' look in the hero shots is real ray-traced refraction, not a drawn effect. Cutaway shots: the same pool cut at y = 0, seen
straight through the flat cut face of the water (perpendicular view = no distortion = true depth).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix

X0, X1, Y0, Y1 = -3.5, 3.5, -2.0, 2.0
ZD = 0.15                       # deck / coping top


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def bsdf(m): return m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal=0.0, r=0.5, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r); b = bsdf(m)
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def tile_mat(name, tile_hex, grout_hex, size, grout=0.045, rough=0.45, jitter=0.05, offset=(0.5, 0.5, 0.5), stagger=False):
    """procedural square tiles from world position: grout where any varying axis is near a grid line; per-tile colour jitter"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sc = nt.nodes.new("ShaderNodeVectorMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = (1 / size,) * 3; L(geo.outputs["Position"], sc.inputs[0])
    of = nt.nodes.new("ShaderNodeVectorMath"); of.operation = "ADD"; of.inputs[1].default_value = offset; L(sc.outputs[0], of.inputs[0])
    if stagger:      # running bond along x for deck slabs
        sp0 = nt.nodes.new("ShaderNodeSeparateXYZ"); L(of.outputs[0], sp0.inputs[0])
        fy = nt.nodes.new("ShaderNodeMath"); fy.operation = "FLOOR"; L(sp0.outputs[1], fy.inputs[0])
        md = nt.nodes.new("ShaderNodeMath"); md.operation = "MULTIPLY"; md.inputs[1].default_value = 0.5; L(fy.outputs[0], md.inputs[0])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; L(sp0.outputs[0], ad.inputs[0]); L(md.outputs[0], ad.inputs[1])
        cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(ad.outputs[0], cb.inputs[0]); L(sp0.outputs[1], cb.inputs[1]); L(sp0.outputs[2], cb.inputs[2]); src = cb.outputs[0]
    else: src = of.outputs[0]
    h = nt.nodes.new("ShaderNodeVectorMath"); h.operation = "ADD"; h.inputs[1].default_value = (0.5, 0.5, 0.5); L(src, h.inputs[0])
    fr = nt.nodes.new("ShaderNodeVectorMath"); fr.operation = "FRACTION"; L(h.outputs[0], fr.inputs[0])
    sb = nt.nodes.new("ShaderNodeVectorMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = (0.5, 0.5, 0.5); L(fr.outputs[0], sb.inputs[0])
    ab = nt.nodes.new("ShaderNodeVectorMath"); ab.operation = "ABSOLUTE"; L(sb.outputs[0], ab.inputs[0])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(ab.outputs[0], sp.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MINIMUM"; L(sp.outputs[0], m1.inputs[0]); L(sp.outputs[1], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MINIMUM"; L(m1.outputs[0], m2.inputs[0]); L(sp.outputs[2], m2.inputs[1])
    gr = nt.nodes.new("ShaderNodeMapRange"); gr.inputs[1].default_value = grout * 0.55; gr.inputs[2].default_value = grout; L(m2.outputs[0], gr.inputs[0])   # 0 grout -> 1 tile
    fl = nt.nodes.new("ShaderNodeVectorMath"); fl.operation = "FLOOR"; L(src, fl.inputs[0])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"; L(fl.outputs[0], wn.inputs["Vector"])
    jt = nt.nodes.new("ShaderNodeMapRange"); jt.inputs[3].default_value = 1 - jitter; jt.inputs[4].default_value = 1 + jitter; L(wn.outputs["Value"], jt.inputs[0])
    tc = nt.nodes.new("ShaderNodeMix"); tc.data_type = "RGBA"; tc.blend_type = "MULTIPLY"; tc.inputs[0].default_value = 1.0
    tc.inputs[6].default_value = (*hexcol(tile_hex), 1); cj = nt.nodes.new("ShaderNodeCombineXYZ"); [L(jt.outputs[0], cj.inputs[i]) for i in range(3)]; L(cj.outputs[0], tc.inputs[7])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexcol(grout_hex), 1); L(gr.outputs[0], mx.inputs[0]); L(tc.outputs[2], mx.inputs[7])
    L(mx.outputs[2], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.70; rr.inputs[4].default_value = rough; L(gr.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.002; L(gr.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def box(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.active_object
    o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(scale=True); o.name = name; o.data.materials.append(m)
    if bevel: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
    return o


def water_side_mat():
    """the water body's side/bottom faces sit 1 mm inside the tiles: pure pass-through (no refraction, no false total internal
    reflection) that still carries the same absorption volume"""
    m = bpy.data.materials.new("water_side"); m.use_nodes = True; nt = m.node_tree; out = nt.nodes["Material Output"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(tr.outputs[0], out.inputs["Surface"])
    va = nt.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (0.50, 0.84, 0.86, 1); va.inputs["Density"].default_value = 0.22
    nt.links.new(va.outputs[0], out.inputs["Volume"]); return m


def water_mat(name, cut=False):
    """clear water (IOR 1.333, faint blue-green transmission tint); shadow and diffuse rays pass straight through so the tiles under
    the water are lit without (disabled) caustics"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = N_W; b.inputs["Roughness"].default_value = 0.0 if not cut else 0.02
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L(lp.outputs["Is Shadow Ray"], mx.inputs[0]); L(lp.outputs["Is Diffuse Ray"], mx.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (1, 1, 1, 1)
    va = nt.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (0.50, 0.84, 0.86, 1); va.inputs["Density"].default_value = 0.22
    L(va.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    ms = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes["Material Output"]
    L(mx.outputs[0], ms.inputs[0]); L(b.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2]); L(ms.outputs[0], out.inputs["Surface"])
    return m


def surface_mesh(name, y0, nx=280, ny=None):
    """closed water body: rippled top grid (vertices 0..NT-1, updated per frame) + flat sides/bottom 1 mm inside the tiles.
    Material slot 0 = water surface, slot 1 = cut face (y = y0 side when y0 = 0)"""
    ny = ny or max(4, int(round((Y1 - y0) / 0.025)))
    e = 0.001; xa, xb, ya, yb, zb = X0 + e, X1 - e, (y0 + e if y0 < 0 else y0), Y1 - e, -DEPTH + e
    xs = np.linspace(xa, xb, nx + 1); ys = np.linspace(ya, yb, ny + 1)
    vv = [(x, y, 0.0) for y in ys for x in xs]; NT = len(vv)
    vid = lambda i, j: j * (nx + 1) + i
    ff = [(vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)) for j in range(ny) for i in range(nx)]
    b0 = NT; vv += [(xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)]
    ff.append((b0 + 3, b0 + 2, b0 + 1, b0))                                               # bottom
    ff.append(tuple([b0, b0 + 1] + [vid(i, 0) for i in range(nx, -1, -1)]))               # south (y = ya) side
    ff.append(tuple([b0 + 2, b0 + 3] + [vid(i, ny) for i in range(nx + 1)]))               # north
    ff.append(tuple([b0 + 1, b0 + 2] + [vid(nx, j) for j in range(ny, -1, -1)]))           # east
    ff.append(tuple([b0 + 3, b0] + [vid(0, j) for j in range(ny + 1)]))                    # west
    me = bpy.data.meshes.new(name); me.from_pydata(vv, [], ff); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for k, p in enumerate(me.polygons):
        p.use_smooth = k < nx * ny
        p.material_index = 0 if k < nx * ny else (1 if (k == nx * ny + 1 and y0 >= 0) else 2)   # sides/bottom: pass-through
    o = link(bpy.data.objects.new(name, me)); o["XY"] = [list(map(float, xs)), list(map(float, ys))]; o["NT"] = NT
    return o


def text_obj(txt, size, m, loc, rot=(0, 0, 0), extrude=0.002):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.size = size; cu.extrude = extrude; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = link(bpy.data.objects.new("txt", cu)); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); return o


SPP = [2]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = True
    sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 8; sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 0.5
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.06; sc.cycles.denoising_quality = "BALANCED"; sc.cycles.denoising_use_gpu = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    wnt = sc.world.node_tree; bg = wnt.nodes["Background"]; bg.inputs[1].default_value = 0.95
    tcw = wnt.nodes.new("ShaderNodeTexCoord"); spw = wnt.nodes.new("ShaderNodeSeparateXYZ"); wnt.links.new(tcw.outputs["Generated"], spw.inputs[0])
    crw = wnt.nodes.new("ShaderNodeValToRGB"); crw.color_ramp.elements[0].position = 0.0; crw.color_ramp.elements[0].color = (*hexcol("#E8E8E3"), 1)
    crw.color_ramp.elements[1].position = 0.75; crw.color_ramp.elements[1].color = (*hexcol("#A9BFCF"), 1)
    wnt.links.new(spw.outputs[2], crw.inputs[0]); wnt.links.new(crw.outputs[0], bg.inputs[0])
    # ---- materials
    WALL = tile_mat("pool_tile", "#C6D9DC", "#A3A9AD", 0.10, grout=0.05, rough=0.45, jitter=0.05)
    LANE = tile_mat("lane_tile", "#34495E", "#5B6B78", 0.10, grout=0.05, rough=0.45, jitter=0.06)
    DECK = tile_mat("deck_slab", "#D8CFBF", "#B8AE9E", 0.40, grout=0.012, rough=0.66, jitter=0.04, stagger=True)
    COPE = mat("coping", "#E3DDD0", 0, 0.62, bump=0.08, bscale=180, bdist=0.0006)
    CONC = mat("concrete", "#C9CBC7", 0, 0.68, bump=0.12, bscale=60, bdist=0.001)
    SOIL = mat("soil", "#A89580", 0, 0.70, bump=0.25, bscale=40, bdist=0.002)
    STEEL = mat("steel", "#A3A9AD", 1.0, 0.45)
    WAT = water_mat("water"); WCUT = water_mat("water_cut", cut=True)
    SIGN = mat("sign_tile", "#F2F1EC", 0, 0.45); INKM = mat("sign_ink", "#34495E", 0, 0.5)
    BASE = mat("pole_base", "#34495E", 0, 0.55)
    # pole stripes from world z: white / teal every 25 cm from the floor, gold cap
    POLE = bpy.data.materials.new("pole"); POLE.use_nodes = True; nt = POLE.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    geo = nt.nodes.new("ShaderNodeNewGeometry"); spz = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], spz.inputs[0])
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "MULTIPLY_ADD"; a1.inputs[1].default_value = 4.0; a1.inputs[2].default_value = DEPTH * 4.0; L(spz.outputs[2], a1.inputs[0])
    fm = nt.nodes.new("ShaderNodeMath"); fm.operation = "FLOORED_MODULO"; fm.inputs[1].default_value = 2.0; L(a1.outputs[0], fm.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = 1.0; L(fm.outputs[0], st.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexcol("#F2F1EC"), 1); mx.inputs[7].default_value = (*hexcol("#328F83"), 1); L(st.outputs[0], mx.inputs[0])
    L(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.5
    CAP = mat("pole_cap", "#D8A34A", 0, 0.5)
    # ---- pool shell (tiled), lane line, walls thickness 0.25 m, coping, deck, soil (cutaway shows the section)
    def shell(tag, ymin):
        objs = []
        yc0 = max(Y0, ymin)
        objs.append(box("floor" + tag, X0 - 0.25, X1 + 0.25, max(Y0 - 0.25, ymin), Y1 + 0.25, -DEPTH - 0.30, -DEPTH, WALL))
        objs.append(box("lane" + tag, -2.9, 2.9, max(0.75, ymin), 1.05, -DEPTH, -DEPTH + 0.0015, LANE))
        objs.append(box("wallE" + tag, X1, X1 + 0.25, max(Y0 - 0.25, ymin), Y1 + 0.25, -DEPTH - 0.01, ZD - 0.06, WALL))
        objs.append(box("wallW" + tag, X0 - 0.25, X0, max(Y0 - 0.25, ymin), Y1 + 0.25, -DEPTH - 0.01, ZD - 0.06, WALL))
        objs.append(box("wallN" + tag, X0 - 0.25, X1 + 0.25, Y1, Y1 + 0.25, -DEPTH - 0.01, ZD - 0.06, WALL))
        if ymin <= Y0: objs.append(box("wallS" + tag, X0 - 0.25, X1 + 0.25, Y0 - 0.25, Y0, -DEPTH - 0.01, ZD - 0.06, WALL))
        # coping ring (rounded stone) overhanging 3 cm
        for nm, a in (("cN", (X0 - 0.33, X1 + 0.33, Y1 - 0.03, Y1 + 0.33)), ("cE", (X1 - 0.03, X1 + 0.33, max(Y0 - 0.33, ymin), Y1 + 0.33)), ("cW", (X0 - 0.33, X0 + 0.03, max(Y0 - 0.33, ymin), Y1 + 0.33))) + ((("cS", (X0 - 0.33, X1 + 0.33, Y0 - 0.33, Y0 + 0.03)),) if ymin <= Y0 else ()):
            objs.append(box(nm + tag, a[0], a[1], a[2], a[3], ZD - 0.06, ZD, COPE, bevel=0.012))
        # deck slabs around
        for nm, a in (("dN", (-9, 9, Y1 + 0.33, 9)), ("dE", (X1 + 0.33, 9, max(-9, ymin), Y1 + 0.33)), ("dW", (-9, X0 - 0.33, max(-9, ymin), Y1 + 0.33))) + ((("dS", (-9, 9, -9, Y0 - 0.33)),) if ymin <= Y0 else ()):
            objs.append(box(nm + tag, a[0], a[1], a[2], a[3], ZD - 0.12, ZD - 0.002, DECK))
        return objs
    full = shell("", -99); half = shell("_h", 0.0)
    # soil + concrete section (only visible in the cutaway): blocks around the shell for y >= 0
    sect = [box("soilW", -9, X0 - 0.25, 0.0, 9, -3.2, ZD - 0.12, SOIL), box("soilE", X1 + 0.25, 9, 0.0, 9, -3.2, ZD - 0.12, SOIL),
            box("soilB", X0 - 0.25, X1 + 0.25, 0.0, 9, -3.2, -DEPTH - 0.30, SOIL), box("soilN", X0 - 0.25, X1 + 0.25, Y1 + 0.25, 9, -DEPTH - 0.30, ZD - 0.12, SOIL)]
    # thin concrete skin on the cut faces of the shell so the section reads as structure
    sect += [box("cfW", X0 - 0.25, X0 - 0.002, -0.004, 0.0, -DEPTH - 0.30, ZD - 0.06, CONC), box("cfE", X1 + 0.002, X1 + 0.25, -0.004, 0.0, -DEPTH - 0.30, ZD - 0.06, CONC),
             box("cfB", X0 - 0.25, X1 + 0.25, -0.004, 0.0, -DEPTH - 0.30, -DEPTH - 0.002, CONC)]
    # water surfaces + cut face
    surf = surface_mesh("water", Y0); surf.data.materials.append(WAT); surf.data.materials.append(WCUT); WS = water_side_mat(); surf.data.materials.append(WS)
    surf_h = surface_mesh("water_h", 0.0); surf_h.data.materials.append(WAT); surf_h.data.materials.append(WCUT); surf_h.data.materials.append(WS)
    cf = surf_h
    # measuring pole on a weighted base
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.025, vertices=64, location=(PX, PY, -DEPTH + 0.0125)); pb = bpy.context.active_object; pb.data.materials.append(BASE)
    bv = pb.modifiers.new("bv", "BEVEL"); bv.width = 0.006; bv.segments = 3
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=DEPTH + 0.5, vertices=48, location=(PX, PY, (0.5 - DEPTH) / 2)); po = bpy.context.active_object; po.data.materials.append(POLE)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(PX, PY, 0.5), segments=32, ring_count=16); cap = bpy.context.active_object; cap.data.materials.append(CAP); bpy.ops.object.shade_smooth()
    # steel ladder at the east end (y = +1.0 .. +1.5): rails from the water down 1.2 m, curving over the coping
    def rail(y):
        cu = bpy.data.curves.new("rail", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.021; cu.bevel_resolution = 6; cu.use_fill_caps = True
        sp = cu.splines.new("BEZIER"); pts = [(X1 - 0.09, y, -1.25), (X1 - 0.09, y, ZD + 0.35), (X1 + 0.20, y, ZD + 0.62), (X1 + 0.45, y, ZD)]
        sp.bezier_points.add(len(pts) - 1)
        for bpt, p in zip(sp.bezier_points, pts): bpt.co = p; bpt.handle_left_type = bpt.handle_right_type = "AUTO"
        o = link(bpy.data.objects.new("rail", cu)); o.data.materials.append(STEEL); return o
    rails = [rail(1.0), rail(1.5)]
    for z in (-0.30, -0.62, -0.94): rails.append(box("step", X1 - 0.16, X1 - 0.02, 1.0, 1.5, z - 0.012, z + 0.012, STEEL, bevel=0.004))
    # depth sign on the near coping: white tile + '2.0 m' (dark-blue relief), facing up
    sx, sy = -2.45, Y0 - 0.17
    box("sign", sx - 0.17, sx + 0.17, sy - 0.10, sy + 0.10, ZD - 0.004, ZD + 0.006, SIGN, bevel=0.004)
    text_obj("2.0 m", 0.11, INKM, (sx, sy, ZD + 0.006), rot=(0, 0, 0), extrude=0.0015)
    # ---- light: soft sun from the upper left + sky + fill
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 3.2; sd.angle = math.radians(9); sd.color = (1.0, 0.975, 0.94)
    so = link(bpy.data.objects.new("sun", sd)); so.rotation_euler = (math.radians(38), math.radians(-14), math.radians(-35))
    fill = rk.area_light(sc, (2.5, -6.0, 3.5), 900, 6.0, (0, 0, -1)); fill.data.color = (0.93, 0.96, 1.0); fill.visible_glossy = False; fill.visible_transmission = False
    rim = rk.area_light(sc, (-1.0, 7.0, 4.0), 600, 5.0, (0, 0, -1)); rim.visible_glossy = False; rim.visible_transmission = False
    camo = rk.camera(sc, (0, -5, 1), (0, 0, 0), 24); camo.rotation_mode = "QUATERNION"; camo.data.sensor_fit = "VERTICAL"; camo.data.sensor_height = 24.0
    camo.data.clip_start = 0.02; camo.data.clip_end = 200

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); up = V((0, 0, 1)) if abs(zc_.z) < 0.999 else V((0, 1, 0))
        xc = up.cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def set_surface(o, t):
        xs, ys = o["XY"]; X, Y = np.meshgrid(np.array(xs), np.array(ys)); Z = ripple(X, Y, t)
        co = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co)
        co[:o["NT"] * 3] = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(np.float32).ravel()
        o.data.vertices.foreach_set("co", co); o.data.update()

    def update(t, f):
        cm = cut_mode(t)
        for o in full: o.hide_render = cm
        for o in half + sect: o.hide_render = not cm
        surf.hide_render = cm; surf_h.hide_render = not cm
        set_surface(surf_h if cm else surf, t)
        loc, tgt, lens = cam_at(t)
        camo.data.lens = lens; camo.location = loc; camo.rotation_quaternion = aim(loc, tgt)
        sc.cycles.samples = SPP[0]; sc.frame_set(f)
    return sc, update


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update = build(res, spp)
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
