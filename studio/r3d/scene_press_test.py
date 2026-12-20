import sys, math, bpy
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
import realkit as rk
sc = rk.scene(res=(540, 960), samples=int(sys.argv[1]) if len(sys.argv) > 1 else 16)
orange = rk.material("orange", (0.8, 0.16, 0.01), metal=0.2, rough=0.32)     # painted machine
chrome = rk.material("chrome", (0.9, 0.9, 0.92), metal=1.0, rough=0.08)
brushed = rk.material("brushed", (0.75, 0.76, 0.78), metal=1.0, rough=0.3)
ballm = rk.material("ball", (0.85, 0.85, 0.87), metal=1.0, rough=0.1)
dark = rk.material("dark", (0.03, 0.03, 0.035), metal=0.6, rough=0.35)
def cyl(r, h, loc, m, v=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc); o = bpy.context.active_object
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); b = o.modifiers.new("b", "BEVEL"); b.width = 0.01; b.segments = 3; o.modifiers.new("w", "WEIGHTED_NORMAL"); return o
def box(sx, sy, sz, loc, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m); b = o.modifiers.new("b", "BEVEL"); b.width = 0.015; b.segments = 3; return o
box(1.6, 0.9, 0.12, (0, 0, 0.12), dark)                 # base plate
cyl(0.95, 0.16, (0, 0, 0.32), brushed)                  # anvil
for x in (-1.25, 1.25): cyl(0.16, 2.6, (x, 0, 1.5), chrome)   # columns
box(1.6, 0.6, 0.25, (0, 0, 2.85), orange)               # crown
cyl(0.62, 0.55, (0, 0, 2.35), orange)                   # ram
cyl(0.55, 0.06, (0, 0, 2.05), chrome)                   # ram face
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(0, 0, 0.82), segments=96, ring_count=48)
b = bpy.context.active_object; bpy.ops.object.shade_smooth(); b.data.materials.append(ballm)
rk.floor(rk.material("floor", (0.01, 0.01, 0.012), metal=0.0, rough=0.15))
def light(loc, e, size, col):
    o = rk.area_light(sc, loc, e, size, target=(0, 0, 1.1)); o.data.color = col; return o
light((-2.4, -0.9, 1.6), 260, 0.6, (1.0, 0.42, 0.08))    # orange rim left
light((2.4, -0.9, 1.3), 260, 0.6, (0.15, 0.5, 1.0))     # blue rim right
light((0.6, -2.8, 4.2), 120, 1.2, (1, 1, 1)); light((0, 1.8, 3.0), 150, 2.0, (1, 0.9, 0.8))              # soft key
cam = rk.camera(sc, (0, -6.4, 1.45), (0, 0, 1.45), lens=40, dof_obj=b, fstop=4.0)
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.render.filepath = "press_test.jpg"
import time; t = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time() - t, 1), "s")
