"""UPHILL DOUBLE CONE — Campus Atlas Europe Instagram Reel, 24 Dec 2026 09:00. Real 3D, Blender Cycles 5.3.1.
Cone pose per frame from motion.state(t) (simulated rolling, geom.py); rails, pads and lines from the same geometry. Units: 1 = 1 cm.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np, bpy, bmesh
from mathutils import Vector
import realkit as rk
from geom import *
from motion import *
CYAN, VIOLET, EMERALD = (0.0, 0.78, 1.0), (0.42, 0.10, 0.98), (0.0, 0.91, 0.35)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
lerp = lambda a, b, k: a + (b - a) * k
V = Vector; PI = math.pi; TP = math.tan(PH); TT = math.tan(TH); TPS = math.tan(PSI)
XT = LC + 0.75                                   # tip-ball x (on the cone axis)
def emis(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = s; return m
def brushed(name, col, rough, scale):
    m = rk.material(name, col, 1.0, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = 3
    q = nt.nodes.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = rough - 0.07; q.inputs["To Max"].default_value = rough + 0.10
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0]); nt.links.new(n.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs["Roughness"]); return m
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def bevel(o, w, s=3): b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = s; b.limit_method = "ANGLE"
def rod(a, b, rad, m, v=40, parent=None):         # cylinder from point a to point b
    a, b = V(a), V(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=rad, depth=d.length, location=(a + b) / 2); o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); o.parent = parent; return o
def ball(c, rad, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=rad, location=c); o = bpy.context.active_object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = parent; return o
def box(size, loc, m, bev=0.2):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.scale = size; bpy.ops.object.transform_apply(scale=True); o.location = loc; o.data.materials.append(m); bevel(o, bev); return o
def lathe(name, prof, m, n=160, parent=None):     # surface of revolution about the x axis, prof = [(x, r)]
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for x, r in prof: rings.append([bm.verts.new((x, r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n))) for i in range(n)])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n): f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); return link(bpy.data.objects.new(name, me), parent)

def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.glossy_bounces = 3
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.09); ST = brushed("steel", (0.74, 0.75, 0.78), 0.25, (1.2, 40, 1.2))
    TI = brushed("titan", (0.36, 0.375, 0.41), 0.26, (40, 1.2, 1.2)); DK = rk.material("dark", (0.035, 0.035, 0.042), 0.85, 0.26)
    CE, VE, EE, WE = emis("ce", CYAN, 2.2), emis("ve", VIOLET, 2.4), emis("ee", EMERALD, 3.0), emis("we", (0.85, 0.9, 1.0), 1.4)
    RUB = rk.material("rub", (0.16, 0.05, 0.34), 0.0, 0.45)
    w = sc.world.node_tree; N = w.nodes.new; lp, gr, mx, tc, mp = N("ShaderNodeLightPath"), N("ShaderNodeTexGradient"), N("ShaderNodeMix"), N("ShaderNodeTexCoord"), N("ShaderNodeMapping")
    mx.data_type = "RGBA"; mp.inputs["Rotation"].default_value = (0, -PI / 2, 0); gr.gradient_type = "EASING"
    w.links.new(tc.outputs["Generated"], mp.inputs[0]); w.links.new(mp.outputs[0], gr.inputs[0])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1); cr.color_ramp.elements[1].color = (0.09, 0.11, 0.15, 1)
    w.links.new(gr.outputs[0], cr.inputs[0]); w.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"]); w.links.new(cr.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0, 0, 0, 1); w.links.new(mx.outputs[2], w.nodes["Background"].inputs[0])
    for (px, py, pz, rz) in ((-60, 0, 20, 0.0), (60, 20, 24, 0.0), (0, -70, 26, PI / 2), (0, 85, 20, PI / 2)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(px, py, pz)); pl = bpy.context.active_object; pl.scale = (5, 60, 1) if rz == 0 else (5, 60, 1)
        pl.rotation_euler = (0, PI / 2, rz); pl.data.materials.append(emis("sb", (0.9, 0.94, 1.0), 1.6)); pl.visible_camera = False; pl.visible_diffuse = False; pl.visible_shadow = False
    fl = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.10)); fl.scale = (12, 12, 1); fl.location = (0, 12, -12.4)
    # --- double cone (spins about its own x axis inside CN; CN carries the centre)
    CN = link(bpy.data.objects.new("CN", None)); SP = link(bpy.data.objects.new("SP", None), CN)
    xs = np.concatenate([np.linspace(-LC + 0.25, -0.35, 60), np.linspace(-0.3, 0.3, 9), np.linspace(0.35, LC - 0.25, 60)])
    prof = [(-LC, 0.0)] + [(x, R - max(abs(x), 0.0) * TPS - (0.03 * (1 - (abs(x) / 0.3) ** 2) if abs(x) < 0.3 else 0)) for x in xs] + [(LC, 0.0)]
    lathe("cone", prof, CH, 192, SP)
    rod((-0.12, 0, 0), (0.12, 0, 0), R - 0.02, VE, 128, SP)                         # violet equator band
    for k in range(4):                                                               # 4 cyan inlays along the slant: show the spin
        a = 2 * PI * k / 4 + PI / 4; c, s_ = math.cos(a), math.sin(a)
        for sg in (-1, 1):
            p0 = V((sg * 0.6, (R - 0.6 * TPS) * c, (R - 0.6 * TPS) * s_)); p1 = V((sg * (LC - 1.6), (R - (LC - 1.6) * TPS) * c, (R - (LC - 1.6) * TPS) * s_))
            o = rod(p0, p1, 0.075, CE, 10, SP); o.scale = (1, 1, 1)
    for sg in (-1, 1):
        rod((sg * (LC - 0.4), 0, 0), (sg * (XT - 0.2), 0, 0), 0.16, CH, 24, SP); ball((sg * XT, 0, 0), 0.36, EE, CN)
    # --- rails (axis lines through geom.rail), apex junction, far-end posts, base
    YA = -W0 / TP; YE = 33.0; apex = V((0, YA, YA * TT))
    for sg in (-1, 1): rod(apex, rail(YE, sg), RHO, TI, 48); ball(rail(YE, sg), RHO * 1.25, CH)
    ball(apex, 0.9, CH); rod(apex - V((0, 0, 0.4)), (0, YA, -11.0), 0.55, CH, 40)
    for sg in (-1, 1):
        p = V(rail(YE, sg)); rod(p - V((0, 0, 0.3)), (p.x, p.y, -11.0), 0.55, CH, 40); rod((p.x, p.y, -10.6), (p.x, p.y, -10.9), 1.2, CH, 40)
    box((27, 46, 1.2), (0, 12.8, -11.6), DK, 0.3); box((27.6, 0.12, 0.12), (0, -11.25, -11.0), CE, 0.03)
    rod((0, YA, -10.6), (0, YA, -10.9), 1.2, CH, 40)
    QP = stop_pad(0.5)
    for sg in (-1, 1): rod(rail(QP + 0.1, sg), rail(QP + 1.1, sg), RHO + 0.5, RUB, 40); rod(rail(QP + 0.1, sg), rail(QP + 0.18, sg), RHO + 0.53, VE, 40)
    # --- reference line (start height of the cone axis) and emerald trail of the tip ball, on the -x side
    ZR = zc(Y0); REF = rod((XT, -3.0, ZR), (XT, 31, ZR), 0.06, WE, 10)
    NQ = 52; e = np.linspace(Y0, Y1, NQ + 1); TR = [rod((XT, e[q], zc_i(e[q])), (XT, e[q + 1] + 0.02, zc_i(e[q + 1])), 0.11, EE, 10) for q in range(NQ)]
    # --- lights (back lights are kept off the mirror floor)
    def Lt(loc, en, size, col, tgt=(0, 12, 0)):
        o = rk.area_light(sc, loc, en, size, tgt); o.data.color = col; o.visible_camera = False; return o
    Lt((-40, -6, 26), 46000, 12, CYAN); Lt((42, 4, 22), 50000, 12, (0.60, 0.33, 1.0))
    Lt((10, -40, 44), 42000, 26, (1, 1, 1)); Lt((0, 14, 62), 30000, 30, (0.95, 0.97, 1)); Lt((-14, 58, 28), 30000, 22, (0.85, 0.93, 1)); Lt((44, 40, 12), 22000, 14, CYAN)
    st = Lt((-46, 12, 6), 9000, 5, (1, 1, 1)); st.data.shape = "RECTANGLE"; st.data.size_y = 44
    lc = bpy.data.collections.new("nofloor")
    for o in sc.collection.objects:
        if o.type == "MESH" and o is not fl and not o.name.startswith("Plane"): lc.objects.link(o)
    for o in sc.collection.objects:
        if o.type == "LIGHT" and o.location.y > 30: o.light_linking.receiver_collection = lc
    cam = rk.camera(sc, (0, -60, 0), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.dof.use_dof = True
    def polar(az, el, d, c):                     # az 0 = from the low end (-y), positive = from the +x side
        a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    def camera(t, y, z):
        i = shot(t); t0 = [0] + CUTS; t1 = CUTS + [DUR]; k = (t - t0[i]) / (t1[i] - t0[i]); ks = smooth(k)
        if i == 0: c = V((0, y + 1.0, z - 0.8)); return polar(lerp(62, 40, ks), lerp(9, 15, k), lerp(52, 46, ks), c), c, 40, c, 5
        if i == 1: c = V((0, 14.5, 0.6)); return polar(lerp(54, 60, k), 7, 92, c), c, 40, V((4, 14, 1.5)), 14
        if i == 2: c = V((0, 12.5, -0.5)); return polar(lerp(-12, 10, ks), lerp(40, 33, k), lerp(74, 66, ks), c), c, 40, V((0, y, z)), 10
        if i == 3:
            _, (cx, cq, cz), _ = contact(y); c = V((cx, cq, cz + 0.3)); return polar(lerp(150, 132, ks), lerp(26, 20, k), lerp(30, 26, ks), c), c, 50, c, 3.5
        if i == 4: c = V((XT - 3, lerp(12, 20, ks), lerp(ZR - 0.5, ZR - 0.9, ks))); return polar(lerp(48, 58, ks), 5, 46, c), c, 50, c, 5
        c = V((0, 13.5, 0.8)); return polar(lerp(48, -36, ks), lerp(17, 25, k), lerp(70, 66, ks), c), c, 40, V((0, y, z)), 10
    def update(t):
        y, z, rot, s = state(t); CN.location = (0, y, z); SP.rotation_euler = (-rot, 0, 0)
        i = shot(t); trail = i in (1, 4, 5); REF.hide_render = i not in (1, 4, 5)
        for q in range(NQ): TR[q].hide_render = not (trail and (e[q] + e[q + 1]) / 2 <= y + 0.05 and s > 0)
        loc, tgt, lens, foc, fs = camera(t, y, z); cam.location = loc; rk.look_at(cam, tgt); cam.data.lens = lens
        cam.data.dof.focus_distance = (loc - V(foc)).length; cam.data.dof.aperture_fstop = fs / 10
    return sc, update

if __name__ == "__main__":
    st = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 6; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "540x960").split("x")))
    sc, update = build(res, spp)
    if st:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); update(float(tt)); sc.render.filepath = f"{out}/s_{float(tt):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        step = int(sys.argv[6]) if len(sys.argv) > 6 else 1
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1, step):
            p = f"{out}/f_{fr:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS); sc.render.filepath = f"{out}/tmp_{os.getpid()}.jpg"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
