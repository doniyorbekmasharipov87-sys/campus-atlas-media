"""CAN ONE PERSON SHAKE A 40-TONNE BRIDGE? — CAE-L-20261227-RESONANCE — one master Blender Cycles scene (144 s, 8640 frames @ 60 fps).
Usage:  python3 resonance.py render <f0> <f1> <outdir> [spp]     (global frames, skips existing -> resumable)
        python3 resonance.py still <t1,t2,...> <outdir> [spp] [scale%]
        python3 resonance.py anchors <out.json>
Units: 1 BU = 1 m.  Simply supported steel footbridge L = 30 m, 40 t, first mode sin(pi x/L), modal mass m = 20 t, f0 = 2 Hz,
k = m (2 pi f0)^2 = 3.158 MN/m, F0 = 280 N (first walking harmonic of one person), zeta = 0.5 % (5 % with dampers).
All vertical motion is a numerical solution of m x'' + c x' + k x = F(t) (exact propagator, dt = 1/960 s); the picture enlarges it x100
(x5000 only for the slow push), the numbers are never exaggerated.  Flutter and sideways-sway shots are labelled schematics.
Helpers (arrow, disc, cyl, box, materials) come from the 24.12 SHAFT scene."""
import sys, os, math, json, time
import numpy as np
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
sys.path.insert(0, "/home/claude/campus-atlas-media/videos/long/2026-12-24/scenes")
import realkit as rk
import shaft as H
from shaft import smooth, lerp, vlerp, seg, link, mesh_obj, disc, cyl, arrow, set_vis, emissive, CYAN, VIOLET, EMERALD

FPS, NF = 60, 8640
RES = (1920, 1080)
W = json.load(open(os.path.join(HERE, "..", "voice", "w.json")))


def WT(sec, tok, n=1):
    k = 0
    for w in W["words"]:
        if w["sec"] == sec and w["text"].lower().strip(".,;:?!") == tok.lower():
            k += 1
            if k == n: return w["start"]
    raise KeyError((sec, tok))


# ---------------------------------------------------------------- physics (SI)
M_, F0_, ZETA, ZETA_D, FN = 20000.0, 280.0, 0.005, 0.05, 2.0
W0 = 2 * math.pi * FN; K_ = M_ * W0 ** 2
XST = F0_ / K_                        # 0.0887 mm
AINF = XST / (2 * ZETA)               # 8.87 mm
DT = 1 / 960


def simulate(f, dur, zeta=ZETA, x0=0.0, v0=0.0, phase0=0.0):
    """x(t) [m, up +], v(t); force F(t) = -F0 sin(2 pi f t + phase0) (first push is downward). RK4, dt = 1/960 s."""
    n = int(dur / DT) + 2; X = np.zeros(n); V = np.zeros(n); x, v = x0, v0; w = 2 * math.pi * f
    acc = lambda x, v, t: (-F0_ * math.sin(w * t + phase0)) / M_ - 2 * zeta * W0 * v - W0 * W0 * x
    for i in range(n):
        X[i], V[i] = x, v; t = i * DT
        k1x, k1v = v, acc(x, v, t); k2x, k2v = v + DT / 2 * k1v, acc(x + DT / 2 * k1x, v + DT / 2 * k1v, t + DT / 2)
        k3x, k3v = v + DT / 2 * k2v, acc(x + DT / 2 * k2x, v + DT / 2 * k2v, t + DT / 2); k4x, k4v = v + DT * k3v, acc(x + DT * k3x, v + DT * k3v, t + DT)
        x += DT / 6 * (k1x + 2 * k2x + 2 * k3x + k4x); v += DT / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
    return X, V


def at(arr, tau):
    p = max(0.0, tau) / DT; i = min(int(p), len(arr) - 2); u = min(1.0, p - i); return float(arr[i] * (1 - u) + arr[i + 1] * u)


def steady(tau): return AINF * math.cos(W0 * tau)            # resonance steady state for F = -F0 sin(w0 t): v is in phase with F


# ---------------------------------------------------------------- key times
T_SETUP = 11.7
T_MASS, T_STIFF, T_PUSH = WT("setup", "twenty"), WT("setup", "three"), WT("setup", "push")
T_TAP = WT("freq", "ring")
T_TEST = 39.3
T_F1, T_F3, T_F2 = WT("test", "one"), WT("test", "three", 3), WT("test", "two")
T_WHY = 55.2; SLOW = 8.0
T_BUILD = 66.8
T_63, T_END_A = WT("build", "sixty-three"), WT("build", "eight")
T_DAMP = 88.2; T_ASM0, T_ASM1 = WT("damper", "damper") + 0.3, WT("damper", "forces")
T_ON = WT("damper", "ten") - 0.1; T_LAT = WT("damper", "london's") - 0.3; T_37 = WT("damper", "thirty-seven"); T_STOP = WT("damper", "stop")
T_MYTH = 105.2; T_CLOSE = 120.2; T_CARD = 131.0

SIM = {1.0: simulate(1.0, 14), 3.0: simulate(3.0, 14), 2.0: simulate(2.0, 14)}
RING = simulate(0.0, 14, x0=0.0, v0=-0.005 * W0)              # free ring-down after one tap (start amplitude 5 mm, illustrative)
DAMPED = simulate(2.0, 14, zeta=ZETA_D, x0=AINF, v0=0.0)      # damper switched on at a crest of the resonance


def build_clock(t):
    """Model seconds since the first step in the growth shot: 63 % (15.9 s) is reached exactly when the voice says 'sixty-three'."""
    if t <= T_BUILD + 0.8: return 0.0
    if t <= T_63: return 15.915 * ((t - T_BUILD - 0.8) / (T_63 - T_BUILD - 0.8))
    return min(70.0, 15.915 + max(0.0, t - T_63 - 1.0) * 14.0)               # hold on the 63 % point while it is named


def exag(t): return 5000.0 if T_SETUP <= t < T_TAP - 0.4 else 100.0


def env_build(t): return AINF * (1 - math.exp(-ZETA * W0 * build_clock(t)))


