"""THREE MACHINES. THE PHYSICS BEHIND THEM. — Campus Atlas Europe, 60 s real-3D (Blender Cycles, CPU).
Usage: python3 scenes.py <press|gears|impact> <f0> <f1> <outdir> [spp]   (local frame numbers at 30 fps)
       python3 scenes.py <scene> still <t_local_s> <outdir> [spp]
Every moving part is driven per frame by update(t) from the real numbers in the brief:
press: P = 25 MPa, D = 80 mm (F = 125.66 kN), v = 10 mm/s; steel ball R = 25 mm on a steel anvil (Hertz at 250 N, magnified view)
gears: Z1 = 20, Z2 = 60, m = 2 mm, alpha = 20 deg, exact involute flanks, centre distance 80 mm, omega2 = -omega1/3 (slow motion)
impact: steel ball 0.5 kg (R = 24.8 mm at 7850 kg/m^3), 12 m/s, stops in 2 ms; crack pattern is ILLUSTRATIVE (not FEA)."""
import sys, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
import realkit as rk

FPS = 60
SCENE = sys.argv[1]
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.34, 0.077, 0.72), (0.0, 0.91, 0.35)   # linear of #00E5FF #9D4EDD #00F5A0


def smooth(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def vlerp(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def seg(t, t0, t1): return smooth((t - t0) / (t1 - t0))


def emissive(name, col, strength=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.4
    return m


def mats():
    M = {}
    M["chrome"] = rk.material("chrome", (0.92, 0.92, 0.94), metal=1.0, rough=0.06)
    M["steel"] = rk.material("steel", (0.72, 0.73, 0.75), metal=1.0, rough=0.28)
    M["titan"] = rk.material("titan", (0.36, 0.37, 0.40), metal=1.0, rough=0.33)
    M["dark"] = rk.material("dark", (0.04, 0.04, 0.045), metal=0.8, rough=0.3)
    M["cyanmet"] = rk.material("cyanmet", CYAN, metal=1.0, rough=0.25)
    M["violetmet"] = rk.material("violetmet", VIOLET, metal=1.0, rough=0.25)
    M["glass"] = rk.material("glass", (0.85, 0.97, 1.0), metal=0.0, rough=0.0, trans=1.0, ior=1.52)
    M["floor"] = rk.material("floor", (0.005, 0.005, 0.006), metal=0.0, rough=0.07)
    M["emerald"] = emissive("em", EMERALD, 5); M["cyanE"] = emissive("cy", CYAN, 3); M["violetE"] = emissive("vi", VIOLET, 5)
    return M


def finish(o, m, smooth_shade=True, bevel=0.0):
    if smooth_shade:
        bpy.ops.object.shade_smooth()
    if m is not None: o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    return o


def cyl(r, h, loc, m, v=96, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; finish(o, m, True, bevel)
    o.modifiers.new("wn", "WEIGHTED_NORMAL"); o.data.shade_smooth()
    return o


def box(sx, sy, sz, loc, m, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object
    o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, False, bevel)


def sphere(r, loc, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=96, ring_count=48)
    return finish(bpy.context.active_object, m)


def tube(r_in, r_out, h, loc, m, n=96, rot=(0, 0, 0), name="tube", a0=0.0, a1=2 * math.pi):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    nv = n if full else n + 1
    rings = []
    for z in (-h / 2, h / 2):
        rings.append([bm.verts.new((r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n), z)) for r in (r_in, r_out) for i in range(nv)])
    lo, hi = rings
    n = nv
    if not full:
        for e in (0, n - 1):
            bm.faces.new((lo[e], lo[n + e], hi[n + e], hi[e]))
    for i in range(n if full else n - 1):
        j = (i + 1) % n
        bm.faces.new((lo[n + i], lo[n + j], hi[n + j], hi[n + i]))      # outer wall
        bm.faces.new((lo[i], hi[i], hi[j], lo[j]))                      # inner wall
        bm.faces.new((hi[i], hi[n + i], hi[n + j], hi[j]))              # top
        bm.faces.new((lo[i], lo[j], lo[n + j], lo[n + i]))              # bottom
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def arrow(length, radius, m, name="arrow"):
    """Arrow along +Z from origin; returns parent empty."""
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    s = cyl(radius, length * 0.72, (0, 0, length * 0.36), m, v=32); s.parent = e
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=radius * 2.4, depth=length * 0.28, location=(0, 0, length * 0.86))
    c = bpy.context.active_object; finish(c, m); c.parent = e
    return e


def lights(sc, target, scale=1.0, key=1.0):
    def L(loc, e, size, col):
        o = rk.area_light(sc, tuple(v * scale for v in loc), e * scale * scale, size * scale, target); o.data.color = col
        o.visible_camera = False; o.visible_transmission = False
    L((-2.6, -1.0, 1.7), 280, 0.7, CYAN)          # cyan rim, left
    L((2.6, -1.0, 1.4), 330, 0.7, (0.62, 0.35, 1.0))  # violet rim, right
    L((0.6, -2.8, 4.2), 140 * key, 1.3, (1, 1, 1))  # soft key
    L((0, 2.2, 3.0), 160, 2.0, (0.9, 0.95, 1.0))  # back light


def set_cam(cam, loc, target, lens=None):
    cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = {"press": 29.0, "gears": 33.0, "impact": 27.0}[SCENE]     # 16:9 frame keeps the old vertical framing, wider sides
    cam.data.shift_x = 0.09                                           # subject slightly left, formula panel on the right
    cam.location = loc; rk.look_at(cam, target)
    cam.data.dof.focus_distance = (Vector(loc) - Vector(target)).length
    if lens: cam.data.lens = lens


# ------------------------------------------------------------------------------------------------ PRESS (0–23.4 s)
def build_press():
    """Units: 1 = 10 cm. Ball R 0.25 (25 mm). Piston D 0.8 (80 mm)."""
    sc = rk.scene(res=RES, samples=SPP, fps=FPS); M = mats()
    rk.floor(M["floor"])
    box(1.5, 1.0, 0.15, (0, 0, 0.15), M["dark"], 0.03)                     # base
    anv = cyl(0.9, 0.075, (0, 0, 0.3375), M["steel"], bevel=0.01)          # anvil plate top at 0.375
    for x in (-1.15, 1.15):
        for y in (-0.6, 0.6):
            cyl(0.075, 3.0, (x, y, 1.8), M["chrome"])                     # four tie rods
            for z in (0.32, 3.18): cyl(0.13, 0.08, (x, y, z), M["titan"], v=6)   # hex nuts
    box(1.45, 0.9, 0.2, (0, 0, 3.1), M["titan"], 0.03)                     # crown
    Q0, Q1 = -math.pi / 2, 0.0                      # front-right quarter (faces the orbit start)
    tube(0.42, 0.62, 1.2, (0, 0, 2.3), M["titan"], name="barrel", a0=Q1, a1=Q0 + 2 * math.pi)
    tube(0.18, 0.66, 0.1, (0, 0, 1.68), M["chrome"], name="capL", a0=Q1, a1=Q0 + 2 * math.pi)
    tube(0.0, 0.66, 0.1, (0, 0, 2.92), M["chrome"], name="capU", a0=Q1, a1=Q0 + 2 * math.pi)
    section = [tube(0.42, 0.62, 1.2, (0, 0, 2.3), M["titan"], name="secB", a0=Q0, a1=Q1),
               tube(0.18, 0.66, 0.1, (0, 0, 1.68), M["chrome"], name="secL", a0=Q0, a1=Q1),
               tube(0.0, 0.66, 0.1, (0, 0, 2.92), M["chrome"], name="secU", a0=Q0, a1=Q1)]
    sec_home = [o.location.copy() for o in section]
    piston = cyl(0.415, 0.22, (0, 0, 2.4), M["chrome"], bevel=0.01)
    rings = [tube(0.416, 0.425, 0.03, (0, 0, 2.4), M["cyanmet"], name=f"ring{i}") for i in range(2)]
    rod = cyl(0.17, 1.5, (0, 0, 1.6), M["chrome"])
    ram = cyl(0.5, 0.14, (0, 0, 1.0), M["titan"], bevel=0.01)
    face = cyl(0.42, 0.03, (0, 0, 0.9), M["chrome"])
    fluid = cyl(0.405, 1.0, (0, 0, 2.6), M["cyanE"], v=64)
    fluid.data.materials[0] = emissive("fl", CYAN, 1.2)
    ball = sphere(0.25, (0, 0, 0.625), M["chrome"])
    # Hertz pressure decal (magnified): p(r) = p0 sqrt(1 - r^2/a^2), violet edge -> cyan centre
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.0, fill_type="NGON", location=(0, 0, 0.3762))
    dec = bpy.context.active_object; dm = bpy.data.materials.new("hertz"); dm.use_nodes = True; dm.blend_method = "BLEND"
    nt = dm.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "LENGTH"
    sq = nt.nodes.new("ShaderNodeMath"); sq.operation = "MULTIPLY"
    one = nt.nodes.new("ShaderNodeMath"); one.operation = "SUBTRACT"; one.inputs[0].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0.0
    sr = nt.nodes.new("ShaderNodeMath"); sr.operation = "SQRT"
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*VIOLET, 1); ramp.color_ramp.elements[1].color = (*CYAN, 1)
    em = nt.nodes.new("ShaderNodeEmission"); st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = 2.2
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    L = nt.links.new
    L(tc.outputs["Object"], vm.inputs[0]); L(vm.outputs["Value"], sq.inputs[0]); L(vm.outputs["Value"], sq.inputs[1])
    L(sq.outputs[0], one.inputs[1]); L(one.outputs[0], mx.inputs[0]); L(mx.outputs[0], sr.inputs[0])
    L(sr.outputs[0], ramp.inputs[0]); L(ramp.outputs["Color"], em.inputs["Color"]); L(sr.outputs[0], st.inputs[0]); L(st.outputs[0], em.inputs["Strength"])
    L(sr.outputs[0], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs["Surface"])
    dec.data.materials.append(dm)
    arrows = []
    for i, (x, y) in enumerate(((0, 0), (0.22, 0.1), (-0.2, -0.12))):
        a = arrow(0.35, 0.025, M["emerald"], f"parrow{i}"); a.rotation_euler = (math.pi, 0, 0); arrows.append((a, x, y))
    farrow = arrow(0.9, 0.04, M["emerald"], "farrow"); farrow.rotation_euler = (math.pi, 0, 0)
    lights(sc, (0, 0, 1.4))
    cam = rk.camera(sc, (0, -6, 1.5), (0, 0, 1.4), lens=40, dof_obj=None, fstop=16); cam.data.dof.use_dof = True

    def update(t):
        # ram: fast approach 0-3 s, slow press 3-13 s, contact at 13.05 s, hold, slight retract after 21 s
        z_face = 0.875 + 0.0                      # ball top
        if t < 3: zf = lerp(1.55, 1.25, seg(t, 0, 3))
        elif t < 13.05: zf = lerp(1.25, z_face, seg(t, 3, 13.05) ** 0.9)
        elif t < 21.0: zf = z_face
        else: zf = lerp(z_face, 1.05, seg(t, 21.0, 23.4))
        face.location.z = zf + 0.015; ram.location.z = zf + 0.1
        rod.location.z = ram.location.z + 0.07 + 0.75
        piston.location.z = rod.location.z + 0.75 + 0.11
        for k, r in enumerate(rings): r.location.z = piston.location.z + (0.05 if k else -0.05)
        top = 2.86; bot = piston.location.z + 0.11
        fluid.scale.z = max(0.01, top - bot); fluid.location.z = (top + bot) / 2
        # cutaway: front-right quarter removed from 6.0 s on (cutter slides in)
        u = seg(t, 4.3, 5.4)                       # cutaway: the quarter section slides out and disappears
        for o, h in zip(section, sec_home):
            o.location = (h.x + 0.5 * u, h.y - 0.5 * u, h.z + 3.2 * u * u); o.hide_render = u >= 0.999
        # pressure arrows in the fluid pulse while pressing (6.3 s .. 13 s)
        vis = 6.3 <= t < 21.0
        for i, (a, x, y) in enumerate(arrows):
            ph = (t * 1.2 + i * 0.33) % 1.0
            a.location = (x, y, top - 0.05 - 0.35 * ph); a.scale = (1, 1, 1) if vis else (0, 0, 0)
        farrow.location = (0, 0.0, 1.95); farrow.scale = (1, 1, 1) if 8.0 <= t < 13.0 else (0, 0, 0)
        farrow.location = (0.0, -0.0, ram.location.z - 0.08); farrow.scale = (0, 0, 0)
        # Hertz decal grows after contact (magnified view)
        g = seg(t, 13.05, 15.0); dec.scale = (0.55 * g + 1e-4, 0.55 * g + 1e-4, 1); dec.hide_render = t < 13.05
        # camera
        if t < 3.0:     # macro push-in toward the ball under the descending press
            u = seg(t, 0, 3); loc = vlerp((0.35, -1.6, 0.8), (0.18, -1.0, 0.7), u); tgt = (0, 0, 0.72); lens = 50
        elif t < 12.4:  # 360 orbit (pull back, sweep around, cutaway visible)
            u = (t - 3.0) / 9.4; ang = -math.pi / 2 + 2 * math.pi * smooth(u)
            rad = lerp(2.2, 6.2, seg(t, 3.0, 5.0)); z = lerp(0.9, 2.0, seg(t, 3.0, 5.0))
            loc = (rad * math.cos(ang), rad * math.sin(ang), z); tgt = (0, 0, lerp(0.8, 1.75, seg(t, 3, 5))); lens = 40
        elif t < 15.6:  # macro side view of the contact point
            u = seg(t, 12.4, 13.6); loc = vlerp((0.0, -6.2, 2.0), (1.15, -1.15, 0.5), u); tgt = vlerp((0, 0, 1.75), (0, 0, 0.5), u); lens = 50
        elif t < 20.2:  # low macro sweep to the other side: the pressure disc glows around the contact
            u = seg(t, 15.6, 18.4); ang = lerp(-0.785, -2.35, u)
            loc = (1.62 * math.cos(ang), 1.62 * math.sin(ang), lerp(0.5, 0.58, u)); tgt = (0, 0, 0.5); lens = 50
        else:           # side view of the whole press
            u = seg(t, 20.2, 21.6); loc = vlerp((1.62 * math.cos(-2.35), 1.62 * math.sin(-2.35), 0.58), (-4.2, -4.6, 1.6), u); tgt = vlerp((0, 0, 0.5), (0, 0, 1.6), u); lens = 40
        set_cam(cam, loc, tgt, lens)
    return sc, update


