"""HOW DOES A TINY BALL CONTROL THE INK IN A BALLPOINT PEN? Campus Atlas Instagram Reel IG-024. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). Units = millimetres. A generic hexagonal stick pen (no brand) writes on ruled
paper; the camera pushes in to the 1.0 mm tungsten-carbide ball; the camera-side half of barrel, refill tube, brass tip and ink
paste slides away (cutaway) and shows the ball in its socket under the rolled-in rim with the ink paste on its back; the ball rolls
(without slipping, quaternion integrated in motion.py) and carries an ink film on its leading side down to the paper, where the
line appears exactly behind the contact point. Then the cutaway closes, the pen lifts and turns tip-up.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix, Quaternion


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.003):
    m = rk.material(n, hexcol(h), metal, r)
    if bump:
        N, L, b = nodes(m); nz = N.new("ShaderNodeTexNoise"); bp = N.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 6
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def lathe_half(name, prof, segs, a0, m, parent, smooth_side=True, mcut=None, full=False):
    """surface of revolution of the CLOSED profile loop prof [(r, z), ...] over angles a0 .. a0 + pi (segs = steps for a full turn),
    closed by two cap faces in the cut plane (y = 0 in pen-local coordinates) -> a solid half for the cutaway"""
    n = max(1, segs // 2) if not full else segs; bm = bmesh.new(); rings = []
    for k in range(n + 1):
        a = a0 + (2 * math.pi if full else math.pi) * k / n
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    P = len(prof)
    for k in range(n):
        A, B = rings[k], rings[k + 1]
        for i in range(P):
            j = (i + 1) % P
            if prof[i][0] < 1e-7 and prof[j][0] < 1e-7: continue
            q = [A[i], A[j], B[j], B[i]]
            try: bm.faces.new(q)
            except ValueError: pass
    capf = []
    for ring in ((rings[0], rings[-1]) if not full else ()):
        try: capf.append(bm.faces.new(ring))
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:                         # cut-plane edges stay sharp (no shading seam where the halves meet)
        fs = e.link_faces
        if len(fs) == 2 and (abs(fs[0].normal.y) > 0.999) != (abs(fs[1].normal.y) > 0.999): e.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = smooth_side and abs(p.normal.y) < 0.999
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m); o.parent = parent
    if mcut is not None:
        o.data.materials.append(mcut)
        for p in o.data.polygons:
            if abs(p.normal.y) > 0.999: p.material_index = 1
    return o


def sphere_arc(r, z0, z1, n):
    """points (r_, z) on a sphere of radius r from height z0 to z1"""
    return [(math.sqrt(max(0.0, r * r - z * z)), z) for z in np.linspace(z0, z1, n)]


# ---------------- profiles (pen local: origin = ball centre, z up the pen), closed loops
def brass_profile():
    outer = [(LIP_RO, LIP_Z), (0.80, 1.5), (1.15, 4.0), (1.15, 7.0), (0.78, 7.0), (0.78, 9.5), (0.55, 9.5), (0.55, 7.0), (0.26, 2.0)]
    zc = math.sqrt(0.505 ** 2 - 0.26 ** 2)                    # top of the spherical seat (r = 0.26)
    inner = sphere_arc(0.505, zc, 0.0, 10) + sphere_arc(0.505, 0.0, LIP_Z, 8)[1:]
    inner[-1] = (LIP_RI, LIP_Z)
    return outer + [(0.26, zc)] + inner[1:]


def ink_profile():
    zc = math.sqrt(0.501 ** 2 - 0.26 ** 2)
    cap = [(0.0, 0.501)] + sphere_arc(0.501, 0.47, zc, 6)
    return cap + [(0.26, 2.0), (0.55, 7.0), (0.55, 9.5), (0.80, 9.5), (0.80, 85.0), (0.0, 85.0)]


TUBE = [(0.80, 7.0), (1.50, 7.0), (1.50, 126.0), (0.80, 126.0)]
CONE = [(1.75, 5.0), (3.25, 20.0), (1.60, 20.0), (1.60, 7.0), (1.17, 7.0), (1.17, 5.0)]
BODY = [(3.70, 20.0), (3.70, 137.0), (1.60, 137.0), (1.60, 20.0)]
PLUG = [(0.0, 126.5), (1.58, 126.5), (1.58, 137.0), (3.05, 137.0), (3.05, 141.5), (2.7, 142.6), (0.0, 142.8)]


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.denoising_prefilter = "NONE"   # ACCURATE prefilter costs ~8 s/frame on 2 cores; measured visually equal on the ball macro
    try: sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception: pass
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.85
    rk.material("tmp", (0.5, 0.5, 0.5), 0, 0.5)

    # ---- paper: off-white, fibre bump, faint ruled lines every 8 mm (object coords = mm)
    pm = mat("paper", "#EEEBE2", 0.0, 0.70); N, L, b = nodes(pm)
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = 4.0 + 400.0; L.new(sep.outputs["Y"], ad.inputs[0])
    md = N.new("ShaderNodeMath"); md.operation = "MODULO"; md.inputs[1].default_value = 8.0; L.new(ad.outputs[0], md.inputs[0])
    df = N.new("ShaderNodeMath"); df.operation = "ABSOLUTE"; sb = N.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = 4.0
    L.new(md.outputs[0], sb.inputs[0]); L.new(sb.outputs[0], df.inputs[0])
    ln = N.new("ShaderNodeMapRange"); ln.inputs["From Min"].default_value = 3.80; ln.inputs["From Max"].default_value = 3.92; L.new(df.outputs[0], ln.inputs["Value"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs["A"].default_value = (*hexcol("#EEEBE2"), 1); c1.inputs["B"].default_value = (*hexcol("#E6E2D6"), 1)
    L.new(nz.outputs["Fac"], c1.inputs["Factor"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs["B"].default_value = (*hexcol("#9DB3CB"), 1)
    L.new(ln.outputs["Result"], c2.inputs["Factor"]); L.new(c1.outputs["Result"], c2.inputs["A"]); L.new(c2.outputs["Result"], b.inputs["Base Color"])
    fb = N.new("ShaderNodeTexNoise"); fb.inputs["Scale"].default_value = 22.0; fb.inputs["Detail"].default_value = 10; fb.inputs["Roughness"].default_value = 0.65
    mpf = N.new("ShaderNodeMapping"); mpf.inputs["Scale"].default_value = (1.0, 3.5, 1.0); L.new(tc.outputs["Object"], mpf.inputs["Vector"]); L.new(mpf.outputs[0], fb.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.012; L.new(fb.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(120, 0, 0)); paper = bpy.context.active_object; paper.scale = (900, 600, 1); paper.data.materials.append(pm)
    # desk under the paper (soft warm grey, only seen in the wide end shot)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(120, 0, -0.12)); dk = bpy.context.active_object; dk.scale = (4000, 4000, 1); dk.data.materials.append(mat("desk", "#D8CFBF", 0.0, 0.65))

    # ---- ink line on the paper: ribbon along the whole stroke, revealed up to the current contact point (attribute s vs S_NOW)
    lm = mat("inkline", "#2B3D84", 0.0, 0.60); N, L, b = nodes(lm)
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "s"
    snow = N.new("ShaderNodeValue"); snow.name = "S_NOW"
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; L.new(at.outputs["Fac"], lt.inputs[0]); L.new(snow.outputs[0], lt.inputs[1])
    lnz = N.new("ShaderNodeTexNoise"); lnz.inputs["Scale"].default_value = 9.0; lnz.inputs["Detail"].default_value = 6
    lc = N.new("ShaderNodeMix"); lc.data_type = "RGBA"; lc.inputs["A"].default_value = (*hexcol("#2B3D84"), 1); lc.inputs["B"].default_value = (*hexcol("#3A4F9A"), 1)
    L.new(lnz.outputs["Fac"], lc.inputs["Factor"]); L.new(lc.outputs["Result"], b.inputs["Base Color"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); out = N["Material Output"]
    L.new(lt.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    S_END = float(S_F[-1]) + 1.0; ss = np.arange(0.0, S_END, 0.08); W2 = 0.215
    bm = bmesh.new(); prev = None; svals = []
    for s in ss:
        x, y = path_xy(s); d = path_dir(s); nx, ny = -d[1], d[0]
        a = bm.verts.new((x + nx * W2, y + ny * W2, 0.004)); c = bm.verts.new((x - nx * W2, y - ny * W2, 0.004)); svals += [s, s]
        if prev: bm.faces.new((prev[0], prev[1], c, a))
        prev = (a, c)
    me = bpy.data.meshes.new("inkline"); bm.to_mesh(me); bm.free()
    att = me.attributes.new("s", "FLOAT", "POINT"); att.data.foreach_set("value", svals)
    line = link(bpy.data.objects.new("inkline", me)); line.data.materials.append(lm)

    # ---- the pen: PEN empty (origin = ball centre), back halves fixed to it, front halves on FRONT (slides away for the cutaway)
    PEN = link(bpy.data.objects.new("PEN", None)); FRONT = link(bpy.data.objects.new("FRONT", None)); FRONT.parent = PEN
    brass = mat("brass", "#B8955A", 1.0, 0.45, bump=0.05, bscale=60.0, bdist=0.002)
    ink = mat("inkpaste", "#24336F", 0.0, 0.42)
    tube = mat("tube", "#E3E2DC", 0.0, 0.50)
    barrel = mat("barrel", "#34495E", 0.0, 0.50, bump=0.03, bscale=6.0, bdist=0.01)
    plug = mat("plug", "#262C32", 0.0, 0.55)
    parts = [("brass", brass_profile(), 128, brass), ("ink", ink_profile(), 96, ink), ("tube", TUBE, 96, tube),
             ("cone", CONE, 96, barrel), ("body", BODY, 6, barrel), ("plug", PLUG, 96, plug)]
    CUT = {"brass": mat("brass_cut", "#C9A974", 1.0, 0.55, bump=0.12, bscale=40.0, bdist=0.004), "ink": mat("ink_cut", "#2A3B7C", 0.0, 0.40, bump=0.05, bscale=8.0, bdist=0.01),
           "tube": mat("tube_cut", "#EDECE6", 0.0, 0.62), "cone": mat("barrel_cut", "#4A6179", 0.0, 0.62), "body": None, "plug": mat("plug_cut", "#3A424A", 0.0, 0.62)}
    CUT["body"] = CUT["cone"]
    HALVES, FULL = [], []
    for nm, prof, segs, m_ in parts:
        a0 = math.pi / 6 if segs == 6 else 0.0
        HALVES.append(lathe_half(nm + "_back", prof, segs, a0, m_, PEN, mcut=CUT[nm]))
        HALVES.append(lathe_half(nm + "_front", prof, segs, a0 + math.pi, m_, FRONT, mcut=CUT[nm]))
        if nm != "ink": FULL.append(lathe_half(nm + "_full", prof, segs, a0, m_, PEN, full=True))   # seamless pen while the cutaway is closed

    # ---- the ball: tungsten carbide, ink film on the leading side (world-aligned mask around BALLC), teal marker meridian
    BALLC = link(bpy.data.objects.new("BALLC", None))
    bm_ = rk.material("ball", hexcol("#8D9196"), 1.0, 0.32); N, L, b = nodes(bm_)
    tcw = N.new("ShaderNodeTexCoord"); tcw.object = BALLC
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; L.new(tcw.outputs["Object"], nrm.inputs[0])
    vd = N.new("ShaderNodeCombineXYZ"); vd.name = "VDIR"; vd.inputs[0].default_value = 1.0
    dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; L.new(nrm.outputs[0], dt.inputs[0]); L.new(vd.outputs[0], dt.inputs[1])
    fm = N.new("ShaderNodeMapRange"); fm.inputs["From Min"].default_value = -0.30; fm.inputs["From Max"].default_value = 0.30; L.new(dt.outputs["Value"], fm.inputs["Value"])
    fa = N.new("ShaderNodeValue"); fa.name = "FILM"; fa.outputs[0].default_value = 1.0
    fmul = N.new("ShaderNodeMath"); fmul.operation = "MULTIPLY"; L.new(fm.outputs["Result"], fmul.inputs[0]); L.new(fa.outputs[0], fmul.inputs[1])
    inkb = N.new("ShaderNodeBsdfPrincipled"); inkb.inputs["Base Color"].default_value = (*hexcol("#24336F"), 1); inkb.inputs["Roughness"].default_value = 0.45
    tco = N.new("ShaderNodeTexCoord"); so = N.new("ShaderNodeSeparateXYZ"); L.new(tco.outputs["Object"], so.inputs[0])
    # 6 small teal marker dots (octahedron directions, object space -> they turn with the ball)
    on = N.new("ShaderNodeVectorMath"); on.operation = "NORMALIZE"; L.new(tco.outputs["Object"], on.inputs[0])
    oa = N.new("ShaderNodeVectorMath"); oa.operation = "ABSOLUTE"; L.new(on.outputs[0], oa.inputs[0])
    so2 = N.new("ShaderNodeSeparateXYZ"); L.new(oa.outputs[0], so2.inputs[0])
    mx1 = N.new("ShaderNodeMath"); mx1.operation = "MAXIMUM"; L.new(so2.outputs["X"], mx1.inputs[0]); L.new(so2.outputs["Y"], mx1.inputs[1])
    ab = N.new("ShaderNodeMath"); ab.operation = "MAXIMUM"; L.new(mx1.outputs[0], ab.inputs[0]); L.new(so2.outputs["Z"], ab.inputs[1])
    mk = N.new("ShaderNodeMapRange"); mk.inputs["From Min"].default_value = 0.972; mk.inputs["From Max"].default_value = 0.978; L.new(ab.outputs[0], mk.inputs["Value"])
    mkb = N.new("ShaderNodeBsdfPrincipled"); mkb.inputs["Base Color"].default_value = (*hexcol("#328F83"), 1); mkb.inputs["Roughness"].default_value = 0.45
    m1 = N.new("ShaderNodeMixShader"); L.new(fmul.outputs[0], m1.inputs[0]); L.new(b.outputs[0], m1.inputs[1]); L.new(inkb.outputs[0], m1.inputs[2])
    mkf = N.new("ShaderNodeMath"); mkf.operation = "MULTIPLY"; mkf.inputs[1].default_value = 0.85; L.new(mk.outputs["Result"], mkf.inputs[0])
    m2 = N.new("ShaderNodeMixShader"); L.new(mkf.outputs[0], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(mkb.outputs[0], m2.inputs[2])
    L.new(m2.outputs[0], N["Material Output"].inputs["Surface"])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R); ball = bpy.context.active_object
    for p in ball.data.polygons: p.use_smooth = True
    ball.data.materials.append(bm_); ball.rotation_mode = "QUATERNION"

    # ---- lights (follow the ball): warm soft key, cool fill, white rim; sized/placed in mm
    LT = []
    def alight(energy, size, col, rel):
        Ld = bpy.data.lights.new("L", "AREA"); Ld.energy = energy; Ld.size = size; Ld.color = col
        o = link(bpy.data.objects.new("L", Ld)); LT.append((o, np.array(rel))); return o
    alight(2.6e6, 160.0, (1.0, 0.95, 0.88), (-260.0, -300.0, 380.0))
    alight(1.0e6, 220.0, (0.88, 0.93, 1.0), (330.0, -260.0, 160.0))
    alight(1.5e6, 120.0, (1.0, 1.0, 1.0), (60.0, 380.0, 260.0))
    cam = rk.camera(sc, (0, -100, 50), (0, 0, 0), 50); cam.rotation_mode = "QUATERNION"; cam.data.clip_start = 0.05; cam.data.clip_end = 20000
    snow_n = lm.node_tree.nodes["S_NOW"]; vdir_n = bm_.node_tree.nodes["VDIR"]

    def aim(loc, tgt):
        return (V(tgt) - V(loc)).to_track_quat("-Z", "Y")

    def update(t, f):
        org, Rm, phi = pen_pose(t); M = Matrix.Identity(4)
        for i in range(3):
            for j in range(3): M[i][j] = Rm[i][j]
            M[i][3] = org[i]
        PEN.matrix_world = M; FRONT.location = front_offset(t)
        closed = cut_open(t) < 1e-5
        for o in HALVES: o.hide_render = closed
        for o in FULL: o.hide_render = not closed
        i = fidx(t); q = Q_F[i]
        if t > T_LIFT0:   # the ball turns with the pen while it is lifted, flipped and spun
            dR = Rm @ rot_y(PHI0).T; dq = Matrix([list(r) for r in dR]).to_quaternion(); q = tuple(dq @ Quaternion(q))
        ball.location = tuple(org); ball.rotation_quaternion = q
        BALLC.location = tuple(org)
        dvec = last_dir(t); vdir_n.inputs[0].default_value = float(dvec[0]); vdir_n.inputs[1].default_value = float(dvec[1]); vdir_n.inputs[2].default_value = 0.0
        if t > T_LIFT0:
            v3 = dR @ np.array([dvec[0], dvec[1], 0.0]); vdir_n.inputs[0].default_value, vdir_n.inputs[1].default_value, vdir_n.inputs[2].default_value = map(float, v3)
        snow_n.outputs[0].default_value = float(s_at(min(t, T_LIFT0)))
        loc, tgt, lens = camera(t); cam.location = loc; cam.rotation_quaternion = aim(loc, tgt); cam.data.lens = lens
        for o, rel in LT: o.location = tuple(np.array(tgt) + rel); rk.look_at(o, tgt)
        sc.frame_set(f)
    return sc, update, dict(cam=cam)


if __name__ == "__main__":
    st_ = sys.argv[1] == "still"; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    spp = int(sys.argv[4]) if len(sys.argv) > 4 else 2; res = tuple(map(int, (sys.argv[5] if len(sys.argv) > 5 else "1080x1920").split("x")))
    sc, update, _ = build(res, spp)
    if st_:
        for tt in sys.argv[2].split(","):
            t0 = time.time(); fr = int(round(float(tt) * FPS)); update(fr / FPS, fr)
            sc.render.filepath = f"{out}/s_{float(tt):05.2f}.png"; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
        for fr in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            p = f"{out}/f_{fr:04d}.png"
            if os.path.exists(p): continue
            t0 = time.time(); update(fr / FPS, fr); sc.render.filepath = f"{out}/tmp_{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print(fr, round(time.time() - t0, 2), flush=True)
