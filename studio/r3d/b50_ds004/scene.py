"""NOISE-CANCELLING HEADPHONES — Campus Atlas Europe YouTube Short (CAE-B50-DS004). Real 3D, Blender Cycles. World unit = 1 mm.
Over-ear headphones on a test head (ear-canal entrance at x = 75 mm). Right cup can be shown cut open (270 deg lathe sweep).
Air = beads moved by the travelling-wave formula (motion.py, time slowed x400, displacement exaggerated); cone moves with the
anti-noise signal. Clearances are checked in geomcheck.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from kit3d import *
from motion import *
TCD = os.environ.get("TC", "/home/claude/nc")
EZ = 150.0                                     # ear height
HRX, HRY, HRZ, HCZ = 75.0, 98.0, 150.0, EZ + 25.0   # superellipsoid head: |x/a|^4+|y/b|^4+|(z-c)/d|^4 = 1
BANDZ = EZ + 95.0                              # headband arc centre height
CUT = (math.pi, 2 * math.pi)                   # cutaway sweep: the -y half is removed, section plane y = 0
def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))

# ---------------------------------------------------------------- profiles (axial x, radius) of the right cup; left = mirror
def rrect(cx, cr, hx, hr, rad, n=6):
    pts = []
    for (qx, qr, a0) in ((cx + hx - rad, cr + hr - rad, 0), (cx - hx + rad, cr + hr - rad, 90), (cx - hx + rad, cr - hr + rad, 180), (cx + hx - rad, cr - hr + rad, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((qx + rad * math.cos(a), qr + rad * math.sin(a)))
    return pts
SHELL = [(100, 51.6), (103, 52.5), (117, 52.5), (125, 50.6), (130.5, 46), (133, 39), (133, 0.01), (130.6, 0.01), (130.6, 38), (128.6, 44), (123.6, 48.3), (116, 50.2), (103, 50.2), (100.4, 49.4)]
CUSH = rrect(87.65, 39.0, 12.35, 12.0, 7.0)    # x 75.3..100, r 27..51
BAFFLE = [(103.0, 21.5), (103.0, 50.0), (105.0, 50.0), (105.0, 21.5)]
CONE = [(104.5, 19.0), (110.5, 7.0), (110.5, 8.2), (105.6, 19.0)]
COIL = [(110.5, 6.7), (116.0, 6.7), (116.0, 7.3), (110.5, 7.3)]
TOPPLATE = [(112.5, 8.2), (115.0, 8.2), (115.0, 16.0), (112.5, 16.0)]
MAGNET = [(115.0, 9.0), (119.0, 9.0), (119.0, 15.0), (115.0, 15.0)]
BACKP = [(119.0, 0.01), (121.0, 0.01), (121.0, 16.0), (119.0, 16.0)]
POLE = [(112.0, 0.01), (119.0, 0.01), (119.0, 5.6), (112.0, 5.6)]
CAP = [(110.5 - 3.5 * math.cos(math.radians(a)) * 1.0, 7.0 * math.sin(math.radians(a))) for a in range(0, 91, 10)][::-1]
CAP = [(110.5 - 3.5 * math.sin(math.radians(a)), 7.0 * math.cos(math.radians(a))) for a in range(0, 91, 10)] + [(110.5, 0.01)]
SURR = [(104.5 + 1.0 * math.sin(math.radians(a)) * -1, 20.2 + 1.0 * math.cos(math.radians(a))) for a in range(0, 181, 15)]
SURR = [(104.5 - 1.1 * math.sin(math.radians(a)), 20.2 + 1.05 * math.cos(math.radians(a))) for a in range(0, 181, 15)] + [(104.5 - 0.6 * math.sin(math.radians(a)), 20.2 + 0.55 * math.cos(math.radians(a))) for a in range(180, -1, -15)]
OUT_MIC = (127.6, 35.5, -0.45)                 # outer (feed-forward) mic: x start, radius, sweep angle (on the remaining shell)
IN_MIC = (98.9, 22.0, 3.60)                    # inner (feedback) mic in front of the baffle


def rot_pt(h, q, a): return V((h, -q * math.sin(a), q * math.cos(a)))


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 3; sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#D8D6D0"), 1); bg.inputs[1].default_value = 0.22
    def mat(n, h, metal, r, sheen=0.0, bump=0.0, bscale=3.0):
        m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = sheen
        if bump:
            nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
            bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        return m
    IVORY = mat("ivory", "#E8E6DF", 0.0, 0.50, bump=0.03, bscale=6)
    CUT_FACE = mat("cutface", "#CFCBC0", 0.0, 0.62)
    LEATH = mat("leather", "#3A3D42", 0.0, 0.62, sheen=0.2, bump=0.12, bscale=0.9)
    FOAM = mat("foam", "#4A4E55", 0.0, 0.70)
    ALU = brushed("alu", (0.62, 0.63, 0.65), 0.45, (0.02, 0.02, 0.6))
    STEELD = rk.material("steeld", (0.30, 0.31, 0.33), 1.0, 0.48)
    CONEM = mat("conepaper", "#8E9196", 0.0, 0.66, bump=0.05, bscale=2.0)
    SURRM = mat("rubber", "#2E3034", 0.0, 0.65)
    COPPER = rk.material("coilcopper", hexcol("#9A6B57"), 1.0, 0.5)
    PCBM = mat("pcb", "#3F5A4E", 0.0, 0.55); CHIP = mat("chip", "#232528", 0.0, 0.5)
    MICM = mat("mic", "#2A2C30", 0.0, 0.55); MESH = rk.material("micmesh", (0.45, 0.46, 0.48), 1.0, 0.55)
    SECT = {}
    HEAD = mat("head", "#A7A39A", 0.0, 0.70, bump=0.02, bscale=4); HOLE = mat("hole", "#1E1F22", 0.0, 0.8)
    TABLE = mat("table", "#C9C5BC", 0.0, 0.68)
    SECT.update({"steeld": mat("steelcut", "#7A7D82", 0.6, 0.45), "conepaper": mat("conecut", "#A3A6AA", 0.0, 0.66), "leather": mat("foamcut", "#6C7076", 0.0, 0.70, bump=0.15, bscale=12), "foam": mat("foamcut2", "#6A6E74", 0.0, 0.70)})
    TEAL = rk.material("teal", hexcol("#4C9897"), 0.0, 0.5); PURP = rk.material("purple", hexcol("#857B9B"), 0.0, 0.5)
    BEADM = bpy.data.materials.new("bead"); BEADM.use_nodes = True; nt = BEADM.node_tree; bb = nt.nodes["Principled BSDF"]; oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], bb.inputs["Base Color"]); bb.inputs["Roughness"].default_value = 0.5
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); tb = bpy.context.active_object; tb.scale = (4000, 4000, 1); tb.data.materials.append(TABLE)
    # ------------------------------------------------------------ test head (rounded block) with ear-canal entrances
    # mannequin test head: superellipsoid (flat sides so the cushions seal), neck and base
    vs, fs = [], []; NU, NV = 96, 64
    for j in range(NV + 1):
        v = -PI / 2 + PI * j / NV
        for i in range(NU):
            u = 2 * PI * i / NU; cu, su, cv, sv = math.cos(u), math.sin(u), math.cos(v), math.sin(v)
            sg = lambda q, e: math.copysign(abs(q) ** e, q)
            vs.append((HRX * sg(cv, 0.5) * sg(cu, 0.5), HRY * sg(cv, 0.5) * sg(su, 0.5), HCZ + HRZ * sg(sv, 0.5)))
    for j in range(NV):
        for i in range(NU): fs.append((j * NU + i, j * NU + (i + 1) % NU, (j + 1) * NU + (i + 1) % NU, (j + 1) * NU + i))
    head = mesh("head", vs, fs, HEAD, split=80); head.data.validate(); [setattr(pp, "use_smooth", True) for pp in head.data.polygons]
    cyl(40.0, HCZ - HRZ + 20, (0, 0, (HCZ - HRZ + 20) / 2 + 10), HEAD, 96, rot=(0, 0, 0))
    cyl(92.0, 12.0, (0, 0, 6.0), HEAD, 128, rot=(0, 0, 0), bev=3.0)
    for s in (-1, 1):
        hc = cyl(3.8, 30, (s * 75, 0, EZ), HOLE, 48, rot=(0, PI / 2, 0)); hc.hide_render = True
        bo = head.modifiers.new(f"ear{s}", "BOOLEAN"); bo.object = hc; bo.operation = "DIFFERENCE"
        lathe(f"canal{s}", [(s * 75 - s * 14, 0.01), (s * 75 - s * 1.2, 0.01), (s * 75 - s * 1.2, 3.75), (s * 75 - s * 14, 3.75)], HOLE, n=48)
    # ------------------------------------------------------------ headphones
    HP = empty("HP")
    def cup(s, a0, a1, tag):
        g = empty(f"cup{s}{tag}", HP); mx = lambda P: [(s * h, q) for h, q in P]
        full = a1 - a0 > 6.2
        def L(n, P, m, par=g):
            o = lathe(f"{n}{s}{tag}", mx(P), m, n=128 if full else 97, parent=par, a0=a0, a1=a1)
            if not full:
                o.data.materials.append(SECT.get(m.name, CUT_FACE)); o.data.polygons[-1].material_index = 1; o.data.polygons[-2].material_index = 1
            return o
        L("shell", SHELL, IVORY); L("cush", CUSH, LEATH); L("baffle", BAFFLE, FOAM if not full else FOAM)
        for P in (TOPPLATE, MAGNET, BACKP, POLE): L("mag", P, STEELD)
        L("trim", [(100.0, 50.2), (101.6, 50.2), (101.6, 52.9), (100.0, 52.4)], ALU); L("capring", [(133.0, 29.0), (133.6, 29.0), (133.6, 31.0), (133.0, 31.0)], ALU)
        L("cap", [(133.0, 0.01), (133.4, 0.01), (133.4, 29.0), (133.0, 29.0)], ALU)
        mv = empty(f"cone{s}{tag}", g)
        L("cone", CONE, CONEM, mv); L("cap", CAP, CONEM, mv); L("coil", COIL, COPPER, mv); sr = L("surr", SURR, SURRM)
        # basket spokes (static), between baffle hole edge and the top plate
        for k in range(4):
            a = PI / 4 + k * PI / 2
            if not full and (a % (2 * PI)) < CUT[0]: continue
            p0 = rot_pt(105.2, 23.0, a); p1 = rot_pt(112.6, 15.6, a); p0.x *= s; p1.x *= s
            b = bar(STEELD, 0.8); b.parent = g
            d = p1 - p0; b.location = p0; b.rotation_quaternion = d.to_track_quat("Z", "Y"); b.scale = (1, 1, d.length)
        # cut faces get a lighter matte so the section reads (same object, the end caps use the material too)
        return g, mv
    CUPS = {}
    for s in (-1, 1):
        CUPS[(s, "full")] = cup(s, 0.0, 2 * PI, "F")
    CUPS[(1, "cut")] = cup(1, CUT[0], CUT[1], "C")
    # mics, board (right cup only, visible in both versions; left cup gets its outer mic port too)
    MICS = {}
    for s in (-1, 1):
        x0, r, a = OUT_MIC; c0 = rot_pt(x0, r, a); c0.x *= s
        m = cyl(2.6, 6.0, (s * (x0 + 3.0), c0.y, EZ + c0.z), MICM, 32, rot=(0, PI / 2, 0), parent=HP)
        torus(3.0, 0.5, (s * 133.2, c0.y, EZ + c0.z), MESH, HP, rot=(0, PI / 2, 0), seg_=48)
        cyl(2.9, 0.4, (s * 133.15, c0.y, EZ + c0.z), MESH, 32, rot=(0, PI / 2, 0), parent=HP)
        MICS[s] = m
    x0, r, a = IN_MIC; c1 = rot_pt(x0, r, a); inmic = cyl(2.6, 4.1, (x0 + 2.05, c1.y, EZ + c1.z), MICM, 32, rot=(0, PI / 2, 0), parent=HP)
    cyl(2.2, 0.3, (x0 - 0.1, c1.y, EZ + c1.z), MESH, 32, rot=(0, PI / 2, 0), parent=HP)
    board = box((14.0, 1.6, 18.0), (117.0, 22.8, EZ + 27.0), PCBM, bev=0.3, parent=HP)
    chip = box((6.0, 1.2, 6.0), (116.0, 21.4, EZ + 28.5), CHIP, bev=0.2, parent=HP)
    for k in range(5): box((1.0, 0.4, 0.5), (112.5 + k * 1.6, 21.6, EZ + 20.5), ALU, bev=0.05, parent=HP)
    px, py, pz = 116.0, 21.4, 28.5
    # move cup groups to ear height
    for g, mv in CUPS.values(): g.location = (0, 0, EZ)
    # ------------------------------------------------------------ yokes, sliders, headband
    RYOKE = []; _b0 = set(bpy.data.objects)
    for s in (-1, 1):
        if s == 1: _b0 = set(bpy.data.objects)
        for yy in (-1, 1):
            pin = cyl(2.4, 4.4, (s * 116, yy * 54.6, EZ), ALU, 32, rot=(PI / 2, 0, 0), parent=HP)                    # pivot pins
            arm = box((8.0, 4.0, 66.0), (s * 116, yy * 58.6, EZ + 31.0), ALU, bev=1.2, parent=HP)                  # fork arms
            if s == 1 and yy == -1: FRONT_YOKE = [pin, arm]
        box((10.0, 121.2, 6.0), (s * 116, 0, EZ + 65.0), ALU, bev=1.6, parent=HP)                            # crossbar
        cyl(3.0, 28.0, (s * 116, 0, EZ + 82.0), ALU, 32, rot=(0, 0, 0), parent=HP)                            # slider rod
        for k in range(4): torus(3.05, 0.22, (s * 116, 0, EZ + 73 + 3 * k), STEELD, HP, rot=(0, 0, 0), seg_=32)   # size marks
        box((14.0, 40.0, 12.0), (s * 116, 0, BANDZ - 2.0), IVORY, bev=3.0, parent=HP)
        if s == 1: RYOKE = [o for o in bpy.data.objects if o not in _b0]                         # slider housing
    def band(name, R, th, w, a0, a1, m, n=120):
        vs, fs = [], []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; cx, cz = math.cos(a), math.sin(a)
            for (rr, yy) in ((R - th / 2, -w / 2), (R + th / 2, -w / 2), (R + th / 2, w / 2), (R - th / 2, w / 2)): vs.append((rr * cx, yy, BANDZ + rr * cz))
        for i in range(n):
            for j in range(4): fs.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))
        fs += [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)]
        o = mesh(name, vs, fs, m, HP, split=60); bevel(o, 1.2); return o
    band("band", 116.0, 7.0, 36.0, 0.0, PI, IVORY)
    band("pad", 104.5, 16.0, 30.0, 0.50, PI - 0.50, LEATH)
    # ------------------------------------------------------------ air beads
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=2.2); proto = bpy.context.active_object; proto.data.materials.append(BEADM)
    bpy.ops.object.shade_smooth(); proto.hide_render = True
    OUTB, INB = [], []
    import random
    rnd = random.Random(4); pts = []
    while len(pts) < 600:
        p = V((rnd.uniform(146, 420), rnd.uniform(-100, 100), rnd.uniform(EZ - 85, EZ + 85)))
        if all((p - q).length > 11.0 for q in pts): pts.append(p)
    for p in pts: o = link(bpy.data.objects.new("b", proto.data)); o.location = p; OUTB.append((o, p))
    for xx in (81.0, 90.0):
        for (yy, zz) in [(0, 0), (0, 9), (0, -9), (9, 0), (-9, 0), (9, 9), (9, -9), (-9, 9), (-9, -9), (0, 18), (0, -18), (18, 0), (-18, 0)]:
            o = link(bpy.data.objects.new("bi", proto.data)); o.scale = (0.9, 0.9, 0.9); p = V((xx, yy, EZ + zz)); o.location = p; INB.append((o, p))
    TEALC, PURPC, NEUT = hexcol("#4C9897"), hexcol("#857B9B"), hexcol("#B9C2C0")
    # ------------------------------------------------------------ lights (soft studio) + camera
    KEY = rk.area_light(sc, (-500, -620, 760), 5.0e6, 600, (40, 0, 160)); KEY.data.color = (1.0, 0.98, 0.95)
    FIL = rk.area_light(sc, (720, -420, 300), 1.6e6, 600, (40, 0, 160)); FIL.data.color = (0.94, 0.96, 1.0)
    RIM = rk.area_light(sc, (120, 700, 520), 2.4e6, 500, (40, 0, 160))
    FRONT = rk.area_light(sc, (150, -300, 330), 0.0, 260, (104, 0, EZ)); FRONT.data.color = (1.0, 0.99, 0.97)
    for Lt in (KEY, FIL, RIM, FRONT): Lt.visible_camera = False
    cam = rk.camera(sc, (0, -800, 300), (0, 0, 150), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.clip_start = 1; cam.data.clip_end = 10000
    cam.data.dof.use_dof = True; cam.rotation_mode = "QUATERNION"

    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    def camera(t):
        """location, target, f-number"""
        if t < B[1]:
            k = seg(t, -0.3, B[1] + 0.4); c = V((lerp(80, 70, k), 0, lerp(205, 195, k) + drop(t) * 0.5)); return polar(lerp(44, 52, k), lerp(14, 11, k), lerp(780, 700, k), c), c, 16
        if t < B[2]:
            k = seg(t, B[1], B[2]); c = V((lerp(106, 110, k), 0, EZ + 10)); return polar(lerp(24, 12, k), lerp(22, 16, k), lerp(360, 310, k), c), c, 14
        if t < B[3]:
            k = seg(t, B[2], B[3]); c = V((lerp(112, 109, k), 0, EZ + 2)); return polar(lerp(6, 16, k), lerp(12, 18, k), lerp(190, 165, k), c), c, 11
        if t < B[4]:
            k = seg(t, B[3], B[4]); c = V((lerp(90, 87, k), 0, EZ)); return polar(lerp(-8, 4, k), lerp(8, 14, k), lerp(185, 165, k), c), c, 11
        if t < B[5]:
            k = seg(t, B[4], B[5]); c = V((lerp(120, 170, k), 0, EZ + 20)); return polar(lerp(14, 8, k), lerp(14, 10, k), lerp(900, 1050, k), c), c, 18
        if t < B[6]:
            k = seg(t, B[5], B[6]); c = V((lerp(110, 114, k), 0.0, EZ + lerp(18, 22, k))); return polar(lerp(-4, 6, k), lerp(10, 6, k), lerp(135, 112, k), c), c, 10
        if t < B[7]:
            k = seg(t, B[6], B[7]); c = V((lerp(94, 90, k), 0, EZ + 2)); return polar(lerp(12, 0, k), lerp(18, 10, k), lerp(225, 200, k), c), c, 11
        k = seg(t, B[7], DUR); c = V((lerp(60, 40, k), 0, 195)); return polar(lerp(40, 14, k), lerp(14, 18, k), lerp(820, 860, k), c), c, 16

    B = shot_bounds
    def update(t):
        HP.location = (0, 0, drop(t))
        cut = CUTAWAY[0] <= t < CUTAWAY[1]
        FRONT.data.energy = 2.2e6 if cut else 0.0
        macro_y = B[2] <= t < B[4] or B[5] <= t < B[7]
        for o in RYOKE: o.hide_render = macro_y
        for o in FRONT_YOKE: o.hide_render = cut
        macro = B[2] <= t < B[4] or B[5] <= t < B[7]
        for o, p in OUTB: o.hide_render = macro
        for (s, kind), (g, mv) in CUPS.items():
            show = (kind == "cut") == cut if s == 1 else True
            for o in [g] + list(g.children_recursive): o.hide_render = not show
        CUPS[(1, "full")][1].location = (cone_x(t), 0, 0); CUPS[(1, "cut")][1].location = (cone_x(t), 0, 0)
        CUPS[(-1, "full")][1].location = (-cone_x(t), 0, 0)
        for o, p in OUTB:
            o.location = (p.x - noise_disp(t, p.x), p.y, p.z + drop(t) * 0)
            pr = math.cos(phase(t, p.x)); k = 0.5 + 0.5 * pr
            o.color = (*[TEALC[i] * (0.62 + 0.55 * k) for i in range(3)], 1)
        a = anc(t)
        for o, p in INB:
            o.location = (p.x - inner_disp(t, p.x), p.y, p.z + drop(t))
            pr = math.cos(phase(t, p.x)) * (1 - (1 - RESID) * a); k = 0.5 + 0.5 * pr; base = [TEALC[i] + (NEUT[i] - TEALC[i]) * a for i in range(3)]
            o.color = (*[base[i] * (0.62 + 0.55 * k) for i in range(3)], 1)
        loc, tgt, Nf = camera(t); cam.location = loc
        d = tgt - loc; zc = -d.normalized(); up = V((0, 0, 1)); xc = up.cross(zc).normalized(); yc = zc.cross(xc)
        cam.rotation_quaternion = Matrix((xc, yc, zc)).transposed().to_quaternion(); cam.data.dof.focus_distance = d.length; cam.data.dof.aperture_fstop = Nf
    return sc, update


if __name__ == "__main__":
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