# ------------------------------------------------------------------------------------------------ GEARS (23.4–39.3 s)
def involute_outline(Z, m, alpha=math.radians(20), n_flank=10):
    r = m * Z / 2; rb = r * math.cos(alpha); ra = r + m; rf = r - 1.25 * m
    inv = lambda a: math.tan(a) - a
    th0 = math.pi / (2 * Z) + inv(alpha)                # half-angle of the tooth at the base circle
    t_a = math.sqrt((ra / rb) ** 2 - 1)
    pts = []
    for k in range(Z):
        c = 2 * math.pi * k / Z
        flank = []
        for i in range(n_flank + 1):
            tt = t_a * i / n_flank; rr = rb * math.sqrt(1 + tt * tt); ph = tt - math.atan(tt)
            flank.append((rr, th0 - ph))
        lower = [(rr, c - a) for rr, a in flank]; upper = [(rr, c + a) for rr, a in reversed(flank)]
        tooth = [(rf, c - th0 - 0.02)] + ([(rb, c - th0)] if rf < rb else []) + lower + upper + ([(rb, c + th0)] if rf < rb else []) + [(rf, c + th0 + 0.02)]
        pts += tooth
        gap_mid = c + math.pi / Z
        pts.append((rf, gap_mid))
    return [(rr * math.cos(a), rr * math.sin(a)) for rr, a in pts]


