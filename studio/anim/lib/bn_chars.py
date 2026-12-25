"""Tiny Campus character library (BOBO + PIP, Character Bible v1; ex-Bolt & Nib) (Campus Atlas animation studio, owner order 25 Dec 2026). World unit = 1 mm.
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


def set_lid(lid, closed, open_angle=2.75):
    """closed 0..1 (1 = fully shut). The cap is rolled UP and back by (1-closed)*open_angle about local x (negative x rotation;
    fixed 25.12 A02: the v0 sign rolled it down, leaving a crescent under the eye). 2.75 rad hides it inside the head when open."""
    lid.rotation_euler.x = -(1.0 - closed) * open_angle


def set_low(lid, closed, open_angle=2.6):
    """lower lid (smile-eyes): 0 = rolled down/back out of sight, 0.4 = soft smile, 1 = shut from below."""
    lid.rotation_euler.x = (1.0 - closed) * open_angle


def tin(name, h, rough=0.45, chip=1.0):
    """painted tin (Bible: metallic 0.3, roughness 0.45) with tiny paint chips on convex edges (Cycles Pointiness x noise)."""
    m = mat(name, h, 0.3, rough, bump=0.025, bscale=40, coat=0.2)
    if not chip: return m
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new
    geo, tc = N("ShaderNodeNewGeometry"), N("ShaderNodeTexCoord")
    edge = N("ShaderNodeMapRange"); edge.inputs[1].default_value = 0.515; edge.inputs[2].default_value = 0.56; L(geo.outputs["Pointiness"], edge.inputs[0])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.45; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.65; L(tc.outputs["Object"], nz.inputs[0])
    mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"; L(edge.outputs[0], mul.inputs[0]); L(nz.outputs["Fac"], mul.inputs[1])
    cut = N("ShaderNodeMapRange"); cut.inputs[1].default_value = 0.40 / chip; cut.inputs[2].default_value = 0.46 / chip; L(mul.outputs[0], cut.inputs[0])
    mix = N("ShaderNodeMix"); mix.data_type = "RGBA"; L(cut.outputs[0], mix.inputs["Factor"])
    mix.inputs["A"].default_value = (*hexcol(h), 1); mix.inputs["B"].default_value = (0.42, 0.43, 0.44, 1); L(mix.outputs["Result"], b.inputs["Base Color"])
    met = N("ShaderNodeMapRange"); met.inputs[3].default_value = 0.3; met.inputs[4].default_value = 1.0; L(cut.outputs[0], met.inputs[0]); L(met.outputs[0], b.inputs["Metallic"])
    return m


def helix(name, r, h, turns, wire, m, parent, loc, n=24):
    """coil spring: a bevelled poly curve from z=0 to z=h (scale z to compress/stretch)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = wire; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); N_ = int(turns * n); sp.points.add(N_)
    for i in range(N_ + 1):
        a = 2 * PI * i / n; sp.points[i].co = (r * math.cos(a), r * math.sin(a), h * i / N_, 1)
    o = link(bpy.data.objects.new(name, cu), parent); o.location = loc; o.data.materials.append(m); return o


