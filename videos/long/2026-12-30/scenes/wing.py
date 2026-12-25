"""WHAT DOES A WING REALLY DO? — CAE-L-20261230-WING — one master Blender Cycles scene (136 s, 8160 frames @ 60 fps).
Usage:  python3 wing.py render <f0> <f1> <outdir> [spp]     (global frames, skips existing -> resumable)
        python3 wing.py still <t1,t2,...> <outdir> [spp] [scale%]
        python3 wing.py anchors <out.json> [f0 f1]
Units: 1 BU = 1 m.  Generic own-design high-wing light aircraft, 1100 kg, wing 10 m x 1.6 m = 16 m^2 (rectangular, own design).
Wing section = the Joukowski aerofoil of flow.py (11.3 % thick), so every streamline and tracer is the computed 2D ideal flow
(Kutta condition, U = 60 m/s, alpha = 0.474 deg -> L' = 1079.1 N/m).  Tracers move in labelled slow motion (x1/40).
Style (owner 23.12): matte / semi-matte natural materials (roughness 0.45-0.70), soft medium light, no neon, no glare.
Render setting (REFERENCES.md, SHAFT): 960x540 internal, 6 spp + OpenImageDenoise, lanczos upscale to 1920x1080 in composite.py.
Sections built so far: hook (0-11.6 s) and setup (11.6-27.4 s).  Later runs add the flow / pressure / myth / newton / same /
limits / close sections INSIDE this file; objects of later sections must stay hidden before their start (part 1 frames stay valid)."""
import sys, os, math, json, time
import numpy as np
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
sys.path.insert(0, "/home/claude/campus-atlas-media/videos/long/2026-12-24/scenes")
import realkit as rk
from shaft import smooth, lerp, vlerp, seg, link, mesh_obj, cyl, arrow, set_vis, emissive, CYAN, VIOLET, EMERALD
from flow import Flow, RHO, PATM, G

FPS, NF = 60, 8160
RES = (960, 540)
W = json.load(open(os.path.join(HERE, "..", "voice", "w.json")))


def WT(sec, tok, n=1):
    k = 0
    for w in W["words"]:
        if w["sec"] == sec and w["text"].lower().strip(".,;:?!") == tok.lower():
            k += 1
            if k == n: return w["start"]
    raise KeyError((sec, tok))


# ---------------------------------------------------------------- physics (verified by flow.py, 21 Dec + 24 Dec)
MASS, SPAN, CHORD = 1100.0, 10.0, 1.6
AREA = SPAN * CHORD                         # 16 m^2
WEIGHT = MASS * G                           # 10 791 N
P_NEED = WEIGHT / AREA                      # 674.4 Pa
ALPHA = 0.4736160767968901                  # deg, lift = weight (brentq in flow.py)
F = Flow(alpha=ALPHA)
SLOW = 1 / 40.0                             # model seconds per film second = 1/40
ROT = np.exp(1j * np.radians(ALPHA))        # chord frame -> world (nose-up pitch alpha, wind horizontal)

# ---------------------------------------------------------------- key times (from the Edge word timings)
T_TONNE, T_HOLDS, T_PCT, T_WHAT = WT("hook", "one"), WT("hook", "holds"), WT("hook", "less"), WT("hook", "what")
T_SETUP = 11.62
T_16, T_EACH, T_69 = WT("setup", "sixteen"), WT("setup", "metre") - 0.69, WT("setup", "sixty-nine")
T_674, T_NORMAL, T_150 = WT("setup", "six"), WT("setup", "normal"), WT("setup", "fifty")
T_FLOW = 27.4
T_CUT, T_SIXTY, T_ABOVE, T_77, T_BELOW = WT("flow", "cut"), WT("flow", "sixty"), WT("flow", "above"), WT("flow", "seventy-seven"), WT("flow", "below")
T_PRESS = 41.85
T_LOWER, T_AVG, T_TOP700, T_BOT30, T_DIFF = WT("pressure", "lower"), WT("pressure", "average"), WT("pressure", "seven"), WT("pressure", "thirty"), WT("pressure", "difference")
T_MYTH = 57.12
T_BACK, T_NOT, T_FIRST, T_3MS = WT("myth", "back"), WT("myth", "not"), WT("myth", "first"), WT("myth", "three")
T_NEWTON = 69.57
T_PULL = 65.80                               # pull back after 'earlier' (tracers downstream)
T_ORB = 54.70                                # 3/4 orbit of the cut wing (silent pause after 'lifts the wing')
# newton + same sections (24 Dec 18:13 run).  All new geometry uses the CORRECT chord->world map w2c (world = chord * conj(ROT),
# as flow.py's momentum check and the Blender root rotation); the older w2 (chord * ROT) tilts the flow 2 alpha = 0.95 deg (known issue, parts 1-3).
T_AHEAD, T_BEHIND, T_PUSH1, T_PUSH2 = WT("newton", "ahead"), WT("newton", "behind"), WT("newton", "pushes", 1), WT("newton", "pushes", 2)
T_FOR, T_1079 = WT("newton", "for"), WT("newton", "one")
T_SAME = 87.62
T_PADD, T_AGAIN, T_NOT2, T_ONEF = WT("same", "pressure"), WT("same", "one", 1), WT("same", "not"), WT("same", "one", 2)
T_LIMITS = 99.99
# limits section (25 Dec 00:13 run): ideal air (no friction), no wing tips, stall (schematic)
T_IDEAL, T_NOFR, T_TIPS = WT("limits", "ideal"), WT("limits", "no", 1), WT("limits", "no", 2)
T_REAL, T_TILTS, T_BREAKS, T_LDROP, T_STALL = WT("limits", "real"), WT("limits", "tilts"), WT("limits", "breaks"), WT("limits", "lift"), WT("limits", "stall")
T_CLOSE = 115.12
T_DOWN, T_HOLDS2, T_SURP = WT("close", "down"), WT("close", "holds"), WT("close", "surprised")
T_CARD = 124.40                              # end card (composite END_T)
T_SKIN = 101.60                              # cut to the side view at the wing tip
YS = -5.45                                   # flow drawn just outside the near wing tip (2D flow, labelled)
A_STALL = 15.0                               # shown angle of attack at the stall (typical value, schematic)
T_STACK = 84.30                              # momentum bars fly to the wing (narration pause 84.2-87.7)
W_SCALE = 0.30                               # field arrows: 0.30 m per 1 m/s of vertical air speed
B_SCALE = 1.0 / 1000.0                       # force bars: 1 m per 1000 N/m
PLANES = (-3.0, 5.0)                         # momentum planes (wind axes, m from the leading edge) = flow.py
FLUX = 539.5                                 # N/m through each plane, whole height (flow.py: 539.547 / 539.547)
RACE_SLOW = 1 / 100.0                        # race shown x1/100
RACE_T0 = T_FIRST + 0.04 - 0.05233 / RACE_SLOW   # top tracer reaches the trailing edge exactly on "first"
CUT_Y = -3.125                               # section plane = outer face of panel 3 (panels 0-2 slide away)
ST2 = -3.17                                  # tracer sheet just in front of the cut face
P_SCALE = 0.30 / 1000.0                      # pressure arrows: 0.30 m per 1000 Pa

# ---------------------------------------------------------------- plane placement
PX, PZ = 0.0, 3.6                           # world position of the wing leading edge (chord line) at mid-span
NPAN = 16; PW = SPAN / NPAN                 # 16 panels of 0.625 m x 1.6 m = 1.000 m^2 each
PICK = 4                                    # panel that is lifted out (y from -2.5 to -1.875 m, camera side)
SCALE_C = Vector((1.0, -8.6, 0.0))          # platform scale on the floor
COL_C = Vector((6.4, -8.6, 0.0))            # pressure columns
COL_H = 6.0                                 # 101 325 Pa column height (m); 674 Pa -> 6.0 * 674.4 / 101325 = 0.0399 m
COL_LO = COL_H * P_NEED / PATM


def w2(q):
    """chord-frame complex point(s) -> world (x, z) arrays."""
    p = np.asarray(q) * ROT; return PX + p.real, PZ + p.imag


def w2c(q):
    """chord-frame complex point(s) -> world (x, z) arrays, correct orientation (matches the pitched mesh)."""
    p = np.asarray(q) * np.conj(ROT); return PX + p.real, PZ + p.imag


def wind_vel(P):
    """world/wind-axis point(s) relative to the leading edge (complex x + i z) -> wind-axis velocity (u + i w), m/s."""
    return F.vel(np.asarray(P, complex) * ROT) * np.conj(ROT)


def field_points():
    """Grid for the vertical-air-speed arrows: every 0.5 m, clear of the wing (>= 0.35 m) and |w| <= 1.7 m/s."""
    out = []
    for x in np.arange(-3.5, 6.01, 0.5):
        for z in np.arange(-1.5, 1.51, 0.5):
            if -0.35 <= x <= 1.95 and abs(z) < 0.40: continue
            w = float(wind_vel(complex(x, z)).imag)
            if abs(w) > 1.7: continue
            out.append((float(x), float(z), w))
    return out


def profile(n=180):
    z, p, v, th = F.surface(6000); i = np.linspace(0, len(z) - 1, n).astype(int); return z[i]