def x_main(t):
    """True displacement (m, up +) of the main bridge at midspan at film time t."""
    if t < T_SETUP: return steady(t)
    if t < T_TAP: return -XST * seg(t, T_PUSH, T_PUSH + 2.4) * (1 - seg(t, 26.0, 27.2))
    if t < T_TEST: return at(RING[0], t - T_TAP)
    if t < T_WHY: return at(SIM[2.0][0], t - T_F2) if t > T_F2 else 0.0
    if t < T_BUILD: return at(SIM[2.0][0], T_WHY - T_F2 + (t - T_WHY) / SLOW)
    if t < T_DAMP: return env_build(t) * math.cos(W0 * (t - T_BUILD))
    if t < T_ON: return AINF * math.cos(W0 * (t - T_ON))
    if t < T_LAT: return at(DAMPED[0], t - T_ON)
    if t < T_CLOSE: return 0.0
    if t < T_CARD: return AINF * math.cos(W0 * (t - T_CARD))
    return at(DAMPED[0], t - T_CARD)


def why_tau(t): return T_WHY - T_F2 + (t - T_WHY) / SLOW
def force_why(t): return -math.sin(W0 * why_tau(t))           # F / F0 (up +)
def vel_why(t): return at(SIM[2.0][1], why_tau(t))            # m/s


def work_why(t):
    """Energy delivered by the walking harmonic since the slow-motion shot began (J)."""
    a, b = int(why_tau(T_WHY) / DT), int(why_tau(t) / DT)
    if b <= a: return 0.0
    i = np.arange(a, b); return float(np.sum(-F0_ * np.sin(W0 * i * DT) * SIM[2.0][1][a:b]) * DT)


def step_phase(t, key="m"):
    """Steps done (1 step = 1 push; a foot lands at every integer). None = nobody walks."""
    if key == "1": return (t - T_F1) * 1.0 if t > T_F1 else 0.0
    if key == "3": return (t - T_F3) * 3.0 if t > T_F3 else 0.0
    if t < T_SETUP: return 2.0 * t + 2.0
    if t < T_TEST: return None
    if t < T_WHY: return 2.0 * (t - T_F2) if t > T_F2 else 0.0
    if t < T_BUILD: return 2.0 * why_tau(t)
    if t < T_DAMP: return 2.0 * (t - T_BUILD) + 2.0
    if t < T_LAT: return 2.0 * (t - T_ON) + 2.0
    if t < T_CLOSE: return None
    return 2.0 * (t - T_CARD) + 40.0


# phase check: x = A cos(w tau) belongs to F = -F0 sin(w tau); each push starts where sin = 0 rises -> a foot lands at every integer 2 tau


def lateral(t):
    """Schematic sideways sway (BU at midspan)."""
    if not T_LAT <= t < T_MYTH: return 0.0
    a = seg(t, T_LAT, T_LAT + 0.8) * (math.exp(-1.6 * (t - T_STOP)) if t > T_STOP else 1.0)
    return 0.75 * a * math.sin(2 * math.pi * 0.8 * (t - T_LAT))


def twist(t):
    """Schematic flutter twist (degrees), self-excited growth to a limit."""
    if not T_MYTH <= t < T_CLOSE: return 0.0
    u = t - T_MYTH; a = 1.2 * math.exp(0.36 * u); a = a / (1 + a / 24.0)
    return a * math.sin(2 * math.pi * 0.42 * u)


# ---------------------------------------------------------------- bridge
L2, ZD = 15.0, 6.0
NX = 48