# ======================================================================================== BOBO (ex-Bolt)
def make_bobo(name="BOBO"):
    """BOBO, the wind-up tin inventor (Character Bible v1): 95 mm to the bulb, teal tin with paint chips, cream chest plate
    with 3 slots + rivets, coil springs between body and feet, wind-up key, pink antenna bulb (glow 0..1)."""
    TIN = tin("bobo_tin", "#3E8C99", chip=0.85); TIN2 = tin("bobo_tin_dark", "#2E6C77", chip=0.6); ARMT = tin("bobo_arm", "#2E6C77", chip=0.0)
    LIDM = tin("bobo_lid", "#3E8C99", chip=0.0)
    CREAM = mat("bobo_cream", "#E9E2D2", 0.0, 0.5)
    SLOT = mat("bobo_slot", "#1F3B40", 0.0, 0.7)
    STEEL = rk.material("bobo_steel", hexcol("#9AA0A6"), 1.0, 0.5)
    BRASS = rk.material("bobo_key", hexcol("#B79A5B"), 1.0, 0.42)
    EYEW = mat("bobo_eye_white", "#F4F2EC", 0.0, 0.32)
    PUP = mat("bobo_pupil", "#15181C", 0.0, 0.2, coat=0.4)
    BULB = rk.material("bobo_bulb", hexcol("#E8A1A8"), 0.0, 0.35); bb = BULB.node_tree.nodes["Principled BSDF"]
    bb.inputs["Subsurface Weight"].default_value = 0.3; bb.inputs["Emission Color"].default_value = (*hexcol("#FFC2C6"), 1); bb.inputs["Emission Strength"].default_value = 0.0
    RUB = mat("bobo_rubber", "#26292D", 0.0, 0.7)
    R = empty(name); R.rotation_mode = "XYZ"
    BODY = empty(name + "_body", R); BODY.rotation_mode = "XYZ"           # squash/lean pivot at the feet
    FEET, SPR = {}, {}
    for s, k in ((-1, "L"), (1, "R")):
        f = empty(f"{name}_foot{k}", R); f.location = (s * 9.0, 0, 0); f.rotation_mode = "XYZ"
        box((13.0, 17.0, 5.0), (0, -1.5, 2.5), TIN2, bev=1.6, parent=f)
        box((13.4, 17.4, 0.8), (0, -1.5, 0.4), RUB, bev=0.3, parent=f)
        cyl(4.6, 1.0, (0, 0, 5.4), STEEL, 32, rot=(0, 0, 0), parent=f)                       # spring seat
        SPR[k] = helix(f"{name}_spring{k}", 3.7, 11.0, 5.5, 0.62, STEEL, f, (0, 0, 5.9))
        cyl(1.5, 11.0, (0, 0, 11.4), STEEL, 16, rot=(0, 0, 0), parent=f)                      # guide rod inside the coil
        FEET[k] = f
    TORSO = empty(name + "_torso", BODY); TORSO.location = (0, 0, 17.0); TORSO.rotation_mode = "XYZ"
    tb = box((34.0, 26.0, 32.0), (0, 0, 16.0), TIN, bev=5.5, parent=TORSO); tb.modifiers["b"].segments = 5
    for s in (-1, 1): cyl(4.4, 1.2, (s * 9.0, 0, -0.2), STEEL, 32, rot=(0, 0, 0), parent=TORSO)   # upper spring seats
    CHEST = empty(name + "_chest", TORSO); CHEST.location = (0, -13.2, 16.5); CHEST.rotation_mode = "XYZ"
    box((22.0, 1.2, 17.0), (0, 0, 0), CREAM, bev=0.8, parent=CHEST)
    for kk in range(3): box((13.0, 0.8, 1.5), (0, -0.55, -4.0 + kk * 4.0), SLOT, bev=0.3, parent=CHEST)   # three slots
    for (rx, rz) in ((-9, 6.5), (9, 6.5), (-9, -6.5), (9, -6.5)): sphere(1.1, (rx, -0.7, rz), STEEL, CHEST, seg=16, rings=8)
    box((36.0, 28.0, 2.2), (0, 0, 31.0), TIN2, bev=0.8, parent=TORSO)                                   # collar seam
    KEY = empty(name + "_key", TORSO); KEY.location = (0, 13.5, 17.0); KEY.rotation_mode = "XYZ"
    cyl(1.6, 8.0, (0, 4.0, 0), BRASS, 24, rot=FY, parent=KEY)
    for s in (-1, 1):
        t = torus(5.2, 1.4, (s * 6.4, 8.2, 0), BRASS, KEY, rot=FY, seg_=40); t.scale = (1.0, 1.0, 0.75)
    box((3.4, 2.4, 3.4), (0, 8.2, 0), BRASS, bev=0.5, parent=KEY)
    ARMS = {}
    for s, k in ((-1, "L"), (1, "R")):
        a = empty(f"{name}_arm{k}", TORSO); a.location = (s * 18.5, 0, 26.0); a.rotation_mode = "XYZ"
        sphere(3.6, (0, 0, 0), STEEL, a, seg=24, rings=12)
        cyl(2.6, 16.0, (s * 1.0, 0, -9.0), ARMT, 24, rot=(0, 0, 0), parent=a)
        sphere(2.9, (s * 1.0, 0, -17.5), STEEL, a, seg=24, rings=12)
        h = empty(f"{name}_hand{k}", a); h.location = (s * 1.0, 0, -20.0)
        for d in (-1, 1): box((2.0, 4.4, 6.0), (d * 2.2, -0.5, -2.8), STEEL, bev=0.6, parent=h)
        ARMS[k] = a
    cyl(4.6, 5.0, (0, 0, 34.0), STEEL, 32, rot=(0, 0, 0), parent=TORSO)
    HEAD = empty(name + "_head", TORSO); HEAD.location = (0, 0, 36.0); HEAD.rotation_mode = "XYZ"
    hb = box((44.0, 31.0, 29.0), (0, 0, 14.5), TIN, bev=6.5, parent=HEAD); hb.modifiers["b"].segments = 5
    box((46.0, 33.0, 2.4), (0, 0, 2.0), TIN2, bev=0.8, parent=HEAD)                                     # jaw seam
    for kk in range(4): box((1.4, 0.9, 6.0), (-5.4 + kk * 3.6, -15.6, 7.2), SLOT, bev=0.2, parent=HEAD)  # vent mouth grille
    for (rx, rz) in ((-19.5, 24), (19.5, 24), (-19.5, 5), (19.5, 5)): sphere(1.0, (rx, -15.4, rz), STEEL, HEAD, seg=16, rings=8)
    EYES = {}
    for s, k in ((-1, "L"), (1, "R")):
        c = (s * 10.0, -13.0, 16.5)
        sphere(7.6, c, EYEW, HEAD, scale=(1, 0.62, 1))
        torus(7.7, 0.9, (c[0], -15.4, c[2]), STEEL, HEAD, rot=FY, seg_=48)
        pv = empty(f"{name}_pupil{k}", HEAD); pv.location = (c[0], -17.0, c[2])
        sphere(3.4, (0, 0, 0), PUP, pv, scale=(1, 0.45, 1), seg=32, rings=16)
        sphere(0.9, (1.2, -1.4, 1.3), EYEW, pv, seg=12, rings=6)
        lid = lid_cap(8.6, LIDM, HEAD, (c[0], -13.0, c[2])); lid.scale = (1, 0.66, 1)
        EYES[k] = (pv, lid, V((c[0], -17.0, c[2])))
    ANT = empty(name + "_antenna", HEAD); ANT.location = (0, 0, 29.0); ANT.rotation_mode = "XYZ"
    cyl(1.0, 13.0, (0, 0, 6.5), STEEL, 16, rot=(0, 0, 0), parent=ANT)
    torus(2.0, 0.6, (0, 0, 0.6), STEEL, ANT, rot=(0, 0, 0), seg_=24)
    sphere(4.0, (0, 0, 15.0), BULB, ANT, seg=32, rings=16)
    return dict(root=R, body=BODY, torso=TORSO, head=HEAD, eyes=EYES, arms=ARMS, feet=FEET, key=KEY, bulb=BULB,
                antenna=ANT, chest=CHEST, springs=SPR)