# ---------------------------------------------------------------- materials
def obj_color_mat(name, metal, rough, emis=0.0):
    """Principled BSDF whose base colour (and optional emission) comes from Object Info > Color (per-object tint)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emis:
        nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emis
    return m


def mats():
    M = {}
    M["alu"] = rk.material("alu", (0.78, 0.79, 0.80), metal=1.0, rough=0.45)            # brushed / satin aluminium fuselage
    M["titan"] = rk.material("titan", (0.42, 0.43, 0.45), metal=1.0, rough=0.50)         # titanium-grey parts
    M["panel"] = obj_color_mat("panel", 0.85, 0.48)                                      # wing panels (tint per object)
    M["graph"] = rk.material("graph", (0.045, 0.047, 0.052), metal=0.0, rough=0.62)      # graphite paint / tyres
    M["glass"] = rk.material("glass", (0.80, 0.90, 0.95), metal=0.0, rough=0.05, trans=1.0, ior=1.5)   # physical glass (exception)
    M["tint"] = rk.material("tint", (0.10, 0.13, 0.16), metal=0.0, rough=0.12, trans=0.6, ior=1.5)    # cabin windows
    M["floor"] = rk.material("floor", (0.032, 0.034, 0.038), metal=0.0, rough=0.55)       # matte graphite studio floor
    M["steel"] = rk.material("steel", (0.62, 0.63, 0.65), metal=1.0, rough=0.48)
    M["cyanP"] = rk.material("cyanP", CYAN, metal=0.0, rough=0.55); M["violetP"] = rk.material("violetP", VIOLET, metal=0.0, rough=0.55)
    M["emP"] = rk.material("emP", EMERALD, metal=0.0, rough=0.55)
    M["cyanE"] = emissive("cyE", CYAN, 0.9); M["violetE"] = emissive("viE", (0.55, 0.25, 1.0), 0.9); M["emE"] = emissive("emE", EMERALD, 0.9)
    M["whiteE"] = emissive("whE", (0.85, 0.88, 0.92), 0.7)
    M["tracer"] = obj_color_mat("tracer", 0.0, 0.5, emis=0.9)
    M["line"] = emissive("lineE", (0.55, 0.62, 0.70), 0.25)
    M["disc"] = rk.material("disc", (0.25, 0.27, 0.30), metal=0.0, rough=0.4, trans=0.0)
    d = M["disc"]; b = d.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = 0.16
    M["fillV"] = rk.material("fillV", (0.42, 0.20, 0.85), metal=0.0, rough=0.5, trans=0.35, ior=1.33)
    M["fillE"] = rk.material("fillE", (0.0, 0.85, 0.45), metal=0.0, rough=0.5, trans=0.35, ior=1.33)
    return M


# ---------------------------------------------------------------- geometry helpers
def stick(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a; o.location = (a + b) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (1, 1, max(1e-3, d.length))


def rod(r, m, v=16):
    o = cyl(r, 1.0, (0, 0, 0), m, v=v); return o


def extrude_profile(name, pts, y0, y1, mat, parent=None, smooth_=True):
    """Closed 2D profile (complex x + i z, chord frame) extruded along y from y0 to y1, capped."""
    bm = bmesh.new(); A = [bm.verts.new((p.real, y0, p.imag)) for p in pts]; B = [bm.verts.new((p.real, y1, p.imag)) for p in pts]; n = len(pts)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(A[::-1]); bm.faces.new(B); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, bm, mat, smooth_)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.y) < 0.5
    if parent: o.parent = parent
    return o


def naca_sym(t, n=60):
    x = (1 - np.cos(np.linspace(0, math.pi, n))) / 2
    yt = 5 * t * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    return x, yt


def loft(name, stations, mat, n=48, ex=2.6, parent=None):
    """Fuselage: superellipse sections (x, half-width, z_bottom, z_top), closed ends."""
    bm = bmesh.new(); R = []
    for x, hw, zb, zt in stations:
        zc, hh = (zb + zt) / 2, (zt - zb) / 2; ring = []
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a)
            ring.append(bm.verts.new((x, hw * math.copysign(abs(c) ** (2 / ex), c), zc + hh * math.copysign(abs(s) ** (2 / ex), s))))
        R.append(ring)
    for k in range(len(R) - 1):
        for i in range(n): bm.faces.new((R[k][i], R[k][(i + 1) % n], R[k + 1][(i + 1) % n], R[k + 1][i]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, bm, mat, True)
    if parent: o.parent = parent
    return o


def ball(r, m, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r); o = bpy.context.active_object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def bx(sx, sy, sz, loc, m, bevel=0.02, parent=None):
    """Box with its origin at its own centre (sx, sy, sz = full sizes)."""
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (sx / 2, sy / 2, sz / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    if parent: o.parent = parent
    return o


def poly_curve(name, n, r, m):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(n - 1); o = link(bpy.data.objects.new(name, cu)); cu.materials.append(m); return o


def set_curve(o, P):
    p = np.ones((len(o.data.splines[0].points), 4)); p[:, :3] = P; o.data.splines[0].points.foreach_set("co", p.ravel().astype(np.float32)); o.data.update_tag()


# ---------------------------------------------------------------- streamlines (computed once, chord frame)
def streamlines():
    """Integrate tracer paths through the computed flow (RK2, dt = 0.1 ms). Returns list of (times, complex positions)."""
    hs = np.array([-0.80, -0.52, -0.32, -0.19, -0.105, -0.03, 0.06, 0.17, 0.31, 0.50, 0.74])
    q = (-2.4 + 1j * hs).astype(complex); dt = 1e-4; P = [q.copy()]
    for _ in range(1500):
        k1 = F.vel(q); k2 = F.vel(q + dt * k1 / 2); q = q + dt * k2; P.append(q.copy())
    P = np.array(P); t = np.arange(len(P)) * dt
    return t, P                                  # P[step, line]


TS, PS = streamlines()
X_END = 5.2
STATIONS = (-3.3,)                              # one span position carries the computed 2D flow (clear of fuselage, tail and struts)
REL_DT = 0.0055                                 # a new timeline of tracers every 5.5 ms of model time (33 cm at 60 m/s)
NREL = 24


def tracer_state(tau):
    """tau = model time (s).  For each release k (released at tau_k = k*REL_DT - offset, periodic) and line j -> position, speed."""
    per = NREL * REL_DT; out = []
    for k in range(NREL):
        a = (tau - k * REL_DT) % per                          # age of this timeline
        i = min(int(a / 1e-4), len(TS) - 2); u = a / 1e-4 - i
        q = PS[i] * (1 - u) + PS[i + 1] * u
        out.append((q, a))
    return out


# ---------------------------------------------------------------- limits section: computed ideal-flow lines for alpha 0.47 .. 15 deg
LIM_ALPHAS = [ALPHA, 3.0, 6.0, 9.0, 12.0, A_STALL]
LIM_HS = np.array([-0.80, -0.52, -0.32, -0.19, -0.105, 0.06, 0.17, 0.31, 0.50, 0.74])
LIM_EVERY, LIM_DT, LIM_N = 6, 1e-4, 1500


def lim_lines(a):
    """World (wind-axis) polylines, relative to the leading edge, for angle of attack a: start 2.4 m ahead at heights LIM_HS."""
    f = F if abs(a - ALPHA) < 1e-9 else Flow(alpha=a); r = np.exp(1j * np.radians(a))
    q = (-2.4 + 1j * LIM_HS) * r; P = [q.copy()]
    for _ in range(LIM_N):
        k1 = f.vel(q); k2 = f.vel(q + LIM_DT * k1 / 2); q = q + LIM_DT * k2; P.append(q.copy())
    P = np.array(P)[::LIM_EVERY] * np.conj(r)                 # chord frame -> wind axes (world, pitched wing)
    return P                                                  # [sample, line]


LIM = np.array([lim_lines(a) for a in LIM_ALPHAS])            # [alpha, sample, line]


def lim_alpha(t):
    """Shown angle of attack (deg): level flight, tilts to 15 deg on 'tilts' (schematic), back to level at the close."""
    if t < T_LIMITS or t >= T_CLOSE: return ALPHA                # close: level flight again (cut at T_CLOSE)
    return ALPHA + (A_STALL - ALPHA) * (seg(t, T_TILTS - 0.3, T_TILTS + 1.4) - seg(t, T_CLOSE, T_CLOSE + 1.6))


def upper_surface(a, x):
    """World z (relative to the leading edge) of the upper skin at world x for angle a (deg)."""
    zs = profile(400); w = zs * np.exp(-1j * np.radians(a)); up = w.imag >= (w.real * -np.tan(np.radians(a)))
    i = np.argsort(w.real[up]); return float(np.interp(x, w.real[up][i], w.imag[up][i]))


def lim_state(t):
    """Displayed lines [sample, line] (complex world offsets from the leading edge) at film time t: computed ideal flow for the
    current angle, then from 'breaks' the upper lines leave the skin (schematic separation, not calculated)."""
    a = lim_alpha(t); k = np.interp(a, LIM_ALPHAS, np.arange(len(LIM_ALPHAS))); i = min(int(k), len(LIM_ALPHAS) - 2); u = k - i
    P = LIM[i] * (1 - u) + LIM[i + 1] * u
    b = seg(t, T_BREAKS - 0.1, T_BREAKS + 1.2) * (1 - seg(t, T_CLOSE, T_CLOSE + 1.2))
    if b > 0:
        xs = 0.10 * CHORD * math.cos(math.radians(a)); P = P.copy()
        for j in range(P.shape[1]):
            if LIM_HS[j] < 0: continue                            # lower lines stay attached
            x, z = P[:, j].real, P[:, j].imag; zh = float(np.interp(xs, x, z)); gap = zh - upper_surface(a, xs)
            wk = math.exp(-max(0.0, gap - 0.02) / 0.45)             # lines close to the skin leave it most
            zz = zh - 0.045 * np.clip(x - xs, 0, None)              # leaves along a nearly straight path (schematic)
            P[:, j] = x + 1j * (z + wk * b * np.clip(zz - z, 0, None) * (x > xs))
        up = [j for j in np.argsort(LIM_HS) if LIM_HS[j] > 0]
        for j0, j1 in zip(up, up[1:]):                            # keep the order of the lines (no crossing)
            g0 = float(np.interp(xs, LIM[0][:, j1].real, LIM[0][:, j1].imag) - np.interp(xs, LIM[0][:, j0].real, LIM[0][:, j0].imag))
            m = P[:, j1].real > xs; P[m, j1] = P[m, j1].real + 1j * np.maximum(P[m, j1].imag, P[m, j0].imag + 0.6 * g0)
    return np.where(P.real < X_END, P, X_END + 1j * P.imag)


def edge_profile(a, d):
    """Velocity-profile arrows above the skin at 50 % chord: heights d (m, along the normal) -> (base points, unit tangent, ideal speeds)."""
    zs = profile(400); up = zs[zs.imag > 0.0]; i = np.argmin(abs(up.real - 0.8)); p0 = up[i]
    j0, j1 = max(i - 3, 0), min(i + 3, len(up) - 1); tg = up[j1] - up[j0]; tg = tg / abs(tg); tg = tg if tg.real > 0 else -tg; nr = 1j * tg
    pts = p0 + nr * np.asarray(d); v = np.abs(F.vel(pts)); return pts * np.conj(ROT), tg * np.conj(ROT), v


EP_D = np.array([0.003, 0.02, 0.04, 0.065, 0.095, 0.13, 0.17])
EP_SCALE = 0.010                             # m per m/s
EP_DELTA = 0.12                              # drawn boundary-layer thickness (real one ~1.5 cm at 0.8 m: drawn x8, schematic)


# ---------------------------------------------------------------- build
def build(spp, res=RES):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; M = mats()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.011, 0.013, 1)
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    bpy.ops.mesh.primitive_plane_add(size=400); fl = bpy.context.active_object; fl.data.materials.append(M["floor"])
    S = {"M": M, "floor": fl}
    # --- aircraft (own generic design, no brand); root empty carries position + pitch
    root = link(bpy.data.objects.new("plane", None)); root.location = (PX, 0, PZ); root.rotation_euler = (0, math.radians(ALPHA), 0); S["root"] = root
    prof = profile(); S["prof"] = prof
    S["panels"] = []
    for i in range(NPAN):
        y0, y1 = -SPAN / 2 + i * PW + 0.004, -SPAN / 2 + (i + 1) * PW - 0.004
        e = link(bpy.data.objects.new(f"pan{i}", None)); e.parent = root
        o = extrude_profile(f"panel{i}", prof, y0, y1, M["panel"], e); o.color = (0.42, 0.43, 0.45, 1)
        S["panels"].append((e, o, (y0 + y1) / 2))
    for sg in (-1, 1):                                                   # wing-tip caps (graphite)
        extrude_profile("tip", prof * 1.0, sg * (SPAN / 2) - 0.004 * (sg < 0) + 0.0, sg * (SPAN / 2) + sg * 0.05, M["graph"], root)
    fus = [(-1.90, 0.30, -1.12, -0.66), (-1.75, 0.42, -1.25, -0.52), (-1.40, 0.52, -1.34, -0.34), (-0.80, 0.57, -1.38, -0.08), (0.20, 0.58, -1.38, -0.05),
           (1.30, 0.56, -1.32, -0.06), (2.20, 0.47, -1.12, -0.14), (3.40, 0.33, -0.86, -0.22), (4.80, 0.20, -0.62, -0.28), (6.05, 0.11, -0.48, -0.31), (6.40, 0.05, -0.43, -0.35)]
    S["fus"] = loft("fuselage", fus, M["alu"], parent=root)
    stripe = loft("stripe", [(x, hw + 0.006, zb + 0.38 * (zt - zb), zb + 0.44 * (zt - zb)) for x, hw, zb, zt in fus[2:-1]], M["cyanP"], parent=root)
    # windshield + side windows (glass)
    ws = bx(0.05, 0.98, 0.42, (-0.95, 0, -0.30), M["tint"], 0.01, root); ws.rotation_euler = (0, math.radians(-52), 0)
    for sg in (-1, 1):
        for x0, x1 in ((-0.62, 0.35), (0.45, 1.25)):
            bx(x1 - x0, 0.03, 0.34, ((x0 + x1) / 2, sg * 0.575, -0.36), M["tint"], 0.01, root)
    # tail: horizontal stabiliser (NACA 0010, chord 0.85, span 3.4) + fin
    xs, yt = naca_sym(0.10); hp = np.concatenate([xs + 1j * yt, (xs + 1j * -yt)[::-1][1:-1]]) * 0.85 + (5.45 - 0.38j)
    extrude_profile("htail", hp, -1.7, 1.7, M["titan"], root)
    bm = bmesh.new(); rings = []
    for k, (z, x0, c) in enumerate(((-0.33, 5.05, 1.25), (0.35, 5.55, 0.95), (1.05, 5.95, 0.62))):
        rings.append([bm.verts.new((x0 + c * xx, sg * c * tt, z)) for sg in (1, -1) for xx, tt in (zip(xs, yt) if sg > 0 else zip(xs[::-1], yt[::-1]))])
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); fin = mesh_obj("fin", bm, M["titan"]); fin.parent = root
    # struts, gear, propeller
    for sg in (-1, 1):
        s_ = rod(0.035, M["steel"]); s_.parent = root; stick(s_, (0.65, sg * 0.56, -1.12), (0.55, sg * 2.7, -0.06))
        l_ = rod(0.04, M["steel"]); l_.parent = root; stick(l_, (0.75, sg * 0.5, -1.30), (0.95, sg * 1.15, -1.78))
        wh = cyl(0.21, 0.13, (0.95, sg * 1.18, -1.83), M["graph"], v=40, rot=(math.pi / 2, 0, 0)); wh.parent = root
        hb = cyl(0.09, 0.15, (0.95, sg * 1.18, -1.83), M["steel"], v=24, rot=(math.pi / 2, 0, 0)); hb.parent = root
    l_ = rod(0.04, M["steel"]); l_.parent = root; stick(l_, (-1.45, 0, -1.25), (-1.50, 0, -1.78))
    nw = cyl(0.17, 0.11, (-1.50, 0, -1.84), M["graph"], v=40, rot=(math.pi / 2, 0, 0)); nw.parent = root
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.24, depth=0.42, location=(-2.08, 0, -0.89), rotation=(0, -math.pi / 2, 0))
    sp_ = bpy.context.active_object; sp_.data.materials.append(M["alu"]); sp_.parent = root
    for p in sp_.data.polygons: p.use_smooth = True
    S["prop"] = link(bpy.data.objects.new("prop", None)); S["prop"].parent = root; S["prop"].location = (-1.98, 0, -0.89)
    for k in range(2):
        bl = bx(0.035, 0.12, 0.92, (0, 0, 0.52), M["graph"], 0.012); bl.parent = S["prop"]; bl.rotation_euler = (0, 0, 0)
        bl.location = (0, 0, 0.52) if k == 0 else (0, 0, -0.52); bl.rotation_euler = (math.radians(14) * (1 if k == 0 else -1), 0, 0)
    disc = cyl(0.97, 0.005, (-2.0, 0, -0.89), M["disc"], v=64, rot=(0, math.pi / 2, 0)); disc.parent = root; S["disc"] = disc
    # --- streamline guide lines (faint) + tracers (computed flow, timelines)
    S["lines"] = []
    for ys in STATIONS:
        for j in range(PS.shape[1]):
            q = PS[:, j]; q = q[q.real < X_END][::6]; x, z = w2(q)
            cu = bpy.data.curves.new("sl", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0035; cu.bevel_resolution = 1
            spl = cu.splines.new("POLY"); spl.points.add(len(x) - 1)
            for i in range(len(x)): spl.points[i].co = (x[i], ys, z[i], 1)
            o = link(bpy.data.objects.new("sl", cu)); cu.materials.append(M["line"]); S["lines"].append(o)
    base = ball(0.024, M["tracer"], 2); bm_ = base.data; bpy.data.objects.remove(base); S["tr"] = []
    for ys in STATIONS:
        for k in range(NREL):
            for j in range(PS.shape[1]):
                o = link(bpy.data.objects.new("tr", bm_)); S["tr"].append((o, ys, k, j))
    # --- weight and lift arrows (same length: 10.8 kN each, level flight)
    S["aW"] = arrow(2.4, 0.05, M["violetE"], "aW"); S["aL"] = arrow(2.4, 0.05, M["emE"], "aL")
    # --- platform scale + pressure arrows
    c = SCALE_C; S["scale"] = [bx(2.1, 1.15, 0.10, (c.x, c.y, 0.05), M["graph"], 0.02), bx(1.98, 1.03, 0.05, (c.x, c.y, 0.125), M["steel"], 0.01),
                               bx(0.12, 0.12, 1.0, (c.x + 1.2, c.y, 0.55), M["titan"], 0.02), bx(0.10, 0.62, 0.36, (c.x + 1.2, c.y, 1.18), M["graph"], 0.03)]
    S["screen"] = bx(0.02, 0.50, 0.24, (c.x + 1.14, c.y, 1.18), M["cyanE"], 0.0); S["scale"].append(S["screen"])
    S["pa"] = []
    for a in range(4):
        for b in range(4):
            o = arrow(0.42, 0.018, M["emE"], "pa"); S["pa"].append((o, -0.6 + 0.4 * a, -0.234 + 0.156 * b))
    # --- pressure columns (true proportion 101 325 : 674.4)
    S["cols"] = []
    for dx, h, fm in ((0.0, COL_H, M["fillV"]), (1.3, COL_LO, M["fillE"])):
        tube = cyl(0.36, COL_H + 0.1, (COL_C.x + dx, COL_C.y, (COL_H + 0.1) / 2 + 0.06), M["glass"], v=64)
        base_ = cyl(0.48, 0.06, (COL_C.x + dx, COL_C.y, 0.03), M["titan"], v=64)
        fill = cyl(0.335, 1.0, (COL_C.x + dx, COL_C.y, 0.5), fm, v=64)
        S["cols"].append((tube, base_, fill, h))
    for i in range(11):                                                   # scale ticks every 0.6 m (= 10 132.5 Pa)
        S.setdefault("ticks", []).append(bx(0.16 if i % 5 else 0.28, 0.012, 0.012, (COL_C.x - 0.46, COL_C.y - 0.0, 0.06 + i * COL_H / 10), M["whiteE"], 0))
    S["body"] = [o for o in root.children if not o.name.startswith("pan")]          # fuselage, tail, gear, struts, prop, tips
    # --- section cut (flow / pressure sections): cut face, spar, second tracer sheet, pressure arrows, probes
    M["cut"] = rk.material("cutm", (0.70, 0.74, 0.76), metal=0.0, rough=0.62)
    S["cutface"] = extrude_profile("cutface", prof * 0.9985 + 0.0012, CUT_Y - 0.006, CUT_Y - 0.002, M["cut"], root)
    sp_x = 0.25 * CHORD
    S["spar"] = bx(0.05, 0.004, 0.16, (sp_x, CUT_Y - 0.0075, 0.005), M["graph"], 0.0, root)
    S["ribs"] = [bx(0.012, 0.004, 0.05, (x, CUT_Y - 0.0075, 0.0), M["titan"], 0.0, root) for x in (0.55, 0.85, 1.15)]
    S["lines2"] = []
    for j in range(PS.shape[1]):
        q = PS[:, j]; q = q[q.real < X_END][::4]; x, z = w2(q)
        cu = bpy.data.curves.new("sl2", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.003; cu.bevel_resolution = 1
        spl = cu.splines.new("POLY"); spl.points.add(len(x) - 1)
        for i in range(len(x)): spl.points[i].co = (x[i], ST2, z[i], 1)
        o = link(bpy.data.objects.new("sl2", cu)); cu.materials.append(M["line"]); S["lines2"].append(o)
    M["tracer2"] = obj_color_mat("tracer2", 0.0, 0.5, emis=1.4)                       # own material: part-1 tracers stay unchanged
    base2 = ball(0.021, M["tracer2"], 2); bm2 = base2.data; bpy.data.objects.remove(base2); S["tr2"] = []
    for k in range(NREL):
        for j in range(PS.shape[1]):
            o = link(bpy.data.objects.new("tr2", bm2)); S["tr2"].append((o, k, j))
    zs, ps, vs, th = F.surface(6000); idx = np.linspace(0, len(zs) - 1, 73).astype(int)[1:-1]; S["parr"] = []
    for i in idx:
        z0 = zs[i]; dz = zs[min(i + 3, len(zs) - 1)] - zs[max(i - 3, 0)]; nrm = -1j * dz / abs(dz)          # outward normal (surface runs counter-clockwise: TE -> top -> LE -> bottom)
        o = arrow(1.0, 0.012, M["violetE"] if ps[i] < 0 else M["emE"], "parr"); S["parr"].append((o, z0, nrm, float(ps[i])))
    S["avg"] = [arrow(1.0, 0.03, M["violetE"], "avgTop"), arrow(1.0, 0.03, M["violetE"], "avgBot")]
    S["racer"] = [ball(0.035, M["cyanE"], 3), ball(0.035, M["violetE"], 3)]
    S["trail"] = [poly_curve("trail0", 300, 0.008, M["cyanE"]), poly_curve("trail1", 300, 0.008, M["violetE"])]
    S["telines"] = [bx(0.012, 0.004, 0.5, (0, 0, 0), M["whiteE"], 0.0) for _ in range(2)]    # start line + finish line (trailing edge)
    S["probe"] = [cyl(0.03, 0.004, (0, 0, 0), M["whiteE"], v=24, rot=(math.pi / 2, 0, 0)) for _ in range(2)]
    # --- newton section: vertical-air-speed arrow field, correct guide lines, momentum planes, force bars, action/reaction arrows
    S["lines3"] = []
    for j in range(PS.shape[1]):
        q = PS[:, j]; q = q[q.real < X_END][::4]; x, z = w2c(q)
        cu = bpy.data.curves.new("sl3", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.003; cu.bevel_resolution = 1
        spl = cu.splines.new("POLY"); spl.points.add(len(x) - 1)
        for i in range(len(x)): spl.points[i].co = (x[i], ST2, z[i], 1)
        o = link(bpy.data.objects.new("sl3", cu)); cu.materials.append(M["line"]); S["lines3"].append(o)
    S["warr"] = []
    for x, z, w in field_points():
        o = arrow(1.0, 0.010, M["cyanE"] if w > 0 else M["violetE"], "warr"); S["warr"].append((o, x, z, w))
    M["pane"] = rk.material("pane", (0.75, 0.82, 0.88), metal=0.0, rough=0.08, trans=1.0, ior=1.45)
    S["planes"] = []
    for X, mat in zip(PLANES, (M["cyanE"], M["violetE"])):
        e = link(bpy.data.objects.new("plane_mom", None)); e.location = (PX + X, ST2, PZ)
        g = bx(0.012, 0.9, 3.4, (0, 0, 0), M["pane"], 0.0, e)
        fr = [bx(0.03, 0.03, 3.4, (0, sy * 0.45, 0), mat, 0.0, e) for sy in (-1, 1)] + [bx(0.03, 0.93, 0.03, (0, 0, sz * 1.7), mat, 0.0, e) for sz in (-1, 1)]
        S["planes"].append((e, [g] + fr))
    S["mbar"] = [bx(0.20, 0.20, 1.0, (0, 0, 0), M["emP"], 0.0) for _ in range(2)]       # 539.5 N/m each (1 m per 1000 N/m)
    S["pbar"] = bx(0.20, 0.20, 1.0, (0, 0, 0), M["emP"], 0.0)                              # pressure sum 1079.1 N/m
    S["aDn"] = arrow(0.65, 0.028, M["violetE"], "aDn"); S["aUp"] = arrow(0.65, 0.028, M["emE"], "aUp")
    # --- limits section: flow lines at the tip, tracers, velocity-profile arrows, tip vortices, eddies, lift arrow
    S["lines4"] = [poly_curve(f"lim{j}", LIM.shape[1], 0.0045, M["line"]) for j in range(LIM.shape[2])]
    base4 = ball(0.026, M["tracer2"], 2); bm4 = base4.data; bpy.data.objects.remove(base4); S["tr4"] = []
    for j in range(LIM.shape[2]):
        for k in range(4): S["tr4"].append((link(bpy.data.objects.new("tr4", bm4)), j, k))
    S["ep"] = [arrow(1.0, 0.009, M["cyanE"], "ep") for _ in EP_D]
    S["vort"] = [poly_curve("vort0", 260, 0.011, M["cyanE"]), poly_curve("vort1", 260, 0.011, M["cyanE"])]
    S["eddy"] = []
    for k in range(5):
        e = poly_curve(f"eddy{k}", 90, 0.009, M["violetE"]); a_ = np.linspace(0, 4 * math.pi, 90); r_ = np.linspace(0.025, 1.0, 90)
        set_curve(e, np.stack([r_ * np.cos(a_), np.zeros(90), r_ * np.sin(a_)], 1)); S["eddy"].append(e)
    S["aL2"] = arrow(1.0, 0.03, M["emE"], "aL2")
    # lights: soft medium studio light (no coloured rims, no glare)
    def L(loc, e, size, tgt, col=(1, 1, 1)):
        o = rk.area_light(sc, loc, e, size, tgt); o.data.color = col; o.visible_camera = False; o.visible_glossy = True; return o
    L((-14, -18, 16), 9000, 14, (0.5, 0, 3))
    L((16, -12, 10), 4200, 16, (0.5, 0, 3), (0.95, 0.97, 1.0))
    L((4, 22, 14), 5200, 18, (0.5, 0, 3.5), (0.92, 0.95, 1.0))
    L((2, -24, 9), 3500, 14, (2.5, -8.6, 2.0))
    cam = rk.camera(sc, (0, -14, 6), (0.5, 0, 3.4), 40); cam.data.dof.use_dof = True; cam.data.clip_end = 600; cam.data.dof.aperture_fstop = 8
    return sc, cam, S


# ---------------------------------------------------------------- camera (each shot labelled in composite.py)
def orb(c, r, az, z): a = math.radians(az); return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def lshift(loc, tgt, k):
    """Move the target k metres to the camera's right, so the subject sits left of the formula panel (x < 1270 px)."""
    f = Vector(tgt) - Vector(loc); r = Vector((f.y, -f.x, 0)).normalized(); return tuple(Vector(tgt) + r * k)


