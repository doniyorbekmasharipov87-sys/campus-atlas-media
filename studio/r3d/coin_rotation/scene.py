"""COIN ROTATION PARADOX — 3 turns or 4? Campus Atlas Europe YouTube Short, slot 22 Dec 2026 10:12.
Blender Cycles 540x960 -> 1080x1920, native 60 fps. Every part is placed per frame by update(t) from gearmath.py (exact rolling, involute teeth).
python3 scene.py <f0> <f1> <outdir> [spp]  |  python3 scene.py still <t1,t2,...> <outdir> [spp]"""
import sys, math, os, time
import numpy as np
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import realkit as rk
import gearmath as gm
from timeline import *

R, r, L = gm.R, gm.r, gm.L
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.34, 0.077, 0.72), (0.0, 0.91, 0.35)
FPS = 60


def smooth(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b): return smooth((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k


def emissive(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[c * 0.5 for c in col], 1); b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = s; b.inputs["Roughness"].default_value = 0.4
    return m


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = loc; return e


def cyl(rad, z0, z1, m, parent=None, loc=(0, 0), v=96, bevel=0.05):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=rad, depth=z1 - z0, location=(loc[0], loc[1], (z0 + z1) / 2))
    o = bpy.context.active_object; o.data.materials.append(m)
    if v > 8: bpy.ops.object.shade_smooth()
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    o.modifiers.new("wn", "WEIGHTED_NORMAL"); o.parent = parent; return o


def torus(R0, r0, z, m, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R0, minor_radius=r0, location=(0, 0, z), major_segments=128, minor_segments=12)
    o = bpy.context.active_object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; return o


class Ribbon:
    """Toothed band whose pitch line has curvature kap (gear ring at 1/R, rack at 0). Chamfered edges. s offset s0."""
    def __init__(self, Z, inner, z0, z1, mats, parent=None, ch=0.035, mat_of_tooth=None):
        self.Z, self.inner, self.z0, self.z1, self.ch = Z, inner, z0, z1, ch
        n = len(gm.ring_profile(Z, 6.0)); self.n = n; F, MI = [], []
        npt = (n - 1) // Z
        for i in range(n - 1):
            a = [k * n + i for k in range(6)]; b = [k * n + i + 1 for k in range(6)]
            mi = mat_of_tooth(i // npt) if mat_of_tooth else 0
            # columns: 0 top outline (inset), 1 side top, 2 side bottom, 3 bottom outline (inset), 4 inner bottom, 5 inner top
            for p, q in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)): F.append((a[p], a[q], b[q], b[p])); MI.append(mi)
        F += [tuple(k * n for k in range(5, -1, -1)), tuple(k * n + n - 1 for k in range(6))]; MI += [MI[0], MI[-1]]
        me = bpy.data.meshes.new("ribbon"); me.from_pydata([(0, 0, 0)] * (6 * n), [], F); [me.materials.append(m) for m in mats]
        me.polygons.foreach_set("material_index", MI)
        self.o = bpy.data.objects.new("ribbon", me); bpy.context.scene.collection.objects.link(self.o); self.o.parent = parent; self.last = None

    def set(self, kap):
        if self.last == kap: return
        self.last = kap; rho = 1 / kap if abs(kap) > 1e-6 else 1e9
        p = gm.ring_profile(self.Z, rho); s, h = p[:, 0], p[:, 1]
        d = np.roll(p, -1, 0) - np.roll(p, 1, 0); d[0] = p[1] - p[0]; d[-1] = p[-1] - p[-2]
        nn = np.stack([-d[:, 1], d[:, 0]], -1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        si, hi = s - nn[:, 0] * self.ch, h - nn[:, 1] * self.ch
        si[0], si[-1] = s[0], s[-1]
        def place(ss, hh, z): c, n, _ = gm.curve(ss, kap); return np.concatenate([c + n * np.asarray(hh)[:, None], np.full((len(ss), 1), z)], 1)
        c, inn = self.ch, np.full(self.n, self.inner)
        V = np.concatenate([place(si, hi, self.z1), place(s, h, self.z1 - c), place(s, h, self.z0 + c), place(si, hi, self.z0), place(s, inn, self.z0), place(s, inn, self.z1)])
        self.o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); self.o.data.update()


