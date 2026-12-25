"""Bolt & Nib character library (Campus Atlas animation studio, owner order 25 Dec 2026). World unit = 1 mm.
Characters are hierarchies of empties + meshes (no armature): every control is a plain transform set per frame by the episode's
choreography. Local frame of every character: front = -y, right = +x, up = +z; root.rotation_euler.z = yaw.
BOLT: wind-up tin robot (~95 mm to the antenna bulb). NIB: field mouse (~58 mm to the ear tips).
Controls returned in dicts so episodes can drive: root, body (squash), head (tilt), lidL/lidR (blink 0..1), pupils (look),
armL/armR (rotation), key (wind-up), bulb (glow), footL/footR, ears, tail points."""
import math, bpy
from mathutils import Vector as V
import realkit as rk
from kit3d import empty, link, cyl, box, torus, bevel, mesh, lathe, FY, PI


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def mat(n, h, metal=0.0, r=0.5, sheen=0.0, bump=0.0, bscale=3.0, sss=0.0, coat=0.0):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = sheen
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.4); b.inputs["Subsurface Scale"].default_value = 1.5
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.35
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def sphere(r, loc, m, parent=None, scale=(1, 1, 1), seg=48, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc); o = bpy.context.active_object
    o.scale = scale; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = parent; return o


def hemi(r, m, parent, loc, seg=40):
    """front hemisphere (opening toward -y), used as an eyelid: rotate about local x to open (positive = up/back)."""
    vs, fs = [], []; NU, NV = seg, 12
    for j in range(NV + 1):
        v = (PI / 2) * j / NV                                   # 0 = rim, pi/2 = pole (front)
        for i in range(NU + 1):
            u = PI * i / NU                                     # top half only (z >= 0)... full ring for a cap
            u = 2 * PI * i / NU
            vs.append((r * math.cos(v) * math.cos(u), -r * math.sin(v), r * math.cos(v) * math.sin(u)))
    for j in range(NV):
        for i in range(NU): fs.append((j * (NU + 1) + i, j * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i))
    o = mesh("lid", vs, fs, m, parent, split=80); o.location = loc; o.rotation_mode = "XYZ"
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.35; return o


def lid_cap(r, m, parent, loc, seg=40):
    """upper eyelid: a spherical cap covering the TOP half of the eye's front; rotation x: 0 = closed (cap over the front),
    +1.75 rad = open (rolled up and back into the head)."""
    vs, fs = [], []; NU, NV = seg, 16
    for j in range(NV + 1):
        v = PI * j / NV                                         # sweep from the top pole (0) to the bottom pole (pi) over the front
        for i in range(NU + 1):
            u = PI * i / NU                                     # front half only (u in 0..pi -> -y side)
            x = r * math.sin(v) * math.cos(u); yy = -r * math.sin(v) * math.sin(u); z = r * math.cos(v)
            vs.append((x, yy, z))
    for j in range(NV):
        for i in range(NU): fs.append((j * (NU + 1) + i, j * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i))
    o = mesh("lid", vs, fs, m, parent, split=80); o.location = loc; o.rotation_mode = "XYZ"
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.3; sol.offset = 1.0; return o


def set_lid(lid, closed, open_angle=1.85):
    """closed 0..1 (1 = fully shut). The cap is rotated up/back by (1-closed)*open_angle about local x."""
    lid.rotation_euler.x = (1.0 - closed) * open_angle