SHOTS = [  # (t0, label) — the composite reads this list
    (0.0, "MACRO VIEW · LEADING EDGE"), (2.6, "3/4 VIEW"), (5.8, "FRONT 3/4 VIEW · LOW"), (7.9, "360° ORBIT"),
    (T_SETUP, "TOP VIEW"), (T_EACH - 0.3, "EXPLODED VIEW"), (T_674 - 0.4, "MACRO VIEW · ONE SQUARE METRE"), (T_NORMAL - 0.3, "SIDE VIEW · PRESSURE COLUMNS"),
    (T_FLOW, "3/4 VIEW · REASSEMBLY"), (T_CUT - 0.1, "SECTION CUT · EXPLODED VIEW"), (T_SIXTY - 0.3, "SIDE VIEW · WING SECTION"), (T_ABOVE - 0.2, "MACRO VIEW · UPPER SURFACE"),
    (T_BELOW - 0.3, "MACRO VIEW · LOWER SURFACE"), (T_PRESS, "SIDE VIEW · PRESSURE ON THE SKIN"), (T_AVG - 0.3, "MACRO VIEW · UPPER SKIN"), (T_BOT30 - 1.0, "LOW VIEW · LOWER SKIN"),
    (T_DIFF - 0.3, "SIDE VIEW · AVERAGES"), (T_ORB, "3/4 ORBIT · CUT WING"), (T_MYTH, "SIDE VIEW · THE 'EQUAL TIME' IDEA"), (RACE_T0 - 0.4, "SIDE VIEW · SLOW MOTION RACE"), (T_FIRST + 0.9, "MACRO VIEW · TRAILING EDGE"), (T_PULL + 0.9, "3/4 PULL-BACK · BOTH COMPUTED PATHS"),
    (T_NEWTON, "WIDE SIDE VIEW · VERTICAL AIR SPEED"), (T_AHEAD - 0.3, "FRONT 3/4 VIEW · AHEAD OF THE WING"), (T_BEHIND - 0.3, "REAR 3/4 VIEW · BEHIND THE WING"),
    (T_PUSH1 - 0.45, "MACRO VIEW · ACTION AND REACTION"), (T_FOR - 0.3, "WIDE VIEW · TWO MOMENTUM PLANES"), (T_STACK, "3/4 ORBIT · ADDING UP"),
    (T_SAME, "SIDE VIEW · PRESSURE ON THE SKIN"), (T_AGAIN - 0.1, "SIDE VIEW · TWO COUNTS"), (T_NOT2 - 0.1, "3/4 VIEW · NOT STACKED"), (T_ONEF - 0.1, "3/4 ORBIT · ONE FORCE"),
    (T_LIMITS, "3/4 VIEW · REASSEMBLY"), (T_SKIN, "SIDE VIEW · AT THE SKIN (WING TIP)"), (T_TIPS - 0.05, "REAR 3/4 VIEW · WING TIPS"),
    (T_REAL - 0.5, "SIDE VIEW · STALL (SCHEMATIC)"), (T_STALL - 0.5, "3/4 ORBIT · STALL (SCHEMATIC)"), (T_CLOSE, "360° ORBIT · LEVEL FLIGHT")]


