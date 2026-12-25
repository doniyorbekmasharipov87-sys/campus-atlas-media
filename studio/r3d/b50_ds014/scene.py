"""FOCAL-PLANE SHUTTER — Campus Atlas Europe Instagram Reel (CAE-B50-DS014). Real 3D, Blender Cycles. World unit = 1 mm.
Generic mirrorless-style camera on a tripod (optical axis +y) photographing a desk fan. Inside: a vertical-travel focal-plane shutter
(2 curtains x 5 blades on parallelogram arms, motion.py) in front of a 36 x 24 mm sensor whose 24 row bands light up with the exposure
each row received. Exploded view: lens forward, body halves apart sideways, sensor back. Clearances: geomcheck.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]  |  python3 scene.py photo OUT  (fan views for the photo)"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from kit3d import *
from motion import *
TCD = os.environ.get("TC", "/home/claude/sh")
def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
SH_Y = -14.0                     # shutter unit plane (base plate front face) in camera coordinates
SEN_Y = -17.0                    # sensor die surface (1.9 mm behind the shutter base plate)
FAN_Y, FLOOR_Z = 700.0, -300.0
LIME = hexcol("#8EA96B"); ROWDARK = hexcol("#5A616B")


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 3; sc.cycles.transmission_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E1E9EB"), 1); bg.inputs[1].default_value = 0.75
    def mat(n, h, metal, r, sheen=0.0, bump=0.0, bscale=3.0):
        m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = sheen
        if bump:
            nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
            bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        return m
    GRAPH = mat("graphite", "#3C4046", 0.0, 0.55, bump=0.05, bscale=1.5)          # body: matte graphite with leatherette grain
    GRIPM = mat("grip", "#2C2F34", 0.0, 0.66, sheen=0.15, bump=0.15, bscale=0.8)
    CUTM = mat("innerwall", "#5A5F66", 0.0, 0.62)
    ALU = brushed("alu", (0.55, 0.56, 0.58), 0.45, (0.02, 0.6, 0.02))
    STEEL = rk.material("steel", (0.52, 0.54, 0.57), 1.0, 0.45)
    RUBBER = mat("rubber", "#26292D", 0.0, 0.68, bump=0.2, bscale=0.4)
    BLADE = mat("blade", "#3F464D", 0.15, 0.50, bump=0.04, bscale=4)                                      # slate curtain blades
    BLADE2 = mat("blade2", "#555D65", 0.15, 0.50, bump=0.04, bscale=4)                                    # second curtain slightly lighter so the two read apart
    PLATE = mat("plate", "#3B4046", 0.0, 0.60)
    CERAM = mat("ceramic", "#BDB8AE", 0.0, 0.62); PCB = mat("pcb", "#3F5A4E", 0.0, 0.55)
    GLASS = rk.material("glass", (1, 1, 1), 0.0, 0.0, trans=1.0, ior=1.52)
    DARK = mat("dark", "#15171A", 0.0, 0.7)
    FANB = mat("fanblade", "#7F97A6", 0.0, 0.48)                                     # muted blue-grey plastic blades
    FANH = mat("fanbody", "#D9D6CF", 0.0, 0.52, bump=0.02, bscale=5)
    FLOORM = mat("floor", "#CDD3D4", 0.0, 0.68)
    ROWM = bpy.data.materials.new("row"); ROWM.use_nodes = True; nt = ROWM.node_tree; rb = nt.nodes["Principled BSDF"]; oi = nt.nodes.new("ShaderNodeObjectInfo")
    rb.inputs["Base Color"].default_value = (*ROWDARK, 1); rb.inputs["Roughness"].default_value = 0.45; rb.inputs["Metallic"].default_value = 0.0
    nt.links.new(oi.outputs["Color"], rb.inputs["Emission Color"]); rb.inputs["Emission Strength"].default_value = 1.0
    # LCD: photo texture (emission, soft) mixed with dark glass when off
    LCDM = bpy.data.materials.new("lcd"); LCDM.use_nodes = True; nt = LCDM.node_tree; lb = nt.nodes["Principled BSDF"]
    lb.inputs["Base Color"].default_value = (0.01, 0.012, 0.014, 1); lb.inputs["Roughness"].default_value = 0.30; lb.inputs["Specular IOR Level"].default_value = 0.15
    tex = nt.nodes.new("ShaderNodeTexImage"); pth = f"{TCD}/photo.png"
    if os.path.exists(pth): tex.image = bpy.data.images.load(pth)
    nt.links.new(tex.outputs["Color"], lb.inputs["Emission Color"]); lb.inputs["Emission Strength"].default_value = 0.0
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, FLOOR_Z)); fl = bpy.context.active_object; fl.scale = (6000, 6000, 1); fl.data.materials.append(FLOORM)
    CAM = empty("CAMBODY")
    # ------------------------------------------------------------ body halves (split plane x = -6): walls only, so halves slide apart without touching the inside
    X0, X1, Y0, Y1, Z0, Z1, TH, XS = -68.0, 68.0, -40.0, 12.0, -42.0, 40.0, 2.6, -6.0
    HALF = {}; CUTTERS = []
    def cutter(size, loc):
        o = box(size, loc, CUTM, bev=0.0); o.hide_render = True; o.hide_viewport = True; return o
    for side, (a, b) in (("L", (X0 - 5, XS)), ("R", (XS, X1 + 5))):
        g = empty("half" + side, CAM); HALF[side] = g                                                   # cutters are parented to their half so they move with it
        INNER = box((X1 - X0 - 2 * TH, Y1 - Y0 - 2 * TH, Z1 - Z0 - 2 * TH), ((X0 + X1) / 2, (Y0 + Y1) / 2, (Z0 + Z1) / 2), CUTM, bev=0.0, parent=g); INNER.hide_render = True
        MH = cyl(26.0, 20, (0, Y1, 0), GRAPH, 96, rot=FY, parent=g); MH.hide_render = True
        o = box((X1 - X0, Y1 - Y0, Z1 - Z0), ((X0 + X1) / 2, (Y0 + Y1) / 2, (Z0 + Z1) / 2), GRAPH, bev=7.0, parent=g); o.modifiers["b"].segments = 5
        hs = box((b - a, 200, 200), ((a + b) / 2, 0, 0), CUTM, bev=0.0, parent=g); hs.hide_render = True
        for nm, ob, op in (("in", INNER, "DIFFERENCE"), ("mh", MH, "DIFFERENCE"), ("hs", hs, "INTERSECT")):
            m_ = o.modifiers.new(nm, "BOOLEAN"); m_.object = ob; m_.operation = op; m_.solver = "EXACT"; CUTTERS.append(ob)
        o.modifiers.new("wn", "WEIGHTED_NORMAL"); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        for (lx, lz) in ((X0 + 1.5, Z1 - 12.0), (X1 - 1.5, Z1 - 12.0)):                                   # strap lugs
            if a <= lx <= b: torus(4.0, 1.1, (lx + math.copysign(2.5, lx), -14.0, lz), ALU, g, rot=FY, seg_=40)
    # left half (seen from the back = photographer's left): top hump (viewfinder) straddles the split -> belongs to the right half
    R_ = HALF["R"]; L_ = HALF["L"]
    box((40.0, 30.0, 16.0), (14.0, -18.0, Z1 + 7.0), GRAPH, bev=3.0, parent=R_)                                 # viewfinder hump
    box((24.0, 5.0, 14.0), (14.0, -42.0, Z1 + 7.0), RUBBER, bev=2.0, parent=R_)                                 # eyecup
    box((20.0, 18.0, 1.4), (14.0, -18.0, Z1 + 15.7), ALU, bev=0.3, parent=R_)                                    # hot shoe
    for k in range(2): box((20.0, 1.4, 1.6), (14.0, -18.0 + (k * 2 - 1) * 8.3, Z1 + 16.8), ALU, bev=0.2, parent=R_)
    box((30.0, 22.0, 58.0), (-52.0, 22.0, -6.0), GRIPM, bev=7.0, parent=L_)                                     # hand grip on the front (photographer's right = -x seen from front)
    cyl(4.5, 3.0, (-50.0, 0.0, Z1 + 1.5), ALU, 48, rot=(0, 0, 0), parent=L_)                                    # shutter button
    for (dx, dy, rr, hh, par) in ((-36.0, -14.0, 9.0, 5.0, L_), (44.0, -16.0, 8.0, 4.0, R_), (-50.0, -4.0, 6.5, 3.0, L_)):   # dials with knurled rims
        cyl(rr, hh, (dx, dy, Z1 + hh / 2), ALU, 64, rot=(0, 0, 0), parent=par, bev=0.6)
        for k in range(36): a_ = 2 * PI * k / 36; box((0.7, 1.2, hh - 1.2), (dx + rr * math.cos(a_), dy + rr * math.sin(a_), Z1 + hh / 2), ALU, rot=(0, 0, a_), bev=0.1, parent=par)
    cyl(9.5, 0.8, (-50.0, 0.0, Z1 + 0.4), RUBBER, 48, rot=(0, 0, 0), parent=L_)                                 # shutter-button collar
    lcd = box((76.0, 1.2, 52.0), (16.0, Y0 - 0.6, -4.0), RUBBER, bev=0.6, parent=R_)                            # LCD bezel
    scr = box((70.0, 0.4, 46.0), (16.0, Y0 - 1.25, -4.0), LCDM, bev=0.0, parent=R_)
    scr.data.uv_layers.new(); scr.rotation_euler = (0, 0, 0)
    # UV for the screen: map x->u, z->v on the back face (box mesh after transform_apply: vertices in local coords)
    me = scr.data; uv = me.uv_layers[0]
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (1.0 - (co.x + 35.0) / 70.0, (co.z + 23.0) / 46.0)
    for k, (bx, bz) in enumerate(((-30, 12), (-30, -4), (-30, -20), (-48, 20))): cyl(3.2, 1.6, (bx, Y0 - 0.8, bz), RUBBER, 32, rot=FY, parent=L_)
    torus(6.0, 1.2, (-40.0, Y0 - 0.8, -4.0), ALU, L_, rot=FY, seg_=48)
    # ------------------------------------------------------------ lens (lathe about y)
    LENS = empty("LENS", CAM)
    lathe("mount", [(12.2, 25.4), (16.0, 25.4), (16.0, 30.5), (12.2, 30.5)], ALU, ax="y", n=128, parent=LENS)
    lathe("barrel", [(16.0, 30.0), (88.0, 30.0), (88.0, 31.5), (92.0, 31.5), (92.0, 27.0), (90.0, 26.0), (17.0, 26.0)], GRAPH, ax="y", n=128, parent=LENS)
    for k in range(60):                                                                                    # knurled focus ring: real ridges
        a = 2 * PI * k / 60; bxr = box((2.0, 26.0, 1.6), (31.0 * math.sin(a), 52.0, 31.0 * math.cos(a)), RUBBER, rot=(0, a, 0), bev=0.3, parent=LENS)
    lathe("ring2", [(66.0, 30.2), (78.0, 30.2), (78.0, 31.0), (66.0, 31.0)], ALU, ax="y", n=128, parent=LENS)
    lathe("frontel", [(89.0 + 3.0 * (1 - (q / 26.5) ** 2), q) for q in [26.5 * i / 12 for i in range(12, -1, -1)]] + [(86.0, 0.01), (86.0, 26.5)], GLASS, ax="y", n=96, parent=LENS)
    lathe("lensin", [(20.0, 0.01), (84.0, 0.01), (84.0, 25.8), (20.0, 25.8)], DARK, ax="y", n=64, parent=LENS)
    # ------------------------------------------------------------ shutter unit (shutter-local: x, z ; y offsets from SH_Y)
    SHU = empty("SHUTTER", CAM); SHU.location = (0, SH_Y, 0)
    def plate_with_hole(name, x0, x1, z0, z1, y0, y1, m, hole=(AW / 2, AH / 2)):
        outer = [(z0, x0), (z1, x0), (z1, x1), (z0, x1)]; hw, hh = hole
        return slab(name, outer, [[(-hh, -hw), (-hh, hw), (hh, hw), (hh, -hw)]], y0, y1, m, parent=SHU)
    plate_with_hole("baseplate", -62.0, 50.0, -30.0, 30.0, -0.5, -1.3, PLATE)
    lip = slab("aperturelip", [(-14.0, -20.0), (14.0, -20.0), (14.0, 20.0), (-14.0, 20.0)], [[(-AH / 2, -AW / 2), (-AH / 2, AW / 2), (AH / 2, AW / 2), (AH / 2, -AW / 2)]], -0.1, -0.5, PLATE, parent=SHU)
    for (sx, sz) in ((-12.0, 26.5), (16.0, 26.5), (40.0, 26.5), (-12.0, -26.5), (16.0, -26.5), (40.0, -26.5), (44.0, 0.0)):
        cyl(1.7, 0.6, (sx, -0.2, sz), STEEL, 32, rot=FY, parent=SHU, bev=0.2)                                  # frame screws
        box((2.4, 0.3, 0.35), (sx, 0.05, sz), PLATE, rot=(0, 0.6, 0), bev=0.0, parent=SHU)                      # screw slot (dark)
    # Each curtain: 5 blades. Blade i hangs on two pins 4.6 mm apart: lever pair i (one lever on shaft 1 at (XP, zp+-2.3), one on shaft 2 at (XP, zp-+2.3)).
    # All levers of a curtain are keyed to their two shafts, so they turn together = a parallelogram linkage: blades translate, never rotate.
    # Layers per blade (y up = toward the lens): lever on shaft 2 (0.00..0.25), lever on shaft 1 (0.35..0.60), blade (0.75..0.95); pitch 1.05 mm.
    CURT = {"F": [], "R": []}; LEV = {"F": [], "R": []}; PINS = {"F": [], "R": []}
    Y0C = {"F": 0.0, "R": 6.0}; ZP = {"F": ZF, "R": ZR}
    SOFF = {(k, sh): (2.3 if sh == 1 else -2.3) * (1 if k == "F" else -1) for k in ("F", "R") for sh in (1, 2)}   # shaft z offsets from the blade-centre pivot line
    def blade(name, m, y):
        o = box((BX1 - BX0, BT, BH), (0, 0, 0), m, bev=0.06, parent=SHU); o.name = name
        for v in o.data.vertices: v.co.x += (BX0 + BX1) / 2
        o.location = (0, y, 0); return o
    def lever(L, y):
        o = box((L + 3.0, 0.25, 1.4), (0, 0, 0), STEEL, bev=0.1, parent=SHU)
        for v in o.data.vertices: v.co.x += (L + 3.0) / 2 - 1.5
        o.location = (0, y, 0); return o
    for key in ("F", "R"):
        for i in range(5):
            yb = Y0C[key] + 1.05 * i
            CURT[key].append(blade(f"{key}b{i}", BLADE if key == "F" else BLADE2, yb + 0.85))
            LEV[key].append((lever(R[i], yb + 0.125), 2, i)); LEV[key].append((lever(R[i], yb + 0.475), 1, i))
            for sh, yc, ln in ((2, yb + 0.475, 0.85), (1, yb + 0.66, 0.5)):
                PINS[key].append((cyl(0.55, ln, (0, 0, 0), STEEL, 16, rot=FY, parent=SHU), sh, i, yc))
        for sh in (1, 2):
            zc = ZP[key] + SOFF[(key, sh)]
            cyl(1.3, 5.6, (XP, Y0C[key] + 2.6, zc), STEEL, 24, rot=FY, parent=SHU)                         # shaft
            cyl(1.0, 0.35, (XP, Y0C[key] + 5.45, zc), ALU, 24, rot=FY, parent=SHU)                         # retaining washer
        cyl(3.6, 2.0, (XP + 8.0, -2.4, ZP[key] - 6.0 * (1 if key == "F" else -1)), STEEL, 48, rot=FY, parent=SHU, bev=0.3)   # spring drum (behind plate)
    # ------------------------------------------------------------ sensor (package + die with 24 row bands)
    SEN = empty("SENSOR", CAM); SEN.location = (0, SEN_Y, 0)
    box((52.0, 3.0, 42.0), (0, -1.7, 0), CERAM, bev=0.6, parent=SEN)
    box((70.0, 1.6, 56.0), (0, -4.0, 0), PCB, bev=0.4, parent=SEN)
    box((38.0, 0.4, 26.0), (0, -0.25, 0), DARK, bev=0.1, parent=SEN)
    ROWS = []
    for k in range(24):
        z = 11.5 - k; o = box((36.0, 0.12, 0.92), (0, -0.02, z), ROWM, bev=0.0, parent=SEN); ROWS.append((o, z))
    for k in range(18): box((0.8, 0.5, 1.2), (-23.0 + 0.0, -0.5, -10.5 + 1.25 * k), ALU, bev=0.05, parent=SEN)   # bond-pad fingers
    # ------------------------------------------------------------ tripod
    _t0 = set(bpy.data.objects)
    cyl(18.0, 14.0, (0, -14.0, Z0 - 7.2), ALU, 64, rot=(0, 0, 0), bev=0.8)
    cyl(24.0, 10.0, (0, -14.0, Z0 - 19.0), GRAPH, 64, rot=(0, 0, 0), bev=1.0)
    for k in range(3):
        a = PI / 2 + 2 * PI * k / 3; top = V((0, -14.0, Z0 - 24.0)); foot = V((150 * math.cos(a), -14.0 + 150 * math.sin(a), FLOOR_Z + 2))
        b = bar(GRAPH, 7.0); b.location = top; d = foot - top; b.rotation_quaternion = d.to_track_quat("Z", "Y"); b.scale = (1, 1, d.length)
        cyl(8.5, 4.0, tuple(foot + V((0, 0, 0))), RUBBER, 32, rot=(0, 0, 0))
    TRI = [o for o in bpy.data.objects if o not in _t0]
    # ------------------------------------------------------------ desk fan (pedestal), hub on the optical axis at y = FAN_Y
    FAN = empty("FAN"); FAN.location = (0, FAN_Y, 0)
    ROT = empty("FANROT", FAN); ROT.rotation_mode = "XYZ"
    lathe("hub", [(-30.0, 0.01), (-30.0, 24.0), (-22.0, 26.0), (-8.0, 22.0), (-2.0, 14.0), (0.0, 0.01)], FANH, ax="y", n=96, parent=ROT)
    def fan_blade(a0):
        vs, fs = [], []; NR, NC = 18, 14
        for i in range(NR + 1):
            r = 22.0 + (150.0 - 22.0) * i / NR; ch = 0.42 + 0.30 * math.sin(math.pi * min(1.0, (r - 22) / 110) * 0.9)   # chord angle (rad) grows then rounds
            if i == NR: ch *= 0.55
            pitch = math.radians(lerp(32, 16, (r - 22) / 128)); sweep = 0.18 * ((r - 22) / 128) ** 2
            for j in range(NC + 1):
                u = -0.5 + j / NC; ang = a0 + sweep + u * ch; w = u * ch * r
                yoff = -w * math.tan(pitch) * 0.6
                for (dy) in (0.0,):
                    vs.append((r * math.cos(ang), yoff - 10.0, r * math.sin(ang)))
        for i in range(NR):
            for j in range(NC): fs.append((i * (NC + 1) + j, i * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j))
        o = mesh("fanblade", vs, fs, FANB, ROT, split=70); s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = 1.8; s.offset = 0
        sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1; return o
    for k in range(3): fan_blade(2 * PI * k / 3)
    lathe("motor", [(30.0, 0.01), (30.0, 30.0), (40.0, 38.0), (88.0, 38.0), (100.0, 30.0), (104.0, 0.01)], FANH, ax="y", n=96, parent=FAN)
    lathe("shaftc", [(-2.0, 0.01), (-2.0, 6.0), (30.0, 6.0), (30.0, 0.01)], STEEL, ax="y", n=32, parent=FAN)
    for k in range(12): box((1.2, 30.0, 4.0), (40.0 * math.cos(2 * PI * k / 12) * 0 + 0, 0, 0), FANH, bev=0.1, parent=FAN).hide_render = True
    box((24.0, 30.0, 40.0), (0, 66.0, -50.0), FANH, bev=6.0, parent=FAN)                                     # neck
    cyl(11.0, -FLOOR_Z - 92.0, (0, 66.0, (FLOOR_Z + (-70.0)) / 2), ALU, 48, rot=(0, 0, 0), parent=FAN)       # pole
    cyl(110.0, 18.0, (0, 66.0, FLOOR_Z + 9.0), FANH, 128, rot=(0, 0, 0), bev=5.0, parent=FAN)                 # base
    # ------------------------------------------------------------ lights + camera
    KEY = rk.area_light(sc, (-420, -520, 620), 5.5e6, 420, (0, 100, 0)); KEY.data.color = (1.0, 0.985, 0.96)
    FIL = rk.area_light(sc, (560, -300, 200), 0.7e6, 500, (0, 100, 0)); FIL.data.color = (0.95, 0.97, 1.0)
    RIM = rk.area_light(sc, (200, 900, 500), 1.6e6, 500, (0, 300, 0))
    INL = rk.area_light(sc, (0, 30.0, 0), 0.0, 30, (0, -20, 0)); INL.data.color = (1.0, 0.99, 0.97)            # light coming through the lens, onto shutter + sensor
    FRONTK = rk.area_light(sc, (-140, 150, 150), 0.0, 120, (0, -14, 0))
    for Lt in (KEY, FIL, RIM, INL, FRONTK): Lt.visible_camera = False
    cam = rk.camera(sc, (0, -800, 300), (0, 0, 0), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.clip_start = 1; cam.data.clip_end = 20000
    cam.data.dof.use_dof = True; cam.rotation_mode = "QUATERNION"

    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    B = shot_bounds
    def camera(t):
        """location, target, f-number, focal length. az 0 = looking from -y (behind the camera body) toward +y."""
        if t < B[1]:                                     # hook: over the shoulder of the camera, LCD + fan
            k = seg(t, -0.2, B[1]); c = V((lerp(-14, 8, k), lerp(160, 60, k), lerp(-14, -14, k))); return polar(lerp(7, 10, k), lerp(16, 15, k), lerp(560, 420, k), c), c, 13, 50
        if t < B[2]:                                     # exploded, from front-left
            k = seg(t, B[1], B[2]); c = V((lerp(-8, -20, k), lerp(40, 15, k), lerp(-18, -8, k))); return polar(lerp(-150, -164, k), lerp(34, 48, k), lerp(430, 450, k), c), c, 16, 32
        if t < B[3]:                                     # front macro, 1/125 s
            k = seg(t, B[2], B[3]); c = V((lerp(-6, -2, k), SH_Y, 0)); return polar(lerp(178, 180, k), lerp(4, 1, k), lerp(112, 100, k), c), c, 11, 50
        if t < B[4]:                                     # oblique on the levers while re-cocking
            k = seg(t, B[3], B[4]); c = V((lerp(-34, -30, k), SH_Y + 5, 0)); return polar(lerp(226, 216, k), lerp(26, 20, k), lerp(98, 90, k), c), c, 9, 50
        if t < B[5]:                                     # 3/4 front, 1/1000 s: slit + levers
            k = seg(t, B[4], B[5]); c = V((lerp(-4, 0, k), SH_Y + 4, lerp(-3, -3, k))); return polar(lerp(200, 190, k), lerp(6, 3, k), lerp(140, 118, k), c), c, 11, 50
        if t < B[6]:                                     # tight macro on the aperture: rows through the slit
            k = seg(t, B[5], B[6]); c = V((lerp(4, 0, k), SH_Y, lerp(9, 8, k))); return polar(lerp(176, 180, k), lerp(3, 1, k), lerp(112, 104, k), c), c, 8, 50
        if t < B[7]:                                     # back to the LCD: the photo, fan behind
            k = seg(t, B[6], B[7]); c = V((16, lerp(-40, 40, k), lerp(-4, 6, k))); return polar(lerp(6, 2, k), lerp(12, 14, k), lerp(175, 300, k), c), c, 12, 50
        k = seg(t, B[7], DUR); c = V((0, 300, lerp(-70, -80, k))); return polar(lerp(-20, -26, k), lerp(14, 16, k), lerp(1250, 1350, k), c), c, 16, 50

    def set_curtain(key, e):
        th = front_edge_theta(e) if key == "F" else rear_edge_theta(e); zp = ZP[key]; sgn = 1 if key == "F" else -1
        c, s = math.cos(th), sgn * math.sin(th)
        for i, o in enumerate(CURT[key]): o.location = (XP + R[i] * c, o.location.y, zp + R[i] * s)
        for (o, sh, i) in LEV[key]: o.location = (XP, o.location.y, zp + SOFF[(key, sh)]); o.rotation_euler = (0, -math.atan2(s, c), 0)
        for (p, sh, i, yc) in PINS[key]: p.location = (XP + R[i] * c, yc, zp + R[i] * s + SOFF[(key, sh)])
        return c, s
    def update(t):
        ef, er, k = edges(t); set_curtain("F", ef); set_curtain("R", er)
        LENS.location = (0, lens_y(t), 0); HALF["L"].location = (-halves_x(t), 0, 0); HALF["R"].location = (halves_x(t), 0, 0); SEN.location = (0, SEN_Y + sensor_y(t), 0)
        ROT.rotation_euler = (0, -fan_angle(t), 0)
        lb.inputs["Emission Strength"].default_value = 2.2 * lcd_on(t)
        inside = B[2] <= t < B[6]
        for o, z in ROWS:
            x = row_exposure(t, z); lit = 1.0 if (k >= 0 and ef < z < er and inside) else 0.0          # row under the open slit right now
            o.color = (*[LIME[i] * 1.5 * x + 0.12 * lit for i in range(3)], 1)
        for o in TRI: o.hide_render = inside
        for o in [HALF["L"], HALF["R"], LENS] + list(HALF["L"].children_recursive) + list(HALF["R"].children_recursive) + list(LENS.children_recursive):
            o.hide_render = True if o in CUTTERS else inside
        INL.data.energy = 3.0e4 if inside else 0.0; FRONTK.data.energy = 4.5e5 if inside else 0.0
        loc, tgt, Nf, fl_ = camera(t); cam.location = loc; cam.data.lens = fl_
        d = tgt - loc; zc = -d.normalized(); up = V((0, 0, 1)); xc = up.cross(zc).normalized(); yc = zc.cross(xc)
        cam.rotation_quaternion = Matrix((xc, yc, zc)).transposed().to_quaternion(); cam.data.dof.focus_distance = d.length; cam.data.dof.aperture_fstop = Nf
    global FANREF; FANREF = (CAM, ROT, cam)
    return sc, update


def photo(out, n=41, res=(480, 320)):
    """Fan seen from the lens (40 mm on 36x24, 3:2), n views spread over the 5 ms the slit needs at 1/1000 s (20 rev/s)."""
    sc, update = build(res, 16); CAM, ROT, cam = FANREF
    update(0.0); CAM.hide_render = True
    for o in CAM.children_recursive: o.hide_render = True
    cam.location = V((0, 96.0, 0)); cam.data.lens = 50; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.dof.use_dof = False
    cam.rotation_quaternion = (V((0, 1, 0))).to_track_quat("-Z", "Z")
    os.makedirs(out, exist_ok=True)
    for j in range(n):
        tr = 5e-3 * j / (n - 1); ROT.rotation_euler = (0, -2 * PI * FAN_REAL * tr, 0)
        sc.render.filepath = f"{out}/p_{j:03d}.png"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("photo view", j, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "photo": photo(sys.argv[2]); sys.exit()
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
