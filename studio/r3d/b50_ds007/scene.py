"""TWO INTERLEAVED BOOKS — Campus Atlas Europe YouTube Short (CAE-B50-DS007). Real 3D, Blender Cycles. World unit = 1 mm.
Every sheet is a real swept solid following bgeom.zpath (tested for interpenetration in bgeom.py). The pull rig is a spring gauge:
posts slide outward on a rail, the books (static, they hold) do not move, so the post travel goes into the spring (extension e).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "bearing")]
from kit3d import *
import bgeom as G
from motion import *
TCD = os.environ.get("TC", "/home/claude/bk")
Y_PAIR = -190.0                       # where the single-pair demo stands on the table
XH = G.XO + G.D + G.XC + 12.8 + 16.0   # hook x of the books gauge (|x|) = cord start + 16 mm
L0 = 46.0                             # spring rest length


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def paper_mat(name):
    """sheet colour comes from the object colour (tension map); matte paper with fibre bump and a little sheen."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    oi, nz, bp = N("ShaderNodeObjectInfo"), N("ShaderNodeTexNoise"), N("ShaderNodeBump")
    nt.links.new(oi.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.62; b.inputs["Sheen Weight"].default_value = 0.25
    nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 6; bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def sheet_solid(name, xs, zf, mat, y0=-G.WY, y1=G.WY, parent=None):
    """thin swept solid: centre line z = zf(x), thickness TS measured along the normal."""
    vs, fs = [], []
    for x in xs:
        z = zf(x); h = 1e-3; s = (zf(x + h) - zf(x - h)) / (2 * h); n = (-s, 1.0); L = math.hypot(*n); nx, nz = n[0] / L * G.TS / 2, n[1] / L * G.TS / 2
        for (dx, dz) in ((-nx, -nz), (nx, nz)):
            for yy in (y0, y1): vs.append((x + dx, yy, z + dz))
    n = len(xs); idx = lambda i, k, yy: i * 4 + k * 2 + yy
    for i in range(n - 1):
        fs += [(idx(i, 1, 0), idx(i + 1, 1, 0), idx(i + 1, 1, 1), idx(i, 1, 1)), (idx(i, 0, 0), idx(i, 0, 1), idx(i + 1, 0, 1), idx(i + 1, 0, 0)),
               (idx(i, 0, 0), idx(i + 1, 0, 0), idx(i + 1, 1, 0), idx(i, 1, 0)), (idx(i, 0, 1), idx(i, 1, 1), idx(i + 1, 1, 1), idx(i + 1, 0, 1))]
    fs += [(idx(0, 0, 0), idx(0, 1, 0), idx(0, 1, 1), idx(0, 0, 1)), (idx(n - 1, 0, 0), idx(n - 1, 0, 1), idx(n - 1, 1, 1), idx(n - 1, 1, 0))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate()
    o = link(bpy.data.objects.new(name, me), parent); o.data.materials.append(mat)
    bm_fix(o); return o


def bm_fix(o):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()


def helix(name, r, wire, turns, mat, parent=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = wire; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); n = int(turns * 24); sp.points.add(n)
    o = link(bpy.data.objects.new(name, cu), parent); o.data.materials.append(mat); o["n"] = n; o["r"] = r; o["turns"] = turns; return o


def set_helix(o, x0, x1, yc, zc):
    sp = o.data.splines[0]; n = o["n"]; r = o["r"]; T = o["turns"]
    for i in range(n + 1):
        u = i / n; a = 2 * math.pi * T * u; sp.points[i].co = (x0 + (x1 - x0) * u, yc + r * math.cos(a), zc + r * math.sin(a), 1)


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 3; sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*hexcol("#D9D6CE"), 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.22
    PAPER = paper_mat("paper")
    CA = rk.material("coverA", hexcol("#4A6F94"), 0.0, 0.62); CB = rk.material("coverB", hexcol("#5E8C6A"), 0.0, 0.62)
    for m in (CA, CB): m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.3
    ST = brushed("steel", (0.55, 0.56, 0.58), 0.45, (0.02, 0.5, 0.02)); STD = rk.material("steeldark", (0.30, 0.31, 0.33), 1.0, 0.55)
    SPR = rk.material("spring", (0.62, 0.63, 0.65), 1.0, 0.40); CORD = rk.material("cord", hexcol("#3A3F45"), 0.0, 0.75)
    TAB = rk.material("table", hexcol("#9E9990"), 0.0, 0.68)
    AT = rk.material("arT", hexcol("#2F4F8F"), 0.0, 0.5); AN = rk.material("arN", hexcol("#2E7D6E"), 0.0, 0.5)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); tb = bpy.context.active_object; tb.scale = (3000, 3000, 1); tb.data.materials.append(TAB)
    # ------------------------------------------------------------------ books
    BA, BB = empty("bookA"), empty("bookB")
    SHEETS = []                                         # (object, book, n from the middle 1..31)
    for book, par in (("A", BA), ("B", BB)):
        xs = G.xs_samples(book)
        for j in range(G.NL):
            cover = j in (0, G.NL - 1)
            o = sheet_solid(f"{book}{j}", xs, (lambda x, j=j, book=book: G.zpath(x, j, book)), (CA if book == "A" else CB) if cover else PAPER, parent=par)
            n = int(abs(G.q(j)) + 0.5); SHEETS.append((o, book, n, cover)); o.color = (*hexcol("#E5DED0"), 1)
        # spine (cover wraps round the glued block)
        sx = -G.XO - G.D - G.XC - 0.6
        box((1.2, 2 * G.WY, G.NL * G.EPS + 0.3), ((sx if book == "A" else -sx), 0, G.ZC), CA if book == "A" else CB, bev=0.5, parent=par)
    # ------------------------------------------------------------------ pull rigs (books at y = 0, single pair at Y_PAIR)
    RIG = {}
    def rig(key, yc, zc, xclamp, jaw_h, parent_of):
        pr = key == "pr"
        for s in (-1, 1):
            g = empty(f"{key}{s}", parent_of(s))        # moves with its book / sheet
            jl = 10.0 if pr else G.XC - 2
            if pr:                                                                          # weighted clamp bar resting on the sheet
                box((jl, 2 * G.WY + 10, 2.0), (s * (xclamp - jl / 2), yc, 1.62), ST, bev=0.5, parent=g)
            else:
                for zz in (zc + jaw_h / 2 + 1.0, zc - jaw_h / 2 - 1.0):                  # jaws above and below the spine block
                    box((jl, 2 * G.WY + 10, 2.0), (s * (xclamp - jl / 2), yc, zz), ST, bev=0.6, parent=g)
                for yy in (yc - G.WY - 3.0, yc + G.WY + 3.0):                             # clamp screws (outside the pages)
                    cyl(1.6, jaw_h + 6.0, (s * (xclamp - jl / 2), yy, zc), STD, 32, rot=(0, 0, 0), parent=g)
            bz, bh = ((4.0, 7.0) if pr else (zc, jaw_h + 4.0))
            box((4.0, 12.0, bh), (s * (xclamp + 3.4), yc, bz), ST, bev=0.6, parent=g)                # end bar
            torus(3.2, 0.9, (s * (xclamp + 9.6), yc, zc), ST, g, rot=(PI / 2, 0, 0), seg_=48)       # eye
            cord = cyl(0.8, 1.0, (0, 0, 0), CORD, 16, rot=(0, PI / 2, 0)); hook = empty(f"{key}h{s}")
            torus(2.6, 0.8, (0, 0, 0), STD, hook, rot=(PI / 2, 0, 0), seg_=40); cyl(4.2, 2.0, (s * 4.0, 0, 0), ST, 48, rot=(0, PI / 2, 0), parent=hook)
            sp = helix(f"{key}sp{s}", 3.4, 0.5, 11, SPR); rod = cyl(0.9, 1.0, (0, 0, 0), ST, 16, rot=(0, PI / 2, 0))
            post = empty(f"{key}p{s}")
            box((6.0, 20.0, zc + 8.0), (s * 3.0, 0, (zc + 8.0) / 2), ST, bev=0.8, parent=post); box((18.0, 26.0, 3.0), (s * 3.0, 0, 3.1), STD, bev=0.6, parent=post)
            box((200.0, 14.0, 1.6), (s * (xclamp + 120), yc, 0.8), STD, bev=0.4)          # rail
            RIG[(key, s)] = dict(cord=cord, hook=hook, sp=sp, rod=rod, post=post, yc=yc, zc=zc, xe=s * (xclamp + 12.8))
    rig("bk", 0.0, G.ZC, G.XO + G.D + G.XC, G.NL * G.EPS, lambda s: BB if s > 0 else BA)
    _before = set(bpy.data.objects)
    PA, PB = empty("pairA"), empty("pairB")
    pa = sheet_solid("pairAs", [-(G.LS - G.XO) + k * G.LS / 60 for k in range(61)], lambda x: G.TS / 2 + 0.03, PAPER, y0=Y_PAIR - G.WY, y1=Y_PAIR + G.WY, parent=PA)
    pa.color = (*hexcol("#E5DED0"), 1)
    pbm = bpy.data.meshes.new("pairBs"); pb = link(bpy.data.objects.new("pairBs", pbm), PB); pb.data.materials.append(PAPER); pb.color = (*hexcol("#ECE6DA"), 1)
    rig("pr", Y_PAIR, 5.0, G.LS - G.XO, 3.0, lambda s: PB if s > 0 else PA)
    # edge stripes so the two single sheets read as "book A" / "book B": thin coloured clamp pads
    for s, m in ((-1, CA), (1, CB)): box((10.0, 2 * G.WY + 10, 0.6), (s * (G.LS - G.XO - 5), Y_PAIR, 2.92), m, bev=0.2, parent=PA if s < 0 else PB)
    PAIR_OBJS = [o for o in bpy.data.objects if o not in _before]
    # ------------------------------------------------------------------ force arrows (model, shot 4)
    ARR = {}
    for k, m in (("T", AT), ("N", AN)): ARR[k] = (bar(m, 0.9), cone(m, 2.4, 5.0))
    # ------------------------------------------------------------------ lights (soft studio)
    KEY = rk.area_light(sc, (-260, -220, 320), 2.4e6, 260, (0, 0, 0)); KEY.data.color = (1.0, 0.98, 0.95)
    FIL = rk.area_light(sc, (240, -160, 160), 0.6e6, 300, (0, 0, 0)); FIL.data.color = (0.93, 0.96, 1.0)
    RIM = rk.area_light(sc, (60, 340, 220), 1.0e6, 260, (0, 0, 0))
    for L in (KEY, FIL, RIM): L.visible_camera = False
    cam = rk.camera(sc, (0, -300, 200), (0, 0, 0), lens=50); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.clip_start = 0.5; cam.data.clip_end = 8000
    cam.data.dof.use_dof = True; cam.rotation_mode = "QUATERNION"
    PAPERC, TINT = hexcol("#E5DED0"), {"A": hexcol("#1F3F75"), "B": hexcol("#1F5A43")}

    def polar(az, el, d, c): a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    FX = -G.XO - G.D / 2                                    # middle of book A's fan-out
    def camera(t):
        """location, target, focus point, f-number, lens"""
        b = shot_bounds
        if t < b[1]:                                           # hook: 3/4 view along the pull axis, slow push-in
            k = seg(t, -0.2, b[1] + 0.3); c = V((lerp(-10, 0, k), 0, 10)); return polar(lerp(-64, -54, k), lerp(30, 27, k), lerp(430, 360, k), c), c, c, 13, 50
        if t < b[2]:                                           # single pair slides apart
            k = seg(t, b[1], b[2]); c = V((0, Y_PAIR, 0)); return polar(lerp(-40, -30, k), lerp(44, 38, k), lerp(400, 370, k), c), c, c, 13, 50
        if t < b[3]:                                           # side view of the fan-out, dolly along it
            k = seg(t, b[2], b[3]); c = V((lerp(-78, -48, k), -G.WY, G.ZC - 2)); return polar(lerp(-8, 6, k), lerp(10, 14, k), lerp(185, 150, k), c), c, c, 11, 50
        if t < b[4]:                                           # side macro + force arrows
            k = seg(t, b[3], b[4]); c = V((lerp(FX - 3, FX + 3, k), -G.WY, G.ZC + 10)); return polar(lerp(5, -5, k), lerp(6, 4, k), lerp(118, 106, k), c), c, c, 9, 50
        if t < b[5]:                                           # tension map: side cutaway, pull back over the whole stack
            k = seg(t, b[4], b[5]); c = V((lerp(-40, -5, k), -G.WY, G.ZC + lerp(8, 30, k))); return polar(lerp(-10, -38, k), lerp(10, 18, k), lerp(200, 360, k), c), c, c, 12, 50
        if t < b[6]:                                           # model numbers: slow orbit, high 3/4
            k = seg(t, b[5], b[6]); c = V((0, 0, 10)); return polar(lerp(-44, -24, k), lerp(36, 42, k), lerp(480, 500, k), c), c, c, 14, 50
        if t < b[7]:                                           # exploded separation
            k = seg(t, b[6], b[7]); c = V((lerp(10, 60, k), 0, 10)); return polar(lerp(-52, -36, k), lerp(32, 36, k), lerp(540, 600, k), c), c, c, 14, 50
        k = seg(t, b[7], DUR); c = V((60, 0, 10)); return polar(lerp(-36, -30, k), lerp(36, 40, k), lerp(600, 630, k), c), c, c, 14, 50

    def place_rig(key, s, e, shift):
        R = RIG[(key, s)]; yc, zc = R["yc"], R["zc"]
        xe = R["xe"] + shift                                   # cord start (eye) x
        xh = xe + s * 16.0                                     # hook (moves with the book)
        xs0 = xh + s * 5.0                                     # spring starts at the hook plate
        xp = xs0 + s * (L0 + e)                                # post face: spring length = rest length + extension
        c = R["cord"]; c.location = ((xe + xh) / 2, yc, zc); c.scale = (1, 1, abs(xh - xe))
        R["hook"].location = (xh, yc, zc); set_helix(R["sp"], xs0, xp, yc, zc)
        r = R["rod"]; r.location = ((xs0 + xp) / 2, yc, zc); r.scale = (1, 1, abs(xp - xs0))
        R["post"].location = (xp, yc, 0)

    def update(t):
        e = pull_e(t); sep = sep_x(t)
        hp = not (shot_bounds[1] - 0.05 <= t < shot_bounds[2] + 0.05)
        for o in PAIR_OBJS:
            if o.type != 'EMPTY': o.hide_render = hp
        BB.location = (sep, 0, 0)
        place_rig("bk", -1, e, 0.0); place_rig("bk", 1, e, sep)
        u = pair_u(t); PA.location = (-u, 0, 0); PB.location = (u, 0, 0)
        place_rig("pr", -1, pair_e(t), -u); place_rig("pr", 1, pair_e(t), u)
        # sheet B of the pair lies on A where they overlap, steps down at A's right edge (rebuilt each frame)
        xr = (G.XO) - u - u                                   # A's right end in B's frame (B moved +u)
        xs = sorted(set([-G.XO + k * G.LS / 120 for k in range(121)] + [xr + d_ for d_ in (-0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5)]))
        xs = [x for x in xs if -G.XO <= x <= G.LS - G.XO]
        zf = lambda x: G.TS / 2 + 0.03 + G.EPS * (1 - G.S((x - xr) / 4.0))
        tmp = sheet_solid("tmp", xs, zf, PAPER, y0=Y_PAIR - G.WY, y1=Y_PAIR + G.WY); old = pb.data; pb.data = tmp.data; bpy.data.objects.remove(tmp)
        if old.users == 0: bpy.data.meshes.remove(old)
        # tension map (model): layer n glows from paper to its book colour, outer layers first
        k = tint(t)
        for o, book, n, cover in SHEETS:
            if cover: continue
            w = math.exp(-ALPHA * (min(n, G.M) / G.M) ** 2)           # T_n / T_max of the continuum model
            reveal = max(0.0, min(1.0, k * (G.M + 6) / 6 - (G.M - n) / 6))
            f = w * reveal; o.color = (*[PAPERC[i] + (TINT[book][i] - PAPERC[i]) * f for i in range(3)], 1); o.update_tag()
        # force arrows on an upper sheet of book A in the fan-out (model, angles drawn x3)
        a = arrows(t); j = G.NL - 9; x0 = FX + 4; z0 = G.zpath(x0, j, "A") + G.TS / 2 + 0.2; s = G.slope(x0, j, "A")
        tx, tz = -1 / math.hypot(1, s), -s / math.hypot(1, s); L = 22 * a
        if a > 0.02: put(*ARR["T"], V((x0, -G.WY - 1.5, z0)), V((x0 + tx * L, -G.WY - 1.5, z0 + tz * L)), hd=5.0)
        else: [setattr(o, "hide_render", True) for o in ARR["T"]]
        LN = abs(tz) * 22 * arrows2(t)
        if arrows2(t) > 0.02: put(*ARR["N"], V((x0, -G.WY - 1.5, z0 + LN + 0.01)), V((x0, -G.WY - 1.5, z0 + 0.01)), hd=5.0)
        else: [setattr(o, "hide_render", True) for o in ARR["N"]]
        loc, tgt, foc, Nf, lens = camera(t); cam.location = loc; cam.data.lens = lens
        d = tgt - loc; zc = -d.normalized(); up = V((0, 0, 1))
        xc = up.cross(zc).normalized(); yc = zc.cross(xc); cam.rotation_quaternion = Matrix((xc, yc, zc)).transposed().to_quaternion()
        cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = Nf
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