def gear_mesh(Z, m, width, mat, name):
    pts = involute_outline(Z, m)                     # counter-clockwise outline
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    lo = [bm.verts.new((x, y, -width / 2)) for x, y in pts]; hi = [bm.verts.new((x, y, width / 2)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    caps = [bm.faces.new(hi), bm.faces.new(list(reversed(lo)))]
    bmesh.ops.triangulate(bm, faces=caps, quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    es = o.modifiers.new("es", "EDGE_SPLIT"); es.split_angle = math.radians(35)
    return o


def build_gears():
    """Units: 1 = 1 cm. m = 0.2, d1 = 4, d2 = 12, a = 8. Axes along Y; gear 2 below, gear 1 above (portrait)."""
    sc = rk.scene(res=RES, samples=SPP, fps=FPS); M = mats()
    rk.floor(M["floor"])
    Z1, Z2, m, W = 20, 60, 0.2, 2.0
    C2 = Vector((0, 0, 7.4)); C1 = C2 + Vector((0, 0, 8.0))
    parts = []          # (object, home location, explode offset along Y, spin source: 1, 2 or 0)

    def add(o, home, off, spin, base_rot=(math.pi / 2, 0, 0)):
        o.rotation_euler = base_rot; parts.append((o, Vector(home), off, spin, base_rot)); return o
    g1 = add(gear_mesh(Z1, m, W, M["steel"], "pinion"), C1, 0.0, 1)
    g2 = add(gear_mesh(Z2, m, W, M["steel"], "gear"), C2, 0.0, 2)
    for C, spin, col, rb_in, rb_out, sh in ((C1, 1, "cyanmet", 0.5, 0.95, 0.42), (C2, 2, "violetmet", 0.9, 1.6, 0.8)):
        for side in (-1, 1):
            ring = add(tube(rb_out - 0.22, rb_out, 0.6, (0, 0, 0), M[col], name="outer"), C + Vector((0, side * 1.5, 0)), side * 4.5, 0)
            inner = add(tube(sh, rb_in, 0.6, (0, 0, 0), M["chrome"], name="inner"), C + Vector((0, side * 1.5, 0)), side * 4.5, spin)
            nb = 10 if spin == 1 else 14; rr = (rb_in + rb_out - 0.22) / 2; br = (rb_out - 0.22 - rb_in) / 2 * 0.95
            for k in range(nb):
                a = 2 * math.pi * k / nb
                b = sphere(br, (0, 0, 0), M["chrome"])
                add(b, C + Vector((rr * math.cos(a), side * 1.5, rr * math.sin(a))), side * 4.5, -spin if False else 0)
                b["ring_angle"] = a; b["ring_r"] = rr; b["ring_C"] = (C.x, C.z); b["spin"] = spin
        shaft = add(cyl(sh, 7.0, (0, 0, 0), M["chrome"], v=64), C, 0.0, spin)
        hub = add(cyl(sh + 0.5, W + 0.6, (0, 0, 0), M[col], v=6), C, 0.0, spin)   # hex hub
    # frame plate behind (dark titanium) with the two bores
    plate = box(5.0, 0.3, 11.0, (0, 6.0, 11.0), M["dark"], 0.05)
    # force vectors at the pitch point (between the gears): Ft tangential (emerald), Fr radial (violet)
    P = C2 + Vector((0, -1.15, 6.0))
    ft = arrow(3.0, 0.09, M["emerald"], "Ft"); fr = arrow(1.1, 0.09, M["violetE"], "Fr")
    lights(sc, tuple(C2 + Vector((0, 0, 4))), scale=6.0)
    cam = rk.camera(sc, (0, -30, 11), tuple(C2 + Vector((0, 0, 4))), lens=45); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 9.0
    SLOW = 1 / 60.0
    w1 = 900 / 60 * 2 * math.pi * SLOW      # rad/s on screen (0.25 rev/s)

    def update(t):
        a1 = w1 * t; a2 = -a1 * Z1 / Z2 + math.pi / Z2        # mesh phase: gap of gear 2 faces the pinion tooth
        ex = seg(t, 11.8, 13.2) * (1 - seg(t, 14.0, 15.4))      # explode then reassemble
        for o, home, off, spin, base in parts:
            ang = a1 if spin == 1 else a2 if spin == 2 else 0.0
            y_off = off * ex
            if "ring_angle" in o.keys():
                s = o["spin"]; cage = (a1 if s == 1 else a2) * 0.4      # balls orbit at ~0.4 of the inner ring speed
                aa = o["ring_angle"] + cage; cx, cz = o["ring_C"]
                o.location = (cx + o["ring_r"] * math.cos(aa), home.y + y_off, cz + o["ring_r"] * math.sin(aa))
                continue
            if o.name.startswith("pinion") or o.name.startswith("gear"):
                y_off = (-3.0 if o.name.startswith("pinion") else 3.0) * ex
            o.location = (home.x, home.y + y_off, home.z)
            o.rotation_euler = (base[0], ang, base[2])
        # force arrows visible 7.0–11.6 s (narration on torque), tangent at pitch point pointing along gear-2 motion
        show = 6.4 <= t < 11.6
        ft.location = P; ft.rotation_euler = (0, math.pi / 2, 0); ft.scale = (1, 1, 1) if show else (0, 0, 0)
        fr.location = P; fr.rotation_euler = (math.pi, 0, 0); fr.scale = (1, 1, 1) if show else (0, 0, 0)
        tgtC = tuple(C2 + Vector((0, 0, 6.0)))
        if t < 3.6:      # macro between the teeth at the pitch point
            u = seg(t, 0, 3.6); loc = vlerp((-7.0, -14.0, 11.6), (-4.6, -11.5, 12.3), u); tgt = (0, -0.6, 13.2); lens = 85
        elif t < 6.4:    # pull back to show the 20:60 pair (orbit)
            u = seg(t, 3.6, 6.0); loc = vlerp((-4.6, -11.5, 12.3), (-6.0, -33.0, 12.5), u); tgt = vlerp((0, -0.6, 13.2), (0, 0, 11.3), u); lens = lerp(85, 45, u)
        elif t < 11.6:   # side view with force vectors, slow drift
            u = seg(t, 6.4, 11.6); loc = vlerp((-6.0, -33.0, 12.5), (6.0, -30.0, 11.5), u); tgt = (0, 0, 11.3); lens = 45
        else:            # exploded view from three-quarter angle, then reassembly
            u = seg(t, 11.6, 12.6); loc = vlerp((6.0, -30.0, 11.5), (-22.0, -26.0, 17.0), u); tgt = vlerp((0, 0, 11.3), (0, 0, 11.0), u); lens = 42
        set_cam(cam, loc, tgt, lens)
    return sc, update


# ------------------------------------------------------------------------------------------------ IMPACT (39.3–60 s)
def build_impact():
    """Units: 1 = 1 cm. Ball R 2.48 (0.5 kg steel). Glass plate 16 x 1 x 20 standing in steel clamps."""
    sc = rk.scene(res=RES, samples=SPP, fps=FPS); M = mats()
    rk.floor(M["floor"])
    box(10.0, 4.0, 0.6, (0, 0.5, 0.6), M["dark"], 0.06)                                   # bench
    plate = box(8.0, 0.5, 10.0, (0, 0.0, 11.2), M["glass"], 0.03)                          # 16 x 1 x 20 cm
    for x in (-7.2, 7.2):
        box(1.6, 1.6, 1.4, (x, 0, 2.6), M["steel"], 0.08)                                  # clamps
        for z in (2.0, 3.2): cyl(0.35, 0.4, (x, -1.75, z), M["chrome"], v=6, rot=(math.pi / 2, 0, 0))
    ball = sphere(2.48, (0, -40, 11.2), rk.material("ballsteel", (0.85, 0.86, 0.88), metal=1.0, rough=0.16))
    random.seed(4)
    IMP = Vector((0, -0.5, 11.2))
    cracks = []

    def crack_curve(points, delay, dur):
        cu = bpy.data.curves.new("crack", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.022; cu.bevel_resolution = 1
        sp = cu.splines.new("POLY"); sp.points.add(len(points) - 1)
        for i, p in enumerate(points): sp.points[i].co = (p[0], p[1], p[2], 1)
        o = bpy.data.objects.new("crack", cu); sc.collection.objects.link(o)
        o.data.materials.append(emissive("ck", (0.75, 0.95, 1.0), 1.1)); cracks.append((o, delay, dur))
    for k in range(16):                                                   # radial cracks through the thickness
        th = 2 * math.pi * k / 16 + random.uniform(-0.15, 0.15); pts = [tuple(IMP)]; r = 0.0; a = th
        L = random.uniform(5.5, 9.5); y = -0.45
        while r < L:
            r += random.uniform(0.35, 0.7); a += random.uniform(-0.12, 0.12); y = min(0.45, y + random.uniform(0.0, 0.12))
            x = r * math.cos(a); z = 11.2 + r * math.sin(a)
            if abs(x) > 7.8 or z < 1.4 or z > 21.0: break
            pts.append((x, y, z))
        if len(pts) > 2: crack_curve(pts, random.uniform(0.0, 0.35), random.uniform(0.6, 1.1))
    for R in (1.6, 2.9, 4.4):                                             # concentric (cone) cracks
        a0 = random.uniform(0, 6.28); pts = []
        for i in range(40):
            a = a0 + 2 * math.pi * i / 40 * random.uniform(0.6, 0.8); rr = R + random.uniform(-0.15, 0.15)
            pts.append((rr * math.cos(a), random.uniform(-0.4, 0.4), 11.2 + rr * math.sin(a)))
        crack_curve(pts, 0.45 + R * 0.12, 1.2)
    shards = []
    for i in range(36):                                                   # spall from the front face (slow motion)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.08, 0.22), location=tuple(IMP))
        s = bpy.context.active_object; s.data.materials.append(M["glass"])
        s.scale = (random.uniform(0.4, 1.4), random.uniform(0.2, 0.6), random.uniform(0.4, 1.4))
        v = Vector((random.uniform(-1, 1), random.uniform(-2.2, -0.8), random.uniform(-0.6, 1.2))).normalized() * random.uniform(2.0, 5.0)
        shards.append((s, v, Vector((random.uniform(-3, 3), random.uniform(-3, 3), random.uniform(-3, 3)))))
    lights(sc, (0, 0, 11), scale=6.0)
    cam = rk.camera(sc, (14, -34, 13), (0, -10, 11), lens=45); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 9.0
    bk = rk.area_light(sc, (8, -40, 20), 2500, 6.0, (0, -40, 11)); bk.data.color = (0.75, 0.95, 1.0); bk.visible_camera = False; bk.visible_transmission = False
    bv = rk.area_light(sc, (-9, -40, 14), 1800, 5.0, (0, -40, 11)); bv.data.color = (0.62, 0.35, 1.0); bv.visible_camera = False; bv.visible_transmission = False
    T_IMP = 4.37

    def update(t):
        yb = lerp(-46.0, -2.98, min(1.0, t / T_IMP)) if t < T_IMP else -2.98    # constant slow-mo speed, stops at the face
        ball.location = (0, yb, 11.2)
        bk.location = (8, yb - 6, 20); rk.look_at(bk, (0, yb, 11.2)); bv.location = (-9, yb + 2, 14); rk.look_at(bv, (0, yb, 11.2))
        g = 1.0 - seg(t, T_IMP - 0.3, T_IMP + 0.4); bk.data.energy = 2500 * g; bv.data.energy = 1800 * g; bk.hide_render = bv.hide_render = g <= 0.001
        for o, d0, dur in cracks:
            u = (t - T_IMP - d0) / dur; o.data.bevel_factor_end = max(0.0, min(1.0, u)); o.hide_render = u <= 0
        for s, v, w in shards:
            tt = max(0.0, t - T_IMP)
            s.location = IMP + v * tt + Vector((0, 0, -1.2 * tt * tt)); s.rotation_euler = tuple(w * tt)
            s.hide_render = t < T_IMP
        if t < T_IMP:      # tracking shot beside the ball
            loc = (lerp(9.0, 13.0, t / T_IMP), yb - 12.0, 13.0); tgt = (0, yb + 0.5, 11.2); lens = 45
        elif t < 8.0:      # impact: front three-quarter macro, slow motion
            u = seg(t, T_IMP, T_IMP + 0.8); loc = vlerp((13.0, -14.98, 13.0), (7.0, -15.0, 14.0), u); tgt = vlerp((0, -0.0, 11.2), (0, 0, 11.2), u); lens = 45
        elif t < 15.5:     # orbit around the cracked plate (refraction through the glass)
            u = seg(t, 8.0, 15.5); ang = lerp(-1.1, 0.55, u); rad = 18.0
            loc = (rad * math.sin(ang), -rad * math.cos(ang), lerp(14.0, 12.5, u)); tgt = (0, 0, 11.2); lens = 45
        else:              # final pull back
            u = seg(t, 15.5, 20.7); ang = 0.55; rad = lerp(18.0, 30.0, u)
            loc = (rad * math.sin(ang), -rad * math.cos(ang), lerp(12.5, 15.0, u)); tgt = (0, 0, lerp(11.2, 9.5, u)); lens = 45
        set_cam(cam, loc, tgt, lens)
    return sc, update


if __name__ == "__main__":
    SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    RES = (960, 540)
    sc, update = {"press": build_press, "gears": build_gears, "impact": build_impact}[SCENE]()
    out = sys.argv[4]
    import os, time
    os.makedirs(out, exist_ok=True)
    if sys.argv[2] == "still":
        for tt in sys.argv[3].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/{SCENE}_t{float(tt):05.1f}.jpg"; bpy.ops.render.render(write_still=True)
            print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for f in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            p = f"{out}/f_{f:04d}.jpg"
            if os.path.exists(p): continue
            update(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