# ======================================================================================== BOLT
def make_bolt(name="BOLT"):
    TIN = mat("tin_teal", "#3E8E9C", 0.0, 0.42, bump=0.03, bscale=40, coat=0.25)
    TIN2 = mat("tin_teal_dark", "#2F6F7C", 0.0, 0.45, coat=0.2)
    CREAM = mat("tin_cream", "#EDE3C8", 0.0, 0.5)
    STEEL = rk.material("bolt_steel", (0.56, 0.57, 0.60), 1.0, 0.42)
    BRASS = rk.material("bolt_key", hexcol("#B79A5B"), 1.0, 0.38)   # wind-up key: soft brass (small part, not decor)
    EYEW = mat("eye_white", "#F4F2EC", 0.0, 0.32)
    PUP = mat("eye_pupil", "#15181C", 0.0, 0.22)
    BULB = rk.material("bulb", hexcol("#E58C7E"), 0.0, 0.35); bb = BULB.node_tree.nodes["Principled BSDF"]
    bb.inputs["Emission Color"].default_value = (*hexcol("#FFB3A1"), 1); bb.inputs["Emission Strength"].default_value = 0.0
    RUB = mat("bolt_rubber", "#26292D", 0.0, 0.7)
    R = empty(name); R.rotation_mode = "XYZ"
    BODY = empty(name + "_body", R)                          # squash/lean pivot at the feet
    # legs + feet
    FEET = {}
    for s, k in ((-1, "L"), (1, "R")):
        f = empty(f"{name}_foot{k}", R); f.location = (s * 9.0, 0, 0)
        box((13.0, 17.0, 5.0), (0, -1.5, 2.5), TIN2, bev=1.6, parent=f)
        box((13.4, 17.4, 0.8), (0, -1.5, 0.4), RUB, bev=0.3, parent=f)
        cyl(3.8, 13.0, (0, 0, 11.0), STEEL, 32, rot=(0, 0, 0), parent=f)
        for kk in range(4): torus(4.0, 0.5, (0, 0, 7.5 + kk * 2.4), STEEL, f, rot=(0, 0, 0), seg_=32)   # spring-coil leg rings
        FEET[k] = f
    TORSO = empty(name + "_torso", BODY); TORSO.location = (0, 0, 17.0); TORSO.rotation_mode = "XYZ"
    tb = box((34.0, 26.0, 32.0), (0, 0, 16.0), TIN, bev=5.5, parent=TORSO); tb.modifiers["b"].segments = 5
    box((22.0, 1.2, 17.0), (0, -13.2, 16.5), CREAM, bev=0.8, parent=TORSO)
    for (rx, rz) in ((-9, 23), (9, 23), (-9, 10), (9, 10)): sphere(1.1, (rx, -13.9, rz), STEEL, TORSO, seg=16, rings=8)
    for kk in range(3): box((12.0, 0.8, 1.2), (0, -14.0, 13.0 + kk * 3.0), TIN2, bev=0.2, parent=TORSO)   # belly vents
    box((36.0, 28.0, 2.2), (0, 0, 31.0), TIN2, bev=0.8, parent=TORSO)                                       # collar seam
    # wind-up key on the back (turns about local +y)
    KEY = empty(name + "_key", TORSO); KEY.location = (0, 13.5, 17.0); KEY.rotation_mode = "XYZ"
    cyl(1.6, 8.0, (0, 4.0, 0), BRASS, 24, rot=FY, parent=KEY)
    for s in (-1, 1):
        t = torus(5.2, 1.4, (s * 6.4, 8.2, 0), BRASS, KEY, rot=FY, seg_=40); t.scale = (1.0, 1.0, 0.75)
    box((3.4, 2.4, 3.4), (0, 8.2, 0), BRASS, bev=0.5, parent=KEY)
    # arms (shoulder pivots), each: upper cylinder + elbow ball + forearm + pincer hand
    ARMS = {}
    for s, k in ((-1, "L"), (1, "R")):
        a = empty(f"{name}_arm{k}", TORSO); a.location = (s * 18.5, 0, 26.0); a.rotation_mode = "XYZ"
        sphere(3.6, (0, 0, 0), STEEL, a, seg=24, rings=12)
        cyl(2.6, 16.0, (s * 1.0, 0, -9.0), TIN2, 24, rot=(0, 0, 0), parent=a)
        sphere(2.9, (s * 1.0, 0, -17.5), STEEL, a, seg=24, rings=12)
        h = empty(f"{name}_hand{k}", a); h.location = (s * 1.0, 0, -20.0)
        for d in (-1, 1): box((2.0, 4.4, 6.0), (d * 2.2, -0.5, -2.8), STEEL, bev=0.6, parent=h)
        ARMS[k] = a
    # neck + head
    cyl(4.6, 5.0, (0, 0, 34.0), STEEL, 32, rot=(0, 0, 0), parent=TORSO)
    HEAD = empty(name + "_head", TORSO); HEAD.location = (0, 0, 36.0); HEAD.rotation_mode = "XYZ"
    hb = box((44.0, 31.0, 29.0), (0, 0, 14.5), TIN, bev=6.5, parent=HEAD); hb.modifiers["b"].segments = 5
    box((46.0, 33.0, 2.4), (0, 0, 2.0), TIN2, bev=0.8, parent=HEAD)                                         # jaw seam
    for kk in range(4): box((1.4, 0.9, 6.0), (-5.4 + kk * 3.6, -15.6, 7.2), TIN2, bev=0.2, parent=HEAD)    # mouth grille
    for (rx, rz) in ((-19.5, 24), (19.5, 24), (-19.5, 5), (19.5, 5)): sphere(1.0, (rx, -15.4, rz), STEEL, HEAD, seg=16, rings=8)
    EYES = {}
    for s, k in ((-1, "L"), (1, "R")):
        c = (s * 10.0, -13.0, 16.5)
        w = sphere(7.6, c, EYEW, HEAD, scale=(1, 0.62, 1))
        rim = torus(7.7, 0.9, (c[0], -15.4, c[2]), STEEL, HEAD, rot=FY, seg_=48)
        pv = empty(f"{name}_pupil{k}", HEAD); pv.location = (c[0], -17.0, c[2])
        sphere(3.4, (0, 0, 0), PUP, pv, scale=(1, 0.45, 1), seg=32, rings=16)
        sphere(0.9, (1.2, -1.4, 1.3), EYEW, pv, seg=12, rings=6)                                          # catch-light (matte white dot)
        lid = lid_cap(8.6, TIN, HEAD, (c[0], -13.0, c[2])); lid.scale = (1, 0.66, 1)
        EYES[k] = (pv, lid, V((c[0], -17.0, c[2])))
    # antenna
    cyl(1.0, 13.0, (0, 0, 35.5), STEEL, 16, rot=(0, 0, 0), parent=HEAD)
    torus(2.0, 0.6, (0, 0, 29.6), STEEL, HEAD, rot=(0, 0, 0), seg_=24)
    sphere(4.0, (0, 0, 44.0), BULB, HEAD, seg=32, rings=16)
    return dict(root=R, body=BODY, torso=TORSO, head=HEAD, eyes=EYES, arms=ARMS, feet=FEET, key=KEY, bulb=BULB)