def camera_at(t):
    """-> location, target, lens, f-stop.  Cuts at SHOTS times, continuous moves inside every shot (no frozen picture)."""
    if t < 2.6:
        u = seg(t, -0.4, 2.9); return vlerp((-1.9, -5.9, 4.15), (-1.2, -5.5, 4.35), u), vlerp((0.2, -3.3, 3.62), (0.6, -3.3, 3.6), u), 40, 5.0
    if t < 5.8:
        u = (t - 2.6) / 3.2; L_ = orb((0.6, 0), lerp(13.5, 12.2, u), lerp(-138, -118, u), lerp(5.6, 5.0, u)); return L_, lshift(L_, (0.8, 0, 3.0), 2.6), 34, 11
    if t < 7.9:
        u = (t - 5.8) / 2.1; L_ = (lerp(-10.2, -9.4, u), lerp(-8.6, -8.0, u), lerp(2.35, 2.55, u)); return L_, lshift(L_, (0.6, -1.4, 3.7), 1.2), 42, 10
    if t < T_SETUP:
        u = (t - 7.9) / (T_SETUP - 7.9); return orb((0.6, 0), lerp(12.0, 13.0, u), lerp(-112, -112 + 120, smooth(u) * 0.6 + u * 0.4), lerp(3.2, 4.6, u)), (0.8, 0, 3.1), 32, 12   # title shot: subject centred, panel hidden
    if t < T_EACH - 0.3:
        u = (t - T_SETUP) / (T_EACH - 0.3 - T_SETUP); return (lerp(0.2, 0.8, u), lerp(-1.5, -0.8, u), 19.5), (lerp(0.8, 0.8, u), lerp(-0.3, 0.0, u), PZ), 30, 16
    if t < T_674 - 0.4:
        u = (t - T_EACH + 0.3) / (T_674 - 0.4 - T_EACH + 0.3); return vlerp((-6.5, -11.5, 6.8), (-4.6, -13.4, 4.0), smooth(u)), vlerp((0.9, -4.2, 3.0), (1.0, -7.4, 1.0), smooth(u)), 30, 12
    if t < T_NORMAL - 0.3:
        u = (t - T_674 + 0.4) / (T_NORMAL - 0.3 - T_674 + 0.4); c = SCALE_C; L_ = orb((c.x, c.y), lerp(4.8, 4.3, u), lerp(-128, -104, u), lerp(1.7, 1.25, u)); return L_, lshift(L_, (c.x, c.y, 0.55), 1.1), 36, 6
    if t < T_FLOW:
        u = seg(t, T_NORMAL - 0.3, T_FLOW); c = COL_C; return (c.x + lerp(-1.4, -2.2, u), c.y - lerp(10.0, 13.5, u), lerp(1.0, 3.4, u)), (c.x + lerp(2.2, 2.8, u), c.y, lerp(0.7, 3.1, u)), 34, 14
    sec = (PX + 0.75, ST2, PZ)                                   # middle of the cut section
    if t < T_CUT - 0.1:
        u = (t - T_FLOW) / (T_CUT - 0.1 - T_FLOW); L_ = orb((0.6, -2.5), lerp(11.5, 10.5, u), lerp(-150, -140, u), lerp(5.2, 5.0, u)); return L_, lshift(L_, (0.6, -2.5, 3.3), 1.8), 34, 12
    if t < T_SIXTY - 0.3:
        u = (t - T_CUT + 0.1) / (T_SIXTY - 0.3 - T_CUT + 0.1); L_ = orb((0.75, -3.2), lerp(9.0, 7.5, u), lerp(-140, -112, smooth(u)), lerp(4.6, 4.0, u)); return L_, lshift(L_, (0.75, -3.4, 3.6), 1.3), 34, 10
    if t < T_ABOVE - 0.2:
        u = (t - T_SIXTY + 0.3) / (T_ABOVE - 0.2 - T_SIXTY + 0.3); return (lerp(1.75, 1.45, u), ST2 - 6.6, PZ + 0.10), (lerp(1.75, 1.45, u), ST2, PZ + 0.02), 40, 14
    if t < T_BELOW - 0.3:
        u = (t - T_ABOVE + 0.2) / (T_BELOW - 0.3 - T_ABOVE + 0.2); return (lerp(1.0, 1.3, u), ST2 - 5.2, PZ + 0.32), (lerp(1.0, 1.3, u), ST2, PZ + 0.08), 60, 11
    if t < T_PRESS:
        u = (t - T_BELOW + 0.3) / (T_PRESS - T_BELOW + 0.3); return (lerp(1.3, 1.05, u), ST2 - 5.2, PZ - 0.42), (lerp(1.3, 1.05, u), ST2, PZ - 0.10), 60, 11
    if t < T_AVG - 0.3:
        u = (t - T_PRESS) / (T_AVG - 0.3 - T_PRESS); return (lerp(1.55, 1.40, u), ST2 - 4.6, PZ + 0.18), (lerp(1.55, 1.40, u), ST2, PZ + 0.05), 40, 12
    if t < T_BOT30 - 1.0:
        u = (t - T_AVG + 0.3) / (T_BOT30 - 1.0 - T_AVG + 0.3); L_ = (lerp(-0.2, 0.3, u), ST2 - 3.6, PZ + 1.05); return L_, lshift(L_, (lerp(0.35, 0.6, u), ST2, PZ + 0.2), 0.55), 40, 8
    if t < T_DIFF - 0.3:
        u = (t - T_BOT30 + 1.0) / (T_DIFF - 0.3 - T_BOT30 + 1.0); L_ = (lerp(0.2, 0.6, u), ST2 - 3.8, PZ - 0.95); return L_, lshift(L_, (lerp(0.5, 0.8, u), ST2, PZ - 0.1), 0.55), 40, 8
    if t < T_ORB:
        u = (t - T_DIFF + 0.3) / (T_ORB - T_DIFF + 0.3); return (lerp(1.65, 1.45, u), ST2 - 5.0, PZ + lerp(0.1, 0.25, u)), (lerp(1.65, 1.45, u), ST2, PZ + 0.05), 40, 12
    if t < T_MYTH:   # 24 Dec 12:13 run: the 52-57 s shot was almost frozen -> slow 3/4 orbit around the cut section
        u = (t - T_ORB) / (T_MYTH - T_ORB); L_ = orb((0.8, ST2, PZ), lerp(3.7, 3.3, u), lerp(-128, -100, smooth(u)), PZ + lerp(0.75, 0.45, u)); return L_, lshift(L_, (0.8, ST2 + 0.1, PZ + 0.25), 0.35), 34, 9
    if t < RACE_T0 - 0.4:
        u = (t - T_MYTH) / (RACE_T0 - 0.4 - T_MYTH); L_ = (lerp(0.2, 0.4, u), ST2 - 8.2, PZ + 0.35); return L_, (lerp(0.75, 0.85, u), ST2, PZ), 40, 16
    if t < T_FIRST + 0.9:
        xr = min(1.15, max(-0.9, PX + race_pos(0, (t - RACE_T0) * RACE_SLOW).real)); L_ = (xr - 0.25, ST2 - 4.4, PZ + 0.22); return L_, (xr, ST2, PZ), 46, 12   # tracks the top tracer
    if t < T_NEWTON:
        u = (t - T_FIRST - 0.9) / (T_NEWTON - T_FIRST - 0.9); L_ = (lerp(1.35, 1.25, u), ST2 - 2.6, PZ + 0.10); T_ = lshift(L_, (lerp(1.45, 1.40, u), ST2, PZ), 0.25)
        if t < T_PULL: return L_, T_, 55, 8
        # 24 Dec 12:13 run: after 'earlier' the picture stood still -> slow pull-back orbit: the whole section with both computed paths
        b = seg(t, T_PULL, T_NEWTON); L2 = orb((0.9, ST2, PZ), lerp(2.6, 3.9, b), lerp(-90, -116, b), PZ + lerp(0.10, 0.85, b)); T2 = lshift(L2, (lerp(1.40, 0.95, b), ST2, PZ + lerp(0.0, 0.1, b)), lerp(0.25, 0.55, b))
        c = seg(t, T_PULL, T_PULL + 1.2); return vlerp(L_, L2, c), vlerp(T_, T2, c), lerp(55, 38, b), lerp(8, 10, b)   # starts exactly on the macro pose
    # ---- newton (69.57-87.62) and same (87.62-99.99): 24 Dec 18:13 run
    if t < T_AHEAD - 0.3:
        u = seg(t, T_NEWTON, T_AHEAD - 0.3); L_ = (lerp(1.2, 1.0, u), ST2 - lerp(9.8, 11.2, u), PZ + lerp(0.25, 0.55, u)); return L_, lshift(L_, (lerp(1.2, 1.1, u), ST2, PZ - 0.05), 2.0), 34, 16
    if t < T_BEHIND - 0.3:
        u = seg(t, T_AHEAD - 0.3, T_BEHIND - 0.3); L_ = orb((-1.6, ST2), lerp(6.4, 5.8, u), lerp(-150, -128, u), PZ + lerp(0.2, 0.6, u)); return L_, lshift(L_, (-1.4, ST2, PZ + 0.1), 1.0), 30, 12
    if t < T_PUSH1 - 0.45:
        u = seg(t, T_BEHIND - 0.3, T_PUSH1 - 0.45); L_ = orb((3.6, ST2), lerp(6.6, 6.0, u), lerp(-38, -62, u), PZ + lerp(1.1, 0.7, u)); return L_, lshift(L_, (3.3, ST2, PZ - 0.05), 1.0), 30, 12
    if t < T_FOR - 0.3:
        u = seg(t, T_PUSH1 - 0.45, T_FOR - 0.3); L_ = (lerp(0.9, 1.3, u), ST2 - lerp(4.4, 4.0, u), PZ + lerp(0.15, 0.30, u)); return L_, lshift(L_, (lerp(1.05, 1.25, u), ST2, PZ), 0.75), 34, 10
    if t < T_STACK:
        u = seg(t, T_FOR - 0.3, T_STACK); L_ = orb((1.0, ST2), lerp(14.0, 13.0, u), lerp(-132, -122, u), PZ + lerp(2.4, 2.0, u)); return L_, lshift(L_, (1.0, ST2, PZ + 0.75), 2.2), 30, 16
    if t < T_SAME:
        u = seg(t, T_STACK, T_SAME); L_ = orb((0.8, ST2), lerp(9.5, 5.8, smooth(u)), lerp(-118, -74, smooth(u)), PZ + lerp(2.0, 1.1, u)); return L_, lshift(L_, (lerp(1.4, 0.6, smooth(u)), ST2, PZ + lerp(1.0, 0.5, u)), lerp(1.6, 0.9, u)), 30, 12
    if t < T_AGAIN - 0.1:
        u = seg(t, T_SAME, T_AGAIN - 0.1); L_ = (lerp(1.25, 1.0, u), ST2 - lerp(6.0, 5.5, u), PZ + lerp(1.0, 0.9, u)); return L_, lshift(L_, (lerp(1.0, 0.85, u), ST2, PZ + 0.45), 0.9), 34, 11   # 24 Dec 21:2x: pulled back, momentum bar stays in frame
    if t < T_NOT2 - 0.1:
        u = seg(t, T_AGAIN - 0.1, T_NOT2 - 0.1); L_ = (lerp(0.30, 0.50, u), ST2 - lerp(4.1, 3.7, u), PZ + lerp(0.8, 0.9, u)); return L_, lshift(L_, (lerp(0.35, 0.45, u), ST2, PZ + 0.65), 0.6), 34, 10
    if t < T_ONEF - 0.1:
        u = seg(t, T_NOT2 - 0.1, T_ONEF - 0.1); L_ = orb((0.45, ST2), lerp(5.0, 4.7, u), lerp(-128, -116, u), PZ + lerp(1.5, 1.7, u)); return L_, lshift(L_, (0.45, ST2, PZ + 1.15), 0.7), 34, 12
    if t < T_LIMITS:
        u = seg(t, T_ONEF - 0.1, T_LIMITS); L_ = orb((0.55, ST2), lerp(5.0, 5.6, u), lerp(-116, -64, smooth(u)), PZ + lerp(1.4, 1.0, u)); return L_, lshift(L_, (0.55, ST2, PZ + 0.55), 0.8), 34, 12
    # ---- limits (99.99-115.12): 25 Dec 00:13 run
    if t < T_SKIN:
        u = seg(t, T_LIMITS, T_SKIN); L_ = orb((0.6, 0), lerp(11.0, 10.0, u), lerp(-134, -114, u), lerp(5.0, 4.6, u)); return L_, lshift(L_, (0.8, -1.6, 3.2), 0.2), 32, 14
    if t < T_TIPS - 0.05:
        u = seg(t, T_SKIN, T_TIPS - 0.05); L_ = (PX + lerp(0.55, 0.95, u), YS - lerp(2.9, 2.5, u), PZ + lerp(0.30, 0.20, u)); return L_, lshift(L_, (PX + lerp(0.75, 1.0, u), YS, PZ + 0.06), 0.45), 40, 11
    if t < T_REAL - 0.5:
        u = seg(t, T_TIPS - 0.05, T_REAL - 0.5); L_ = orb((3.2, -5.0), lerp(7.2, 6.4, u), lerp(-22, -40, u), PZ + lerp(2.6, 2.1, u)); return L_, lshift(L_, (lerp(3.4, 3.0, u), -4.6, PZ - 0.1), 1.8), 30, 12
    if t < T_STALL - 0.5:
        u = seg(t, T_REAL - 0.5, T_STALL - 0.5); L_ = (PX + lerp(0.7, 1.0, u), YS - lerp(4.6, 4.0, u), PZ + lerp(0.40, 0.28, u)); return L_, lshift(L_, (PX + lerp(0.9, 1.1, u), YS, PZ - 0.12), 0.75), 36, 12
    if t >= T_CLOSE:                                             # close + end card: one slow 360° orbit of the level aircraft
        u = (t - T_CLOSE) / (136.0 - T_CLOSE); L_ = orb((0.6, 0), lerp(12.0, 14.5, smooth(u)), -150 + 360 * u, lerp(4.4, 5.6, smooth(u))); return L_, (0.7, 0, 3.85), 32, 14
    u = (t - T_STALL + 0.5) / (T_CLOSE - T_STALL + 0.5); L_ = orb((PX + 1.0, YS), lerp(4.0, 5.0, u), lerp(-90, -126, smooth(min(1, u))), PZ + lerp(0.28, 1.20, u))
    return L_, lshift(L_, (PX + lerp(1.1, 1.0, u), YS, PZ - 0.12), lerp(0.75, 0.95, u)), 36, 12   # part 6 run: close section from T_CLOSE


