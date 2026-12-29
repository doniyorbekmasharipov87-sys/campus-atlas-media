"""THE KETTLE CLICKS OFF BY ITSELF — HOW DOES IT KNOW? Campus Atlas Instagram Reel IG-018. Real 3D, Blender Cycles 5.3.1,
NATIVE 1080x1920, 60 fps (every frame rendered). A 1.7 L jug kettle (brushed stainless body, dark-blue plastic skirt, lid and handle,
grey power base) on a warm table. Cutaway version (front half removed): water, element plate + ring element, the hidden steam tube
(teal) inside the handle, and the switch unit under the floor: half-section snap disc (steel top / brass bottom), push rod, leaf
spring with silver contacts. Bench set (x = BX): brass + steel strips (growth x200), the bonded strip bending, a free demo disc.
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import numpy as np
import bpy, bmesh
import realkit as rk
from motion import *
from mathutils import Vector as V, Matrix


def hexcol(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(n, h, metal, r, bump=0.0, bscale=300.0, bdist=0.0003, coat=0.0, alpha=1.0, emis=None):
    m = rk.material(n, hexcol(h), metal, r); b = m.node_tree.nodes["Principled BSDF"]
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.4
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emis: b.inputs["Emission Color"].default_value = (*hexcol(emis), 1); b.inputs["Emission Strength"].default_value = 0.0
    if bump:
        nt = m.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = bdist; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def brushed(n, h, r, scale=900.0, vertical=True):
    """natural brushed metal: fine stretched noise in the roughness + a weak bump"""
    m = mat(n, h, 1.0, r); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale * 0.02) if vertical else (scale * 0.02, scale, scale)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = r - 0.07; mr.inputs["To Max"].default_value = r + 0.07
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.0001
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"]); return m


def water_mat():
    m = bpy.data.materials.new("water"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hexcol("#EAF4F2"), 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.333; b.inputs["Roughness"].default_value = 0.04; return m


def mesh_obj(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(m); return link(bpy.data.objects.new(name, me))


def lathe(name, prof, m, segs=96, a0=0.0, a1=2 * math.pi, closed_prof=False):
    """profile (r, z) revolved about z from angle a0 to a1; a partial revolve of a closed profile gets end caps (cut faces)"""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6; n = len(prof); K = segs if full else segs + 1
    verts = []; faces = []
    for k in range(K):
        a = a0 + (a1 - a0) * k / segs
        for r, z in prof: verts.append((r * math.cos(a), r * math.sin(a), z))
    rows = n if closed_prof else n - 1
    for k in range(segs):
        k2 = (k + 1) % K
        for i in range(rows):
            j = (i + 1) % n; faces.append((k * n + i, k * n + j, k2 * n + j, k2 * n + i))
    o = mesh_obj(name, verts, faces, m)
    if not full and closed_prof:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
        for k in (0, K - 1):
            vs = [bm.verts[k * n + i] for i in range(n)]
            try:
                f = bm.faces.new(vs if k else list(reversed(vs))); f.smooth = False
                bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
            except Exception: pass
        bm.to_mesh(o.data); bm.free()
    return o


def sweep(name, path, rx, ry, m, a0=0.0, a1=2 * math.pi, segs=32, wall=0.0, cap=True):
    """tube with an elliptical section (rx in the path plane, ry across = world y) along a path in the xz plane;
    a0..a1 = section angles kept (0..pi keeps the y >= 0 half); wall > 0 makes a hollow shell with cut faces"""
    P = np.array(path, float); N = len(P); verts = []; faces = []
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    Y = np.array([0, 1.0, 0]); full = abs(a1 - a0 - 2 * math.pi) < 1e-6; S = segs if full else segs + 1
    layers = [(rx, ry)] + ([(rx - wall, ry - wall)] if wall > 0 else [])
    for (ax, ay) in layers:
        for i in range(N):
            nrm = np.cross(Y, T[i]); nrm /= np.linalg.norm(nrm)
            for k in range(S):
                a = a0 + (a1 - a0) * k / segs
                verts.append(P[i] + nrm * ax * math.cos(a) + Y * ay * math.sin(a))
    def idx(l, i, k): return l * N * S + i * S + k
    for l in range(len(layers)):
        for i in range(N - 1):
            for k in range(segs):
                k2 = (k + 1) % S
                q = (idx(l, i, k), idx(l, i + 1, k), idx(l, i + 1, k2), idx(l, i, k2))
                faces.append(q if l == 0 else tuple(reversed(q)))
    if wall > 0:
        for i in range(N - 1):          # cut faces along the two section edges
            if not full:
                for k in (0, S - 1):
                    q = (idx(0, i, k), idx(1, i, k), idx(1, i + 1, k), idx(0, i + 1, k)); faces.append(q if k else tuple(reversed(q)))
        if cap:
            for i in (0, N - 1):
                for k in range(segs):
                    k2 = (k + 1) % S; faces.append((idx(0, i, k), idx(0, i, k2), idx(1, i, k2), idx(1, i, k)))
    return mesh_obj(name, verts, faces, m)


def box(name, c, s, m, bev=0.0006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.active_object; o.name = name; o.scale = s; o.data.materials.append(m)
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2
    return o


def cyl(name, r, c, depth, m, v=48, rot=(0, 0, 0), bev=0.0003):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=v, location=c, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if bev: bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev; bv.segments = 2; bv.limit_method = "ANGLE"
    return o


def sphere(name, r, c, m, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=seg, ring_count=seg // 2); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


class Dome:
    """two-layer snap disc (top layer steel, bottom brass): spherical cap z = s*H*(1-(r/R)^2); vertex z updated per frame"""
    def __init__(self, name, R, H, t_layer, c, a0, a1, m_top, m_bot, nr=14, segs=64):
        self.c = c; self.H = H; self.R = R; self.objs = []
        rr = np.linspace(0, R, nr)
        for lay, mm in ((0, m_top), (1, m_bot)):
            z_top = t_layer * (1 - lay); z_bot = -t_layer * lay      # layer 0: 0..+t, layer 1: -t..0 (relative to the mid surface)
            prof = [(0.0, z_bot)] + [(r, z_bot) for r in rr[1:]] + [(r, z_top) for r in rr[::-1][:-1]] + [(0.0, z_top)]
            o = lathe(name + str(lay), prof, mm, segs=segs, a0=a0, a1=a1, closed_prof=True); o.location = c
            co = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            self.objs.append((o, co.copy(), np.sqrt(co[:, 0] ** 2 + co[:, 1] ** 2)))

    def set(self, s, dz=0.0):
        for o, co, r in self.objs:
            c2 = co.copy(); c2[:, 2] += s * self.H * (1 - (r / self.R) ** 2); o.data.vertices.foreach_set("co", c2.ravel()); o.data.update()
            o.location = (self.c[0], self.c[1], self.c[2] + dz)

    def mid(self, s): return s * self.H


def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"
    try: sc.cycles.denoising_prefilter = "FAST"
    except Exception: pass
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.diffuse_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.seed = 0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#E8E8E3"), 1); bg.inputs[1].default_value = 0.42
    M = dict(table=mat("table", "#D8CFBF", 0.0, 0.66, bump=0.15, bscale=60, bdist=0.0006), back=mat("back", "#E8E8E3", 0.0, 0.7),
             body=brushed("body", "#A3A9AD", 0.46), bodyin=mat("bodyin", "#B4B9BC", 1.0, 0.5), plastic=mat("plastic", "#34495E", 0.0, 0.52, coat=0.1),
             plasticin=mat("plasticin", "#2B3A4B", 0.0, 0.62), base=mat("basem", "#C9CBC7", 0.0, 0.55), ink=mat("ink", "#262C32", 0.0, 0.5),
             steel=mat("steel", "#A3A9AD", 1.0, 0.45), brass=mat("brass", "#D8A34A", 1.0, 0.45), copper=mat("copper", "#B8865A", 1.0, 0.45),
             silver=mat("silver", "#D9DBDB", 1.0, 0.35), tube=mat("tube", "#328F83", 0.0, 0.55), tubein=mat("tubein", "#2A7A70", 0.0, 0.62),
             element=mat("element", "#8E9498", 1.0, 0.5, emis="#B94B42"), led=mat("led", "#2D4F4A", 0.0, 0.3, emis="#5FD3BF"),
             water=water_mat(), bubble=mat("bubble", "#FFFFFF", 0.0, 0.08), steam=mat("steam", "#F4F4F0", 0.0, 0.7, alpha=0.75),
             wire=mat("wire", "#B94B42", 0.0, 0.5), wire2=mat("wire2", "#34495E", 0.0, 0.5), bench=mat("bench", "#C9CBC7", 0.0, 0.62, bump=0.1, bscale=120),
             scale=mat("scalem", "#262C32", 0.0, 0.55))
    bb = M["bubble"].node_tree.nodes["Principled BSDF"]; bb.inputs["Transmission Weight"].default_value = 1.0; bb.inputs["IOR"].default_value = 0.76
    # table + soft back wall
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0.5, 0, 0)); bpy.context.active_object.data.materials.append(M["table"])
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0.5, 1.2, 1.0), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(M["back"])
    G = {}
    HALF = (0.0, math.pi)       # keep y >= 0 for the cutaway
    # ---------- power base (always full)
    G["base"] = lathe("base", [(0.0, 0.0), (0.096, 0.0), (0.098, 0.004), (0.096, 0.010), (0.088, 0.012), (0.030, 0.012), (0.026, 0.016), (0.0, 0.016)], M["base"], 128)
    # ---------- body: stainless shell z 0.050..0.236 + skirt 0.012..0.052 (closed profiles so the cut shows the wall)
    body_prof = [(0.0795, 0.050), (0.0812, 0.070), (0.0805, 0.120), (0.0782, 0.180), (0.0752, 0.226), (0.0744, 0.236), (0.0716, 0.236), (0.0724, 0.226),
                 (0.0754, 0.180), (0.0776, 0.120), (0.0782, 0.070), (0.0767, 0.050)]
    skirt_prof = [(0.0790, 0.012), (0.0808, 0.016), (0.0818, 0.030), (0.0812, 0.052), (0.0780, 0.052), (0.0786, 0.030), (0.0778, 0.016), (0.0768, 0.012)]
    G["body_full"] = lathe("body", body_prof, M["body"], 160, closed_prof=True)
    G["skirt_full"] = lathe("skirt", skirt_prof, M["plastic"], 160, closed_prof=True)
    G["body_cut"] = lathe("bodyc", body_prof, M["body"], 96, *HALF, closed_prof=True)
    G["skirt_cut"] = lathe("skirtc", skirt_prof, M["plastic"], 96, *HALF, closed_prof=True)
    # floor of the skirt (underside cover) - only seen in the cutaway
    G["floor_cut"] = lathe("floorc", [(0.0, 0.0125), (0.0770, 0.0125), (0.0770, 0.0145), (0.0, 0.0145)], M["plasticin"], 64, *HALF, closed_prof=True)
    # element plate + concealed ring element
    G["plate_cut"] = lathe("platec", [(0.0, Z_PLATE - 0.0015), (0.0770, Z_PLATE - 0.0015), (0.0770, Z_PLATE), (0.0, Z_PLATE)], M["steel"], 96, *HALF, closed_prof=True)
    G["elem_cut"] = sweep("elemc", [(0.050 * math.cos(a), 0.050 * math.sin(a), 0) for a in np.linspace(0, math.pi, 50)], 0.0034, 0.0034, M["element"], segs=20)
    G["elem_cut"].location.z = Z_PLATE - 0.0050
    # turn the ring (it was swept in the xy plane: rebuild in plane) -> simpler: a half torus
    bpy.data.objects.remove(G["elem_cut"])
    G["elem_cut"] = lathe("elemc", [(0.030 + 0.0034 * math.cos(a), Z_PLATE - 0.0050 + 0.0034 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)[:-1]], M["element"], 72, *HALF, closed_prof=True)
    # ---------- water (cutaway only): half cylinder with a polar top surface (vertex ripple per frame)
    wprof = [(0.0, Z_PLATE + 0.0003), (R_IN - 0.0012, Z_PLATE + 0.0003)] + [(R_IN - 0.0012 - (R_IN - 0.0012) * k / 16, Z_WATER) for k in range(17)]
    G["water"] = lathe("water", wprof, M["water"], 72, *HALF, closed_prof=True)
    wco = np.zeros(len(G["water"].data.vertices) * 3); G["water"].data.vertices.foreach_get("co", wco); wco = wco.reshape(-1, 3)
    wtop = np.where(np.abs(wco[:, 2] - Z_WATER) < 1e-6)[0]
    # bubbles (y >= 0 half), deterministic
    rng = np.random.default_rng(18); BUB = []
    for k in range(70):
        r = 0.010 + 0.060 * math.sqrt(rng.random()); a = rng.uniform(0.15, math.pi - 0.15)
        o = sphere(f"bub{k}", 1.0, (0, 0, 0), M["bubble"], 12); o.hide_render = True
        BUB.append(dict(o=o, x=r * math.cos(a), y=max(0.006, r * math.sin(a)), ph=rng.random(), v=rng.uniform(0.11, 0.17), rmax=rng.uniform(0.0018, 0.0036), lvl=rng.random()))
    # ---------- lid (hinged at the handle side) full + cut
    lid_prof = [(0.0, 0.2525), (0.020, 0.2520), (0.050, 0.2490), (0.0700, 0.2430), (0.0748, 0.2385), (0.0748, 0.2345), (0.0700, 0.2345), (0.0700, 0.2300), (0.0670, 0.2300), (0.0670, 0.2390), (0.0, 0.2440)]
    HINGE = (0.070, 0.0, 0.240)
    G["lid_pivot"] = link(bpy.data.objects.new("lidpivot", None)); G["lid_pivot"].location = HINGE
    for nm, a0, a1 in (("lid_full", 0, 2 * math.pi), ("lid_cut", *HALF)):
        o = lathe(nm, lid_prof, M["plastic"], 128 if nm == "lid_full" else 72, a0, a1, closed_prof=True); o.parent = G["lid_pivot"]; o.location = (-HINGE[0], 0, -HINGE[2]); G[nm] = o
        k = cyl(nm + "_knob", 0.012, (-HINGE[0], 0, 0.2555 - HINGE[2]), 0.007, M["plastic"], bev=0.002); k.parent = G["lid_pivot"]; G[nm + "_knob"] = k
    # ---------- spout (pouring lip at -x): a short half-cone shell on the rim, always full
    sp_prof = [(0.0, 0.0), (0.020, 0.0), (0.0, 0.0)]
    spv = []; spf = []; NA = 24
    for i in range(3):
        for k in range(NA + 1):
            a = -math.pi / 2 + math.pi * k / NA; L = (0.0, 0.020, 0.036)[i]; w = (0.034, 0.024, 0.013)[i]; dz = (0.0, 0.006, 0.014)[i]
            spv.append((-0.0728 - L, w * math.sin(a), 0.218 + dz - 0.016 * abs(math.cos(a)) * (1 - i / 3)))
    for i in range(2):
        for k in range(NA): spf.append((i * (NA + 1) + k, i * (NA + 1) + k + 1, (i + 1) * (NA + 1) + k + 1, (i + 1) * (NA + 1) + k))
    G["spout"] = mesh_obj("spout", spv, spf, M["body"]); sd = G["spout"].modifiers.new("sd", "SOLIDIFY"); sd.thickness = 0.0024
    # ---------- handle (hollow shell) full + cut, and the steam tube inside (teal), full + cut
    hp = catmull(HANDLE, 12)
    G["handle_full"] = sweep("handle", hp, 0.0105, 0.0135, M["plastic"], segs=40, wall=0.0018)
    G["handle_cut"] = sweep("handlec", hp, 0.0105, 0.0135, M["plastic"], 0.0, math.pi, segs=24, wall=0.0018)
    G["tube_cut"] = sweep("tubec", TUBE_PATH, 0.0031, 0.0031, M["tube"], 0.0, math.pi, segs=16, wall=0.0008)
    # ---------- switch unit under the floor (cutaway only): housing (back half), disc, rod, leaf, contacts, wires
    U = []
    U.append(box("hs_back", (0.055, 0.0135, 0.0248), (0.044, 0.0015, 0.0222), M["plasticin"]))
    U.append(box("hs_top", (0.0405, 0.0065, 0.0350), (0.015, 0.0145, 0.0016), M["plasticin"])); U.append(box("hs_top2", (0.0675, 0.0065, 0.0350), (0.019, 0.0145, 0.0016), M["plasticin"]))
    U.append(box("hs_bot", (0.055, 0.0065, 0.0145), (0.044, 0.0145, 0.0016), M["plasticin"]))
    U.append(box("hs_seat", (0.052, 0.0065, 0.0262), (0.030, 0.0145, 0.0012), M["plasticin"]))      # ring seat of the disc (shelf)
    seat_hole = cyl("seat_hole", DISC_R - 0.0012, (DISC_C[0], 0.0, 0.0262), 0.004, M["plasticin"])
    b_ = U[-1].modifiers.new("hole", "BOOLEAN"); b_.object = seat_hole; b_.operation = "DIFFERENCE"; seat_hole.hide_render = True; seat_hole.hide_viewport = True
    disc = Dome("disc", DISC_R, DISC_H, 0.0005, (DISC_C[0], 0.0, DISC_C[2]), 0.0, math.pi, M["steel"], M["brass"])
    rod = cyl("rod", 0.0012, (DISC_C[0], 0.0, 0.0), 0.0100, M["steel"], v=24); ROD_Z0 = DISC_C[2] - 0.0005 - DISC_H * 0.0 - 0.0040 - 0.0003
    LEAF_PIV = (0.036, 0.0, 0.0200)
    leaf_p = link(bpy.data.objects.new("leafpiv", None)); leaf_p.location = LEAF_PIV
    leaf = box("leaf", (0.019, 0.0, 0.0), (0.038, 0.0060, 0.0005), M["copper"], bev=0.0001); leaf.parent = leaf_p
    c1 = cyl("cont1", 0.0016, (0.034, 0.0, 0.0007), 0.0010, M["silver"], v=24); c1.parent = leaf_p
    c2 = cyl("cont2", 0.0016, (LEAF_PIV[0] + 0.034, 0.0, LEAF_PIV[2] + 0.0022), 0.0010, M["silver"], v=24)
    brk = box("bracket", (LEAF_PIV[0] + 0.034, 0.0, LEAF_PIV[2] + 0.0060), (0.0040, 0.0060, 0.0044), M["copper"], bev=0.0002)
    anch = box("anchor", (LEAF_PIV[0] - 0.002, 0.0, LEAF_PIV[2] - 0.0010), (0.006, 0.0070, 0.0060), M["plasticin"])
    w1 = sweep("wire1", catmull([(LEAF_PIV[0] - 0.004, 0.006, 0.019), (0.031, 0.008, 0.027), (0.034, 0.006, 0.0335)], 10), 0.0007, 0.0007, M["wire"], segs=12)
    w2 = sweep("wire2", catmull([(LEAF_PIV[0] + 0.037, 0.006, 0.027), (0.074, 0.008, 0.031), (0.070, 0.006, 0.0335)], 10), 0.0007, 0.0007, M["wire2"], segs=12)
    U += [disc_o for disc_o, _, _ in disc.objs] + [rod, leaf, c1, c2, brk, anch, w1, w2]
    G["unit"] = U
    # ---------- exterior switch lever + indicator (on the skirt, facing the camera side)
    PH = -0.42
    lv_p = link(bpy.data.objects.new("leverpiv", None)); lv_p.location = (0.0822 * math.cos(PH), 0.0822 * math.sin(PH), 0.033); lv_p.rotation_euler = (0, 0, PH)
    lv = box("lever", (0.0035, 0.0, -0.006), (0.006, 0.014, 0.016), M["ink"], bev=0.0015); lv.parent = lv_p
    PL = -0.80
    led = cyl("led", 0.0030, (0.0822 * math.cos(PL), 0.0822 * math.sin(PL), 0.032), 0.003, M["led"], rot=(0, math.pi / 2, PL), bev=0.0006)
    G["ext"] = [lv, led]
    # ---------- steam puffs in the tube (cutaway) - small soft white spheres
    PUFF = [sphere(f"puff{k}", 0.0019, (0, 0, 0), M["steam"], 12) for k in range(18)]
    for p in PUFF: p.hide_render = True
    # ---------- bench (x = BX): slab, clamp, two strips, scale, demo disc on 3 pins
    Bn = []
    Bn.append(box("slab", (BX + 0.05, 0.02, 0.004), (0.26, 0.16, 0.008), M["bench"], bev=0.002))
    Bn.append(box("clamp", (BX - 0.008, 0.0, 0.017), (0.018, 0.040, 0.026), M["steel"], bev=0.001))
    Bn.append(box("clampjaw", (BX - 0.008, 0.0, STRIP_Z + 0.004), (0.020, 0.042, 0.006), M["ink"], bev=0.001))
    s_steel = box("strip_steel", (0, 0, 0), (1, 1, 1), M["steel"], bev=0.0)
    s_brass = box("strip_brass", (0, 0, 0), (1, 1, 1), M["brass"], bev=0.0)
    # bonded strip: one mesh per layer, bent per frame
    NS = 60

    def strip_mesh(name, m):
        vs = []; fs = []
        for i in range(NS + 1):
            for (yy, zz) in ((-STRIP_W / 2, 0), (STRIP_W / 2, 0), (STRIP_W / 2, 1), (-STRIP_W / 2, 1)): vs.append((i / NS, yy, zz))
        for i in range(NS):
            for k in range(4):
                a, b2 = i * 4 + k, i * 4 + (k + 1) % 4; fs.append((a, b2, b2 + 4, a + 4))
        fs.append((3, 2, 1, 0)); fs.append((NS * 4, NS * 4 + 1, NS * 4 + 2, NS * 4 + 3))
        return mesh_obj(name, vs, fs, m, smooth=False)
    bond_s, bond_b = strip_mesh("bond_steel", M["steel"]), strip_mesh("bond_brass", M["brass"])
    base_co = {}
    for o in (bond_s, bond_b):
        co = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); base_co[o.name] = co.reshape(-1, 3).copy()
    ddisc = Dome("ddisc", DEMO_R, DEMO_H, 0.0007, DEMO_DISC, 0.0, 2 * math.pi, M["steel"], M["brass"], nr=16, segs=96)
    SEAT = lathe("dseat", [(DEMO_R - 0.0012, 0.0080), (DEMO_R + 0.0022, 0.0080), (DEMO_R + 0.0022, 0.0115), (DEMO_R - 0.0012, 0.0115)], M["ink"], 96, closed_prof=True)
    SEAT.location = (DEMO_DISC[0], DEMO_DISC[1], 0.0); Bn.append(SEAT)
    for i in range(11):   # engraved scale marks on the slab under the strips (every 10 mm)
        Bn.append(box(f"mk{i}", (BX + 0.010 * i, -0.024, 0.0081), (0.0007, 0.010 if i % 5 == 0 else 0.006, 0.0003), M["scale"], bev=0.0))
    BENCH = Bn + [s_steel, s_brass, bond_s, bond_b] + [o for o, _, _ in ddisc.objs]
    # ---------- lights: soft key / fill / rim for the kettle, and a small rig for the bench
    def alight(energy, size, col, off, tgt):
        o = rk.area_light(sc, (0, -1, 1), energy, size, (0, 0, 0)); o.data.color = col; o.data.shape = "DISK"; o.location = V(off); rk.look_at(o, tgt); return o
    alight(55, 1.2, (1.0, 0.96, 0.91), (-0.9, -1.1, 1.2), (0, 0, 0.13)); alight(20, 1.6, (0.92, 0.96, 1.0), (1.1, -0.9, 0.5), (0, 0, 0.12))
    alight(40, 0.8, (1.0, 1.0, 1.0), (0.3, 0.9, 0.9), (0, 0, 0.15))
    alight(22, 0.7, (1.0, 0.97, 0.93), (BX - 0.4, -0.5, 0.6), (BX + 0.05, 0, 0.02)); alight(9, 0.8, (0.93, 0.96, 1.0), (BX + 0.5, -0.4, 0.3), (BX + 0.05, 0, 0.02))
    cam = rk.camera(sc, (0, -2, 0.2), (0, 0, 0.15), 50); cam.rotation_mode = "QUATERNION"; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24.0
    cam.data.clip_start = 0.004; cam.data.clip_end = 20; cam.data.dof.use_dof = True

    def aim(loc, tgt):
        d_ = V(tgt) - V(loc); zc_ = -d_.normalized(); xc = V((0, 0, 1)).cross(zc_).normalized(); yc = zc_.cross(xc)
        return Matrix((xc, yc, zc_)).transposed().to_quaternion()

    def show(objs, on):
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o.hide_render = not on

    def update(t, f):
        cut = cutaway(t); bch = bench(t)
        show([G["body_full"], G["skirt_full"], G["handle_full"], G["lid_full"], G["lid_full_knob"]] + G["ext"], not cut)
        show([G["body_cut"], G["skirt_cut"], G["handle_cut"], G["lid_cut"], G["lid_cut_knob"], G["tube_cut"], G["water"], G["plate_cut"], G["elem_cut"], G["floor_cut"]] + G["unit"], cut)
        # element glow + indicator
        pw = power(t)
        M["element"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6 * pw
        M["led"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 9.0 * pw
        # lid
        G["lid_pivot"].rotation_euler = (0, math.radians(70) * lid_k(t), 0)
        # lever: ON = tilted down, OFF = up
        lv.rotation_euler = (0, math.radians(lerp(14, -14, lever_k(t))), 0)
        # water ripple + bubbles
        bo = boil(t)
        if cut:
            c2 = wco.copy(); x, y = wco[wtop, 0], wco[wtop, 1]
            c2[wtop, 2] = Z_WATER + bo * 0.0018 * (np.sin(x * 260 + t * 11) * np.cos(y * 240 - t * 9) + 0.6 * np.sin((x + y) * 410 + t * 17))
            G["water"].data.vertices.foreach_set("co", c2.ravel()); G["water"].data.update()
        for b in BUB:
            vis = cut and b["lvl"] < bo
            b["o"].hide_render = not vis
            if vis:
                H = Z_WATER - Z_PLATE - 0.006; ph = (b["ph"] + t * b["v"] / H) % 1.0; z = Z_PLATE + 0.003 + ph * H
                r = b["rmax"] * (0.45 + 0.55 * ph) * (0.6 + 0.4 * bo); b["o"].scale = (r, r, r * 0.92)
                b["o"].location = (b["x"] + 0.002 * math.sin(t * 7 + b["ph"] * 20), b["y"], z)
        # steam puffs
        us = steam_tube(t) if cut else []
        for k, p in enumerate(PUFF):
            if k < len(us):
                p.hide_render = False; q = tube_pt(us[k]); p.location = (q[0], 0.0015, q[2]); s_ = 0.8 + 0.35 * math.sin(k * 2.1 + t * 9); p.scale = (s_, s_, s_)
            else: p.hide_render = True
        # snap disc, rod, leaf
        s = snap_kettle(t); disc.set(s)
        rz = DISC_C[2] - 0.0005 + disc.mid(s) - 0.0040 - 0.0001     # rod hangs under the disc centre (touching the bottom layer)
        rk_ = rod_k(t); rod.location = (DISC_C[0], 0.0, min(rz, DISC_C[2] - 0.0005 + DISC_H - 0.0041))
        rod.location.z = lerp(DISC_C[2] - 0.0005 + DISC_H - 0.0051, DISC_C[2] - 0.0005 - DISC_H - 0.0051, rk_)
        rod_bot = rod.location.z - 0.0050                                  # leaf follows the rod (rotates about its anchor)
        ang = math.atan2(max(0.0, (LEAF_PIV[2] + 0.00025) - rod_bot), DISC_C[0] - LEAF_PIV[0]) if rod_bot < LEAF_PIV[2] + 0.00025 else 0.0
        leaf_p.rotation_euler = (0, ang, 0)
        # bench
        show(BENCH, bch)
        g = grow(t); bd = bond(t); bn = bend(t)
        sep = bd < 1e-6 and t < T5 + 0.01
        Ls = STRIP_L + S_DL * GROW_X * g; Lb = STRIP_L + B_DL * GROW_X * g
        show([s_steel, s_brass], bch and t < T5 + 0.80)
        show([bond_s, bond_b], bch and t >= T5 + 0.80 and t < T_DOMED - 0.12)
        s_steel.scale = (Ls, STRIP_W, LAYER); s_steel.location = (BX + Ls / 2, 0.006 * (1 - bd), STRIP_Z - LAYER / 2)
        yb = lerp(-0.012, 0.006 * (1 - bd), bd); zb = lerp(STRIP_Z - LAYER / 2, STRIP_Z + LAYER / 2, bd)
        s_brass.scale = (Lb, STRIP_W, LAYER); s_brass.location = (BX + Lb / 2, yb if bd > 0 else -0.012, zb)
        # bonded strip: arc with tip drop BEND_TIP*bn (brass on top expands more -> curls down)
        tip = BEND_TIP * bn
        kap = 2 * tip / STRIP_L ** 2 if tip > 1e-7 else 0.0
        for o, z0 in ((bond_s, STRIP_Z - LAYER), (bond_b, STRIP_Z)):
            co = base_co[o.name].copy(); u = co[:, 0] * STRIP_L; zz = z0 + co[:, 2] * LAYER
            if kap > 0:
                Rm = 1.0 / kap; rr_ = Rm + (zz - STRIP_Z)          # centre of curvature below the strip (curls down)
                th = u / Rm; co[:, 0] = BX + rr_ * np.sin(th); co[:, 2] = STRIP_Z - Rm + rr_ * np.cos(th)
            else:
                co[:, 0] = BX + u; co[:, 2] = zz
            co[:, 1] = co[:, 1]
            o.data.vertices.foreach_set("co", co.ravel()); o.data.update()
        ddisc.set(snap_demo(t), disc_bounce(t))
        for o in Bn[1:3]: o.hide_render = not (bch and t < T_DOMED - 0.12)
        for o in Bn:
            if o.name.startswith("mk"): o.hide_render = not (bch and t < T_DOMED - 0.12)
        for o in [SEAT] + [o_ for o_, _, _ in ddisc.objs]: o.hide_render = not (bch and t >= T_DOMED - 0.12)
        (loc, tgt), lens, fs = cam_at(t)
        cam.data.lens = lens; cam.location = loc; cam.rotation_quaternion = aim(loc, tgt)
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length; cam.data.dof.aperture_fstop = fs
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
