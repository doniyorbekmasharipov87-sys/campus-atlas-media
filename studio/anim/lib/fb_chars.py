"""Frosty Box character library — FLI, the knitted mitten who is always cold (Character Bible v1, A03, 26 Dec 2026).
World unit = 1 mm. Same conventions as bn_chars.py: hierarchy of empties + meshes (no armature), every control is a plain
transform set per frame by code. Local frame: front = -y, right = +x, up = +z; root.rotation_euler.z = yaw.

FLI (70 mm): cranberry wool mitten body (procedural stockinette knit: real V-stitch bump + fibre sheen), ribbed cuff as his
feet/base with a cream stripe, cream knitted snowflake (intarsia, stitch-quantised) on the back, thumb = his one arm,
two dark wooden button eyes (wood grain, 4 holes, cream thread cross) with stitched knitted upper lids + lower lids
(smile-eyes), and a loose cranberry yarn thread unravelling from the cuff (set_thread: grows through an episode).
Controls: root, body (squash / lean pivoting on the cuff edge), thumb (raise, forward, twist), eyes (lid, low, tilt, look),
thread (length, lift, wiggle)."""
import math, bpy
from mathutils import Vector as V, Matrix
from kit3d import empty, link, cyl, box, mesh, PI
from bn_chars import hexcol, mat, lid_cap, set_lid, set_low

CRAN, CREAM, WOOD = "#B23A48", "#EFE6D8", "#4A3A30"


# ------------------------------------------------------------------------------------------------ geometry helpers
def loft(name, rings, m, parent=None, n=96, rib=None, close_bottom=True, close_top=True):
    """closed surface from elliptic rings [(z, rx, ry)] (front = -y at theta 0); rib = (count, depth) modulates the radius
    (real ribbed knit geometry). Poles close both ends."""
    vs, fs = [], []
    for (z, rx, ry) in rings:
        for i in range(n):
            t = 2 * PI * i / n; f = 1.0 + (rib[1] * math.cos(rib[0] * t) if rib else 0.0)
            vs.append((rx * f * math.sin(t), -ry * f * math.cos(t), z))
    k = len(rings)
    for j in range(k - 1):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    if close_bottom:
        vs.append((0, 0, rings[0][0])); b = len(vs) - 1
        for i in range(n): fs.append((b, (i + 1) % n, i))
    if close_top:
        vs.append((0, 0, rings[-1][0])); t_ = len(vs) - 1
        for i in range(n): fs.append(((k - 1) * n + i, (k - 1) * n + (i + 1) % n, t_))
    return mesh(name, vs, fs, m, parent, split=89)


def _n(nt, kind, **kw):
    nd = nt.nodes.new(kind)
    for k, v in kw.items(): setattr(nd, k, v)
    return nd


def _math(nt, op, a, b=None, clamp=False):
    """math node with sockets or constants as inputs; returns the output socket."""
    nd = nt.nodes.new("ShaderNodeMath"); nd.operation = op; nd.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): nd.inputs[i].default_value = x
        else: nt.links.new(x, nd.inputs[i])
    return nd.outputs[0]


