"""WHY DON'T TRAIN WHEELS NEED A DIFFERENTIAL? Campus Atlas Instagram Reel IG-023. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A generic railway wheelset (two 920 mm wheels, 1:20 coned treads, flanges,
one solid axle, axle boxes) rolling on a 60 kg/m-like track (rails canted 1:20, concrete sleepers with clips, ballast) that runs
straight and then curves left with R = 1000 m. All motion comes from motion.py.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as Vec, Matrix


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mix_mat(n, h1, h2, metal, r, scale, bump=0.2, bdist=0.002, coord="Object", voronoi=False, r2=None):
    """two-tone material driven by noise / voronoi (concrete, ballast stones, earth, rail rust)"""
    m = mat(n, h1, metal, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if voronoi:
        tx = nt.nodes.new("ShaderNodeTexVoronoi"); tx.inputs["Scale"].default_value = scale; L(tc.outputs[coord], tx.inputs["Vector"])
        fac = tx.outputs["Color"]
        pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 0.5; L(tx.outputs["Distance"], pw.inputs[0])
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = scale * 6; n2.inputs["Detail"].default_value = 6; L(tc.outputs[coord], n2.inputs["Vector"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L(n2.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.25; L(pw.outputs[0], ad.inputs[2])
        hgt = ad.outputs[0]
        sep = nt.nodes.new("ShaderNodeSeparateColor"); L(fac, sep.inputs[0]); fac = sep.outputs[0]
    else:
        tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = scale; tx.inputs["Detail"].default_value = 10; L(tc.outputs[coord], tx.inputs["Vector"])
        fac = tx.outputs["Fac"]; hgt = tx.outputs["Fac"]
    mr = nt.nodes.new("ShaderNodeMapRange"); L(fac, mr.inputs["Value"]); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs["Result"], mx.inputs["Factor"])
    mx.inputs[6].default_value = (*hexcol(h1), 1); mx.inputs[7].default_value = (*hexcol(h2), 1); L(mx.outputs[2], b.inputs["Base Color"])
    if r2 is not None:
        rr = nt.nodes.new("ShaderNodeMapRange"); L(mr.outputs["Result"], rr.inputs["Value"]); rr.inputs["To Min"].default_value = r; rr.inputs["To Max"].default_value = r2; L(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist
    if voronoi: bp.invert = True
    L(hgt, bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh_obj(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o


def sweep(name, prof, frames, m, closed=True, smooth=False, auto=0.0):
    """sweep a closed 2D profile (u lateral, z) along frames [(x, y, nx, ny)] (nx, ny = unit lateral direction)"""
    P = np.array(prof); n = len(P); F = np.array(frames); k = len(F)
    V_ = np.zeros((k, n, 3)); V_[:, :, 0] = F[:, None, 0] + F[:, None, 2] * P[None, :, 0]; V_[:, :, 1] = F[:, None, 1] + F[:, None, 3] * P[None, :, 0]; V_[:, :, 2] = P[None, :, 1]
    faces = []
    for i in range(k - 1):
        for j in range(n if closed else n - 1):
            jj = (j + 1) % n; faces.append((i * n + j, (i + 1) * n + j, (i + 1) * n + jj, i * n + jj))
    if closed: faces += [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    o = mesh_obj(name, V_.reshape(-1, 3), faces, m)
    if smooth or auto:
        for p in o.data.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if auto: bpy.context.view_layer.objects.active = o; o.data.set_sharp_from_angle(angle=math.radians(auto)) if hasattr(o.data, "set_sharp_from_angle") else None
    return o


def instances(name, tmpl_v, tmpl_f, xforms, m, smooth=False):
    """one mesh of many copies of a template (verts in local x fwd, y left, z up); xforms [(x, y, z, heading)]"""
    tv = np.array(tmpl_v, float); nv = len(tv); allv, allf = [], []
    for i, (x, y, z, h) in enumerate(xforms):
        c, s = math.cos(h), math.sin(h); R_ = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        allv.append(tv @ R_.T + [x, y, z]); allf += [tuple(i * nv + q for q in f) for f in tmpl_f]
    return mesh_obj(name, np.concatenate(allv), allf, m, smooth)


def box_vf(sx, sy, sz, cx=0, cy=0, cz=0, taper=1.0):
    v = []
    for z in (-1, 1):
        k = 1.0 if z < 0 else taper
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v.append((cx + x * sx / 2 * k, cy + y * sy / 2, cz + z * sz / 2))
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def merge_vf(*parts):
    V_, F_ = [], []
    for v, f in parts: o = len(V_); V_ += list(v); F_ += [tuple(o + q for q in ff) for ff in f]
    return V_, F_


def revolve(name, prof, m, n=128, side=+1, yc=0.0, smooth=True):
    """revolve a closed (w, r) profile about the local y axis; w measured outward: local y = yc + side * w"""
    P = np.array(prof); k = len(P); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V_ = np.zeros((n, k, 3)); V_[:, :, 0] = np.cos(a)[:, None] * P[None, :, 1]; V_[:, :, 2] = np.sin(a)[:, None] * P[None, :, 1]; V_[:, :, 1] = yc + side * P[None, :, 0]
    faces = []
    for i in range(n):
        ii = (i + 1) % n
        for j in range(k): jj = (j + 1) % k; faces.append((i * k + j, i * k + jj, ii * k + jj, ii * k + j))
    o = mesh_obj(name, V_.reshape(-1, 3), faces, m, smooth)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def wheel_mat():
    """steel wheel: bright rolling band on the tread (worn by the rail), satin steel elsewhere, painted web"""
    m = mat("wheel", "#A3A9AD", 0.9, 0.50); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(sep.outputs["X"], cb.inputs["X"]); L(sep.outputs["Z"], cb.inputs["Y"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(cb.outputs[0], ln.inputs[0])
    # radius > 0.405 -> rim steel; < 0.40 -> painted web (dark blue-grey)
    web = nt.nodes.new("ShaderNodeMapRange"); L(ln.outputs["Value"], web.inputs["Value"]); web.inputs["From Min"].default_value = 0.396; web.inputs["From Max"].default_value = 0.402
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(web.outputs["Result"], mx.inputs["Factor"])
    mx.inputs[6].default_value = (*hexcol("#4A535B"), 1); mx.inputs[7].default_value = (*hexcol("#9AA0A5"), 1)
    # rolling band: radius 0.4585..0.4615 (the cone near the taping line) brighter, smoother
    band = nt.nodes.new("ShaderNodeMapRange"); L(ln.outputs["Value"], band.inputs["Value"]); band.inputs["From Min"].default_value = 0.4570; band.inputs["From Max"].default_value = 0.4590
    band2 = nt.nodes.new("ShaderNodeMapRange"); L(ln.outputs["Value"], band2.inputs["Value"]); band2.inputs["From Min"].default_value = 0.4618; band2.inputs["From Max"].default_value = 0.4600
    bm_ = nt.nodes.new("ShaderNodeMath"); bm_.operation = "MINIMUM"; L(band.outputs["Result"], bm_.inputs[0]); L(band2.outputs["Result"], bm_.inputs[1])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; L(bm_.outputs[0], mx2.inputs["Factor"]); L(mx.outputs[2], mx2.inputs[6])
    mx2.inputs[7].default_value = (*hexcol("#C3C8CB"), 1); L(mx2.outputs[2], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); L(bm_.outputs[0], rr.inputs["Value"]); rr.inputs["To Min"].default_value = 0.52; rr.inputs["To Max"].default_value = 0.40; L(rr.outputs["Result"], b.inputs["Roughness"])
    mt = nt.nodes.new("ShaderNodeMapRange"); L(web.outputs["Result"], mt.inputs["Value"]); mt.inputs["To Min"].default_value = 0.0; mt.inputs["To Max"].default_value = 0.9; L(mt.outputs["Result"], b.inputs["Metallic"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 6; L(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.06; bp.inputs["Distance"].default_value = 0.00005; L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def rail_mat():
    """rail: rusty brown sides, bright running band on the crown (world z > -0.004)"""
    m = mix_mat("rail", "#7E6656", "#6B5548", 0.3, 0.68, 60, bump=0.15, bdist=0.0006, coord="Object"); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sep.inputs[0])
    gm = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(gm.outputs["Position"], sp.inputs[0])
    top = nt.nodes.new("ShaderNodeMapRange"); L(sp.outputs["Z"], top.inputs["Value"]); top.inputs["From Min"].default_value = -0.0060; top.inputs["From Max"].default_value = -0.0035
    old = b.inputs["Base Color"].links[0].from_socket
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(top.outputs["Result"], mx.inputs["Factor"]); L(old, mx.inputs[6]); mx.inputs[7].default_value = (*hexcol("#B9BEC2"), 1)
    L(mx.outputs[2], b.inputs["Base Color"])
    mt = nt.nodes.new("ShaderNodeMapRange"); L(top.outputs["Result"], mt.inputs["Value"]); mt.inputs["To Min"].default_value = 0.3; mt.inputs["To Max"].default_value = 0.95; L(mt.outputs["Result"], b.inputs["Metallic"])
    rr = nt.nodes.new("ShaderNodeMapRange"); L(top.outputs["Result"], rr.inputs["Value"]); rr.inputs["To Min"].default_value = 0.68; rr.inputs["To Max"].default_value = 0.42; L(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def sectionize(m, h):
    """faces seen from inside (behind the camera's clipping plane) show a flat section colour, like a cut face"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
    gm = nt.nodes.new("ShaderNodeNewGeometry"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*hexcol(h), 1); em.inputs["Strength"].default_value = 0.85
    ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(gm.outputs["Backfacing"], ms.inputs[0]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"]); return m


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "FAST"; sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0; sc.cycles.blur_glossy = 1.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    # sky: soft light neutral, a little brighter at the zenith
    nt = sc.world.node_tree; bg = nt.nodes["Background"]; bg.inputs[1].default_value = 1.0
    sky = nt.nodes.new("ShaderNodeTexCoord"); spz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(sky.outputs["Generated"], spz.inputs[0])
    ramp_ = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(spz.outputs["Z"], ramp_.inputs[0])
    ramp_.color_ramp.elements[0].position = 0.45; ramp_.color_ramp.elements[0].color = (*hexcol("#D8CFBF"), 1)
    ramp_.color_ramp.elements[1].position = 0.75; ramp_.color_ramp.elements[1].color = (*hexcol("#E8E8E3"), 1)
    nt.links.new(ramp_.outputs[0], bg.inputs[0])

    M = dict(axle=mat("axle", "#C9CBC7", 0.6, 0.48, bump=0.05, bscale=800, bdist=0.00005), box=mat("abox", "#34495E", 0.0, 0.58, bump=0.08, bscale=500, bdist=0.0001),
             dsteel=mat("dsteel", "#8B9196", 0.85, 0.50), white=mat("mark", "#E8E8E3", 0.0, 0.55), gold=mat("goldmark", "#D8A34A", 0.0, 0.52),
             clip=mat("clip", "#3A4148", 0.6, 0.55), pad=mat("pad", "#262C32", 0.0, 0.70))
    conc = mix_mat("concrete", "#C9CBC7", "#B4B6B1", 0.0, 0.72, 30, bump=0.25, bdist=0.0015)
    ballast = mix_mat("ballast", "#A3A5A1", "#666A6D", 0.0, 0.70, 22, bump=1.0, bdist=0.045, coord="Object", voronoi=True, r2=0.62)
    stonem = mix_mat("stone", "#A5A7A3", "#62666A", 0.0, 0.66, 9, bump=0.35, bdist=0.004, coord="Object", r2=0.74)
    earth = mix_mat("earth", "#A9A88C", "#958F76", 0.0, 0.75, 0.15, bump=0.2, bdist=0.05)
    rmat = sectionize(rail_mat(), "#BFC3C5"); wmat = sectionize(wheel_mat(), "#D8A34A")
    M["axle"] = sectionize(M["axle"], "#D8A34A")

    # ---- track geometry
    ss = np.concatenate([np.arange(S_TRACK[0], 0.0, 0.5), np.arange(0.0, S_TRACK[1] + 0.01, 0.5)])
    def frames_at(offset, step=1):
        out = []
        for s in ss[::step]:
            c, T, N = track(s); out.append((c[0] + N[0] * offset, c[1] + N[1] * offset, N[0], N[1]))
        return out
    for side in (-1, +1):          # right (outer, -1) and left (inner, +1) rail; u outward = side * N
        prof = [(side * u, z) for u, z in RAIL_C]
        if side < 0: prof = prof[::-1]
        sweep(f"rail{side}", prof, frames_at(side * B), rmat, closed=True, auto=35)
    bal = [(-2.6, -0.62), (-1.65, -0.27), (1.65, -0.27), (2.6, -0.62)][::-1]
    sweep("ballast", bal, frames_at(0.0, 4), ballast, closed=False)
    # real ballast stones (low-poly, randomly scaled/rotated) on the ballast top where the camera comes close
    rng = np.random.default_rng(23)
    ico_v = np.array([(-1, 1.618, 0), (1, 1.618, 0), (-1, -1.618, 0), (1, -1.618, 0), (0, -1, 1.618), (0, 1, 1.618), (0, -1, -1.618), (0, 1, -1.618),
                      (1.618, 0, -1), (1.618, 0, 1), (-1.618, 0, -1), (-1.618, 0, 1)], float); ico_v /= np.linalg.norm(ico_v[0])
    ico_f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    SV, SF = [], []
    for (s0, s1) in ((-175.0, -105.0), (8.0, 178.0)):
        n = int((s1 - s0) * 3.3 * 420)
        sv = rng.uniform(s0, s1, n); uv_ = rng.uniform(-1.62, 1.62, n)
        for chunk in range(0, n, 20000):
            ss_c = sv[chunk:chunk + 20000]; uu = uv_[chunk:chunk + 20000]; m = len(ss_c)
            C = np.array([np.r_[track(q)[0], track(q)[2]] for q in ss_c])
            ctr = np.stack([C[:, 0] + C[:, 2] * uu, C[:, 1] + C[:, 3] * uu, -0.268 + rng.uniform(-0.012, 0.010, m)], 1)
            sc3 = rng.uniform(0.018, 0.030, (m, 1)) * np.stack([rng.uniform(0.75, 1.3, m), rng.uniform(0.75, 1.3, m), rng.uniform(0.55, 0.85, m)], 1)
            q = rng.normal(size=(m, 4)); q /= np.linalg.norm(q, axis=1)[:, None]; w, x, y, z = q.T
            Rm = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], 1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], 1),
                           np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1)], 1)
            jit = ico_v[None] * (1 + rng.uniform(-0.18, 0.18, (m, 12, 1)))
            Vv = np.einsum("mij,mkj->mki", Rm, jit * sc3[:, None, :]) + ctr[:, None, :]
            base = sum(len(a) for a in SV); SV.append(Vv.reshape(-1, 3))
            SF.append((np.arange(m)[:, None, None] * 12 + base + np.array(ico_f)[None]).reshape(-1, 3))
    Vall = np.concatenate(SV); Fall = np.concatenate(SF)
    # stones in ~6 m chunks
    sc.cycles.use_distance_cull = False   # tested: no speed gain, so no culling (no far-stone pop)
    cen = Vall.reshape(-1, 12, 3).mean(1); key = np.floor(cen[:, 0] / 6.0).astype(int) * 1000 + np.floor(cen[:, 1] / 6.0).astype(int)
    for kk in np.unique(key):
        idx = np.nonzero(key == kk)[0]; vv = Vall.reshape(-1, 12, 3)[idx].reshape(-1, 3); ff = (np.arange(len(idx))[:, None, None] * 12 + np.array(ico_f)[None]).reshape(-1, 3)
        me = bpy.data.meshes.new(f"stones{kk}"); me.vertices.add(len(vv)); me.vertices.foreach_set("co", vv.astype(np.float32).ravel())
        me.loops.add(len(ff) * 3); me.polygons.add(len(ff)); me.polygons.foreach_set("loop_start", np.arange(0, len(ff) * 3, 3)); me.polygons.foreach_set("vertices", ff.astype(np.int32).ravel())
        me.update(); st = link(bpy.data.objects.new(f"stones{kk}", me)); st.data.materials.append(stonem); st.cycles.use_distance_cull = True
    bpy.ops.mesh.primitive_plane_add(size=1400, location=(150, 0, -0.62)); g = bpy.context.active_object; g.data.materials.append(earth)

    # sleepers every 0.6 m (B70-like: 2.6 m, trapezoid), rail pads, clips
    xs = []
    for s in np.arange(S_TRACK[0] + 0.3, S_TRACK[1], 0.6):
        c, T, N = track(s); xs.append((c[0], c[1], math.atan2(T[1], T[0])))
    sv, sf = box_vf(0.24, 2.60, 0.20, cz=-0.287, taper=0.85)
    instances("sleepers", sv, sf, [(x, y, 0, h) for x, y, h in xs], conc)
    pv, pf = merge_vf(box_vf(0.17, 0.19, 0.010, cy=-B, cz=-0.178), box_vf(0.17, 0.19, 0.010, cy=B, cz=-0.178))
    instances("pads", pv, pf, [(x, y, 0, h) for x, y, h in xs], M["pad"])
    parts = []
    for yy in (-B, B):
        for sgn in (-1, 1):       # clip toe on the rail foot + body
            parts += [box_vf(0.022, 0.050, 0.016, cy=yy + sgn * 0.090, cz=-0.158), box_vf(0.060, 0.020, 0.030, cy=yy + sgn * 0.112, cz=-0.165)]
    cv, cf = merge_vf(*parts)
    instances("clips", cv, cf, [(x, y, 0, h) for x, y, h in xs], M["clip"])

    # ---- wheelset (parented to an empty that is placed per frame)
    ws = link(bpy.data.objects.new("wheelset", None)); spin = link(bpy.data.objects.new("spin", None)); spin.parent = ws
    for side in (-1, +1):
        w = revolve(f"wheel{side}", WHEEL_PROFILE, wmat, n=192, side=side, yc=side * B)
        # revolve side: local y = yc + side*w, with w outward: right wheel outward = -y
        w.parent = spin
        # white paint check mark across the rim face and a gold witness dot (shows the rotation)
        mk = mesh_obj(f"wmark{side}", *box_vf(0.10, 0.003, 0.012), M["white"]); mk.location = (0.0, side * (B + 0.0655), 0.43); mk.parent = spin
        for k in range(6):        # hub bolts / grease nipple ring
            a = 2 * math.pi * k / 6; bo = mesh_obj(f"bolt{side}{k}", *box_vf(0.016, 0.010, 0.016), M["dsteel"]); bo.location = (0.12 * math.cos(a), side * (B + 0.088), 0.12 * math.sin(a)); bo.parent = spin
    # axle: wheel seats 0.197, body 0.17 (slight waist), journals 0.13 out to the axle boxes
    ap = [(-1.05, 0.0), (-1.05, 0.060), (-1.02, 0.065), (-0.86, 0.065), (-0.85, 0.0985), (-0.66, 0.0985), (-0.64, 0.085), (0.64, 0.085), (0.66, 0.0985), (0.85, 0.0985), (0.86, 0.065), (1.02, 0.065), (1.05, 0.060), (1.05, 0.0)]
    ax = revolve("axle", [(w_, r_) for w_, r_ in ap[::-1]], M["axle"], n=96, side=1, yc=0.0); ax.parent = spin
    am = mesh_obj("axlemark", *box_vf(0.30, 0.004, 0.006), M["gold"]); am.location = (0.0, 0.0, 0.0862); am.rotation_euler = (0, 0, math.pi / 2); am.parent = spin
    am.scale = (1, 1, 1)
    for side in (-1, +1):         # axle boxes (do not spin)
        hb = revolve(f"abox{side}", [(0.0, 0.0), (0.0, 0.150), (0.012, 0.158), (0.170, 0.158), (0.182, 0.150), (0.190, 0.110), (0.205, 0.105), (0.205, 0.0)], M["box"], n=96, side=side, yc=side * 0.865)
        hb.parent = ws
        lug = mesh_obj(f"lug{side}", *box_vf(0.42, 0.15, 0.05), M["box"]); lug.location = (0.0, side * 0.955, 0.165); lug.parent = ws
        for k in range(4):
            a = 2 * math.pi * (k + 0.5) / 4; bo = mesh_obj(f"capbolt{side}{k}", *box_vf(0.022, 0.012, 0.022), M["dsteel"]); bo.location = (0.075 * math.cos(a), side * 1.074, 0.075 * math.sin(a)); bo.parent = ws

    # ---- light: soft sun (key) + sky (fill) + camera-relative rim/fill area lights scaled with the shot size
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.angle = math.radians(9); sun.color = (1.0, 0.96, 0.90)
    so = link(bpy.data.objects.new("sun", sun)); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
    def alight(energy, size, col):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.visible_camera = False; o.visible_glossy = False; return o
    LK = [(alight(30, 1.0, (0.93, 0.96, 1.0)), Vec((0.6, -0.9, 0.5))), (alight(40, 0.8, (1.0, 1.0, 1.0)), Vec((0.2, 1.0, 0.8)))]
    cam = rk.camera(sc, (0, -1, 0.3), (0, 0, 0.05), 40); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.01; cam.data.clip_end = 2000; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = Vec(tgt) - Vec(loc); zc_ = -d_.normalized(); xc = Vec((0, 0, 1)).cross(zc_).normalized(); yc_ = zc_.cross(xc)
        return Matrix((xc, yc_, zc_)).transposed().to_quaternion()

    def update(t, f):
        p, T, N, roll, sp, y = pose(t)
        Mw = Matrix(((T[0], N[0], 0, p[0]), (T[1], N[1], 0, p[1]), (0, 0, 1, p[2]), (0, 0, 0, 1))) @ Matrix.Rotation(roll, 4, "X")
        ws.matrix_world = Mw; spin.rotation_euler = (0, sp, 0)
        (loc, tgt), lens = cam_at(t)
        cam.data.lens = lens; cam.data.clip_start = clip_of(t); cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        dist = (Vec(tgt) - Vec(loc)).length; cam.data.dof.focus_distance = dist; cam.data.dof.aperture_fstop = 11.0 * max(1.0, dist / 0.5)
        for i_, (o, off) in enumerate(LK):
            k_ = max(0.4, min(dist, 6.0) / 1.2); o.location = Vec(tgt) + off * k_; rk.look_at(o, tgt)
            o.data.size = (1.0, 0.8)[i_] * k_; o.data.energy = (30, 40)[i_] * k_ * k_ * (1.0 if dist < 8 else 0.0)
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