# ---------------------------------------------------------------- per-frame update
def speed_col(v):
    """|v|/U -> linear RGB: 0.88 violet, 1.00 pale grey, 1.28 cyan."""
    r = (v / F.U - 1.0)
    if r >= 0: u = min(1, r / 0.28); return (lerp(0.55, CYAN[0], u), lerp(0.58, CYAN[1], u), lerp(0.62, CYAN[2], u), 1)
    u = min(1, -r / 0.12); return (lerp(0.55, 0.42, u), lerp(0.58, 0.16, u), lerp(0.62, 0.85, u), 1)


def speed_col2(v):
    """Section-view colour scale (stronger than the hook's): |v|/U 0.90 violet, 1.00 pale grey, 1.18+ cyan."""
    r = (v / F.U - 1.0)
    if r >= 0: u = min(1, r / 0.18); return (lerp(0.62, CYAN[0], u), lerp(0.64, CYAN[1], u), lerp(0.68, CYAN[2], u), 1)
    u = min(1, -r / 0.10); return (lerp(0.62, 0.42, u), lerp(0.64, 0.16, u), lerp(0.68, 0.85, u), 1)


def panel_path(t):
    """Lifted panel: offset (world) from its place in the wing, as a function of film time."""
    a = seg(t, T_EACH - 0.2, T_EACH + 0.9); b = seg(t, T_EACH + 0.7, T_69 + 0.2); c = seg(t, T_69 + 0.1, T_69 + 1.2)
    y_mid = -SPAN / 2 + (PICK + 0.5) * PW
    dst = Vector((SCALE_C.x - 0.8 - PX, SCALE_C.y - y_mid, 0.155 + 0.11 - PZ))      # panel bottom on the platform (profile bottom ~ -0.11 m)
    lift = seg(t, T_674 + 0.6, T_674 + 2.0) * 0.55                                    # held by the 674 Pa pressure arrows
    return Vector((0, 0, 0.9 * a)).lerp(Vector((dst.x, dst.y, dst.z + 0.9)), b) + Vector((0, 0, -0.9 * c)) + Vector((0, 0, lift if c > 0.99 else 0))


