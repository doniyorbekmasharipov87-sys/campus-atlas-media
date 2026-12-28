"""AN EMPTY LIFT GOING DOWN - WHY DOES THE MOTOR HAVE TO WORK? Campus Atlas Instagram Reel IG-013. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps. Traction lift, 10 stops (3 m), front of the shaft cut away (camera on the -y side): concrete shaft with rail
brackets and landing sills, T-section guide rails, car (sling + cab, front removed, lit ceiling, handrail, test weights for the full ride),
counterweight (frame + cast-iron filler plates), 4 steel ropes, traction sheave (grooved, spoked) + motor + disc brake + deflector sheave
on a bedplate in the machine room. Rope surface texture and both sheaves move with the real rope travel (motion.py).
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


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.001, coat=0.0, emit=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.45
    if emit: b.inputs["Emission Color"].default_value = (*hexcol(h), 1); b.inputs["Emission Strength"].default_value = emit
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 6
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def rope_mat():
    """steel wire rope: helical strand bands from the UV set by rope_mesh"""
    m = bpy.data.materials.new("rope"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.48
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); wv = N("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 2 * math.pi / 20; wv.inputs["Distortion"].default_value = 0.0   # one band per UV unit (UV u = helix phase)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*hexcol("#6F767B"), 1); cr.color_ramp.elements[1].color = (*hexcol("#B4BABD"), 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m["mapping"] = mp.name; return m


def box(name, loc, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    if bevel:
        bpy.ops.object.transform_apply(scale=True); bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 2
    o.data.materials.append(m); return o


def cyl(name, loc, r, depth, m, axis="z", verts=48, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts, location=loc); o = bpy.context.active_object; o.name = name
    if axis == "y": o.rotation_euler = (math.pi / 2, 0, 0)
    if axis == "x": o.rotation_euler = (0, math.pi / 2, 0)
    o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_smooth()
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); return o


def tee_rail(name, x, y, z0, z1, m, face="+x"):
    """T-section guide rail (T89-like: flange 89 mm, blade 62 mm, 16 mm thick), blade pointing towards `face`"""
    h = z1 - z0; zc = (z0 + z1) / 2; sgn = 1 if face[0] == "+" else -1
    if face[1] == "x":
        a = box(name + "f", (x - sgn * 0.031, y, zc), (0.010, 0.089, h), m); b_ = box(name + "b", (x, y, zc), (0.062, 0.016, h), m)
    else:
        a = box(name + "f", (x, y - sgn * 0.031, zc), (0.089, 0.010, h), m); b_ = box(name + "b", (x, y, zc), (0.016, 0.062, h), m)
    return join([a, b_], name)


def text_obj(name, s, loc, size, m, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.004
    try: cu.font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
    except Exception: pass
    o = link(bpy.data.objects.new(name, cu)); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); return o


def sheave(name, r, width, grooves, m_body, m_rim, spokes=5):
    """grooved sheave, axis along y, centred at origin (object), groove radius r (rope centre-line)"""
    parts = [cyl(name + "rim", (0, 0, 0), r + 0.004, width, m_rim, "y", 128)]
    hole = cyl("rimhole", (0, 0, 0), r - 0.045, width * 1.2, m_rim, "y", 128); b = parts[0].modifiers.new("ri", "BOOLEAN"); b.object = hole; b.operation = "DIFFERENCE"; b.solver = "EXACT"
    for gy in grooves:
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0068, major_segments=96, minor_segments=10, location=(0, gy, 0), rotation=(math.pi / 2, 0, 0))
        t_ = bpy.context.active_object; b = parts[0].modifiers.new("g", "BOOLEAN"); b.object = t_; b.operation = "DIFFERENCE"; b.solver = "EXACT"
    bpy.context.view_layer.objects.active = parts[0]
    for md in list(parts[0].modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    for o in list(bpy.data.objects):
        if o.name.startswith("Torus") or o.name.startswith("rimhole"): bpy.data.objects.remove(o)
    # web with lightening holes + hub
    web = cyl(name + "web", (0, 0, 0), r - 0.035, width * 0.40, m_body, "y", 96)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes; hcx, hcz = 0.58 * r * math.cos(a), 0.58 * r * math.sin(a)
        h_ = cyl("hole", (hcx, 0, hcz), 0.20 * r, width, m_body, "y", 40); b = web.modifiers.new("h", "BOOLEAN"); b.object = h_; b.operation = "DIFFERENCE"; b.solver = "EXACT"
        bpy.context.view_layer.objects.active = web; bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(h_)
    hub = cyl(name + "hub", (0, 0, 0), 0.16 * r + 0.03, width * 1.15, m_rim, "y", 48, smooth=False)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    for o_ in (parts[0], web):
        bpy.ops.object.select_all(action="DESELECT"); o_.select_set(True); bpy.context.view_layer.objects.active = o_; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    mark = box(name + "mark", (0, -width * 0.2 - 0.003, r - 0.10), (0.035, 0.006, 0.08), mat(name + "mk", "#D8A34A", 0.0, 0.5))
    return join(parts + [web, hub, mark], name)


SPP = [2]


def build(res, spp):
    SPP[0] = spp
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.08
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.9
    M = dict(concrete=mat("concrete", "#C9CBC7", 0.0, 0.68, bump=0.25, bscale=40, bdist=0.004), slab=mat("slab", "#D8CFBF", 0.0, 0.66, bump=0.1, bscale=60),
             cut=mat("cut", "#B8B2A6", 0.0, 0.70), rail=mat("rail", "#A3A9AD", 1.0, 0.45, bump=0.05, bscale=400), paint=mat("paint", "#34495E", 0.0, 0.55, coat=0.2),
             steel=mat("steel", "#A3A9AD", 1.0, 0.45), cabin=mat("cabin", "#D8CFBF", 0.0, 0.55), cabin_out=mat("cabin_out", "#C9CBC7", 0.2, 0.5),
             floorc=mat("floorc", "#5E666C", 0.0, 0.62, bump=0.2, bscale=180), cut_edge=mat("cut_edge", "#D8A34A", 0.0, 0.55),
             plate=mat("plate", "#4C5257", 0.6, 0.6, bump=0.15, bscale=200), weight=mat("weight", "#D8A34A", 0.55, 0.52, bump=0.35, bscale=120, bdist=0.0015),
             motor=mat("motor", "#34495E", 0.1, 0.5, coat=0.3), brake=mat("brake", "#B94B42", 0.1, 0.5, coat=0.2), lamp=mat("lamp", "#F4F1EA", 0.0, 0.5, emit=3.5),
             numm=mat("numm", "#262C32", 0.0, 0.6), sill=mat("sill", "#A3A9AD", 1.0, 0.5, bump=0.4, bscale=900))
    RM = rope_mat(); RMAP = RM.node_tree.nodes[RM["mapping"]]
    # ---------------- shaft (static)
    Z0, Z1 = -1.4, SLAB + 0.25
    box("back", (0.05, 1.05, (Z0 + 34) / 2), (2.8, 0.2, 34 - Z0), M["concrete"])
    box("wallL", (-1.74, 0.0, (Z0 + SLAB) / 2), (1.2, 1.9, SLAB - Z0), M["concrete"]); box("wallR", (1.84, 0.0, (Z0 + SLAB) / 2), (1.2, 1.9, SLAB - Z0), M["concrete"])
    box("pit", (0.05, 0.0, Z0 - 0.1), (2.6, 1.9, 0.2), M["concrete"])
    for k in range(NFLOOR):
        z = k * FH
        box(f"slabL{k}", (-1.74, -0.955, z - 0.12), (1.2, 0.012, 0.24), M["slab"]); box(f"slabR{k}", (1.84, -0.955, z - 0.12), (1.2, 0.012, 0.24), M["slab"])   # floor slabs drawn on the cut face of the walls
        text_obj(f"num{k}", str(k + 1), (CWX, 0.947, z + 1.55), 0.32, M["numm"])
        for zb in (z + 0.6, z + 2.1):                                                               # rail brackets
            box(f"brL{k}{zb}", (-0.99, 0.875, zb), (0.10, 0.10, 0.12), M["steel"]); box(f"brR{k}{zb}", (0.33, 0.875, zb), (0.10, 0.10, 0.12), M["steel"]); box(f"brW{k}{zb}", (CWX - CWW / 2 - 0.05, 0.5, zb), (0.06, 0.9, 0.08), M["steel"]); box(f"brW2{k}{zb}", (CWX + CWW / 2 + 0.05, 0.5, zb), (0.06, 0.9, 0.08), M["steel"])
    rails = [tee_rail("railCL", -0.95, 0.0, Z0, SLAB, M["rail"], "+x"), tee_rail("railCR", 0.31, 0.0, Z0, SLAB, M["rail"], "-x"),
             tee_rail("railWF", CWX - CWW / 2 - 0.05, 0.0, Z0, SLAB, M["rail"], "+x"), tee_rail("railWB", CWX + CWW / 2 + 0.05, 0.0, Z0, SLAB, M["rail"], "-x")]
    for r_ in rails[:2]: box(r_.name + "arm", (r_.location.x, 0.42, 0), (0.05, 0.8, 0.05), M["steel"]).hide_render = True
    box("buffer", (CARX, 0.0, Z0 + 0.35), (0.22, 0.22, 0.5), M["brake"], 0.01)
    # ---------------- machine room
    mf = box("mrfloor", (0.05, -0.01, SLAB + 0.125), (2.48, 1.88, 0.25), M["slab"])
    for hx in (CARX, CWX):                                                                          # rope holes in the machine-room floor
        hb = box("hole", (hx, 0.0, SLAB + 0.125), (0.12, 0.26, 0.6), M["slab"]); b = mf.modifiers.new("h", "BOOLEAN"); b.object = hb; b.operation = "DIFFERENCE"; b.solver = "EXACT"
        bpy.context.view_layer.objects.active = mf; bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(hb)
    box("bed", (0.26, 0.22, SLAB + 0.33), (0.96, 0.70, 0.16), M["paint"], 0.008)
    for x_ in (-0.2, 0.2):
        box("ped" + str(x_), (x_, 0.48, SLAB + 0.63), (0.12, 0.45, 0.44), M["paint"], 0.006)
    ts = sheave("traction", TSR, 0.20, [y for y in ROPE_Y], M["paint"], M["steel"]); ts.location = (TSX, 0.0, TSZ)
    ds = sheave("deflector", DSR, 0.20, [y for y in ROPE_Y], M["paint"], M["steel"], 4); ds.location = (DSX, 0.0, DSZ)
    cyl("dsaxle", (DSX, 0.12, DSZ), 0.035, 0.42, M["steel"], "y")
    box("dsbracket", (DSX, 0.32, (SLAB + 0.41 + DSZ) / 2), (0.12, 0.06, DSZ - SLAB - 0.41 + 0.08), M["paint"], 0.005)
    cyl("motor", (TSX, 0.48, TSZ), 0.30, 0.50, M["motor"], "y", 96); cyl("motorcap", (TSX, 0.75, TSZ), 0.26, 0.06, M["paint"], "y", 96)
    for k in range(10):
        a = 2 * math.pi * k / 10; box(f"fin{k}", (TSX + 0.305 * math.cos(a), 0.48, TSZ + 0.305 * math.sin(a)), (0.02, 0.44, 0.02), M["paint"]).rotation_euler = (0, -a, 0)
    disc = cyl("disc", (TSX, 0.17, TSZ), 0.27, 0.025, M["steel"], "y", 96)
    cal = [box("cal1", (TSX + 0.20, 0.17, TSZ + 0.18), (0.10, 0.08, 0.12), M["brake"], 0.01), box("cal2", (TSX - 0.20, 0.17, TSZ + 0.18), (0.10, 0.08, 0.12), M["brake"], 0.01)]
    cyl("shaft", (TSX, 0.05, TSZ), 0.045, 0.5, M["steel"], "y")
    box("mrwallL", (-1.24, -0.02, SLAB + 1.65), (0.2, 1.86, 2.8), M["concrete"]); box("mrwallR", (1.34, -0.02, SLAB + 1.65), (0.2, 1.86, 2.8), M["concrete"])
    box("mrceil", (0.05, -0.02, SLAB + 3.15), (2.6, 1.86, 0.2), M["slab"])
    # ---------------- car: platform, cab (front removed, cut edges marked), sling, guide shoes, hitch
    car_parts = []
    cx0, cx1 = CARX - CARW / 2, CARX + CARW / 2; cy0, cy1 = -CARD / 2, CARD / 2; th = 0.04
    car_parts.append(box("platform", (CARX, 0, -0.08), (CARW + 0.06, CARD + 0.06, 0.16), M["paint"], 0.006))
    car_parts.append(box("cabfloor", (CARX, 0, 0.005), (CARW, CARD, 0.01), M["floorc"]))
    car_parts.append(box("cabL", (cx0 + th / 2, 0, CABH / 2), (th, CARD, CABH), M["cabin"])); car_parts.append(box("cabR", (cx1 - th / 2, 0, CABH / 2), (th, CARD, CABH), M["cabin"]))
    car_parts.append(box("cabB", (CARX, cy1 - th / 2, CABH / 2), (CARW, th, CABH), M["cabin"])); car_parts.append(box("cabT", (CARX, 0, CABH + th / 2), (CARW, CARD, th), M["cabin_out"]))
    car_parts.append(box("lamp", (CARX, 0, CABH - 0.006), (CARW * 0.7, CARD * 0.7, 0.012), M["lamp"]))
    car_parts.append(box("rail_h", (CARX, cy1 - 0.09, 0.92), (CARW - 0.16, 0.035, 0.035), M["steel"], 0.01))
    car_parts.append(box("cop", (cx1 - 0.06, -0.45, 1.15), (0.02, 0.22, 0.60), M["steel"], 0.004))
    for k in range(8): car_parts.append(box("btn", (cx1 - 0.075, -0.45 + (k % 2) * 0.08 - 0.04, 1.0 + (k // 2) * 0.09), (0.01, 0.045, 0.045), M["lamp"] if k == 0 else M["paint"]))
    # sling: two stiles (at the rails), crosshead, bottom channel
    for x_ in (cx0 - 0.05, cx1 + 0.05): car_parts.append(box("stile", (x_, 0, 1.3), (0.09, 0.16, 2.9), M["paint"], 0.004))
    car_parts.append(box("crosshead", (CARX, 0, CABH + 0.40), (CARW + 0.24, 0.21, 0.18), M["paint"], 0.004))
    for x_ in (cx0 - 0.08, cx1 + 0.08):
        for z_ in (-0.05, CABH + 0.45): car_parts.append(box("shoe", (x_ - 0.02 if x_ < CARX else x_ + 0.02, 0, z_), (0.06, 0.13, 0.12), M["steel"], 0.006))
    car_parts.append(box("hitch", (CARX, 0, CABH + 0.52), (0.30, 0.22, 0.03), M["steel"], 0.004))
    for y_ in ROPE_Y:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.12, vertices=12, location=(CARX, y_, CABH + 0.60)); sp = bpy.context.active_object; sp.data.materials.append(M["steel"]); car_parts.append(sp)
        car_parts.append(cyl("rod", (CARX, y_, HITCH - 0.03), 0.006, 0.12, M["steel"]))
    car_parts.append(box("operator", (CARX, cy0 + 0.12, CABH + 0.12), (CARW * 0.8, 0.14, 0.20), M["steel"], 0.006))
    CAR = join(car_parts, "car")
    ki = list(CAR.data.materials).index(M["cabin"]) if M["cabin"].name in [m.name for m in CAR.data.materials] else None
    CAR.data.materials.append(M["cut_edge"]); ke = len(CAR.data.materials) - 1
    for p_ in CAR.data.polygons:                                   # cut faces of the cab walls (front of the cutaway) -> #D8A34A
        if abs(p_.center.y - cy0) < 1e-3 and p_.normal.y < -0.9 and cx0 - 1e-3 < p_.center.x < cx1 + 1e-3 and 0.0 < p_.center.z < CABH + th + 1e-3: p_.material_index = ke
    # test weights: 40 x 25 kg (0.30 x 0.14 x 0.086 m cast iron = 3.6 L) for the full ride
    wparts = []; k = 0
    for layer in range(3):
        for i in range(3):
            for j in range(5):
                if k >= 40: break
                x_ = CARX - 0.33 + i * 0.33; y_ = -0.36 + j * 0.155; z_ = 0.01 + 0.043 + layer * 0.09
                wparts.append(box("tw", (x_, y_, z_), (0.30, 0.14, 0.086), M["weight"], 0.014))
                bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.008, location=(x_, y_, z_ + 0.043), rotation=(math.pi / 2, 0, 0)); h_ = bpy.context.active_object; h_.data.materials.append(M["steel"]); wparts.append(h_)
                k += 1
    TW = join(wparts, "testweights")
    # ---------------- counterweight: frame + 14 filler plates
    cwp = [box("cwbot", (CWX, 0, 0.08), (CWW + 0.04, CWD + 0.04, 0.16), M["paint"], 0.005), box("cwtop", (CWX, 0, CWH - 0.09), (CWW + 0.04, CWD + 0.04, 0.18), M["paint"], 0.005)]
    for x_ in (CWX - CWW / 2 + 0.01, CWX + CWW / 2 - 0.01): cwp.append(box("cwup", (x_, 0, CWH / 2), (0.07, CWD + 0.035, CWH), M["paint"], 0.005))
    npl = 14; ph = (CWH - 0.36) / npl
    for i in range(npl): cwp.append(box("pl", (CWX, 0, 0.16 + ph * (i + 0.5)), (CWW - 0.10, CWD - 0.02, ph - 0.008), M["plate"], 0.006))
    for x_ in (CWX - CWW / 2 - 0.035, CWX + CWW / 2 + 0.035):
        for z_ in (0.02, CWH - 0.02): cwp.append(box("cwshoe", (x_, 0, z_), (0.05, 0.12, 0.10), M["steel"], 0.005))
    for y_ in ROPE_Y: cwp.append(cyl("cwrod", (CWX, y_, CWH + 0.06), 0.012, 0.14, M["steel"], "z", 12))
    CW = join(cwp, "counterweight")
    # ---------------- ropes (meshes rebuilt per frame: car rope, wrap arcs, span, deflector, cw rope)
    ROPES = []
    for i, y_ in enumerate(ROPE_Y):
        me = bpy.data.meshes.new(f"rope{i}"); o = link(bpy.data.objects.new(f"rope{i}", me)); o.data.materials.append(RM); ROPES.append((o, y_))
    # external tangent between traction (TS) and deflector (DS), both clockwise (rope on the top of both)
    dx, dz = DSX - TSX, DSZ - TSZ; Dd = math.hypot(dx, dz); base = math.atan2(dz, dx); al = math.acos((TSR - DSR) / Dd)
    ang = base + al                                                    # normal direction of the tangent points (from the centres)
    PT1 = (TSX + TSR * math.cos(ang), TSZ + TSR * math.sin(ang)); PT2 = (DSX + DSR * math.cos(ang), DSZ + DSR * math.sin(ang))
    A1 = ang                                                           # traction: from pi (left, rope from the car) clockwise to ang
    A2 = ang                                                           # deflector: from ang clockwise to 0 (right side, down to the cw)

    def rope_path(zcar, zcw):
        P = [(CARX, zcar + HITCH)]
        for a in np.linspace(math.pi, A1, 40): P.append((TSX + TSR * math.cos(a), TSZ + TSR * math.sin(a)))
        for a in np.linspace(A2, 0.0, 30): P.append((DSX + DSR * math.cos(a), DSZ + DSR * math.sin(a)))
        P.append((CWX, zcw + CWH + 0.12)); return P

    def rope_mesh(me, P, y_, trav, r=0.0055, nseg=8, pitch=0.032):
        """tube along P (starts at the car hitch, so arc length = material coordinate of the rope): UV u = arc/pitch + k/nseg -> helical strands move with the rope"""
        bm = bmesh.new(); rings = []; P = np.array(P, float); uvl = bm.loops.layers.uv.new("UV")
        S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for i, (x, z) in enumerate(P):
            tdir = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; tdir /= np.linalg.norm(tdir) + 1e-12; nrm = np.array([-tdir[1], tdir[0]])
            ring = []
            for k in range(nseg):
                a = 2 * math.pi * k / nseg; off_n, off_y = r * math.cos(a), r * math.sin(a)
                ring.append(bm.verts.new((x + nrm[0] * off_n, y_ + off_y, z + nrm[1] * off_n)))
            rings.append(ring)
        for i, (A, B) in enumerate(zip(rings, rings[1:])):
            for k in range(nseg):
                f = bm.faces.new((A[k], A[(k + 1) % nseg], B[(k + 1) % nseg], B[k])); f.smooth = True
                for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))): lp[uvl].uv = (S[ii] / pitch + kk / nseg, kk / nseg)
        bm.to_mesh(me); bm.free()

    # ---------------- lights (follow the camera target) + camera
    KEY = rk.area_light(sc, (0, -3, 3), 900, 3.0); KEY.data.color = (1.0, 0.975, 0.95); KEY.data.shape = "DISK"
    FILL = rk.area_light(sc, (0, -3, 3), 300, 4.0); FILL.data.color = (0.94, 0.97, 1.0); FILL.data.shape = "DISK"
    RIM = rk.area_light(sc, (0, 1, 3), 260, 2.0); RIM.data.shape = "DISK"
    cabL = bpy.data.lights.new("cabL", "AREA"); cabL.energy = 60; cabL.size = 0.8; cabL.color = (1.0, 0.97, 0.92); CABL = link(bpy.data.objects.new("cabL", cabL))
    mrL = bpy.data.lights.new("mrL", "AREA"); mrL.energy = 200; mrL.size = 1.5; MRL = link(bpy.data.objects.new("mrL", mrL)); MRL.location = (0.2, -0.3, SLAB + 2.9)
    cam = rk.camera(sc, (0, -6, 10), (0, 0, 10), 35); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.05; cam.data.clip_end = 200; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def place(o, loc, tgt): o.location = V(loc); rk.look_at(o, tgt)

    def update(t, f):
        zc, v = car(t); zw = cw_z(t)
        CAR.location = (0, 0, zc); TW.location = (0, 0, zc); TW.hide_render = not full(t)
        CW.location = (0, 0, zw); CABL.location = (CARX, 0, zc + CABH - 0.05); CABL.rotation_euler = (0, 0, 0)
        trav = rope_travel(t)
        for o, y_ in ROPES: rope_mesh(o.data, rope_path(zc, zw), y_, trav)
        ts.rotation_euler = (0, -trav / TSR, 0); ds.rotation_euler = (0, -trav / DSR, 0)   # car down -> rope over the top moves towards the car side
        (loc, tgt), lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = fs
        T_ = V(tgt); L_ = V(loc); dv = (T_ - L_).normalized(); side = V((dv.y, -dv.x, 0)).normalized() if abs(dv.z) < 0.99 else V((1, 0, 0))
        place(KEY, T_ - dv * 3.5 - side * 2.4 + V((0, 0, 2.2)), T_); place(FILL, T_ - dv * 3.8 + side * 3.0 + V((0, 0, -0.6)), T_); place(RIM, T_ + V((0.6, 1.2, 2.5)), T_)
        sc.cycles.samples = SPP[0]; sc.frame_set(f)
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