def set_bulb(bobo, glow):
    """antenna bulb glow 0..1 (soft, never neon: max emission strength 2.5)."""
    bobo["bulb"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.5 * max(0.0, min(1.0, glow))


def fit_springs(bobo):
    """stretch/compress each coil so it always spans foot seat -> torso seat (call after moving body/feet)."""
    top = bobo["body"].scale.z * bobo["torso"].location.z - 0.8 + bobo["body"].location.z
    for k, sp in bobo["springs"].items():
        sp.scale.z = max(0.35, (top - bobo["feet"][k].location.z - 5.9) / 11.0)


# ======================================================================================== PIP (ex-Nib)
def make_pip(name="PIP"):
    """PIP, the clever field mouse (Character Bible v1): 58 mm to the ear tips, warm-grey velvety fur, cream belly, pink ears/nose
    with light subsurface, glossy black eyes with upper AND lower lids (smile-eyes), whiskers, long tail (set_tail, '?' curl)."""
    FUR = mat("pip_fur", "#9C9792", 0.0, 0.7, sheen=0.8, bump=0.12, bscale=60)
    b = FUR.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Roughness"].default_value = 0.35; b.inputs["Sheen Tint"].default_value = (1.0, 0.97, 0.93, 1)
    BELLY = mat("pip_belly", "#EFE7DA", 0.0, 0.7, sheen=0.6, bump=0.08, bscale=60)
    PINK = mat("pip_pink", "#E7A9AE", 0.0, 0.5, sss=0.3)
    NOSE = mat("pip_nose", "#D98990", 0.0, 0.35, sss=0.2)
    EYE = mat("pip_eye", "#0F1012", 0.0, 0.12, coat=0.6)
    HI = mat("pip_hi", "#F6F6F2", 0.0, 0.3)
    WHISK = mat("pip_whisker", "#F4F1EA", 0.0, 0.45)
    R = empty(name); R.rotation_mode = "XYZ"
    BODY = empty(name + "_body", R); BODY.rotation_mode = "XYZ"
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
    sphere(6.2, (0, -9.0, 4.0), FUR, HEAD, scale=(0.95, 1.35, 0.85))
    sphere(4.4, (0, -10.6, 2.0), BELLY, HEAD, scale=(1.0, 1.1, 0.7))
    sphere(2.5, (0, -17.0, 5.0), NOSE, HEAD, seg=32, rings=16)
    EYES, LOW = {}, {}
    for s, k in ((-1, "L"), (1, "R")):
        c = (s * 5.6, -8.0, 10.0)
        pv = empty(f"{name}_pupil{k}", HEAD); pv.location = c
        sphere(2.9, (0, 0, 0), EYE, pv, seg=32, rings=16)
        sphere(0.75, (0.9, -2.3, 1.2), HI, pv, seg=12, rings=6)
        lid = lid_cap(3.25, FUR, HEAD, c); EYES[k] = (pv, lid, V(c))
        lo = lid_cap(3.2, FUR, HEAD, c); set_low(lo, 0.0); LOW[k] = lo
    EARF = mat("pip_ear_fur", "#9C9792", 0.0, 0.7, sheen=0.15, bump=0.08, bscale=60)   # low sheen: thin ear discs glowed when back-lit (A02 back view)
    EARS = {}
    for s, k in ((-1, "L"), (1, "R")):
        e = empty(f"{name}_ear{k}", HEAD); e.location = (s * 8.5, 1.0, 15.5); e.rotation_mode = "XYZ"; e.rotation_euler = (0, s * -0.35, 0)
        cyl(9.0, 1.6, (s * 3.0, 0, 6.0), EARF, 48, rot=FY, parent=e)
        cyl(7.0, 0.6, (s * 3.0, -1.0, 6.0), PINK, 48, rot=FY, parent=e); EARS[k] = e
    for s in (-1, 1):
        for kk, ang in enumerate((0.25, 0.0, -0.22)):
            w = cyl(0.2, 15.0, (0, 0, 0), WHISK, 8, rot=(0, 0, 0), parent=HEAD)
            d = V((s * math.cos(ang), -0.25, math.sin(ang))).normalized(); w.rotation_mode = "QUATERNION"; w.rotation_quaternion = d.to_track_quat("Z", "Y")
            w.location = V((s * 3.5, -13.5, 4.0 + kk * 0.9)) + d * 7.8
    cu = bpy.data.curves.new(name + "_tailc", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.5; cu.bevel_resolution = 4; cu.use_fill_caps = True
    cu.resolution_u = 24
    sp = cu.splines.new("NURBS"); sp.points.add(TAILN - 1); sp.use_endpoint_u = True; sp.order_u = 4
    t = link(bpy.data.objects.new(name + "_tail", cu), BODY); t.data.materials.append(PINK)
    taper = bpy.data.curves.new(name + "_taper", "CURVE"); tsp = taper.splines.new("POLY"); tsp.points.add(2)
    for i, (x, y) in enumerate(((0, 1.0), (0.6, 0.7), (1.0, 0.3))): tsp.points[i].co = (x, y, 0, 1)
    tob = link(bpy.data.objects.new(name + "_taperobj", taper)); tob.hide_render = True; cu.taper_object = tob
    P = dict(root=R, body=BODY, head=HEAD, eyes=EYES, lower=LOW, ears=EARS, arms=ARMS, feet=FEET, tail=t)
    set_tail(P, 0.0); return P


TAILN = 9


def set_tail(nib, t, curl=1.0, wag=1.0, q=0.0, side=1.0):
    """tail from the rump: q=0 relaxed arc back and up with a travelling sideways wag; q=1 the 'thinking' question mark
    (stem rises at the side of the body, hook curls over at the top), blended linearly."""
    sp = nib["tail"].data.splines[0]
    qpts = [(4, 9, 5), (12, 13, 6), (20, 15, 12), (25, 15, 22), (26, 15, 33), (23, 15, 41), (18, 15, 43), (14, 15, 40), (15, 15, 35)]
    for i in range(TAILN):
        u = i / (TAILN - 1); s_ = 46.0 * u
        x = wag * 6.0 * math.sin(2 * PI * 0.7 * t - 2.2 * u) * u
        y = 10.0 + s_ * 0.85
        z = 5.0 + curl * 16.0 * math.sin(PI * u * 0.9) - 2.0 * u
        qx, qy, qz = qpts[i]; qx *= side
        sp.points[i].co = (x + (qx - x) * q, y + (qy - y) * q, z + (qz - z) * q, 1)


# ======================================================================================== expressions (presets)
def _arms(arms, spec):
    for k, (s, a) in (("L", (-1, arms["L"])), ("R", (1, arms["R"]))):
        x, y, z = spec.get(k, spec.get("both", (0, 0, 0)))
        a.rotation_euler = (x, -s * y, s * z)                  # y > 0 raises the arm sideways, z > 0 swings outward-back


def set_eyes(eyes, closed, tilt=0.0, look=(0.0, 0.0), pupil=1.0):
    """upper lids (0 open .. 1 shut), tilt > 0 = worried (inner corners up), tilt < 0 = cross/determined; look = (dx, dz)."""
    for k, (pv, lid, base) in eyes.items():
        s = -1 if k == "L" else 1
        set_lid(lid, closed); lid.rotation_euler.y = s * tilt
        pv.location = base + V((look[0], 0, look[1])); pv.scale = (pupil, pupil, pupil)


BOBO_EXPR = {   # lid, tilt, look, pupil, torso(x,y), head(x,y,z), arms, antenna(droop x, droop y, stretch), bulb, squash, hop
    "neutral":     dict(lid=0.25, tilt=0.0, look=(0, 0), pupil=1.0, torso=(0, 0), head=(0, 0, 0), arms={"both": (0, 0.08, 0)}, ant=(0, 0, 1.0), bulb=0.0),
    "proud":       dict(lid=0.5, tilt=-0.05, look=(0, 0.6), pupil=1.0, torso=(-0.13, 0), head=(-0.14, 0, 0), arms={"both": (0.55, 0.55, 0.0)}, ant=(-0.12, 0, 1.0), bulb=0.35),
    "excited":     dict(lid=0.0, tilt=0.12, look=(0, 0.8), pupil=1.12, torso=(-0.06, 0), head=(-0.1, 0, 0), arms={"both": (0, 2.35, 0)}, ant=(0, 0, 1.06), bulb=1.0, squash=1.05, hop=10.0),
    "surprised":   dict(lid=0.0, tilt=0.0, look=(0, 0), pupil=0.72, torso=(-0.1, 0), head=(-0.12, 0, 0), arms={"both": (-0.25, 0.7, 0)}, ant=(0, 0, 1.18), bulb=0.45, squash=1.04),
    "worried":     dict(lid=0.38, tilt=0.38, look=(-1.4, -1.0), pupil=0.95, torso=(0.06, 0), head=(0.08, 0.07, 0), arms={"both": (-0.75, 0.0, -0.35)}, ant=(0.55, 0.2, 1.0), bulb=0.0),
    "embarrassed": dict(lid=0.5, tilt=0.22, look=(-1.8, -1.5), pupil=1.0, torso=(0.05, -0.06), head=(0.16, 0.06, 0.42), arms={"L": (0.45, 0.1, 0.0), "R": (-0.35, 2.45, 0.0)}, ant=(0.25, -0.4, 1.0), bulb=0.0, chest=0.07),
    "sad":         dict(lid=0.58, tilt=0.28, look=(0, -1.6), pupil=1.0, torso=(0.2, 0), head=(0.32, 0, 0), arms={"both": (-0.12, 0.0, 0.0)}, ant=(0.95, 0, 1.0), bulb=0.0, squash=0.95),
    "sleepy":      dict(lid=0.72, tilt=0.05, look=(0, -0.8), pupil=1.0, torso=(0.08, 0.12), head=(0.12, 0.1, 0), arms={"L": (0.05, 0.0, 0), "R": (-0.05, 0.02, 0)}, ant=(0.4, 0.7, 1.0), bulb=0.05, squash=0.97),
    "determined":  dict(lid=0.45, tilt=-0.32, look=(0, 0), pupil=1.0, torso=(0.12, 0), head=(0.05, 0, 0), arms={"both": (-1.25, 0.2, -0.1)}, ant=(-0.1, 0, 1.05), bulb=0.6),
}


def bobo_expr(B, name):
    e = dict(BOBO_EXPR["neutral"]); e.update(BOBO_EXPR[name])
    set_eyes(B["eyes"], e["lid"], e["tilt"], e["look"], e["pupil"])
    B["torso"].rotation_euler = (e["torso"][0], e["torso"][1], 0); B["head"].rotation_euler = e["head"]
    _arms(B["arms"], e["arms"]); a = e["ant"]; B["antenna"].rotation_euler = (a[0], a[1], 0); B["antenna"].scale = (1, 1, a[2])
    set_bulb(B, e["bulb"]); sq = e.get("squash", 1.0); B["body"].scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
    B["root"].location.z = e.get("hop", 0.0); B["chest"].rotation_euler.y = e.get("chest", 0.0); fit_springs(B)


PIP_EXPR = {    # lid, low, tilt, look, pupil, ears(fwd, droop), head(x,y,z), body(lean x, squash), arms, tail(curl, wag, q), hop
    "neutral":    dict(lid=0.08, low=0.0, tilt=0.0, look=(0, 0), pupil=1.0, ears=(0, 0), head=(0, 0, 0), lean=0.0, squash=1.0, arms={"both": (0, 0, 0)}, tail=(1.0, 0.3, 0.0)),
    "deadpan":    dict(lid=0.38, low=0.06, look=(0, 0)),
    "curious":    dict(lid=0.05, ears=(0.35, -0.1), head=(-0.05, 0.32, 0), look=(0.5, 0.3), arms={"both": (-0.35, 0, 0)}, tail=(1.0, 0.2, 0.55)),
    "alarmed":    dict(lid=0.0, pupil=0.75, ears=(-0.65, 0), head=(-0.08, 0, 0), squash=1.06, arms={"both": (-0.9, 0.55, 0)}, tail=(0.2, 0.0, 0.0)),
    "delighted":  dict(lid=0.18, low=0.42, ears=(0.12, -0.15), head=(-0.12, -0.1, 0), arms={"both": (-0.4, 1.9, 0)}, hop=9.0, squash=1.04, tail=(1.3, 1.0, 0.0)),
    "worried":    dict(lid=0.3, tilt=0.32, look=(0, -0.5), ears=(-0.2, 0.75), head=(0.16, 0, 0), lean=0.06, arms={"both": (-1.05, 0, -0.5)}, tail=(0.4, 0.0, 0.0)),
    "proud":      dict(lid=0.32, low=0.4, ears=(0.05, 0.05), head=(-0.06, -0.22, 0), look=(0, 0.2), arms={"both": (-0.95, 0, -0.45)}, tail=(1.2, 0.5, 0.0)),
    "unimpressed": dict(lid=0.42, low=0.12, tilt=-0.08, look=(0.3, 0.0), ears=(-0.05, 0.25), head=(0.0, 0.12, 0), arms={"both": (-1.15, 0, -0.62)}, tail=(0.8, 0.0, 0.0)),
    "thinking":   dict(lid=0.15, look=(0.9, 1.2), ears=(0.2, -0.05), head=(-0.1, 0.15, 0), arms={"L": (0, 0, 0), "R": (-2.3, 0, -0.55)}, tail=(1.0, 0.0, 1.0)),
}


def pip_expr(P, name):
    e = dict(PIP_EXPR["neutral"]); e.update(PIP_EXPR[name])
    set_eyes(P["eyes"], e["lid"], e["tilt"], e["look"], e["pupil"])
    for k, lo in P["lower"].items(): set_low(lo, e["low"])
    for k, ear in P["ears"].items():
        s = -1 if k == "L" else 1; ear.rotation_euler = (e["ears"][0], s * (-0.35 + e["ears"][1]), 0)
    P["head"].rotation_euler = e["head"]; sq = e["squash"]; P["body"].scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
    P["body"].rotation_euler.x = e["lean"]; _arms(P["arms"], e["arms"]); c, w, q = e["tail"]; set_tail(P, 0.4, c, w, q, e.get("side", 1.0))
    P["root"].location.z = e.get("hop", 0.0)


# backwards-compatible names (p01 bench, earlier code)
make_bolt, make_nib = make_bobo, make_pip


def look(eyes, target_world, amount=1.0, maxd=1.6):
    """move each pupil a little toward a world target (pupils stay on the eye surface region)."""
    for k, (pv, lid, base) in eyes.items():
        par = pv.parent; mw = par.matrix_world.inverted()
        tl = mw @ V(target_world); d = (tl - base); d.y = 0; L = d.length
        off = d * (min(maxd, L) / L) if L > 1e-6 else V((0, 0, 0))
        pv.location = base + off * amount