def race_paths():
    """Two tracers released 1.6 m ahead of the leading edge, 1 cm above / below the dividing streamline (flow.py), RK2 dt = 10 us."""
    out = []
    for y0 in (-0.0684128 + 0.01, -0.0684128 - 0.01):
        q = complex(-1.6, y0); dt = 1e-5; P = [q]
        while q.real < 2.6 and len(P) < 12000:
            k1 = complex(F.vel(q)); k2 = complex(F.vel(q + dt * k1 / 2)); q += dt * k2; P.append(q)
        out.append(np.array(P))
    return out                                   # sample i at model time i * 10 us


RACE = race_paths()
T_ARR = [float(np.interp(CHORD, P.real, np.arange(len(P)) * 1e-5)) for P in RACE]   # 52.3 ms / 55.3 ms (check with flow.py)


def race_pos(k, tau):
    P = RACE[k]; i = min(int(max(tau, 0) / 1e-5), len(P) - 2); u = max(tau, 0) / 1e-5 - i; return P[i] * (1 - u) + P[i + 1] * u


def section(t):
    """0..1: panels 0-2 slide away (section cut open) from 'cut'; stays open through the pressure section."""
    if t < T_CUT: return 0.0
    if t < T_NEWTON: return seg(t, T_CUT, T_CUT + 1.6)
    if t < T_LIMITS: return 1.0                                   # newton + same: wing stays cut (section views)
    return 1.0 - seg(t, T_LIMITS + 0.1, T_LIMITS + 1.5)           # limits: panels slide back in (reassembly)