def knit(name, base, R=15.5, sw=2.3, sh=1.85, flake=None, stripe=None, rib=False, bump=0.55):
    """wool with a procedural stockinette knit: columns of V stitches around the object's z axis (u = angle * R / sw,
    v = z / sh), each leg a rounded bulge -> Bump; fibre sheen + fine noise fuzz; roughness 0.8 (Bible).
    flake = (zc, radius_in_stitches): cream 6-arm snowflake knitted on the back (stitch-quantised like real intarsia).
    stripe = (z0, z1): cream band. rib = vertical rib knit (cuff) instead of V stitches."""
    m = mat(name, base, 0.0, 0.8, sheen=0.25); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Sheen Roughness"].default_value = 0.5; b.inputs["Sheen Tint"].default_value = (1.0, 0.6, 0.65, 1)
    tc = _n(nt, "ShaderNodeTexCoord"); sp = _n(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    ang = _math(nt, "ARCTAN2", x, _math(nt, "MULTIPLY", y, -1.0))             # 0 at the front, +-pi at the back
    u = _math(nt, "MULTIPLY", ang, R / sw); v = _math(nt, "DIVIDE", z, sh)
    fu = _math(nt, "SUBTRACT", _math(nt, "FRACT", u), 0.5); a = _math(nt, "ABSOLUTE", fu)
    if rib:
        h = _math(nt, "POWER", _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "FRACT", u), PI)), 0.6)
    else:
        s = _math(nt, "FRACT", _math(nt, "ADD", v, _math(nt, "MULTIPLY", a, 1.25)))
        leg = _math(nt, "POWER", _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", s, _math(nt, "SUBTRACT", 1.0, s)), 4.0), 0.7)
        col = _math(nt, "SUBTRACT", 1.0, _math(nt, "POWER", _math(nt, "MULTIPLY", a, 2.0), 5.0))
        h = _math(nt, "MULTIPLY", leg, col)
    nz = _n(nt, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 10; nt.links.new(tc.outputs["Object"], nz.inputs[0])
    hh = _math(nt, "ADD", h, _math(nt, "MULTIPLY", nz.outputs["Fac"], 0.35))
    bp = _n(nt, "ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.35
    nt.links.new(hh, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    mask = None
    if flake:
        zc, rad = flake
        angb = _math(nt, "ARCTAN2", x, y)                                      # 0 at the back centre
        qu = _math(nt, "ADD", _math(nt, "FLOOR", _math(nt, "MULTIPLY", angb, R / sw)), 0.5)
        qv = _math(nt, "ADD", _math(nt, "FLOOR", _math(nt, "DIVIDE", _math(nt, "SUBTRACT", z, zc), sh)), 0.5)
        qv = _math(nt, "MULTIPLY", qv, sh / sw)                                # isotropic (stitch units of width)
        r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", qu, qu), _math(nt, "MULTIPLY", qv, qv)))
        th = _math(nt, "ARCTAN2", qv, qu)
        t = _math(nt, "FLOORED_MODULO", th, PI / 3)
        d = _math(nt, "MULTIPLY", r, _math(nt, "SINE", _math(nt, "MINIMUM", t, _math(nt, "SUBTRACT", PI / 3, t))))
        arm = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", d, 0.55), _math(nt, "LESS_THAN", r, rad))
        tip = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", r, rad * 0.62)), 0.75),
                    _math(nt, "LESS_THAN", d, rad * 0.30))                    # cross-bars on every arm
        tip2 = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", r, rad * 0.88)), 0.6),
                     _math(nt, "LESS_THAN", d, rad * 0.18))
        hole = _math(nt, "LESS_THAN", r, 1.1)                                  # small open centre ring
        ring = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", r, 2.2), _math(nt, "SUBTRACT", 1.0, hole))
        mask = _math(nt, "MINIMUM", _math(nt, "ADD", _math(nt, "ADD", _math(nt, "ADD", arm, tip), tip2), ring), 1.0)
        mask = _math(nt, "MULTIPLY", mask, _math(nt, "GREATER_THAN", y, 3.0))
        mask = _math(nt, "MULTIPLY", mask, _math(nt, "SUBTRACT", 1.0, hole))
    if stripe:
        st = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", z, stripe[0]), _math(nt, "LESS_THAN", z, stripe[1]))
        mask = st if mask is None else _math(nt, "MAXIMUM", mask, st)
    if mask is not None:
        mx = _n(nt, "ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(mask, mx.inputs["Factor"])
        mx.inputs["A"].default_value = (*hexcol(base), 1); mx.inputs["B"].default_value = (*hexcol(CREAM), 1)
        nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def wood(name, h=WOOD):
    """wooden button: fine concentric grain (wave rings round the button axis), roughness 0.5, a thin varnish coat for a soft
    catch-light so the eyes read on the phone."""
    m = mat(name, h, 0.0, 0.5, coat=0.25); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = _n(nt, "ShaderNodeTexCoord"); mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 0.15, 1.0)
    wv = _n(nt, "ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "Y"; wv.inputs["Scale"].default_value = 0.9
    wv.inputs["Distortion"].default_value = 3.0; wv.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs[0])
    mx = _n(nt, "ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(wv.outputs["Fac"], mx.inputs["Factor"])
    c = hexcol(h); mx.inputs["A"].default_value = (*c, 1); mx.inputs["B"].default_value = (c[0] * 0.62, c[1] * 0.6, c[2] * 0.6, 1)
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"]); return m


# ------------------------------------------------------------------------------------------------ FLI
HAND = [(10.5, 14.6, 10.2), (13.0, 15.2, 10.6), (17.0, 15.9, 11.0), (24.0, 17.1, 11.5), (32.0, 18.3, 11.95), (40.0, 18.9, 12.15),
        (47.0, 18.9, 12.15), (53.0, 18.3, 11.9), (58.0, 16.9, 11.2), (62.0, 14.6, 10.0), (65.0, 11.8, 8.3), (67.2, 8.6, 6.2),
        (68.7, 5.4, 4.0), (69.6, 2.4, 1.8)]
CUFF = [(0.0, 14.9, 10.6), (0.35, 15.9, 11.35), (1.2, 16.4, 11.75), (3.0, 16.5, 11.85), (11.0, 16.4, 11.8), (12.3, 16.1, 11.55),
        (13.1, 15.4, 11.0), (13.5, 14.4, 10.2)]
EYE_Z, EYE_X, EYE_R = 46.5, 8.2, 5.9


def _surface_y(rings, x, z):
    """front surface y of an elliptic-ring loft at (x, z) (linear in z between rings) and its xy normal yaw."""
    for (z0, a0, b0), (z1, a1, b1) in zip(rings, rings[1:]):
        if z0 <= z <= z1:
            f = (z - z0) / (z1 - z0); a, b = a0 + (a1 - a0) * f, b0 + (b1 - b0) * f; break
    y = -b * math.sqrt(max(0.0, 1 - (x / a) ** 2)); yaw = math.atan2(x / a ** 2, -y / b ** 2)
    return y, yaw


def make_fli(name="FLI"):
    """FLI, the knitted mitten who is always cold (Character Bible v1): 70 mm, cranberry wool #B23A48, cream #EFE6D8 snowflake on
    the back, wooden button eyes #4A3A30 with stitched lids, thumb arm, ribbed cuff base, loose yarn thread."""
    WOOL = knit("fli_wool", CRAN, flake=(40.0, 7.4))
    CUFFM = knit("fli_cuff", CRAN, R=16.0, sw=1.7, rib=True, stripe=(6.6, 8.9), bump=0.4)
    THUMBM = knit("fli_thumb", CRAN, R=5.6, sw=1.9, sh=1.7)
    LIDM = knit("fli_lid", CRAN, R=4.0, sw=1.2, sh=1.0, bump=0.3)
    YARN = mat("fli_yarn", CREAM, 0.0, 0.75, sheen=0.8, bump=0.2, bscale=6.0)
    THREAD = mat("fli_thread_wool", CRAN, 0.0, 0.8, sheen=0.9, bump=0.35, bscale=1.2)
    tb = THREAD.node_tree.nodes["Principled BSDF"]; tb.inputs["Sheen Roughness"].default_value = 0.45
    WD = wood("fli_button"); HOLE = mat("fli_hole", "#1A1411", 0.0, 0.7)
    R = empty(name); R.rotation_mode = "XYZ"
    BODY = empty(name + "_body", R); BODY.rotation_mode = "XYZ"              # pivot at the cuff base centre
    cuff = loft(name + "_cuff", CUFF, CUFFM, BODY, n=120, rib=(36, 0.03))
    hand = loft(name + "_hand", HAND, WOOL, BODY, n=96)
    for o in (cuff, hand):
        ss = o.modifiers.new("ss", "SUBSURF"); ss.levels = 1; ss.render_levels = 1
    # thumb (his arm): pivot inside the body side, local +z along the thumb
    TH = empty(name + "_thumb", BODY); TH.location = (14.2, -0.5, 30.0); TH.rotation_mode = "XYZ"
    tm = loft(name + "_thumbm", [(-2.0, 5.2, 4.6), (2.0, 6.0, 5.2), (9.0, 5.9, 5.1), (15.0, 5.6, 4.9), (19.0, 5.0, 4.4), (21.6, 3.9, 3.5),
                                 (23.3, 2.4, 2.2), (24.1, 0.9, 0.9)], THUMBM, TH, n=48)
    ss = tm.modifiers.new("ss", "SUBSURF"); ss.levels = 1; ss.render_levels = 1
    # button eyes with stitched lids (upper + lower)
    EYES, LOW = {}, {}
    for s, k in ((-1, "L"), (1, "R")):
        ys, yaw = _surface_y(HAND, s * EYE_X, EYE_Z)
        sock = empty(f"{name}_socket{k}", BODY); sock.location = (s * EYE_X, ys + 0.9, EYE_Z); sock.rotation_euler = (0, 0, yaw)
        ev = empty(f"{name}_eye{k}", sock); ev.rotation_mode = "XYZ"                      # 'pupil' control: the button itself
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=EYE_R); bo = bpy.context.active_object
        bo.scale = (1, 0.36, 1); bo.data.materials.append(WD); bpy.ops.object.shade_smooth(); bo.parent = ev
        for (hx, hz) in ((-1.35, 1.35), (1.35, 1.35), (-1.35, -1.35), (1.35, -1.35)):
            dome = EYE_R * 0.36 * math.sqrt(1 - (hx * hx + hz * hz) / EYE_R ** 2)
            cyl(0.62, 0.22, (hx, -dome + 0.06, hz), HOLE, 20, parent=ev)
        # no thread cross over the holes: X-eyes read as 'dead', '||' read as a pause sign (tested 26.12); clean 4-hole buttons
        lid = lid_cap(EYE_R + 0.55, LIDM, sock, (0, 0, 0)); lid.scale = (1, 0.46, 1)
        for i in range(5):                                                              # cream stitches across the lid edge (centre part)
            v = PI * (0.76 + 0.48 * i / 4); rr = EYE_R + 0.6
            st = cyl(0.2, 1.1, (rr * math.sin(v), -0.15, rr * math.cos(v)), YARN, 10, rot=(0, 0, 0), parent=lid)
            st.rotation_euler = (0, v, 0)                                              # radial across the edge
        lo = lid_cap(EYE_R + 0.45, LIDM, sock, (0, 0, 0)); lo.scale = (1, 0.44, 1); set_low(lo, 0.0)
        EYES[k] = (ev, lid, V((0, 0, 0))); LOW[k] = lo
    # loose yarn thread (cranberry, from the cuff's left-front edge to the floor)
    cu = bpy.data.curves.new(name + "_threadc", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.62; cu.bevel_resolution = 3
    cu.use_fill_caps = True; cu.resolution_u = 16
    sp = cu.splines.new("NURBS"); sp.points.add(THN - 1); sp.use_endpoint_u = True; sp.order_u = 4
    th = link(bpy.data.objects.new(name + "_thread", cu), R); th.data.materials.append(THREAD)
    F = dict(root=R, body=BODY, thumb=TH, eyes=EYES, lower=LOW, thread=th, wool=WOOL)
    set_thread(F, 0.3); return F


THN = 10
THREAD_ANCHOR = V((-11.5, -7.4, 1.1))       # on the cuff's lower edge (front-left), in body space


def set_thread(F, length, lift=0.0, t=0.0, wiggle=0.0):
    """loose thread: length 0..1 (0 = 12 mm stub, 1 = 92 mm trail across the sill), lift 0..1 raises the free end in an arc
    (excited / caught), wiggle = travelling sideways wave amplitude (mm) at time t. Lies on the floor (z = radius) otherwise."""
    BODY = F["body"]; a = BODY.matrix_basis @ THREAD_ANCHOR; L = 12.0 + 80.0 * max(0.0, min(1.0, length))
    sp = F["thread"].data.splines[0]; r = 0.62
    for i in range(THN):
        u = i / (THN - 1); s = L * u
        if i == 0: p = V((a.x + 0.4, a.y + 0.8, a.z + 0.6))
        else:
            x = a.x - 3.0 - s * 0.62 + wiggle * math.sin(6.0 * t - 5.0 * u) * u
            y = a.y - 2.0 - s * 0.72 + 2.6 * math.sin(3.1 * u + 0.6)
            z = r + max(0.0, a.z - r) * (1 - u) ** 3 + lift * 26.0 * math.sin(PI * min(1.0, u * 1.1)) * u
            p = V((x, y, z))
        sp.points[i].co = (p.x, p.y, p.z, 1)


def set_thumb(F, raise_=0.45, fwd=0.0, yaw=0.0):
    """thumb pose: raise_ = sideways lift from hanging (rad, + = up/out), fwd = tip toward the camera (rad), yaw = swing round the
    body (rad, - = across his front toward his other side; applied last, about the body z axis)."""
    F["thumb"].rotation_euler = (fwd, raise_, yaw)


def set_fli_eyes(F, lid, low=0.0, tilt=0.0, look=(0.0, 0.0)):
    """lid 0 open .. 1 shut (upper, stitched), low 0..1 lower lid (0.4 = smile-eyes), tilt > 0 worried / < 0 stubborn,
    look = (dx, dz) in mm (the button slides under the lids, max ~0.7 mm)."""
    for k, (ev, lid_o, base) in F["eyes"].items():
        s = -1 if k == "L" else 1
        set_lid(lid_o, lid, open_angle=2.85); lid_o.rotation_euler.y = s * tilt
        ev.location = base + V((look[0], 0, look[1]))
    for k, lo in F["lower"].items(): set_low(lo, low, open_angle=2.8)


def set_body(F, squash=1.0, lean=0.0, side=0.0, hop=0.0):
    """volume-keeping squash (z scale; x, y = 1/sqrt), lean (+ = forward) and side lean pivot on the cuff EDGE (the body is lifted
    so the cuff never sinks into the floor)."""
    B = F["body"]; B.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash); B.rotation_euler = (lean, side, 0)
    sq = 1 / math.sqrt(squash)
    lift = 11.8 * sq * abs(math.sin(lean)) + 16.5 * sq * abs(math.sin(side))
    B.location = (0, 0, lift + hop)


FLI_EXPR = {   # lid, low, tilt, look, squash, lean, side, thumb(raise, fwd, yaw), thread(len, lift), hop
    "neutral":    dict(lid=0.12, low=0.0, tilt=0.0, look=(0, 0), squash=1.0, lean=0.0, side=0.0, thumb=(0.45, 0.0, 0.0), thread=(0.3, 0.0), hop=0.0),
    "cold":       dict(lid=0.55, low=0.12, tilt=0.22, look=(0, -0.3), squash=0.92, lean=0.06, side=0.03, thumb=(0.1, 0.2, 0.0), thread=(0.35, 0.0)),
    "hopeful":    dict(lid=0.0, tilt=0.18, look=(0, 0.6), squash=1.07, lean=-0.09, thumb=(0.95, 0.35, 0.0), thread=(0.3, 0.0), hop=0.0),
    "overjoyed":  dict(lid=0.2, low=0.45, tilt=0.1, look=(0, 0.3), squash=1.06, lean=-0.06, side=-0.05, thumb=(2.05, 0.1, 0.0), thread=(0.55, 0.55), hop=9.0),
    "hurt":       dict(lid=0.52, low=0.05, tilt=0.38, look=(-0.2, -0.6), squash=0.9, lean=0.16, side=0.04, thumb=(2.45, 0.2, 0.0), thread=(0.25, 0.0)),
    "stubborn":   dict(lid=0.42, low=0.12, tilt=-0.34, look=(0, 0), squash=0.97, lean=0.18, thumb=(0.2, -0.45, 0.0), thread=(0.3, 0.0)),
    "cosy":       dict(lid=0.7, low=0.38, tilt=0.06, look=(0, -0.2), squash=0.74, lean=-0.03, side=0.06, thumb=(1.85, -0.1, 0.0), thread=(0.3, 0.0)),
    "surprised":  dict(lid=0.0, tilt=0.05, look=(0, 0.5), squash=1.12, lean=-0.16, side=0.04, thumb=(1.95, -0.2, 0.0), thread=(0.65, 0.35), hop=0.0),
    "loving":     dict(lid=0.22, low=0.42, tilt=0.14, look=(0, 0.25), squash=1.02, lean=0.07, thumb=(0.75, 1.0, 0.0), thread=(0.4, 0.0)),
}


def fli_expr(F, name, t=0.0):
    e = dict(FLI_EXPR["neutral"]); e.update(FLI_EXPR[name])
    set_body(F, e["squash"], e["lean"], e.get("side", 0.0), e.get("hop", 0.0))
    set_thumb(F, *e["thumb"]); set_fli_eyes(F, e["lid"], e["low"], e["tilt"], e["look"])
    bpy.context.view_layer.update(); set_thread(F, e["thread"][0], e["thread"][1], t)