def xbars(name, bars, mat):
    """Merged bars along X (each (x0,x1,y0,y1,z0,z1,n)) with shape keys: mode (dz = sin), lat (dy = sin), twist (dz = y sin 2x)."""
    bm = bmesh.new()
    for x0, x1, y0, y1, z0, z1, n in bars:
        prev = None
        for i in range(n + 1):
            x = lerp(x0, x1, i / n); r = [bm.verts.new((x, y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
            if prev:
                for j in range(4): bm.faces.new((prev[j], prev[(j + 1) % 4], r[(j + 1) % 4], r[j]))
            else: bm.faces.new(r[::-1])
            prev = r
        bm.faces.new(prev)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, bm, mat, False)
    o.shape_key_add(name="Basis")
    fs = {"mode": lambda c: (c.x, c.y, c.z + math.sin(math.pi * (c.x + L2) / 30)), "lat": lambda c: (c.x, c.y + math.sin(math.pi * (c.x + L2) / 30), c.z),
          "twist": lambda c: (c.x, c.y, c.z + c.y * math.sin(2 * math.pi * (c.x + L2) / 30))}
    for nm, fn in fs.items():
        k = o.shape_key_add(name=nm); k.slider_min, k.slider_max = -5, 5
        for v, kd in zip(o.data.vertices, k.data): kd.co = fn(v.co)
        k.value = 0
    return o


def stick(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a; o.location = (a + b) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (1, 1, max(1e-3, d.length))


def ball(r, m, seg_=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=seg_ // 2, radius=r); o = bpy.context.active_object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


class Walker:
    """Titanium mannequin stepping on the spot (1.78 m tall, faces +X)."""
    def __init__(s, M):
        rod = lambda r, m: cyl(r, 1.0, (0, 0, 0), m, v=24)
        s.leg = [[rod(0.075, M["titan"]), rod(0.055, M["brushed"]), ball(0.085, M["chrome"]), ball(0.095, M["chrome"]), box(0.13, 0.05, 0.035, (0, 0, 0), M["cyanmet"], 0.02)] for _ in range(2)]
        s.arm = [[rod(0.048, M["titan"]), rod(0.038, M["brushed"]), ball(0.055, M["chrome"]), ball(0.05, M["chrome"])] for _ in range(2)]
        s.torso = rod(0.17, M["titan"]); s.chest = ball(0.22, M["titan"]); s.pelvis = ball(0.17, M["dark"]); s.neck = rod(0.05, M["brushed"]); s.head = ball(0.125, M["brushed"], 40)
        s.belt = disc("belt", 0.19, 0.16, 0.05, M["cyanE"]); s.belt.rotation_euler = (math.pi / 2, 0, 0)
        s.all = [o for g in s.leg + s.arm for o in g] + [s.torso, s.chest, s.pelvis, s.neck, s.head, s.belt]

    def pose(s, x, y, z, ph):
        set_vis(s.all, ph is not None)
        if ph is None: return
        bob = 0.025 * math.cos(2 * math.pi * ph); hip = z + 0.90 + bob - 0.03
        for i, sg in enumerate((-1, 1)):
            u = (ph + i) % 2.0                                     # 0..1 stance, 1..2 in the air, lands at 2 = 0
            lift = 0.24 * math.sin(math.pi * (u - 1)) ** 2 if u > 1 and ph > 0 else 0.0
            h = Vector((x, y + sg * 0.11, hip)); f = Vector((x + 0.10 * lift / 0.24 * 0.5, y + sg * 0.11, z + 0.09 + lift))
            d = f - h; D = min(d.length, 0.879); a = 0.44; hh = math.sqrt(max(0.0, a * a - D * D / 4)); mid = h + d * 0.5
            fw = Vector((1, 0, 0)); fw = (fw - d * (fw.dot(d) / d.length_squared)).normalized(); kn = mid + fw * hh
            th, sh, kj, hj, ft = s.leg[i]; stick(th, h, kn); stick(sh, kn, f); kj.location = kn; hj.location = h
            ft.location = f + Vector((0.05, 0, -0.045)); ft.rotation_euler = (0, 0.9 * lift, 0)
            sw = 0.45 * math.sin(math.pi * ph) * (-sg) if ph > 0 else 0.0
            S_ = Vector((x, y + sg * 0.25, hip + 0.52)); E = S_ + Vector((math.sin(sw) * 0.28 - 0.02, sg * 0.05, -math.cos(sw) * 0.28)); Ha = E + Vector((math.sin(sw + 0.5) * 0.26, 0, -math.cos(sw + 0.5) * 0.26))
            ua, fa, ej, hd = s.arm[i]; stick(ua, S_, E); stick(fa, E, Ha); ej.location = E; hd.location = Ha
        stick(s.torso, (x, y, hip + 0.02), (x, y, hip + 0.42)); s.chest.location = (x, y, hip + 0.42); s.chest.scale = (0.8, 1.05, 0.95); s.pelvis.location = (x, y, hip)
        stick(s.neck, (x, y, hip + 0.55), (x, y, hip + 0.70)); s.head.location = (x + 0.01, y, hip + 0.78); s.belt.location = (x, y, hip + 0.12)


class Bridge:
    def __init__(s, M, y0, accent, met):
        s.y0 = y0; s.def_ = []
        g = lambda y: [(-L2 - .4, L2 + .4, y - .28, y + .28, ZD - .30, ZD - .22, NX), (-L2 - .4, L2 + .4, y - .045, y + .045, ZD - 1.02, ZD - .30, NX), (-L2 - .4, L2 + .4, y - .28, y + .28, ZD - 1.10, ZD - 1.02, NX)]
        s.def_.append(xbars("girders", g(-1.0) + g(1.0), M["brushed"]))
        s.def_.append(xbars("slab", [(-L2 - .4, L2 + .4, -1.75, 1.75, ZD - .22, ZD, NX)], M["deck"]))
        s.def_.append(xbars("strip", [(-L2 - .4, L2 + .4, sg * 1.75 - .04, sg * 1.75 + .04, ZD - .16, ZD - .06, NX) for sg in (-1, 1)], accent))
        posts = [(x - .035, x + .035, sg * 1.62 - .035, sg * 1.62 + .035, ZD, ZD + 1.08, 1) for sg in (-1, 1) for x in np.linspace(-L2, L2, 21)]
        rails = [(-L2 - .1, L2 + .1, sg * 1.62 - .05, sg * 1.62 + .05, ZD + 1.06, ZD + 1.14, NX) for sg in (-1, 1)] + [(-L2, L2, sg * 1.62 - .016, sg * 1.62 + .016, ZD + h, ZD + h + .032, NX) for sg in (-1, 1) for h in (.36, .72)]
        s.def_.append(xbars("rails", posts + rails, M["rail"]))
        joints = [(x - .02, x + .02, -1.6, 1.6, ZD, ZD + .006, 1) for x in np.linspace(-L2, L2, 31)]; s.def_.append(xbars("joints", joints, M["joint"]))
        cross = [(x - .06, x + .06, -1.0, 1.0, ZD - .85, ZD - .70, 1) for x in np.linspace(-L2, L2, 11)]; s.def_.append(xbars("cross", cross, M["titan"]))
        for o in s.def_: o.location.y = y0
        s.fix = []
        for sx in (-1, 1):
            s.fix += [box(.75, 2.1, 2.25, (sx * (L2 + .1), y0, 2.25), M["titan"], .12), box(1.1, 2.5, .25, (sx * (L2 + .1), y0, .25), M["dark"], .1)]
            for yy in (-1, 1): s.fix.append(cyl(.18, .7, (sx * L2, y0 + yy, ZD - 1.29), M["chrome"], v=32, rot=(math.pi / 2, 0, 0)))
            s.fix.append(box(.77, .06, 1.8, (sx * (L2 + .1), y0 - 2.1, 2.3), met, .03))
        s.walk = Walker(M); s.all = s.def_ + s.fix

    def set(s, vis, dz=0.0, lat=0.0, tw=0.0, ph=None, piers=True):
        set_vis(s.all, vis)
        for o in s.def_:
            kb = o.data.shape_keys.key_blocks; kb["mode"].value = dz; kb["lat"].value = lat; kb["twist"].value = math.tan(math.radians(tw))
        s.walk.pose(0.0, s.y0, ZD + dz + 0.006, ph if vis else None)


def box(sx, sy, sz, loc, m, bevel=0.15):
    """Box with its origin at its own centre (unlike shaft.box), so it can be moved and scaled per frame."""
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o


def poly_curve(name, n, r, m):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(n - 1); o = link(bpy.data.objects.new(name, cu)); cu.materials.append(m); return o


def set_curve(o, P):
    p = np.ones((len(o.data.splines[0].points), 4)); p[:, :3] = P; o.data.splines[0].points.foreach_set("co", p.ravel().astype(np.float32)); o.data.update_tag()


def sector_shell(name, r1, r0, x0, x1, a0, a1, mat, n=72):
    """Cylinder shell along X, angular sector a0..a1 (radians, 0 = +Y, 90 deg = +Z)."""
    bm = bmesh.new(); R = []
    for i in range(n + 1):
        a = lerp(a0, a1, i / n); c, s_ = math.cos(a), math.sin(a)
        R.append([bm.verts.new((x, r * c, r * s_)) for x, r in ((x0, r0), (x1, r0), (x1, r1), (x0, r1))])
    for i in range(n):
        for j in range(4): bm.faces.new((R[i][j], R[i][(j + 1) % 4], R[i + 1][(j + 1) % 4], R[i + 1][j]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, bm, mat)
    for p in o.data.polygons: p.use_smooth = abs(p.normal.x) < .5 and p.area < 1.2
    return o


# ---------------------------------------------------------------- damper model (stage, x10 scale): exact oil continuity past the piston
DC = Vector((-2.2, -14.0, 5.2)); DR, DRI, DL = 1.75, 1.5, 4.0       # centre, radii, half length
AP, AO = math.pi * (DRI ** 2 - 0.35 ** 2), 6 * math.pi * 0.17 ** 2    # piston area, 6 orifices
HP = 0.35                                                             # half piston thickness
STROKE = 1.25


def oil_map():
    u = np.linspace(-6.0, 6.0, 4001); d = np.clip((np.abs(u) - HP) / 0.9, 0, 1); d = d * d * (3 - 2 * d); area = AO + (AP - AO) * d
    V = np.concatenate([[0], np.cumsum((area[1:] + area[:-1]) / 2 * np.diff(u))]); return u, V, d
OU, OV, OD = oil_map()


def piston_x(t):
    if t < T_ASM1: return 0.0
    return STROKE * math.sin(2 * math.pi * 0.5 * (t - T_ASM1)) * seg(t, T_ASM1, T_ASM1 + 0.3)


# ---------------------------------------------------------------- build
def build(spp, res=RES):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; M = H.mats()
    M["deck"] = rk.material("deckm", (0.05, 0.052, 0.06), metal=0.6, rough=0.38); M["joint"] = rk.material("jointm", (0.25, 0.27, 0.3), metal=1.0, rough=0.3)
    for k, st_ in (("cyanE", 1.5), ("violetE", 1.6), ("emerald", 1.5), ("white", 1.6)): M[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = st_
    M["rail"] = rk.material("railm", (0.86, 0.88, 0.92), metal=0.9, rough=0.42)
    M["oil"] = emissive("oilE", CYAN, 1.6); M["wind"] = emissive("windE", (0.35, 0.75, 1.0), 1.3)
    M["thin"] = rk.material("thing", (0.8, 0.95, 1.0), metal=0.0, rough=0.02, trans=1.0, ior=1.08)
    bpy.ops.mesh.primitive_plane_add(size=600); fl = bpy.context.active_object; fl.data.materials.append(M["floor"])
    S = {"M": M, "floor": fl}
    S["b"] = {"m": Bridge(M, 0.0, M["cyanE"], M["cyanmet"]), "3": Bridge(M, 9.0, M["violetE"], M["violetmet"]), "1": Bridge(M, 18.0, M["white"], M["chrome"])}
    # --- mass on a spring (stage in front of the bridge)
    sx, sy = -4.0, -11.0; S["sp"] = (sx, sy)
    cu = bpy.data.curves.new("coil", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.2; cu.bevel_resolution = 5; sp = cu.splines.new("POLY"); n = 420; sp.points.add(n - 1)
    for i in range(n):
        u = i / (n - 1); a = 2 * math.pi * 5.5 * u; e = min(1, u * 14, (1 - u) * 14); sp.points[i].co = (1.15 * math.cos(a), 1.15 * math.sin(a), 0.5 * (1 - 0) * 0 + u * 1.0, 1)
    cu.materials.append(M["cyanmet"]); S["coil"] = link(bpy.data.objects.new("coil", cu)); S["coil"].location = (sx, sy, 0.75)
    # coil is modelled at full length (scale 1 = rest length) to keep the wire round
    for p in sp.points: p.co.z *= 3.6
    S["block"] = box(1.9, 1.5, 1.05, (sx, sy, 5.45), M["titan"], 0.16); S["band"] = box(1.92, 1.52, 0.07, (sx, sy, 5.45), M["cyanE"], 0.0)
    S["springset"] = [S["coil"], S["block"], S["band"], cyl(1.75, 0.5, (sx, sy, 0.5), M["dark"]), cyl(1.6, 0.16, (sx, sy, 0.78), M["chrome"])]
    S["plate"] = cyl(1.6, 0.16, (sx, sy, 4.34), M["chrome"]); S["springset"].append(S["plate"])
    S["rods"] = [cyl(0.08, 7.4, (sx + a * 1.62, sy + b * 1.22, 4.1), M["rail"], v=24) for a in (-1, 1) for b in (-1, 1)]
    ticks = [box(0.18 if i % 5 else 0.32, 0.03, 0.018, (sx + 2.45 + (0 if i % 5 else 0.14), sy, 4.45 + 0.1 * i), M["white"], 0) for i in range(21)]
    S["ruler"] = [box(0.05, 0.05, 1.25, (sx + 2.25, sy, 5.45), M["chrome"], 0)] + ticks; S["pointer"] = box(0.22, 0.03, 0.03, (sx + 2.05, sy, 5.45), M["emerald"], 0)
    S["trace"] = poly_curve("trace", 420, 0.05, M["emerald"])
    S["Fpush"] = arrow(1.9, 0.10, M["emerald"], "Fpush"); S["hammer"] = [ball(0.32, M["chrome"]), cyl(0.07, 2.6, (0, 0, 0), M["brushed"], v=16)]
    # --- response curve behind the three bridges: height = D(f) / 100 * 9 m
    fr = np.concatenate([np.linspace(0.5, 1.9, 60), np.linspace(1.9, 2.1, 121)[1:], np.linspace(2.1, 3.5, 60)[1:]]); r = fr / FN; D = 1 / np.sqrt((1 - r * r) ** 2 + (2 * ZETA * r) ** 2)
    S["fr"], S["D"] = fr, D; S["resp"] = poly_curve("resp", len(fr), 0.075, M["emerald"]); S["respx"] = lambda f: (f - 2.0) * 9.0
    S["axis"] = [cyl(0.06, 28.0, (0, 25, 9.6), M["rail"], v=16, rot=(0, math.pi / 2, 0))] + [cyl(0.05, 0.5, (S["respx"](f), 25, 9.6), M["white"], v=12) for f in (1, 2, 3)]
    S["fball"] = {f: ball(0.26, m) for f, m in ((1.0, M["white"]), (3.0, M["violetE"]), (2.0, M["cyanE"]))}
    # --- force and velocity arrows at midspan (slow motion)
    S["aF"] = arrow(1.0, 0.075, M["emerald"], "aF"); S["aV"] = arrow(1.0, 0.075, M["violetE"], "aV"); S["ghost"] = xbars("ghost", [(-L2, L2, -1.80, -1.78, ZD - .02, ZD + .02, NX)], M["white"])
    # --- growth plot under the deck + gain / loss columns
    S["plot"] = poly_curve("plot", 240, 0.06, M["emerald"]); ax = [cyl(0.045, 13.4, (-1.3, -4, 0.7), M["rail"], v=16, rot=(0, math.pi / 2, 0)), cyl(0.045, 4.0, (-8.0, -4, 2.7), M["rail"], v=16)]
    S["axes"] = ax + [cyl(0.03, 0.3, (-8 + 13.0 * s_ / 60, -4, 0.7), M["white"], v=12) for s_ in (10, 20, 30, 40, 50, 60)]
    S["l63"] = [box(0.16, 0.02, 0.02, (-8 + 0.55 * i, -4, 0.7 + 3.55 * 0.632), M["white"], 0) for i in range(1, 7)] ; S["head"] = ball(0.17, M["cyanE"])
    S["cols"] = {"g": cyl(0.42, 1.0, (-11.6, -4, 1), M["emerald"], v=48), "l": cyl(0.42, 1.0, (-10.0, -4, 1), M["violetE"], v=48)}
    S["colbase"] = [cyl(0.62, 0.5, (x, -4, 0.45), M["chrome"], v=48) for x in (-11.6, -10.0)] + [cyl(0.03, 4.0, (x + dx, -4, 2.7), M["rail"], v=12) for x in (-11.6, -10.0) for dx in (-0.55, 0.55)] + [disc("cring", 0.6, 0.5, 0.06, M["chrome"]) for _ in range(2)]
    for o, x in zip(S["colbase"][-2:], (-11.6, -10.0)): o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, -4, 4.7)
    # --- damper model on the stage
    E = {k: link(bpy.data.objects.new("dm_" + k, None)) for k in ("shell", "capL", "capR", "pist")}; S["dm"] = E; P = []
    a0, a1 = math.radians(-128), math.radians(112)                      # open toward the camera (-Y)
    def add(k, o): o.parent = E[k]; P.append(o); return o
    add("shell", sector_shell("shell", DR, DRI, -DL, DL, a0, a1, M["titan"]))
    for x in (-3.4, 0, 3.4): add("shell", sector_shell("ring", DR + 0.12, DR, x - 0.16, x + 0.16, a0, a1, M["cyanmet"]))
    for k, sg in (("capL", -1), ("capR", 1)):
        d = add(k, disc("cap", DR + 0.12, 0.37, 0.55, M["brushed"])); d.rotation_euler = (0, 0, math.pi / 2); d.location = (0, 0, 0)
        for i in range(8):
            a = 2 * math.pi * i / 8; add(k, cyl(0.13, 0.2, (sg * 0.36, 1.45 * math.cos(a), 1.45 * math.sin(a)), M["cyanmet"], v=6, rot=(0, math.pi / 2, 0)))
    pd = disc("piston", DRI - 0.03, 0.0, 2 * HP, M["violetmet"]); pd.rotation_euler = (0, 0, math.pi / 2); S["orif"] = []
    bm = bmesh.new()
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6; S["orif"].append((0.95 * math.cos(a), 0.95 * math.sin(a)))
    cuts = [cyl(0.17, 2.0, (0, 0, 0), M["emerald"], v=32) for _ in range(6)]
    for c, (cy_, cz_) in zip(cuts, S["orif"]):
        c.rotation_euler = (0, math.pi / 2, 0); c.location = (0, cy_, cz_)
        md = pd.modifiers.new("h", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = c; md.solver = "EXACT"
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(pd.evaluated_get(dg)); pd.modifiers.clear(); pd.data = me
    for c in cuts: bpy.data.objects.remove(c)
    for p in pd.data.polygons: p.use_smooth = abs(p.normal.y) < .5
    add("pist", pd)
    for y, z in S["orif"]:
        for sg in (-1, 1):
            o = add("pist", disc("orr", 0.215, 0.172, 0.05, M["emerald"])); o.rotation_euler = (0, 0, math.pi / 2); o.location = (sg * (HP + 0.02), y, z)
    add("pist", cyl(0.35, 12.7, (0, 0, 0), M["brushed"], rot=(0, math.pi / 2, 0)))
    for x in (-7.0, 7.0): o = add("pist", disc("eye", 0.75, 0.33, 0.5, M["titan"])); o.location = (x, 0, 0)
    S["dmparts"] = P; rng = np.random.default_rng(3); S["oil"] = []
    me = ball(0.062, M["oil"], 12); base = me.data; bpy.data.objects.remove(me); Vt = OV[-1]
    for i in range(210):
        o = link(bpy.data.objects.new("oil", base)); k = i % 6; rr = 0.95 * 0 + math.sqrt(rng.uniform(0.22, 0.93 ** 2)) * DRI; an = 2 * math.pi * (k + rng.uniform(0.04, 0.96)) / 6
        S["oil"].append((o, k, rng.uniform(0, Vt), rr, an, rng.uniform(0, 0.13), rng.uniform(0, 2 * math.pi)))
    # --- two vertical dampers under midspan of the main bridge
    S["vd"] = []
    for y in (-1.0, 1.0):
        for x in (-1.6, 1.6):
            body = cyl(0.36, 2.5, (x, y, 1.85), M["titan"], v=48); r1 = cyl(0.39, 0.16, (x, y, 2.9), M["emerald"], v=48); foot = cyl(0.55, 0.6, (x, y, 0.3), M["dark"], v=48); rod = cyl(0.14, 1.0, (x, y, 4), M["rail"], v=32); cl = box(0.3, 0.3, 0.1, (x, y, 4.8), M["cyanmet"], 0.03)
            S["vd"].append((body, r1, foot, rod, cl, x))
    # --- 37 damper markers along the deck (sideways-sway schematic)
    S["d37"] = []
    for i in range(37):
        x = lerp(-14.4, 14.4, i / 36); sg = 1 if i % 2 else -1
        S["d37"].append((cyl(0.13, 1.0, (x, sg * 2.45, ZD - 0.1), M["emerald"], v=20, rot=(math.pi / 2, 0, 0)), x, sg))
    # --- wind streaks (flutter schematic)
    st = cyl(0.028, 1.5, (0, 0, 0), M["wind"], v=10, rot=(math.pi / 2, 0, 0)); bpy.ops.object.transform_apply(rotation=True); bs = st.data; bpy.data.objects.remove(st); S["windo"] = []
    for i in range(110):
        o = link(bpy.data.objects.new("w", bs)); S["windo"].append((o, rng.uniform(-14, 14), rng.uniform(0, 34), (1 if i % 2 else -1) * rng.uniform(0.55, 2.6)))
    # lights, camera
    H.lights(sc); L = rk.area_light(sc, (-6, -46, 22), 24000, 14, (0, -10, 5)); L.visible_camera = False
    L = rk.area_light(sc, (0, 44, 40), 30000, 30, (0, 10, 6)); L.visible_camera = False
    # the big white soft boxes light the metal but must not mirror as white squares in the floor
    fl = S["floor"]; col = bpy.data.collections.new("floor_excl"); col.objects.link(fl); col.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for o in sc.objects:
        if o.type == "LIGHT" and min(o.data.color) > .85: o.light_linking.receiver_collection = col
    cam = rk.camera(sc, (0, -40, 12), (0, 0, 6), 40); cam.data.dof.use_dof = True; cam.data.clip_end = 1000
    return sc, cam, S


# ---------------------------------------------------------------- camera
def orb(c, r, az, z): a = math.radians(az); return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def camera_at(t):
    """-> location, target, lens, f-stop. Planned cuts at section starts; continuous moves inside each shot."""
    if t < 4.2:
        u = seg(t, -0.6, 4.4); return orb((0, 0), lerp(7.6, 9.6, u), lerp(-128, -84, u), lerp(6.5, 8.2, u)), (0.6, 0, 6.75), 34, 5.6
    if t < T_SETUP:
        u = seg(t, 4.2, T_SETUP + .6); return orb((0, 0), lerp(26, 33, u), lerp(-122, -62, u), lerp(8.2, 13, u)), (lerp(-1, 0, u), 0, 5.2), 34, 16
    sx, sy = -4.0, -11.0
    if t < T_TAP - 0.5:
        u = seg(t, T_SETUP, 17.0); v = seg(t, T_PUSH - 1.0, T_PUSH + 1.4)
        a = vlerp(orb((sx, sy), 24, -112, 9.5), orb((sx, sy), 18.5, -84, 7.0), u)
        if t > 15.2: w = seg(t, 15.2, 22.7); a0 = orb((sx, sy), 18.5, -84, 7.0); a1 = orb((sx, sy), 16.9, -66, 8.4); a = tuple(q + (n - m) * w for q, m, n in zip(a, a0, a1))   # keeps drifting while m and k are read (no frozen picture); gone when v = 1
        b = orb((sx, sy), 11.5, -74, 6.6)
        if t > 24.0:                                             # slow eased orbit: no frozen picture while the sag is read (part 2; ends in the cut at T_TAP - .5)
            w = seg(t, 24.0, T_TAP + 1.5); return orb((sx, sy), lerp(11.5, 9.9, w), lerp(-74, -90, w), lerp(6.6, 7.1, w)), (sx + lerp(2.0, 1.7, w), sy, 5.6), 34, 11
        return vlerp(a, b, v), vlerp((sx + 3.4, sy + 3, 4.6), (sx + 2.0, sy, 5.6), v), 34, 11
    if t < T_TEST:
        u = seg(t, T_TAP - 0.5, T_TEST + 0.4); return orb((sx - 1.5, sy), lerp(17, 20, u), lerp(-100, -72, u), lerp(6.4, 8.2, u)), (lerp(sx - 0.2, sx + 0.8, u), sy, 5.0), 34, 14
    if t < T_WHY:
        u = seg(t, T_TEST, 43.5); v = seg(t, 42.0, 51.5)       # one continuous push-in (was at rest 43.5-46.8 s)
        a = vlerp((-24, -30, 27), (-12, -36, 19.5), u); b = (-7, -31, 14.0); return vlerp(a, b, v), vlerp((3.0, 9, 6.5), (4.0, 8, 8.4), 0.4 * u + (1 - 0.4 * u) * v), 32, 22
    if t < T_BUILD:
        u = seg(t, T_WHY - .5, T_BUILD); return orb((0.4, 0), lerp(9.2, 8.2, u), lerp(-104, -74, u), lerp(6.9, 7.6, u)), (1.5, 0, 6.6), 32, 8
    if t < T_DAMP:
        u = seg(t, T_BUILD - .5, 77.0); v = seg(t, 80.6, 88.6)
        a = vlerp((-6.5, -24, 6.6), (-1.5, -26.5, 6.0), u); return vlerp(a, orb((0, 0), 30, -52, 10.5), v), vlerp((-1.0, -2, 4.3), (2.2, 0, 4.6), v), 32, 16
    if t < T_ON:
        u = seg(t, T_DAMP, T_ON); return orb((DC.x, DC.y), lerp(19.5, 15.5, u), lerp(-112, -78, u), lerp(8.6, 6.8, u)), (lerp(DC.x + 1.8, DC.x + 3.0, u), DC.y, lerp(4.7, 4.9, u)), 34, 11
    if t < T_LAT:
        u = seg(t, T_ON - .4, T_LAT); return orb((0, 0), lerp(13.5, 17, u), lerp(-118, -98, u), lerp(3.4, 4.6, u)), (2.2, 0, 4.3), 30, 11
    if t < T_MYTH:
        u = seg(t, T_LAT, 99.5); v = seg(t, 101.0, T_MYTH + .4)
        return vlerp(vlerp((1.0, -13, 29), (1.0, -3.5, 34), u), (12, -19, 16), v), vlerp((1.0, 0.2, 6), (1.0, 0, 5.4), v), 32, 22
    if t < T_CLOSE:
        u = seg(t, T_MYTH, 113); v = seg(t, 113, T_CLOSE + .4); a = vlerp((-27, -15, 8.4), (-23, -20, 12.5), u); return vlerp(a, (-9, -27, 12.0), v), vlerp((1.0, 0, 5.6), (2.0, 0, 5.6), v), 34, 20
    u = (t - T_CLOSE) / (144 - T_CLOSE); return orb((0, 0), lerp(27, 34, smooth(u)), lerp(-140, -40, u), lerp(8.0, 13.5, smooth(u))), (0, 0, 7.2), 32, 18


# ---------------------------------------------------------------- per-frame update
def make_update(sc, cam, S):
    M = S["M"]; B = S["b"]; sx, sy = S["sp"]
    def update(t):
        ex = exag(t); x = x_main(t); dz = x * ex
        three = T_TEST <= t < T_WHY
        B["m"].set(not T_DAMP <= t < T_ON, dz if not T_SETUP <= t < T_TAP - .4 else dz, lateral(t), twist(t), step_phase(t))
        for key, f, t0 in (("3", 3.0, T_F3), ("1", 1.0, T_F1)):
            if three: B[key].set(True, at(SIM[f][0], t - t0) * 100 if t > t0 else 0.0, 0, 0, step_phase(t, key))
            else: B[key].set(False)
        # mass on a spring
        on = T_SETUP <= t < T_TEST; set_vis(S["springset"] + S["rods"], on); set_vis(S["ruler"] + [S["pointer"]], on and t > T_STIFF - 1.0)
        if on:
            rise = 1 - seg(t, T_SETUP, T_SETUP + 1.5); off = -9.0 * rise * 0 
            S["block"].location.z = S["band"].location.z = 5.45 + dz + 3.2 * rise; S["plate"].location.z = 4.34 + dz * 1.0 + 0.0
            S["coil"].scale = (1, 1, (3.51 + dz) / 3.6); S["pointer"].location.z = 5.45 + dz
        g = seg(t, T_PUSH, T_PUSH + 2.4) * (1 - seg(t, 26.0, 27.2)); set_vis([S["Fpush"]], on and g > 0.02)
        S["Fpush"].scale = (1, 1, max(1e-3, g)); S["Fpush"].rotation_euler = (math.pi, 0, 0); S["Fpush"].location = (sx, sy, 6.55 + dz + 1.9 * g)
        hv = T_TAP - 1.0 <= t < T_TAP + 1.2; set_vis(S["hammer"], hv)
        if hv:
            d = 2.2 * (1 - seg(t, T_TAP - 1.0, T_TAP) ** 2) if t < T_TAP else 2.6 * seg(t, T_TAP + .03, T_TAP + 1.2)
            S["hammer"][0].location = (sx, sy, 6.83 + d); S["hammer"][1].location = (sx, sy, 8.2 + d)
        tr = T_TAP <= t < T_TEST; set_vis([S["trace"]], tr and t > T_TAP + .05)
        if tr:
            back = np.linspace(0, min(7.0, t - T_TAP), 420); P = np.zeros((420, 3)); P[:, 0] = sx - 1.95 - 1.35 * back; P[:, 1] = sy
            P[:, 2] = 5.45 + 100 * np.array([at(RING[0], t - T_TAP - b) for b in back]); set_curve(S["trace"], P)
        # response curve
        gr = seg(t, 41.0, 43.0); set_vis([S["resp"]] + S["axis"], three and gr > .01)
        if three:
            n = len(S["fr"]); P = np.zeros((n, 3)); P[:, 0] = [S["respx"](f) for f in S["fr"]]; P[:, 1] = 25; P[:, 2] = 9.6 + gr * S["D"] * 0.09; set_curve(S["resp"], P)
        for f, o in S["fball"].items():
            t0 = {1.0: T_F1, 3.0: T_F3, 2.0: T_F2}[f]; g = seg(t, t0, t0 + .5); set_vis([o], three and g > .01); o.scale = (max(g, .01),) * 3
            Dn = 1 / math.sqrt((1 - (f / 2) ** 2) ** 2 + (2 * ZETA * f / 2) ** 2)
            if f == 2.0 and t > T_F2: Dn = 100 * (1 - math.exp(-ZETA * W0 * (t - T_F2)))
            o.location = (S["respx"](f), 25 - .1, 9.6 + Dn * 0.09)
        # force / velocity
        w = T_WHY <= t < T_BUILD; set_vis([S["ghost"]], w)
        for o, v, xx in ((S["aF"], force_why(t) if w else 0, 0.95), (S["aV"], vel_why(t) / 0.047 if w else 0, 1.75)):
            set_vis([o], w and abs(v) > .03); o.scale = (1, 1, max(1e-3, abs(v) * 1.15)); o.rotation_euler = (0 if v > 0 else math.pi, 0, 0); o.location = (xx, -1.2, ZD + dz + (1.45 if o is S["aF"] else 1.45))
        # growth plot
        gp = T_BUILD <= t < T_DAMP; fade = seg(t, T_BUILD, T_BUILD + .8) * (1 - seg(t, 84.5, 86.0)); lift = lerp(-5.2, 0, fade); ck = build_clock(t); A = env_build(t)
        grp = S["axes"] + S["colbase"]; set_vis(grp + [S["plot"], S["head"]] + list(S["cols"].values()), gp and fade > .01); set_vis(S["l63"], gp and t > T_63 - .8 and fade > .01)
        if gp:
            for o in grp + S["l63"]:
                if "z0" not in o: o["z0"] = o.location.z
                o.location.z = o["z0"] + lift
            ts = np.linspace(0, min(60, max(ck, .05)), 240); P = np.zeros((240, 3)); P[:, 0] = -8 + 13.0 * ts / 60; P[:, 1] = -4; P[:, 2] = 0.7 + lift + 3.55 * (1 - np.exp(-ZETA * W0 * ts)); set_curve(S["plot"], P); S["head"].location = P[-1]
            for k, e in (("g", A / AINF), ("l", (A / AINF) ** 2)):           # pi F0 A  vs  2 pi zeta k A^2 (J per step, same scale)
                h = max(.01, 3.55 * e); o = S["cols"][k]; o.scale = (1, 1, h); o.location.z = 0.7 + lift + h / 2
        # damper model
        dm = T_DAMP <= t < T_ON; set_vis(S["dmparts"], dm)
        px = piston_x(t); eo = 1 - seg(t, T_ASM0, T_ASM1)
        if dm:
            E = S["dm"]; E["shell"].location = DC + Vector((0, 1.6 * eo, 2.6 * eo)); E["capL"].location = DC + Vector((-DL - .27 - 2.0 * eo, 0, 0)); E["capR"].location = DC + Vector((DL + .27 + 2.0 * eo, 0, 0)); E["pist"].location = DC + Vector((px, 0, -0.5 * eo))
            E["pist"].rotation_euler = (0.9 * eo, 0, 0)
        oilon = dm and t > T_ASM1 - .3; go = seg(t, T_ASM1 - .3, T_ASM1 + .3)
        for o, k, v0, rr, an, r1, a1 in S["oil"]:
            if not oilon: o.hide_render = True; continue
            v = (v0 - AP * px) % OV[-1]; u = float(np.interp(v, OV, OU)); s_ = float(np.interp(u, OU, OD)); xw = px + u; oy, oz = S["orif"][k]
            y = lerp(oy + r1 * math.cos(a1), rr * math.cos(an), s_); z = lerp(oz + r1 * math.sin(a1), rr * math.sin(an), s_)
            o.hide_render = abs(xw) > DL - .1; o.location = DC + Vector((xw, y, z)); o.scale = (go,) * 3
        # vertical dampers (rise into place while the deck swings; motion is damped from T_ON)
        vd = T_ON <= t < T_LAT or t >= T_CARD - 1.5; up = seg(t, T_CARD - 1.5, T_CARD) if t > 110 else 1.0
        for body, r1, foot, rod, cl, xx in S["vd"]:
            set_vis([body, r1, foot, rod, cl], vd); dd = dz * math.sin(math.pi * (xx + L2) / 30); zt = ZD - 1.1 + dd
            if t >= T_CARD - 1.5 and t < T_CARD: zt = lerp(3.4, zt, up)
            low = -3.2 * (1 - up); body.location.z = 1.85 + low; r1.location.z = 2.9 + low; foot.location.z = .3 + low
            z0 = 2.4 + low; rod.scale = (1, 1, max(.05, zt - z0)); rod.location.z = (zt + z0) / 2; cl.location.z = zt - .1 + low * 0
        # sideways sway schematic
        lat = lateral(t); ls = T_LAT <= t < T_MYTH
        for i, (o, xx, sg) in enumerate(S["d37"]):
            g = seg(t, T_37 + i * 0.03, T_37 + i * 0.03 + .25) if ls else 0; set_vis([o], g > .01); y0 = lat * math.sin(math.pi * (xx + L2) / 30) + sg * 1.8; y1 = sg * 3.4
            o.scale = (1, 1, max(.02, abs(y1 - y0) * g)); o.location.y = y1 - sg * abs(y1 - y0) * g / 2
        # wind (schematic streaks bent by the twisting deck)
        wd = T_MYTH <= t < T_CLOSE; tw = math.tan(math.radians(twist(t)))
        for o, xx, y0, z0 in S["windo"]:
            o.hide_render = not wd
            if wd:
                y = (y0 + 9.0 * (t - T_MYTH)) % 34 - 17; sl = tw * math.sin(2 * math.pi * (xx + L2) / 30); q = math.exp(-abs(z0) / 2.2)
                f = lambda yy: (q * sl * (yy if abs(yy) < 1.8 else math.copysign(1.8, yy) * math.exp(-(abs(yy) - 1.8) / 4)) + math.copysign(0.55 * math.exp(-(yy / 3.0) ** 2) * q, z0))
                o.location = (xx, y, ZD - .3 + z0 + f(y)); o.rotation_euler = (math.atan2(f(y + .4) - f(y - .4), .8), 0, 0)
        loc, tgt, lens, fs = camera_at(t); cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens; cam.data.dof.aperture_fstop = fs; cam.data.dof.focus_distance = (Vector(loc) - Vector(tgt)).length
    return update


def bz(S, t, key="m", dx=0.0, up=0.0, y=None):
    x = x_main(t) * exag(t) if key == "m" else 0.0
    b = S["b"][key]; return Vector((dx, b.y0 - 1.9 if y is None else y, ZD + x + up))


ANCHORS = {   # name -> function(S, t)
    "walk": lambda S, t: bz(S, t, up=2.15, y=0),
    "deck": lambda S, t: bz(S, t, dx=-6, up=-1.7),
    "block": lambda S, t: S["block"].matrix_world @ Vector((0, -1.6, 0.35)),
    "spring": lambda S, t: Vector((-4.0, -12.4, 2.4)),
    "pointer": lambda S, t: S["pointer"].matrix_world @ Vector((1.3, 0, 0.55)),
    "push": lambda S, t: S["Fpush"].matrix_world @ Vector((0, 0, -0.35)),
    "b2": lambda S, t: Vector((-13.0, -1.9, ZD + 2.0)), "b3": lambda S, t: Vector((-13.0, 7.1, ZD + 2.0)), "b1": lambda S, t: Vector((-13.0, 16.1, ZD + 2.0)),
    "p1": lambda S, t: S["fball"][1.0].matrix_world @ Vector((0, 0, 1.3)), "p2": lambda S, t: S["fball"][2.0].matrix_world @ Vector((0, 0, 1.0)), "p3": lambda S, t: S["fball"][3.0].matrix_world @ Vector((0, 0, 1.3)),
    "aF": lambda S, t: bz(S, t, dx=0.6, up=1.5, y=-1.2), "aV": lambda S, t: bz(S, t, dx=2.1, up=1.5, y=-1.2),
    "gain": lambda S, t: Vector((-11.6, -4, 5.25)), "loss": lambda S, t: Vector((-10.0, -4, 5.25)), "p63": lambda S, t: Vector((-8 + 13.0 * 15.9 / 60, -4, 0.7 + 3.55 * .632)), "head": lambda S, t: S["head"].matrix_world.translation + Vector((0, 0, .5)),
    "tax0": lambda S, t: Vector((-8, -4, .3)), "tax1": lambda S, t: Vector((5, -4, .3)),
    "dpist": lambda S, t: S["dm"]["pist"].matrix_world.translation + Vector((0, -1.0, -2.2)), "doil": lambda S, t: DC + Vector((-2.8, -1.2, -1.6)), "drod": lambda S, t: DC + Vector((5.6, -.4, .8)),
    "vd": lambda S, t: Vector((-1.6, -1.4, 2.3)), "d37": lambda S, t: Vector((-6, -4.3, ZD)), "tw": lambda S, t: Vector((-7.5, -2, ZD + 3.2)),
}


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "anchors":
        from bpy_extras.object_utils import world_to_camera_view
        sc, cam, S = build(1); update = make_update(sc, cam, S); out = {}
        keep = {S["block"], S["pointer"], S["head"], cam, *S["fball"].values(), *S["dm"].values(), S["Fpush"]}      # only label carriers: the depsgraph stays light
        for o in list(sc.collection.all_objects):
            if o not in keep:
                for c_ in list(o.users_collection): c_.objects.unlink(o)
        for f in range(NF):
            t = f / FPS; update(t); bpy.context.view_layer.update(); row = {}
            for k, fn in ANCHORS.items():
                p = world_to_camera_view(sc, cam, fn(S, t)); row[k] = (round(p.x, 4), round(1 - p.y, 4), round(p.z, 2))
            out[f] = row
        json.dump(out, open(sys.argv[2], "w")); print("anchors", len(out)); sys.exit()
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
