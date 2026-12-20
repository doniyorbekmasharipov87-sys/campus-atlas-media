"""Falling slinky — realistic 3D (Blender Cycles) driven by slinky_sim.py (real simulation, not faked).
Shots (screen time, 24 fps):  A 0-2.4 s hanging (sim t=0), camera arc · B 2.4-8.0 s release, 10x slow motion (sim 0 -> 0.56 s)
· C 8.0-17.5 s close-up of the bottom half, 30x slow motion (sim 0.13 -> 0.445 s).
usage: python3 scene_slinky.py SIM.npz OUTDIR F0 F1 [samples] [resx]"""
import sys, math, bpy, numpy as np
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
import realkit as rk
from mathutils import Vector

SIM, OUT, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 8
RX = int(sys.argv[6]) if len(sys.argv) > 6 else 540
FPS = 24
d = np.load(SIM); Z = d["z"]; HZ = float(d["hz"]); N = int(d["N"]); FLOOR = float(d["floor"])
TA, TB, TC = 2.4, 8.0, 17.5
def sim_t(t):
    if t < TA: return 0.0
    if t < TB: return (t - TA) / 10.0
    return 0.13 + (t - TB) / 30.0
def coils(ts):
    x = ts * HZ; i = min(int(x), len(Z) - 2); f = x - i
    return Z[i] * (1 - f) + Z[i + 1] * f

sc = rk.scene(res=(RX, RX * 16 // 9), samples=SPP, fps=FPS)
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.cycles.max_bounces, sc.cycles.glossy_bounces = 6, 4

chrome = rk.material("chrome", (0.90, 0.90, 0.92), metal=1.0, rough=0.12)
steel = rk.material("steel", (0.62, 0.63, 0.66), metal=1.0, rough=0.3)
orange = rk.material("orange", (0.55, 0.07, 0.0), metal=0.2, rough=0.35)
dark = rk.material("dark", (0.03, 0.03, 0.035), metal=0.6, rough=0.35)
gold = rk.material("gold", (1.0, 0.7, 0.25), metal=1.0, rough=0.2)
fl = rk.floor(rk.material("floor", (0.008, 0.008, 0.01), metal=0.0, rough=0.16)); fl.location.z = FLOOR - 0.0012

R, WIRE, PPT = 0.045, 0.0011, 18          # coil radius, wire radius, points per turn
cd = bpy.data.curves.new("slinky", "CURVE"); cd.dimensions = "3D"
cd.bevel_depth = WIRE; cd.bevel_resolution = 2; cd.use_fill_caps = True
sp = cd.splines.new("POLY"); NP = (N - 1) * PPT + 1; sp.points.add(NP - 1)
slinky = bpy.data.objects.new("slinky", cd); sc.collection.objects.link(slinky); cd.materials.append(chrome)
ANG = [2 * math.pi * j / PPT for j in range(NP)]

def set_coils(z):
    for j in range(NP):
        i, u = divmod(j, PPT)
        zz = z[i] if i >= N - 1 else z[i] + (z[i + 1] - z[i]) * u / PPT
        sp.points[j].co = (R * math.cos(ANG[j]), R * math.sin(ANG[j]), zz, 1)

def cyl(r, h, loc, m, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.active_object
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def box(sx, sy, sz, loc, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (sx, sy, sz)
    o.data.materials.append(m); b = o.modifiers.new("b", "BEVEL"); b.width = 0.003; b.segments = 2; return o

ZT = float(Z[0, 0])
# stand: base plate, upright, arm, two clamp jaws gripping the top coil
box(0.16, 0.12, 0.012, (0.30, 0.10, FLOOR + 0.012), dark)
cyl(0.012, ZT + 0.12 - FLOOR, (0.30, 0.10, (ZT + 0.12 + FLOOR) / 2), chrome)
cyl(0.010, 0.30, (0.15, 0.10, ZT + 0.09), chrome, rot=(0, math.pi / 2, 0))
cyl(0.022, 0.05, (0.30, 0.10, ZT + 0.09), orange, rot=(0, math.pi / 2, 0))
jawL = box(0.012, 0.03, 0.03, (R + 0.010, 0, ZT + 0.004), orange)
jawR = box(0.012, 0.03, 0.03, (R - 0.026, 0, ZT + 0.004), orange)
cyl(0.006, 0.09, (R - 0.008, 0.06, ZT + 0.05), chrome)

foc = bpy.data.objects.new("foc", None); sc.collection.objects.link(foc)
cam = rk.camera(sc, (0, -2.4, 1.2), (0, 0, 1.2), lens=35, dof_obj=foc, fstop=4.0)
def light(loc, e, size, col):
    L = bpy.data.lights.new("L", "AREA"); L.energy = e; L.size = size; L.color = col
    o = bpy.data.objects.new("L", L); sc.collection.objects.link(o); o.location = loc; return o
LT = [light((-1.0, -0.5, 1.5), 150, 0.5, (1.0, 0.45, 0.12)), light((0.9, -0.2, 1.2), 160, 0.5, (0.2, 0.55, 1.0)),
      light((0.0, -1.4, 2.4), 35, 1.0, (1, 1, 1)), light((0.2, 1.1, 1.4), 110, 1.0, (1, 0.95, 0.9))]
for o in LT: rk.look_at(o, (0, 0, ZT - 0.45))

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def setup(f):
    t = f / FPS; ts = sim_t(t); z = coils(ts); set_coils(z)
    rel = max(0.0, (t - TA) * 24)                       # frames since release: jaws snap open
    o = 0.03 * ease(rel / 3)
    jawL.location.x = R + 0.010 + o; jawR.location.x = R - 0.026 - o
    mid = 1.0
    if t < TA:                                           # A: arc from a low close look at the top coils to the full spring
        u = ease(t / TA); tgt = Vector((0, 0, ZT - 0.25 * (1 - u) - (ZT - mid) * u))
        dist = 0.9 + 1.1 * u; ang = math.radians(-35 + 25 * u); h = -0.25 * (1 - u)
        cam.location = tgt + Vector((dist * math.sin(ang), -dist * math.cos(ang), h)); foc.location = tgt
    elif t < TB:                                         # B: full view, slow drift
        u = (t - TA) / (TB - TA); tgt = Vector((0, 0, 1.0 - 0.04 * u))
        dist = 2.0 - 0.1 * u; ang = math.radians(-10 + 8 * u)
        cam.location = tgt + Vector((dist * math.sin(ang), -dist * math.cos(ang), 0.05)); foc.location = Vector((0, 0, float(z[-1]) + 0.2))
    else:                                                # C: close-up on the bottom coil (it hangs still, then the wave hits)
        u = (t - TB) / (TC - TB); zb0 = float(z[-1])      # follow the bottom coil (still until the wave arrives, then down to the floor)
        tgt = Vector((0, 0, zb0 + 0.17))
        dist = 0.95 - 0.12 * u; ang = math.radians(28 - 10 * u)
        cam.location = tgt + Vector((dist * math.sin(ang), -dist * math.cos(ang), -0.10)); foc.location = Vector((0, 0, zb0 + 0.04))
    rk.look_at(cam, cam.location + (tgt - cam.location))

if __name__ == "__main__":
    import os, time
    os.makedirs(OUT, exist_ok=True)
    for f in range(F0, F1 + 1):
        if os.path.exists(f"{OUT}/f_{f:04d}.jpg"): continue
        setup(f); sc.frame_set(f); sc.render.filepath = f"{OUT}/f_{f:04d}.jpg"
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("frame", f, round(time.time() - t0, 1), flush=True)
