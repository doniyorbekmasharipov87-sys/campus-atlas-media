"""IG-020 V2 (seat belt, owner-approved concept frames 29.12): Blender preview stills of the mechanism part — the B-pillar of a
car with a clear window in the trim showing the retractor (spool + webbing roll, steel frame, ratchet ring, pawl, inertia disc,
ball sensor) as in the owner-approved frame CAE_Seatbelt_Realistic_3D_Concept.png. People shots will come from Runway
(owner decision 29.12 ~23:00). Reuses the IG-020 retractor model (ig_IG-020/scene.py) and adds the car interior around it.
python3 preview.py OUT t1,t2,...  (shot = 'wide' | 'macro' | 'lock' chosen per still)"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); IG = os.path.join(HERE, "..", "ig_IG-020")
sys.path[:0] = [IG, os.path.join(HERE, "..")]
import numpy as np
import bpy
import scene as S
from motion import *
from mathutils import Vector as V, Matrix

PILLAR_Y = -0.062                     # front face of the B-pillar trim (the retractor sits behind it)
WIN = (-0.050, 0.055, -0.062, 0.070)  # clear window in the trim: x0, x1, z0, z1
UPPER_Z = 0.36                        # upper belt outlet in the trim


def hexcol(h): return S.hexcol(h)


def mat_clear():
    m = bpy.data.materials.new("clear"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.94, 0.95, 1); b.inputs["Roughness"].default_value = 0.04
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.49; b.inputs["Alpha"].default_value = 1.0
    return m


def build_car(Mt):
    trim = S.mat("trim", "#3C3F43", 0.0, 0.62, bump=0.25, bscale=1800, bdist=0.0002)
    trim2 = S.mat("trim2", "#2F3236", 0.0, 0.58, bump=0.2, bscale=1500, bdist=0.0002)
    beige = S.mat("beige", "#C9B9A0", 0.0, 0.70, bump=0.3, bscale=900, bdist=0.0003)
    silver = S.mat("silver", "#A3A9AD", 0.85, 0.40)
    # B-pillar trim with a rounded clear window (boolean cut), clear panel in the opening
    pil = S.slab("pillar", S.rrect(0.20, 1.10, 0.03, 8, 0.004, 0.28), PILLAR_Y - 0.010, PILLAR_Y, trim, 0.004)
    hole = S.slab("hole", S.rrect(WIN[1] - WIN[0], WIN[3] - WIN[2], 0.012, 8, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2), PILLAR_Y - 0.03, PILLAR_Y + 0.02, trim)
    hole.hide_render = True; hole.hide_viewport = True
    bo = pil.modifiers.new("win", "BOOLEAN"); bo.object = hole; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
    S.box("cavity", 0.004, 0.040, 0.0, 0.17, 0.012, 0.30, trim2, 0.004)
    for sx in (-1, 1): S.box(f"cavwall{sx}", 0.004 + sx * 0.082, -0.012, 0.0, 0.006, 0.10, 0.30, trim2, 0.002)
    S.slab("clearpanel", S.rrect(WIN[1] - WIN[0] + 0.004, WIN[3] - WIN[2] + 0.004, 0.014, 8, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2), PILLAR_Y - 0.0085, PILLAR_Y - 0.0055, mat_clear(), 0.001)
    # bevelled frame around the window and the upper outlet bezel
    S.ring_solid("winframe", S.rrect(WIN[1] - WIN[0] + 0.012, WIN[3] - WIN[2] + 0.012, 0.016, 8, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2)[::-1][::-1],
                 S.rrect(WIN[1] - WIN[0] + 0.002, WIN[3] - WIN[2] + 0.002, 0.013, 8, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2), PILLAR_Y - 0.013, PILLAR_Y - 0.010, trim2, 0.0008)
    S.box("outlet", -0.026, PILLAR_Y - 0.016, UPPER_Z, 0.074, 0.014, 0.030, trim2, 0.006, 4)
    S.box("outlet_in", -0.026, PILLAR_Y - 0.0235, UPPER_Z, 0.056, 0.002, 0.008, Mt["dark"], 0.001)
    S.box("upperpanel", 0.004, PILLAR_Y - 0.012, UPPER_Z + 0.03, 0.15, 0.006, 0.20, trim, 0.012, 4)
    # front door (left of the pillar, same plane): lower panel, beige insert, armrest, silver handle; window above
    S.box("door", -0.48, PILLAR_Y + 0.02, -0.06, 0.74, 0.03, 0.62, trim, 0.01, 3)
    S.box("insert", -0.40, PILLAR_Y - 0.002, -0.10, 0.48, 0.016, 0.20, beige, 0.01, 3)
    S.box("arm", -0.38, PILLAR_Y - 0.05, -0.22, 0.50, 0.09, 0.05, trim2, 0.015, 4)
    S.box("handlecup", -0.22, PILLAR_Y - 0.004, 0.09, 0.15, 0.012, 0.05, trim2, 0.012, 3)
    S.box("handle", -0.22, PILLAR_Y - 0.016, 0.10, 0.13, 0.012, 0.016, silver, 0.006, 3)
    S.box("sill", -0.48, PILLAR_Y + 0.02, 0.26, 0.74, 0.05, 0.02, trim2, 0.005)
    S.box("roofrail", -0.3, PILLAR_Y + 0.02, 0.88, 1.2, 0.06, 0.05, trim, 0.01)
    # outside: low sun, pine trees, road (out of focus)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 20, -0.9)); g = bpy.context.active_object; g.data.materials.append(S.mat("ground", "#5E6B4A", 0.0, 0.9))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-2.0, 12, -0.89)); r = bpy.context.active_object; r.scale = (2.5, 30, 1); r.rotation_euler = (0, 0, 0.35); r.data.materials.append(S.mat("road", "#4A4C4F", 0.0, 0.8))
    bark = S.mat("bark", "#5A4030", 0.0, 0.85); nee = S.mat("needles", "#2F4A2E", 0.0, 0.9)
    rng = np.random.default_rng(3)
    for k in range(34):
        x = rng.uniform(-14, 9); y = rng.uniform(5, 26); h = rng.uniform(9, 16)
        if abs(x + 2.0 - (y - 12) * math.tan(0.35)) < 2.5: continue
        S.cyl(f"trunk{k}", rng.uniform(0.15, 0.25), h, (x, y, -0.9 + h / 2), (0, 0, 0), bark, 10)
        for j in range(3):
            bpy.ops.mesh.primitive_cone_add(radius1=rng.uniform(1.0, 1.8) * (1 - 0.25 * j), depth=rng.uniform(2.5, 3.5), location=(x, y, -0.9 + h - 1.2 - j * 1.6), vertices=10)
            bpy.context.active_object.data.materials.append(nee)
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.5; sun.color = (1.0, 0.78, 0.52); sun.angle = math.radians(2)
    so = bpy.data.objects.new("sun", sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(84), 0, math.radians(200))
    w = bpy.context.scene.world.node_tree; bgn = w.nodes["Background"]
    sky = w.nodes.new("ShaderNodeTexGradient"); tc = w.nodes.new("ShaderNodeTexCoord"); mp = w.nodes.new("ShaderNodeMapping"); cr = w.nodes.new("ShaderNodeValToRGB")
    mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
    w.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); w.links.new(mp.outputs["Vector"], sky.inputs["Vector"]); w.links.new(sky.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (1.0, 0.80, 0.55, 1); cr.color_ramp.elements[1].color = (0.55, 0.68, 0.85, 1); w.links.new(cr.outputs["Color"], bgn.inputs[0]); bgn.inputs[1].default_value = 1.0


def run(out, shots):
    sc, update, extra = S.build((1080, 1920), 4)
    Mt = {m.name: m for m in bpy.data.materials}; Mt["dark"] = bpy.data.materials["plast"]
    for n in ("panel",): bpy.data.objects[n].hide_render = True
    build_car(Mt)
    sc.cycles.samples = 8; sc.cycles.transmission_bounces = 4; sc.cycles.max_bounces = 6
    cam = extra["cam"]; web = bpy.data.objects["web"]
    os.makedirs(out, exist_ok=True)
    for name, t, cam_loc, tgt, lens, latch_pull in shots:
        f = int(round(t * FPS)); update(t, f)
        for n in ("cover", "bezel", "cov_inset", "cov_cap", "cscrew0", "cscrew1") + tuple(f"cov_rib{k}" for k in range(4)):
            if n in bpy.data.objects: bpy.data.objects[n].hide_render = True
        # belt: from the roll up through the guide to the upper outlet, then out of the trim diagonally towards the camera-left
        s = state(t); R = coil_r(s["pay"]); gx, gz = GUIDE
        tx, tz = S.tangent_left(R, gx, gz)
        # strip lies in the xz plane at y=0; the outer part is a separate bent strip
        path = S.resample([(tx, tz), (gx, gz), (gx, UPPER_Z)], 90); bpy.data.objects["web"].data  # keep topology
        strip = [o for o in bpy.data.objects if o.name == "web"][0]
        # rebuild with the Strip helper of the scene (same object): use its 'set' through a fresh Strip wrapper
        _set_strip(strip, path, -s["pay"])
        _outer_belt(latch_pull)
        cam.location = cam_loc; d_ = V(tgt) - V(cam_loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc_ = zc_.cross(xc)
        cam.rotation_quaternion = Matrix((xc, yc_, zc_)).transposed().to_quaternion(); cam.data.lens = lens
        cam.data.dof.focus_distance = d_.length; cam.data.dof.aperture_fstop = 5.6
        k_ = max(0.25, d_.length / 0.55)
        for o, off, e, sz in zip([o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA"], (V((-0.9, -1.1, 1.0)), V((1.2, -0.9, 0.3)), V((0.3, 1.1, 0.9))), (60, 24, 30), (1.2, 1.5, 0.8)):
            o.location = V(tgt) + off * k_; S.rk.look_at(o, tgt); o.data.size = sz * k_; o.data.energy = e * k_ * k_ * 0.8
        sc.frame_set(f); sc.render.filepath = f"{out}/{name}.png"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
        print("still", name, flush=True)


_ST = {}


def _set_strip(obj, pts, u0):
    P = np.array(pts); n = len(P)
    d = np.gradient(P, axis=0); d /= (np.linalg.norm(d, axis=1)[:, None] + 1e-12); nrm = np.stack([d[:, 1], -d[:, 0]], 1)
    co = np.zeros((n, 4, 3)); hw = WW / 2; ht = TW / 2
    for k, (yy, oo) in enumerate(((-hw, ht), (hw, ht), (hw, -ht), (-hw, -ht))):
        co[:, k, 0] = P[:, 0] + nrm[:, 0] * oo; co[:, k, 1] = yy; co[:, k, 2] = P[:, 1] + nrm[:, 1] * oo
    obj.data.vertices.foreach_set("co", co.ravel()); obj.data.update()


def _outer_belt(pull):
    """the belt leaving the upper outlet: straight strip from the outlet towards the camera-left, latch plate at its end"""
    a = V((-0.026, PILLAR_Y - 0.020, UPPER_Z)); b = V((-0.026 - 0.22 * pull, PILLAR_Y - 0.26 * pull, UPPER_Z - 0.30 * pull))
    L = (b - a).length
    if "outer" not in bpy.data.objects:
        st = S.Strip("outer", 40, bpy.data.materials["webbing"]); _ST["outer"] = st
    st = _ST["outer"]; n = st.n
    st.set([(0.0, -L * k / (n - 1)) for k in range(n)], 0.0)        # local: along -z, width along y
    ax = (b - a).normalized(); wdir = V((1, 0, 0)).cross(ax); wdir = (wdir if wdir.length > 1e-6 else V((0, 1, 0))).normalized()
    if wdir.y < 0: wdir = -wdir
    nrm = ax.cross(wdir).normalized()
    # local axes: x -> nrm (thickness), y -> wdir (width), z -> -ax (length runs along -z)
    m3 = Matrix((nrm, wdir, -ax)).transposed()
    st.o.matrix_world = Matrix.Translation(a) @ m3.to_4x4()
    if "latch" in bpy.data.objects:
        lt = bpy.data.objects["latch"]
        lt.matrix_world = Matrix.Translation(b) @ Matrix((nrm, wdir, -ax)).transposed().to_4x4() @ Matrix.Rotation(math.pi, 4, "X")


if __name__ == "__main__":
    out = sys.argv[1]
    shots = [
        ("p1_wide", 11.0, (-0.36, -0.60, 0.30), (-0.07, -0.08, 0.17), 26, 1.0),
        ("p2_window", 18.0, (-0.16, -0.30, 0.07), (-0.004, -0.03, 0.004), 40, 1.0),
        ("p3_lock", 24.4, (-0.07, -0.19, 0.04), (0.002, -0.034, 0.006), 50, 1.0),
    ]
    run(out, shots)