def make_update(sc, cam, S):
    M = S["M"]
    def update(t):
        hook = t < T_SETUP or t >= T_CLOSE                       # close (part 6): the hook's computed tracers return
        # propeller (shown as the blurred disc a camera sees at ~2400 rpm) — blades hidden while flying
        S["prop"].hide_render = True
        for c_ in S["prop"].children: c_.hide_render = True
        # tracers + guide lines only in the hook (later sections add their own flow shots)
        tau = t * SLOW; st = tracer_state(tau) if hook else None
        for o in S["lines"]: o.hide_render = not hook
        if hook:
            for o, ys, k, j in S["tr"]:
                q, a = st[k][0][j], st[k][1]
                if q.real > X_END or a < 2e-4: o.hide_render = True; continue
                o.hide_render = False; x, z = w2(q); o.location = (float(x), ys, float(z)); o.color = speed_col(abs(complex(F.vel(q))))
                fade = min(1.0, a / 0.004, (X_END - q.real) / 0.6); o.scale = (max(0.05, fade),) * 3
        else:
            for o, *_ in S["tr"]: o.hide_render = True
        # weight / lift arrows
        gw, gl = seg(t, T_TONNE, T_TONNE + 0.6), seg(t, T_HOLDS, T_HOLDS + 0.6); on = t < T_SETUP - 0.2
        if t >= T_CLOSE: gw, gl, on = 0.75 * seg(t, T_DOWN - 0.2, T_DOWN + 0.4), 0.75 * seg(t, T_HOLDS2 - 0.2, T_HOLDS2 + 0.4), t < T_CARD   # same length, 75 %
        set_vis([S["aW"]], on and gw > 0.01); set_vis([S["aL"]], on and gl > 0.01)
        S["aW"].location = (PX + 0.45, 0, PZ - 1.42); S["aW"].rotation_euler = (math.pi, 0, 0); S["aW"].scale = (1, 1, max(gw, 1e-3))
        S["aL"].location = (PX + 0.40, 0, PZ + 0.16); S["aL"].rotation_euler = (0, 0, 0); S["aL"].scale = (1, 1, max(gl, 1e-3))
        # panels: count-up highlight (TOP VIEW), then panel PICK lifts out to the scale
        for i, (e, o, ym) in enumerate(S["panels"]):
            h = 0.0
            if T_SETUP <= t < T_FLOW:
                t0 = T_16 - 0.25 + i * 0.075; h = seg(t, t0, t0 + 0.25) * (1 - seg(t, T_EACH - 0.4, T_EACH + 0.2))
            col = (0.42, 0.43, 0.45); hc = (0.0, 0.55, 0.70)
            if i == PICK and T_EACH - 0.4 <= t < T_FLOW: h = 1.0
            o.color = (lerp(col[0], hc[0], h), lerp(col[1], hc[1], h), lerp(col[2], hc[2], h), 1)
            e.location = panel_path(t) if (i == PICK and T_EACH - 0.2 <= t < T_FLOW) else Vector((0, 0, 0))
            if i == PICK and T_FLOW <= t < T_FLOW + 1.6:                         # reassembly: back into the wing along an arc
                r = seg(t, T_FLOW, T_FLOW + 1.5); p0 = panel_path(T_FLOW - 1e-3); e.location = p0.lerp(Vector((0, 0, 0)), r) + Vector((0, 0, 1.2 * math.sin(math.pi * r)))
                o.color = (lerp(0.0, 0.42, r), lerp(0.55, 0.43, r), lerp(0.70, 0.45, r), 1)
            cut = section(t)
            if i < 3 and cut > 0:                                               # panels 0-2 slide out along the span: section cut
                e.location = Vector((0, -6.0 * cut, 0.25 * math.sin(math.pi * min(1, cut))))
                o.hide_render = cut >= 0.999
            elif i < 3: o.hide_render = False
        # pressure arrows under the panel on the scale
        pv = seg(t, T_674 + 0.5, T_674 + 1.7) * (1 - seg(t, T_NORMAL + 0.2, T_NORMAL + 0.9))
        for o, dx, dy in S["pa"]:
            set_vis([o], pv > 0.01); o.location = (SCALE_C.x + dx, SCALE_C.y + dy, 0.16); o.scale = (1, 1, max(pv, 1e-3))
        # columns
        cg = seg(t, T_NORMAL - 0.2, T_NORMAL + 1.6); cl = seg(t, T_674 + 0.3, T_674 + 1.0)
        vis = T_NORMAL - 0.4 <= t < T_FLOW
        for k, (tube, base_, fill, h) in enumerate(S["cols"]):
            set_vis([tube, base_], vis); g = cg if k == 0 else 1.0; hh = max(1e-3, h * g); set_vis([fill], vis and hh > 2e-3)
            fill.scale = (1, 1, hh); fill.location.z = 0.06 + hh / 2
        set_vis(S["ticks"], vis and cg > 0.5)
        cut = section(t); cv = cut > 0.98
        set_vis(S["body"], not (T_SIXTY - 0.3 <= t < T_LIMITS or T_SKIN <= t < T_TIPS - 0.05 or T_REAL - 0.5 <= t < T_CLOSE))   # limits side views: body hidden (labelled)
        set_vis(S["scale"], t < T_NEWTON)                     # setup props (scale) not part of the newton / same shots           # section views: aircraft body hidden, only the cut wing (labelled SECTION VIEW)
        if not (T_SIXTY - 0.3 <= t < T_LIMITS): S["prop"].hide_render = True; [setattr(c_, "hide_render", True) for c_ in S["prop"].children]
        set_vis([S["cutface"], S["spar"]] + S["ribs"], cut > 0.02)
        fl2 = T_SIXTY - 0.6 <= t < T_MYTH
        for o in S["lines2"]: o.hide_render = not (T_SIXTY - 0.6 <= t < T_NEWTON)
        if fl2 and not (t >= RACE_T0 - 0.4):
            st2 = tracer_state((t - T_SIXTY + 0.6) * SLOW + 0.0)
            for o, k, j in S["tr2"]:
                q, a = st2[k][0][j], st2[k][1]
                if q.real > X_END or a < 2e-4: o.hide_render = True; continue
                o.hide_render = False; x, z = w2(q); o.location = (float(x), ST2, float(z)); o.color = speed_col2(abs(complex(F.vel(q))))
                fade = min(1.0, a / 0.004, (X_END - q.real) / 0.6); o.scale = (max(0.05, fade),) * 3
        elif T_NEWTON <= t < T_FOR - 0.3:                                   # newton: same computed tracers, correct orientation
            st3 = tracer_state((t - T_NEWTON) * SLOW + 0.37 * NREL * REL_DT)
            for o, k, j in S["tr2"]:
                q, a = st3[k][0][j], st3[k][1]
                if q.real > X_END or a < 2e-4: o.hide_render = True; continue
                o.hide_render = False; x, z = w2c(q); o.location = (float(x), ST2, float(z)); o.color = speed_col2(abs(complex(F.vel(q))))
                fade = min(1.0, a / 0.004, (X_END - q.real) / 0.6); o.scale = (max(0.05, fade),) * 3
        else:
            for o, *_ in S["tr2"]: o.hide_render = True
        for o in S["lines3"]: o.hide_render = not (T_NEWTON <= t < T_LIMITS)
        # vertical-air-speed field: ahead group on 'ahead', behind group on 'behind'; fades for the bar shots
        for o, x, z, w in S["warr"]:
            g_ = seg(t, T_AHEAD - 0.1, T_AHEAD + 0.7) if x < 0.8 else seg(t, T_BEHIND - 0.1, T_BEHIND + 0.7)
            g_ *= 1 - seg(t, T_STACK + 1.5, T_SAME)
            Lw = abs(w) * W_SCALE * g_; vis_ = T_NEWTON <= t < T_SAME and Lw > 0.004; set_vis([o], vis_)
            if not vis_: continue
            if w > 0: o.location = (PX + x, ST2 - 0.01, PZ + z - Lw / 2); o.rotation_euler = (0, 0, 0)
            else: o.location = (PX + x, ST2 - 0.01, PZ + z + Lw / 2); o.rotation_euler = (math.pi, 0, 0)
            o.scale = (1, 1, max(Lw, 1e-3))
        # momentum planes (rise on 'for'), flux bars on top, then the bars fly to the wing and stack: 539.5 + 539.5 = 1079 N/m
        gp = seg(t, T_FOR - 0.2, T_FOR + 0.8) * (1 - seg(t, T_SAME + 0.2, T_SAME + 1.0))
        for e, objs in S["planes"]:
            set_vis(objs, T_FOR - 0.2 <= t < T_SAME + 1.0 and gp > 0.01); e.scale = (1, 1, max(gp, 1e-3))
        hb = FLUX * B_SCALE; gb = seg(t, T_FOR + 0.7, T_FOR + 1.7)
        stack = [(PX + 0.40, ST2 - 0.12, PZ + 0.14), (PX + 0.40, ST2 - 0.12, PZ + 0.14 + hb + 0.004)]
        for k, (o, X) in enumerate(zip(S["mbar"], PLANES)):
            p0 = Vector((PX + X, ST2, PZ + 1.72)); p1 = Vector(stack[k]); r = seg(t, T_STACK + 0.15 * k, T_STACK + 1.5 + 0.15 * k)
            p = p0.lerp(p1, smooth(r)) + Vector((0, 0, 0.35 * math.sin(math.pi * r)))
            if t >= T_SAME:                                              # same section: momentum stack moves left of the pressure bar ...
                p = p1 + Vector((lerp(0, -0.25, seg(t, T_SAME + 0.4, T_SAME + 1.4)), 0, 0))
                up = seg(t, T_NOT2 + 0.05, T_NOT2 + 0.75) - seg(t, T_ONEF - 0.55, T_ONEF + 0.05)            # ... tries to stack on it ('not two forces') ...
                p = p + Vector((0.5 * up, 0, hb * 2 * up + 0.004 * up))
                p = p + Vector((0.25 * seg(t, T_ONEF + 0.3, T_ONEF + 1.2), 0, 0))                          # ... and both meet in one bar ('one force')
            o.location = (p.x, p.y, p.z + hb * gb / 2) if t < T_STACK else (p.x, p.y, p.z + hb / 2); o.scale = (1, 1, max(hb * (gb if t < T_STACK else 1), 1e-3))
            set_vis([o], T_FOR + 0.7 <= t < T_LIMITS)
        gpb = seg(t, T_AGAIN - 0.2, T_AGAIN + 0.8); hp = 1079.1 * B_SCALE * gpb; xpb = PX + 0.65 - 0.25 * seg(t, T_ONEF + 0.3, T_ONEF + 1.2)
        S["pbar"].location = (xpb, ST2 - 0.12, PZ + 0.14 + hp / 2); S["pbar"].scale = (1, 1, max(hp, 1e-3))
        set_vis([S["pbar"]], T_AGAIN - 0.2 <= t < T_LIMITS and gpb > 0.01 and t < T_ONEF + 1.25)
        # action / reaction: the wing pushes air down (violet, behind the trailing edge), the air pushes the wing up (emerald)
        g1 = seg(t, T_PUSH1, T_PUSH1 + 0.5) * (1 - seg(t, T_FOR - 0.4, T_FOR - 0.1)); g2 = seg(t, T_PUSH2, T_PUSH2 + 0.5) * (1 - seg(t, T_FOR - 0.4, T_FOR - 0.1))
        S["aDn"].location = (PX + 2.05, ST2 - 0.02, PZ - 0.06); S["aDn"].rotation_euler = (math.pi, 0, 0); S["aDn"].scale = (1, 1, max(g1, 1e-3)); set_vis([S["aDn"]], g1 > 0.01)
        S["aUp"].location = (PX + 0.40, ST2 - 0.02, PZ + 0.13); S["aUp"].scale = (1, 1, max(g2, 1e-3)); set_vis([S["aUp"]], g2 > 0.01)
        g = seg(t, T_LOWER, T_LOWER + 1.2) * (1 - seg(t, T_MYTH - 0.6, T_MYTH)) if t >= T_PRESS else 0.0
        same = T_SAME <= t < T_LIMITS
        if same: g = seg(t, T_SAME + 0.3, T_PADD + 0.6) * (1 - seg(t, T_NOT2 - 0.6, T_NOT2))
        for o, z0, nrm, pp in S["parr"]:
            Lh = abs(pp) * P_SCALE * g; vis_ = g > 0.01 and Lh > 0.004; set_vis([o], vis_)
            if not vis_: continue
            q0 = z0 * (np.conj(ROT) if same else ROT); nr = nrm * (np.conj(ROT) if same else ROT); base = q0 if pp < 0 else q0 + nr * Lh; dirc = nr if pp < 0 else -nr
            o.location = (PX + base.real, ST2 + 0.005, PZ + base.imag); o.rotation_euler = (0, math.atan2(dirc.real, dirc.imag), 0); o.scale = (1, 1, max(Lh, 1e-3))
        ga = seg(t, T_TOP700 - 0.3, T_TOP700 + 0.6) * (1 - seg(t, T_MYTH - 0.6, T_MYTH)); gb = seg(t, T_BOT30 - 0.3, T_BOT30 + 0.6) * (1 - seg(t, T_MYTH - 0.6, T_MYTH))
        top_, bot_ = S["avg"]; set_vis([top_], ga > 0.01); set_vis([bot_], gb > 0.01)
        top_.location = (PX + 0.8, ST2 - 0.25, PZ + 0.12); top_.scale = (1, 1, max(704 * P_SCALE * 2 * ga, 1e-3))
        bot_.location = (PX + 0.8, ST2 - 0.25, PZ - 0.08); bot_.rotation_euler = (math.pi, 0, 0); bot_.scale = (1, 1, max(29.6 * P_SCALE * 2 * gb, 1e-3))
        rc = RACE_T0 - 0.4 <= t < T_NEWTON; tau = (t - RACE_T0) * RACE_SLOW
        set_vis(S["racer"] + S["trail"] + S["telines"], rc)
        if rc:
            for k in range(2):
                q = race_pos(k, tau); x, z = w2(q); S["racer"][k].location = (float(x), ST2 - 0.02, float(z)); S["racer"][k].hide_render = bool(q.real > 2.55)   # path ends at 2.6 m: no frozen tracer
                hist = np.array([race_pos(k, tau * a) for a in np.linspace(0, 1, 300)]); hx, hz = w2(hist)
                set_curve(S["trail"][k], np.stack([hx, np.full(300, ST2 - 0.02), hz], 1))
            for o, xx in zip(S["telines"], (-1.6, CHORD)):
                w_ = complex(xx, -0.07) * ROT; o.location = (PX + w_.real, ST2 - 0.03, PZ + w_.imag)
        pr = T_ABOVE - 0.2 <= t < T_PRESS
        for o, (pz, tt) in zip(S["probe"], ((0.19852 + 0.12j, T_77 - 0.6), (0.14547 - 0.10j, T_BELOW))):
            set_vis([o], pr and t >= tt); w_ = complex(pz) * ROT; o.location = (PX + w_.real, ST2 - 0.01, PZ + w_.imag)
        # ---- limits section (25 Dec 00:13 run)
        S["root"].rotation_euler = (0, math.radians(lim_alpha(t)), 0)
        lv = (T_SKIN <= t < T_TIPS - 0.05) or (T_REAL - 0.5 <= t < T_CLOSE)
        for o in S["lines4"]: o.hide_render = not lv
        if lv:
            P = lim_state(t)
            for j, o in enumerate(S["lines4"]): set_curve(o, np.stack([PX + P[:, j].real, np.full(P.shape[0], YS), PZ + P[:, j].imag], 1))
            dts = LIM_EVERY * LIM_DT; nS = P.shape[0]
            for o, j, k in S["tr4"]:
                ph = ((t - T_SKIN) * SLOW / dts + k * nS / 4.0) % (nS - 1); i = int(ph); u = ph - i; q = P[i, j] * (1 - u) + P[i + 1, j] * u
                if q.real > X_END - 0.05: o.hide_render = True; continue
                o.hide_render = False; o.location = (PX + q.real, YS - 0.01, PZ + q.imag)
                i2 = min(i + 1, nS - 1); i1 = max(i2 - 1, 0); o.color = speed_col2(abs(P[i2, j] - P[i1, j]) / dts)
        else:
            for o, *_ in S["tr4"]: o.hide_render = True
        ge = seg(t, T_IDEAL - 0.1, T_IDEAL + 0.6) * (1 - seg(t, T_TIPS - 0.3, T_TIPS - 0.05)); rl = seg(t, T_NOFR + 0.1, T_NOFR + 0.6)
        pts, tgv, vv = edge_profile(ALPHA, EP_D)
        for o, p_, v_, d_ in zip(S["ep"], pts, vv, EP_D):
            eta = min(1.0, d_ / EP_DELTA); fac = lerp(1.0, 2 * eta - eta * eta, rl); Lh = v_ * EP_SCALE * fac * ge   # schematic smooth layer profile: speed 0 at the skin
            set_vis([o], ge > 0.01 and Lh > 0.004)
            o.location = (PX + p_.real, YS - 0.012, PZ + p_.imag); o.rotation_euler = (0, math.atan2(tgv.real, tgv.imag), 0); o.scale = (1, 1, max(Lh, 1e-3))
        gv = seg(t, T_TIPS - 0.1, T_TIPS + 1.1); vvis = T_TIPS - 0.05 <= t < T_REAL - 0.5
        set_vis(S["vort"], vvis)
        if vvis:
            te = complex(CHORD, -0.01) * np.conj(ROT); sv = np.linspace(0, 6.4 * gv + 1e-3, 260); rr = 0.03 + 0.19 * np.clip(sv / 2.5, 0, 1)
            for o, sg in zip(S["vort"], (-1, 1)):
                ph = -2 * math.pi * 0.7 * t - 2 * math.pi * sv / 0.75 + math.pi   # phase falls: out below, up round the tip, inward on top (both tips)
                set_curve(o, np.stack([PX + te.real + sv, sg * (SPAN / 2 + 0.05) - sg * rr * np.cos(ph), PZ + te.imag + rr * np.sin(ph)], 1))
        gy = seg(t, T_BREAKS + 0.2, T_BREAKS + 1.3) * (1 - seg(t, T_CLOSE, T_CLOSE + 0.6)); yv = gy > 0.01 and t < T_CLOSE
        set_vis(S["eddy"], yv)
        if yv:
            a = lim_alpha(t)
            for k, o in enumerate(S["eddy"]):
                x = 0.35 + 0.32 * k; zsurf = upper_surface(a, x); z = zsurf + 0.10 + 0.035 * k
                R_ = (0.085 + 0.02 * k) * gy; a_ = np.linspace(0, 4 * math.pi, 90) - 2 * math.pi * (0.9 + 0.15 * k) * t; r_ = np.linspace(0.12, 1.0, 90) * R_   # clockwise seen from the camera side
                o.location = (PX + x, YS - 0.005, PZ + z + 0.03 * k); set_curve(o, np.stack([r_ * np.cos(a_), np.zeros(90), -r_ * np.sin(a_)], 1))
        gl = seg(t, T_REAL - 0.3, T_REAL + 0.4) * (1 - seg(t, T_CLOSE, T_CLOSE + 0.6))
        Ll = 0.45 + 0.25 * seg(t, T_TILTS - 0.3, T_TILTS + 1.4) - 0.38 * seg(t, T_LDROP - 0.1, T_LDROP + 0.9)
        a = lim_alpha(t); qc = complex(0.25 * CHORD, 0.0) * np.exp(-1j * math.radians(a))
        S["aL2"].location = (PX + qc.real, YS - 0.03, PZ + qc.imag + 0.12); S["aL2"].scale = (1, 1, max(Ll * gl, 1e-3)); set_vis([S["aL2"]], gl > 0.01 and t < T_CLOSE)
        loc, tgt, lens, fs = camera_at(t); cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens; cam.data.dof.aperture_fstop = fs; cam.data.dof.focus_distance = (Vector(loc) - Vector(tgt)).length
    return update


