"""Gear train 10^12 : 1 — realistic 3D (Blender Cycles) for YT 20 Dec 2026 (ANTI-BORING protocol).
Motor pinion (axle 0, 10 teeth) turns 1 rev/s; 12 compound axles, each a 100-tooth gear + a 10-tooth pinion (module 0.01).
Axle k turns at (-1/10)^k rev/s exactly (kinematics computed, not faked). Gear 12: 1 turn per 10^12 s = 31 688 years.
usage: python3 scene_gear_train.py OUTDIR F0 F1 [samples]"""
import sys, math, bpy, bmesh
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
import realkit as rk
from mathutils import Vector

OUT, F0, F1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 8
FPS = 24
sc = rk.scene(res=(540, 960), samples=SPP, fps=FPS)
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass

steel = rk.material("steel", (0.78, 0.79, 0.81), metal=1.0, rough=0.24)
chrome = rk.material("chrome", (0.92, 0.92, 0.94), metal=1.0, rough=0.08)
brass = rk.material("brass", (1.0, 0.66, 0.30), metal=1.0, rough=0.2)
orange = rk.material("orange", (0.85, 0.17, 0.01), metal=0.15, rough=0.3)
teal = rk.material("teal", (0.02, 0.38, 0.48), metal=0.3, rough=0.25)
dark = rk.material("dark", (0.03, 0.03, 0.035), metal=0.7, rough=0.3)
rk.floor(rk.material("floor", (0.008, 0.008, 0.01), metal=0.0, rough=0.14))

M = 0.01; STEP = 0.55; NAX = 13
ANG = [math.radians(22 if k % 2 == 0 else -22) for k in range(NAX)]
P = [Vector((0, 0))]
for k in range(1, NAX):
    P.append(P[-1] + STEP * Vector((math.cos(ANG[k]), math.sin(ANG[k]))))
Z = lambda k: 0.30 + 0.1 * k          # plane of gear k (pinion k sits on plane k+1)