# ======================================================================================== NIB
def make_nib(name="NIB"):
    FUR = mat("nib_fur", "#9C8F86", 0.0, 0.62, sheen=0.6, bump=0.12, bscale=60)
    BELLY = mat("nib_belly", "#D9CFC3", 0.0, 0.62, sheen=0.5, bump=0.08, bscale=60)
    PINK = mat("nib_pink", "#E2A3A3", 0.0, 0.5, sss=0.25)
    NOSE = mat("nib_nose", "#C9787E", 0.0, 0.32, sss=0.15)
    EYE = mat("nib_eye", "#121315", 0.0, 0.18)
    HI = mat("nib_hi", "#F6F6F2", 0.0, 0.3)
    WHISK = mat("nib_whisker", "#E8E2D8", 0.0, 0.5)
    R = empty(name); R.rotation_mode = "XYZ"
    BODY = empty(name + "_body", R); BODY.rotation_mode = "XYZ"                 # squash/lean pivot at the feet
    sphere(12.5, (0, 1.0, 17.0), FUR, BODY, scale=(1.0, 0.86, 1.22))
    sphere(8.0, (0, -7.2, 15.5), BELLY, BODY, scale=(1.0, 0.45, 1.35))
    FEET = {}
    for s, k in ((-1, "L"), (1, "R")):
        f = empty(f"{name}_foot{k}", R); f.location = (s * 6.5, -3.0, 0)
        sphere(4.0, (0, -2.5, 2.2), PINK, f, scale=(0.8, 1.6, 0.55)); FEET[k] = f
    ARMS = {}
    for s, k in ((-1, "L"), (1, "R")):
        a = empty(f"{name}_arm{k}", BODY); a.location = (s * 9.5, -5.0, 25.0); a.rotation_mode = "XYZ"
        sphere(2.4, (s * 0.5, -0.5, -5.0), FUR, a, scale=(1, 1, 2.6), seg=24, rings=12)
        sphere(2.3, (s * 0.8, -1.2, -11.0), PINK, a, seg=24, rings=12); ARMS[k] = a
    HEAD = empty(name + "_head", BODY); HEAD.location = (0, -1.0, 33.0); HEAD.rotation_mode = "XYZ"
    sphere(11.5, (0, 0, 7.0), FUR, HEAD, scale=(1.0, 0.95, 0.92))
    sphere(6.2, (0, -9.0, 4.0), FUR, HEAD, scale=(0.95, 1.35, 0.85))         # snout
    sphere(4.4, (0, -10.6, 2.0), BELLY, HEAD, scale=(1.0, 1.1, 0.7))         # muzzle
    sphere(2.5, (0, -17.0, 5.0), NOSE, HEAD, seg=32, rings=16)
    EYES = {}
    for s, k in ((-1, "L"), (1, "R")):
        c = (s * 5.6, -8.0, 10.0)
        pv = empty(f"{name}_pupil{k}", HEAD); pv.location = c
        sphere(2.9, (0, 0, 0), EYE, pv, seg=32, rings=16)
        sphere(0.75, (0.9, -2.3, 1.2), HI, pv, seg=12, rings=6)
        lid = lid_cap(3.25, FUR, HEAD, c); EYES[k] = (pv, lid, V(c))
    EARS = {}
    for s, k in ((-1, "L"), (1, "R")):
        e = empty(f"{name}_ear{k}", HEAD); e.location = (s * 8.5, 1.0, 15.5); e.rotation_mode = "XYZ"; e.rotation_euler = (0, s * -0.35, 0)
        cyl(9.0, 1.6, (s * 3.0, 0, 6.0), FUR, 48, rot=FY, parent=e)
        cyl(7.0, 0.6, (s * 3.0, -1.0, 6.0), PINK, 48, rot=FY, parent=e); EARS[k] = e
    for s in (-1, 1):                                                          # whiskers: thin rods from the snout
        for kk, ang in enumerate((0.25, 0.0, -0.22)):
            w = cyl(0.22, 15.0, (0, 0, 0), WHISK, 8, rot=(0, 0, 0), parent=HEAD)
            d = V((s * math.cos(ang), -0.25, math.sin(ang))).normalized(); w.rotation_mode = "QUATERNION"; w.rotation_quaternion = d.to_track_quat("Z", "Y")
            w.location = V((s * 3.5, -13.5, 4.0 + kk * 0.9)) + d * 7.8
    # tail: a bevelled curve, points updated per frame by set_tail()
    cu = bpy.data.curves.new(name + "_tailc", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.5; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(6); sp.use_endpoint_u = True; sp.order_u = 4
    t = link(bpy.data.objects.new(name + "_tail", cu), BODY); t.data.materials.append(PINK)
    taper = bpy.data.curves.new(name + "_taper", "CURVE"); tsp = taper.splines.new("POLY"); tsp.points.add(2)
    for i, (x, y) in enumerate(((0, 1.0), (0.6, 0.7), (1.0, 0.25))): tsp.points[i].co = (x, y, 0, 1)
    tob = link(bpy.data.objects.new(name + "_taperobj", taper)); tob.hide_render = True; cu.taper_object = tob
    return dict(root=R, body=BODY, head=HEAD, eyes=EYES, ears=EARS, arms=ARMS, feet=FEET, tail=t)


def set_tail(nib, t, curl=1.0, wag=1.0):
    """tail from the rump, arcing back and up; wag = sideways sine travelling along it."""
    sp = nib["tail"].data.splines[0]
    for i in range(7):
        u = i / 6; s_ = 46.0 * u
        x = wag * 6.0 * math.sin(2 * PI * 0.7 * t - 2.2 * u) * u
        y = 10.0 + s_ * 0.85
        z = 5.0 + curl * 16.0 * math.sin(PI * u * 0.9) - 2.0 * u
        sp.points[i].co = (x, y, z, 1)


def look(eyes, target_world, amount=1.0, maxd=1.6):
    """move each pupil a little toward a world target (pupils stay on the eye surface region)."""
    for k, (pv, lid, base) in eyes.items():
        par = pv.parent; mw = par.matrix_world.inverted()
        tl = mw @ V(target_world); d = (tl - base); d.y = 0; L = d.length
        off = d * (min(maxd, L) / L) if L > 1e-6 else V((0, 0, 0))
        pv.location = base + off * amount