def make_planet(M, name):
    """12-tooth gear, origin on its axis, bottom z = 0, thickness 1.2; tooth centred on body angle 180 deg; arrow on body +y."""
    E = empty(name)
    g = Ribbon(12, -1.35, 0, 1.2, [M["planet"]], parent=None); g.set(1 / r)
    piv = empty(name + "_g", E, (0, 0, 0)); piv.rotation_euler = (0, 0, math.radians(15)); g.o.parent = piv
    g.o.location = (r, 0, 0)                                              # ribbon starts at (0,0) with centre (-rho,0)
    cyl(1.0, 0.1, 1.02, M["dark"], E, bevel=0.02); torus(1.34, 0.05, 1.02, M["emmet"], E)
    # raised arrow
    pts = [(-0.17, -1.05), (0.17, -1.05), (0.17, 0.45), (0.62, 0.45), (0, 1.5), (-0.62, 0.45), (-0.17, 0.45)]
    A = arrow_mesh(pts, 1.24, 1.42, M["arrow"], E)
    return E, [g.o], A


def arrow_mesh(pts, z0, z1, m, parent):
    n = len(pts); V = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    F = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new("arrow"); me.from_pydata(V, [], F); me.materials.append(m)
    o = bpy.data.objects.new("arrow", me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o


def tree(e): return [e] + [c for ch in e.children for c in tree(ch)]


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS)
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    M = dict(ring=rk.material("ring", (0.62, 0.64, 0.68), 1.0, 0.25), planet=rk.material("planet", (0.42, 0.435, 0.47), 1.0, 0.26), silver=rk.material("silver", (0.72, 0.74, 0.78), 1.0, 0.24),
             chrome=rk.material("chrome", (0.93, 0.93, 0.95), 1.0, 0.06), dark=rk.material("dark", (0.035, 0.037, 0.045), 0.85, 0.3),
             plate=rk.material("plate", (0.02, 0.021, 0.026), 0.6, 0.24), emmet=rk.material("emmet", (0.0, 0.75, 0.33), 1.0, 0.24),
             violet=rk.material("violet", (0.40, 0.13, 0.85), 1.0, 0.24), floor=rk.material("floor", (0.004, 0.004, 0.005), 0.0, 0.16),
             arrow=emissive("arrow", (0.0, 0.85, 0.22), 0.75), ghost=emissive("ghost", (0.30, 0.04, 0.85), 1.5), num=emissive("num", (0.0, 0.85, 0.22), 0.6),
             sun=emissive("sun", (0.75, 0.93, 1.0), 6.0), orbit=emissive("orbit", (0.30, 0.04, 0.85), 1.2))
    for k in ("ring", "planet", "silver", "emmet", "violet"):               # machined look: fine roughness variation
        nt = M[k].node_tree; tc, nz, mr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange")
        nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 7; mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7
        mr.inputs["To Min"].default_value = 0.21; mr.inputs["To Max"].default_value = 0.27
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Roughness"])
    FL = rk.floor(M["floor"]); FL.scale = (8, 8, 1)
    # ---------------- stage A: the mechanism
    A = empty("A"); base = empty("base", A)
    cyl(11.4, 0.0, 0.7, M["plate"], base, v=192, bevel=0.12); torus(11.0, 0.07, 0.7, M["violet"], base)
    BIG = empty("BIG", A); ring = Ribbon(36, -1.3, 1.6, 2.8, [M["ring"]]); ring.set(1 / R)
    pv = empty("pv", BIG); pv.rotation_euler = (0, 0, math.pi / 2); ring.o.parent = pv; ring.o.location = (R, 0, 0)     # gap at the top (90 deg)
    cyl(4.75, 1.75, 2.5, M["dark"], BIG, v=160, bevel=0.04); torus(4.62, 0.07, 2.52, M["emmet"], BIG)
    cyl(1.0, 0.7, 2.4, M["ring"], base)                                 # fixed centre post
    BOLTS = empty("BOLTS", A)
    for k in range(6):
        a = math.radians(60 * k); x, y = 3.95 * math.cos(a), 3.95 * math.sin(a)
        cyl(0.36, 2.5, 2.86, M["silver"], BOLTS, (x, y), v=6, bevel=0.04); cyl(0.17, 1.0, 2.5, M["silver"], BOLTS, (x, y), v=24, bevel=0)
    ARM = empty("ARM", A)                                                # carrier arm under the gears, along local +y
    cyl(1.55, 0.95, 1.4, M["violet"], ARM); cyl(1.15, 0.95, 1.4, M["violet"], ARM, (0, 8))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4, 1.17)); o = bpy.context.active_object; o.scale = (1.1, 7.2, 0.34); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(M["violet"]); o.parent = ARM
    b = o.modifiers.new("b", "BEVEL"); b.width = 0.06; b.segments = 2
    cyl(0.42, 1.3, 2.5, M["chrome"], ARM, (0, 8), bevel=0.03)
    PL, _, _ = make_planet(M, "PL"); PL.parent = A
    nums = []
    for k in range(6):
        cu = bpy.data.curves.new(f"n{k}", "FONT"); cu.body = str(k) if k < 5 else "?"; cu.size = 5.0; cu.extrude = 0.12; cu.bevel_depth = 0.02; cu.align_x = "CENTER"; cu.align_y = "CENTER"
        cu.font = FONT; o = bpy.data.objects.new(f"n{k}", cu); sc.collection.objects.link(o); cu.materials.append(M["num"]); o.location = (0, 0, 2.72); o.parent = BIG; nums.append(o)
    stamps = []
    for k in range(1, 5):
        a = math.radians(90 + 90 * k); pts = [(-0.15, -1.0), (0.15, -1.0), (0.15, 0.4), (0.55, 0.4), (0, 1.35), (-0.55, 0.4), (-0.15, 0.4)]
        s = arrow_mesh(pts, 0.72, 0.8, M["ghost"], base); s.location = (8 * math.cos(a), 8 * math.sin(a), 0); stamps.append(s)
    # ---------------- stage B: rim unrolled to a rack (each colour = 12 teeth = one circumference of the small gear)
    B = empty("B"); rack = Ribbon(36, -1.3, 0.15, 1.35, [M["silver"], M["emmet"], M["violet"]], parent=B, mat_of_tooth=lambda k: min(2, k // 12))
    PB, _, _ = make_planet(M, "PB"); PB.parent = B
    # ---------------- stage C: Earth and Sun (same rolling law, 3 "days" per lap)
    C = empty("C")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.9, segments=64, ring_count=32, location=(0, 0, 3.6)); SUN = bpy.context.active_object; bpy.ops.object.shade_smooth(); SUN.data.materials.append(M["sun"]); SUN.parent = C; SUN.visible_shadow = False; SUN.visible_diffuse = False
    pl = bpy.data.lights.new("sunl", "POINT"); pl.energy = 16000; pl.shadow_soft_size = 1.5; pl.color = (0.93, 0.97, 1.0); po = bpy.data.objects.new("sunl", pl); sc.collection.objects.link(po); po.location = (0, 0, 3.6); po.parent = C
    torus(8, 0.045, 3.6, M["orbit"], C)
    EA = empty("EA", C); EA.rotation_mode = "XYZ"
    bpy.ops.mesh.primitive_uv_sphere_add(radius=2.0, segments=96, ring_count=48); e = bpy.context.active_object; bpy.ops.object.shade_smooth(); e.parent = EA
    m = bpy.data.materials.new("earth"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc, nz, cr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = 0.62; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.55
    el = cr.color_ramp.elements; el[0].position = 0.52; el[0].color = (0.004, 0.06, 0.22, 1); el[1].position = 0.545; el[1].color = (0.03, 0.30, 0.10, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.32; bs.inputs["Emission Color"].default_value = (0.01, 0.05, 0.10, 1); bs.inputs["Emission Strength"].default_value = 0.35; e.data.materials.append(m)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.42, depth=1.3, location=(0, 2.6, 0), rotation=(-math.pi / 2, 0, 0)); c = bpy.context.active_object; c.data.materials.append(M["arrow"]); c.parent = EA
    # ---------------- lights: emerald left, violet right, soft boxes above/behind for the metal
    LI = empty("LI")
    NOFLOOR = bpy.data.collections.new("nofloor"); NOFLOOR.objects.link(FL); NOFLOOR.collection_objects[0].light_linking.link_state = "EXCLUDE"   # no soft-box squares on the black floor
    def Lt(loc, e, size, col, tgt=(0, 0, 1)):
        o = rk.area_light(sc, loc, e, size, tgt); o.data.color = col; o.visible_camera = False; o.parent = LI; o.light_linking.receiver_collection = NOFLOOR; return o
    Lt((-24, -6, 13), 14000, 8, (0.10, 1.0, 0.62)); Lt((24, -4, 13), 15000, 8, (0.55, 0.32, 1.0))
    Lt((0, 28, 33), 12000, 21, (0.95, 0.98, 1.0)); Lt((4, -20, 36), 12000, 16, (1, 1, 1)); Lt((-6, 62, 50), 9000, 26, (0.9, 0.95, 1.0), (0, 30, 0)); Lt((-42, 82, 58), 17000, 46, (0.95, 0.97, 1.0), (0, 24, 0))
    cam = rk.camera(sc, (0, -40, 30), (0, 0, 0), lens=45); cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0; cam.data.clip_end = 500

    stages = {"A": tree(A), "B": tree(B), "C": tree(C)}; lamps = [o for o in LI.children]; E0 = [o.data.energy for o in lamps]; prev = [None]

    def sph(tgt, d, az, el): a, e_ = math.radians(az), math.radians(el); return Vector(tgt) + d * Vector((math.cos(e_) * math.cos(a), math.cos(e_) * math.sin(a), math.sin(e_)))

    # stage B camera: fixed view direction, fitted to the interesting points, then low-pass filtered in time
    tb = np.arange(T_B, T_E + 1e-9, 1 / 30); V_EL, V_AZ = 40.0, -58.0
    fwd = -np.array(sph((0, 0, 0), 1, V_AZ, V_EL)); right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    hx, hy = math.tan(math.atan(18 / 45)) * 9 / 16, 18 / 45
    fit = []
    for t in tb:
        kap, s = kap_s(t); lo, hi = fit_range(t); ss = np.linspace(lo, hi, 60); c, n, _ = gm.curve(ss, kap); g, _ = gm.roller(s, kap)
        P = np.concatenate([c + n * 0.4, c - n * 1.3, g + 2.7 * np.stack([np.cos(np.linspace(0, 6.28, 16)), np.sin(np.linspace(0, 6.28, 16))], -1)]); P = np.concatenate([P, np.full((len(P), 1), 0.8)], 1)
        T = P.mean(0); D = 60.0
        for _ in range(25):
            q = P - T; z = D + q @ fwd; x, y = (q @ right) / z / hx, (q @ up) / z / hy
            D *= max((x.max() - x.min()) / 1.72, (y.max() - y.min()) / 0.86) ** 0.7
            T = T + right * (x.max() + x.min()) / 2 * hx * D * 0.8 + up * ((y.max() + y.min()) / 2 + 0.08) * hy * D * 0.8
        fit.append([*T, D])
    fit = np.array(fit); w = np.hanning(25); w /= w.sum(); pad = np.pad(fit, ((12, 12), (0, 0)), mode="edge"); fit = np.stack([np.convolve(pad[:, k], w, "valid") for k in range(4)], 1)

    def update(t):
        st = stage(t)
        if st != prev[0]:
            for k, obs in stages.items():
                for o in obs: o.hide_render = k != st
            prev[0] = st
            for i, (o, e0) in enumerate(zip(lamps, E0)): o.data.energy = e0 * {"A": (1, 1, 1, 1, 0, 0), "B": (1.4, 1.4, 0.4, 0.5, 0.55, 0.65), "C": (.12, .12, .12, .12, .12, 0)}[st][i]
        if st == "A":
            ph = math.radians(phi_deg(t)); a = math.pi / 2 + ph
            x = explode(t); BIG.location.z = 3.0 * x; BOLTS.location.z = 6.5 * x; ARM.location.z = 0.9 * x
            ARM.rotation_euler = (0, 0, ph); PL.location = (8 * math.cos(a), 8 * math.sin(a), 1.6 + 4.6 * x); PL.rotation_euler = (0, 0, 4 * ph)
            n = count(t) if t >= T_COUNT - 0.15 else 5
            for k, o in enumerate(nums):
                o.hide_render = k != n
                if k == n and 1 <= n <= 4:
                    u = t - T_COUNT - n * LAP / 4; p = 1 + 0.28 * math.exp(-7 * u) if u >= 0 else 1; o.scale = (p, p, 1)
            for k, s in enumerate(stamps): s.hide_render = not (T_COUNT + (k + 1) * LAP / 4 <= t < T_B)
            loc, tgt, lens, foc = cam_A(t)
        elif st == "B":
            kap, s = kap_s(t); rack.set(kap); g, psi = gm.roller(s, kap); PB.location = (g[0], g[1], 0.15); PB.rotation_euler = (0, 0, psi)
            f = [float(np.interp(t, tb, fit[:, k])) for k in range(4)]; tgt = Vector(f[:3]); loc = tgt - Vector(fwd) * f[3]; lens = 45; foc = Vector((g[0], g[1], 1))
        else:
            ph = math.radians(150 + 360 * (t - T_C) / 5.0); a = math.pi / 2 + ph
            EA.location = (8 * math.cos(a), 8 * math.sin(a), 3.6); EA.rotation_euler = (0, 0, 4 * ph)
            k = (t - T_C) / (T_G - T_C); tgt = Vector((0, 0, 2.8)); loc = sph(tgt, lerp(46, 52, smooth(k)), lerp(-125, -70, k), lerp(30, 50, smooth(k))); lens = 45; foc = EA.location.copy()
        if st == "A":                                            # digits always face the camera
            v = loc - tgt; zr = math.atan2(v.y, v.x) + math.pi / 2 if not T_COUNT - 0.15 <= t < T_B else 0.0
            for o in nums: o.rotation_euler = (0, 0, zr)
        cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens; cam.data.dof.focus_distance = (loc - foc).length
        if st == "B": cam.rotation_euler = Vector(fwd).to_track_quat("-Z", "Y").to_euler()

    def planet(t): a = math.radians(90 + phi_deg(t)); return Vector((8 * math.cos(a), 8 * math.sin(a), 2.8))

    def cam_A(t):
        c0 = Vector((0, 0, 1.6))
        if t < T_B:                                              # orbit down-low hook -> steep, fixed-direction counting view
            k = seg(t, 0.0, T_COUNT - 0.1); az = lerp(105, 270, k); el = lerp(33, 66, k ** 1.3); d = lerp(29, 53, max(k, 0.16 * seg(t, 0.1, 0.9)))
            if t > T_COUNT: d -= 2.0 * seg(t, T_COUNT, T_B)
            tgt = planet(t).lerp(c0, 0.36 + 0.64 * seg(t, 0.9, 3.0)); return sph(tgt, d, az, el), tgt, 45, planet(t)
        if t < T_C:                                              # fast 360 orbit with exploded view
            k = (t - T_E) / (T_C - T_E); tgt = Vector((0, 0, 1.8 + 1.8 * explode(t))); return sph(tgt, 52, 200 + 230 * k, 30), tgt, 45, Vector((0, 0, 3))
        k = (t - T_G) / (T_END - T_G); tgt = Vector((0, 0, 1.4)); return sph(tgt, lerp(46, 54, smooth(k)), 235 + 60 * k, lerp(26, 40, smooth(k))), tgt, 45, planet(t)
    return sc, update


if __name__ == "__main__":
    FONT = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf") if False else None
    still = sys.argv[1] == "still"; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    _scene = rk.scene
    def patched(**k):
        global FONT
        s = _scene(**k); FONT = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"); return s
    rk.scene = patched
    sc, update = build((540, 960), spp)
    if still:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), flush=True)
    else:
        for f in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{f:04d}.jpg"
            if os.path.exists(p): continue
            update(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