def gear_mesh(name, n, thick, r_in=None, mat=steel):
    r = n * M / 2; ra, rr = r + M, r - 1.25 * M
    pts = []
    for i in range(n):
        a0 = 2 * math.pi * i / n; p = 2 * math.pi / n
        for da, rad in ((-0.30, rr), (-0.17, ra), (0.17, ra), (0.30, rr)):
            pts.append((rad * math.cos(a0 + da * p), rad * math.sin(a0 + da * p)))
    bm = bmesh.new()
    top = [bm.verts.new((x, y, thick / 2)) for x, y in pts]
    bot = [bm.verts.new((x, y, -thick / 2)) for x, y in pts]
    N = len(pts)
    if r_in is None:
        bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    else:
        it = [bm.verts.new((r_in * math.cos(2 * math.pi * j / N), r_in * math.sin(2 * math.pi * j / N), thick / 2)) for j in range(N)]
        ib = [bm.verts.new((v.co.x, v.co.y, -thick / 2)) for v in it]
        for j in range(N):
            jn = (j + 1) % N
            bm.faces.new((top[j], top[jn], it[jn], it[j])); bm.faces.new((bot[jn], bot[j], ib[j], ib[jn]))
            bm.faces.new((it[j], it[jn], ib[jn], ib[j]))
    for j in range(N):
        jn = (j + 1) % N; bm.faces.new((top[jn], top[j], bot[j], bot[jn]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat)
    b = o.modifiers.new("b", "BEVEL"); b.width = 0.0025; b.segments = 1; b.limit_method = "ANGLE"
    return o


def cyl(r, h, loc, m, v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc); o = bpy.context.active_object
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o


def box(sx, sy, sz, loc, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (sx, sy, sz)
    o.data.materials.append(m); return o


rot = []   # (object, axle, offset)
for k in range(NAX):
    x, y = P[k]
    if k >= 1:   # big gear: rim + spokes + hub, all parented to an empty that rotates
        e = bpy.data.objects.new(f"g{k}", None); sc.collection.objects.link(e); e.location = (x, y, Z(k))
        rim = gear_mesh(f"rim{k}", 100, 0.035, r_in=0.40); rim.parent = e
        for s in range(6):
            a = s * math.pi / 3
            sp = box(0.185, 0.018, 0.012, (0, 0, 0), steel); sp.parent = e
            sp.location = (0.235 * math.cos(a), 0.235 * math.sin(a), 0); sp.rotation_euler = (0, 0, a)
        hub = cyl(0.07, 0.05, (0, 0, 0), orange if k % 2 else teal); hub.parent = e
        for s in range(6):
            a = s * math.pi / 3 + 0.3
            bolt = cyl(0.009, 0.012, (0.045 * math.cos(a), 0.045 * math.sin(a), 0.03), chrome, v=6); bolt.parent = e
        phi = math.atan2(*(P[k] - P[k - 1]).yx)
        rot.append((e, k, phi + math.pi - math.radians(1.8)))
    top = Z(k + 1) + 0.03 if k < NAX - 1 else Z(k) + 0.04
    cyl(0.018, top, (x, y, top / 2), chrome, v=24)                        # shaft from the floor
    cyl(0.06, 0.03, (x, y, 0.015), dark)                                  # foot
    if k < NAX - 1:
        pin = gear_mesh(f"p{k}", 10, 0.06, mat=brass); pin.location = (x, y, Z(k + 1))
        phi = math.atan2(*(P[k + 1] - P[k]).yx)
        rot.append((pin, k, phi))

mot = cyl(0.17, Z(1) - 0.12, (0, 0, (Z(1) - 0.12) / 2 + 0.02), orange, v=64)  # motor
cyl(0.175, 0.02, (0, 0, Z(1) - 0.09), chrome, v=64)

# camera rig: focus point travels along the train; lights ride with the camera
foc = bpy.data.objects.new("foc", None); sc.collection.objects.link(foc)
cam = rk.camera(sc, (0, -2, 1), (0, 0, 0.5), lens=32, dof_obj=foc, fstop=2.2)
def light(off, e, size, col):
    L = bpy.data.lights.new("L", "AREA"); L.energy = e; L.size = size; L.color = col
    o = bpy.data.objects.new("L", L); sc.collection.objects.link(o); return o, Vector(off)
LIGHTS = [light((-1.6, -0.5, 0.6), 120, 0.5, (1.0, 0.42, 0.08)), light((1.4, 0.4, 0.5), 140, 0.5, (0.15, 0.5, 1.0)),
          light((0.3, -1.6, 1.8), 70, 1.0, (1, 1, 1)), light((0.5, 1.4, 1.4), 60, 1.2, (1, 0.9, 0.8))]

# focus keyframes (time s -> axle index, fractional), measured against the voice cues
KEYS = [(0.0, 0.25), (2.6, 0.9), (7.1, 4.0), (9.6, 5.2), (11.3, 12.0), (18.6, 12.0)]
def ease(u): return u * u * (3 - 2 * u)
def axle_at(t):
    for (t0, a0), (t1, a1) in zip(KEYS, KEYS[1:]):
        if t <= t1: return a0 + (a1 - a0) * ease((t - t0) / (t1 - t0))
    return KEYS[-1][1]
def point(a):
    k = min(int(a), NAX - 2); f = a - k
    p = P[k].lerp(P[k + 1], f); return Vector((p.x, p.y, Z(k) * (1 - f) + Z(k + 1) * f))


def setup(f):
    t = f / FPS
    for o, k, off in rot:
        o.rotation_euler = (0, 0, off + 2 * math.pi * t * (-0.1) ** k)
    a = axle_at(t); fp = point(a)
    hold = max(0.0, t - 11.3)
    dist = 1.2 - 0.03 * hold                       # slow push-in on the last gear
    foc.location = fp
    cam.location = fp + Vector((-0.55, -1.25, 0.62)) * dist
    rk.look_at(cam, fp + Vector((0.28, 0.05, -0.02)))
    for o, off in LIGHTS:
        o.location = fp + off; rk.look_at(o, fp)


if __name__ == "__main__":
    import os, time
    os.makedirs(OUT, exist_ok=True)
    for f in range(F0, F1 + 1):
        if os.path.exists(f"{OUT}/f_{f:04d}.jpg"): continue
        setup(f); sc.frame_set(f); sc.render.filepath = f"{OUT}/f_{f:04d}.jpg"
        t = time.time(); bpy.ops.render.render(write_still=True); print("frame", f, round(time.time() - t, 1), flush=True)