def scale_reading(t):
    """Scale display (kg): platform scale as a damped spring, f = 3 Hz, zeta = 0.35 (model of the instrument); 0 when the air holds the panel."""
    t_on = T_69 + 1.2
    if t < t_on: return 0.0
    tt = t - t_on; wn = 2 * math.pi * 3.0; z = 0.35; wd = wn * math.sqrt(1 - z * z)
    r = 1 - math.exp(-z * wn * tt) * (math.cos(wd * tt) + z / math.sqrt(1 - z * z) * math.sin(wd * tt))
    off = seg(t, T_674 + 0.6, T_674 + 2.0)
    return MASS / AREA * r * (1 - off)


def wpt(x, y, z): return Vector((x, y, z))


ANCHORS = {   # name -> function(S, t): world points for overlay labels
    "le": lambda S, t: wpt(PX + 0.1, -2.9, PZ + 0.25),
    "aW": lambda S, t: wpt(PX + 0.45, 0, PZ - 3.1), "aL": lambda S, t: wpt(PX + 0.40, 0, PZ + 2.7),
    "plane": lambda S, t: wpt(PX + 0.6, 0, PZ + 1.0),
    "wingtop": lambda S, t: wpt(PX + 0.8, -4.0, PZ + 0.4), "wingbot": lambda S, t: wpt(PX + 0.8, -4.0, PZ - 0.35),
    "panel": lambda S, t: S["panels"][PICK][0].matrix_world.translation + Vector((0.8, -SPAN / 2 + (PICK + 0.5) * PW, 0.25)),
    "screen": lambda S, t: S["screen"].matrix_world.translation + Vector((0, 0, 0.30)),
    "pa": lambda S, t: wpt(SCALE_C.x + 0.2, SCALE_C.y - 0.9, 0.35),
    "colhi": lambda S, t: wpt(COL_C.x - 0.2, COL_C.y - 0.4, min(2.6, COL_H * seg(t, T_NORMAL - 0.2, T_NORMAL + 1.6)) + 0.3), "collo": lambda S, t: wpt(COL_C.x + 1.3, COL_C.y, 0.55),
    "colmid": lambda S, t: wpt(COL_C.x + 0.65, COL_C.y, 1.6),
    "pup": lambda S, t: wpt(PX + 0.199, ST2, PZ + 0.20), "plo": lambda S, t: wpt(PX + 0.145, ST2, PZ - 0.17),
    "up_air": lambda S, t: wpt(PX + 0.8, ST2, PZ + 0.45), "free": lambda S, t: wpt(PX - 1.6, ST2, PZ + 0.35),
    "avgT": lambda S, t: wpt(PX + 0.8, ST2 - 0.25, PZ + 0.12 + 704 * P_SCALE * 2 + 0.1), "avgB": lambda S, t: wpt(PX + 0.8, ST2 - 0.25, PZ - 0.25),
    "r0": lambda S, t: S["racer"][0].matrix_world.translation + Vector((0, 0, 0.12)), "r1": lambda S, t: S["racer"][1].matrix_world.translation + Vector((0, 0, -0.12)),
    "te": lambda S, t: wpt(PX + CHORD + 0.05, ST2, PZ - 0.02),
    "stag": lambda S, t: wpt(PX - 0.05, ST2, PZ - 0.02),
    "ahead": lambda S, t: wpt(PX - 2.0, ST2, PZ + 1.0), "behind": lambda S, t: wpt(PX + 3.5, ST2, PZ - 0.9),
    "aDn": lambda S, t: wpt(PX + 2.05, ST2, PZ - 0.75), "aUp": lambda S, t: wpt(PX + 0.40, ST2, PZ + 0.85),
    "plF": lambda S, t: wpt(PX + PLANES[0], ST2, PZ + 2.45), "plR": lambda S, t: wpt(PX + PLANES[1], ST2, PZ + 2.45),
    "mb": lambda S, t: S["mbar"][1].matrix_world.translation + Vector((0, 0, 0.75)), "pb": lambda S, t: S["pbar"].matrix_world.translation + Vector((0, 0, 0.62)),
    "ep": lambda S, t: wpt(PX + 1.25, YS, PZ + 0.30), "epw": lambda S, t: wpt(PX + 0.80, YS, PZ + 0.02),
    "vt": lambda S, t: wpt(PX + 4.6, -5.0, PZ + 0.45), "eddy": lambda S, t: wpt(PX + 1.0, YS, PZ + 0.55),
    "aL2": lambda S, t: S["aL2"].matrix_world.translation + Vector((0, 0, 0.62)), "tipLE": lambda S, t: wpt(PX - 0.6, YS, PZ + 0.3),
    "mb0": lambda S, t: S["mbar"][0].matrix_world.translation + Vector((-0.35, 0, 0)),
}


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "anchors":
        from bpy_extras.object_utils import world_to_camera_view
        sc, cam, S = build(1); update = make_update(sc, cam, S); out = {}
        f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF - 1
        old = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
        for o, *_ in S["tr"]: bpy.data.objects.remove(o)
        S["tr"] = []
        for f in range(f0, f1 + 1):
            t = f / FPS; update(t); bpy.context.view_layer.update(); row = {}
            for k, fn in ANCHORS.items():
                p = world_to_camera_view(sc, cam, fn(S, t)); row[k] = (round(p.x, 4), round(1 - p.y, 4), round(p.z, 2))
            old[str(f)] = row
        json.dump(old, open(sys.argv[2], "w")); print("anchors", f0, f1); sys.exit()
    ia = 3 if mode == "still" else 4
    spp = int(sys.argv[ia + 1]) if len(sys.argv) > ia + 1 else 6
    sc, cam, S = build(spp); update = make_update(sc, cam, S)
    outd = sys.argv[ia]; os.makedirs(outd, exist_ok=True)
    if mode == "still":
        if len(sys.argv) > ia + 2: sc.render.resolution_percentage = int(sys.argv[ia + 2])
        for tt in sys.argv[2].split(","):
            t0 = time.time(); f = round(float(tt) * FPS); update(f / FPS); sc.render.filepath = f"{outd}/f_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
            print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for f in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            p = f"{outd}/f_{f:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
            print("frame", f, round(time.time() - t0, 2), flush=True)
