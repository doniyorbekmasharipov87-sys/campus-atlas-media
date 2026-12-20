"""realkit — realistic 3D (Blender Cycles, CPU) for the ANTI-BORING protocol (owner order 20 Dec 2026 12:54).
Install once per session:  pip download bpy==5.3.1 --no-deps -d /tmp/bpydl && pip install --break-system-packages /tmp/bpydl/bpy-*.whl
Measured on this 2-core server (20 Dec): 540x960, 8 spp adaptive + OpenImageDenoise, bounces 4/2/4/1 -> ~7.7 s per frame
(metal gears + glass sphere + 3 area lights). 18 s at 24 fps = 432 frames = ~55 min. 32 spp = 21 s/frame (too slow).
EEVEE on CPU (llvmpipe) = 47 s/frame -> never use. Upscale to 1080x1920 with ffmpeg lanczos after rendering.
Render in chunks (frame_start/frame_end) of <= 9 min per shell call; JPEG q95 frames; check stills before encoding.
Rigid-body physics works headless: bpy.ops.ptcache.bake_all(bake=True) before rendering. Log collision events for SFX."""
import bpy, math
from mathutils import Vector


def scene(res=(540, 960), samples=8, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.max_bounces, sc.cycles.glossy_bounces, sc.cycles.transmission_bounces, sc.cycles.diffuse_bounces = 4, 2, 4, 1
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.fps = fps
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    return sc


def material(name, col, metal=1.0, rough=0.2, trans=0.0, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1) if len(col) == 3 else col
    b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = ior
    return m

STEEL = dict(col=(0.80, 0.80, 0.82), metal=1.0, rough=0.18)
BRASS = dict(col=(1.0, 0.62, 0.25), metal=1.0, rough=0.22)
COPPER = dict(col=(0.95, 0.45, 0.30), metal=1.0, rough=0.25)
GLASS = dict(col=(1, 1, 1), metal=0.0, rough=0.0, trans=1.0, ior=1.5)
FLOOR = dict(col=(0.02, 0.02, 0.025), metal=0.0, rough=0.12)   # glossy black floor -> reflections


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area_light(sc, loc, energy, size, target=(0, 0, 0.5)):
    L = bpy.data.lights.new("L", "AREA"); L.energy = energy; L.size = size
    o = bpy.data.objects.new("L", L); sc.collection.objects.link(o); o.location = loc; look_at(o, target)
    return o


def three_point(sc, target=(0, 0, 0.5)):
    return [area_light(sc, (2, -2, 3), 600, 2, target), area_light(sc, (-3, -1, 2), 250, 3, target), area_light(sc, (0, 3, 2.5), 400, 1.5, target)]


def camera(sc, loc, target, lens=50, dof_obj=None, fstop=2.8):
    c = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(c); sc.camera = c
    c.data.lens = lens; c.location = loc; look_at(c, target)
    if dof_obj is not None:
        c.data.dof.use_dof = True; c.data.dof.focus_object = dof_obj; c.data.dof.aperture_fstop = fstop
    return c


def floor(m):
    bpy.ops.mesh.primitive_plane_add(size=40); p = bpy.context.active_object; p.data.materials.append(m); return p


def render_range(sc, out_dir, f0, f1):
    """Render frames f0..f1 to out_dir/f_####.jpg (call repeatedly in <= 9-minute chunks)."""
    for f in range(f0, f1 + 1):
        sc.frame_set(f); sc.render.filepath = f"{out_dir}/f_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
