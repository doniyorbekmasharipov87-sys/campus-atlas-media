"""Bolt & Nib workshop set: wooden workbench, pegboard wall, window light, props (tin can, cheese, pencil, ruler, matchbox,
mug, thread spool, screws). World unit = 1 mm, bench top z = 0, camera usually looks toward +y."""
import math, bpy
from mathutils import Vector as V
import realkit as rk
from kit3d import empty, link, cyl, box, torus, mesh, lathe, slab, FY, PI
from bn_chars import mat, hexcol, sphere


def wood(name, h1, h2, scale=0.02, rough=0.55):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    tc, mp, wv, nz, ramp, bp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexWave"), N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeBump")
    mp.inputs["Scale"].default_value = (scale, scale * 6, scale); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 2.0; wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3
    nz.inputs["Scale"].default_value = 3.0
    ramp.color_ramp.elements[0].color = (*hexcol(h1), 1); ramp.color_ramp.elements[1].color = (*hexcol(h2), 1)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs[0]); nt.links.new(wv.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    bp.inputs["Strength"].default_value = 0.08; nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough; return m


def build_set(sc, can_xy=(0.0, 70.0)):
    W = {}
    BENCH = wood("bench", "#B98D5E", "#9C7047", scale=0.012, rough=0.58)
    box((900.0, 520.0, 40.0), (40.0, 60.0, -20.0), BENCH, bev=2.0)
    WALL = mat("pegboard", "#9FC3BC", 0.0, 0.68, bump=0.02, bscale=2)
    wall = box((1400.0, 10.0, 900.0), (40.0, 330.0, 300.0), WALL, bev=0.0)
    HOLE = mat("peghole", "#5E7C77", 0.0, 0.8)
    for i in range(-14, 16):
        for j in range(0, 14):
            if (i + j) % 1 == 0: cyl(2.6, 1.0, (40 + i * 30.0, 324.6, 20 + j * 30.0), HOLE, 12, rot=FY)
    # tools on the pegboard (soft, out of focus): hammer + screwdriver + scissors-like shapes, muted colours
    HAND = mat("tool_handle", "#3F6D9E", 0.0, 0.55); STL = rk.material("tool_steel", (0.55, 0.56, 0.58), 1.0, 0.4)
    cyl(9.0, 110.0, (-170.0, 315.0, 160.0), HAND, 32, rot=(0, 0, 0)); cyl(3.0, 90.0, (-170.0, 315.0, 255.0), STL, 24, rot=(0, 0, 0))
    box((26.0, 18.0, 120.0), (210.0, 315.0, 190.0), mat("hammer_wood", "#B2865A", 0.0, 0.6), bev=4.0); box((90.0, 22.0, 30.0), (210.0, 315.0, 262.0), STL, bev=3.0)
    # props
    CAN = mat("can_tin", "#A9ADB2", 0.6, 0.38); LABEL = mat("can_label", "#3D5A99", 0.0, 0.55); STRIPE = mat("can_stripe", "#EDE3C8", 0.0, 0.55)
    cx, cy = can_xy
    lathe("can", [(0.0, 0.01), (0.0, 33.0), (2.5, 34.0), (104.0, 34.0), (105.5, 33.0), (105.5, 0.01)], CAN, ax="z", n=96).location = (cx, cy, 0)
    lathe("label", [(14.0, 34.25), (92.0, 34.25), (92.0, 34.55), (14.0, 34.55)], LABEL, ax="z", n=96).location = (cx, cy, 0)
    lathe("stripe", [(48.0, 34.6), (58.0, 34.6), (58.0, 34.8), (48.0, 34.8)], STRIPE, ax="z", n=96).location = (cx, cy, 0)
    for zz in (8.0, 98.0): torus(34.2, 0.8, (cx, cy, zz), CAN, None, rot=(0, 0, 0), seg_=96)
    W["can_top"] = 105.5
    # pencil (hexagonal) along y at x = 170, axis height 4.0 (flat side down): circumradius 4.6
    PEN = mat("pencil", "#E3B23C", 0.0, 0.5); ERA = mat("eraser", "#D98C95", 0.0, 0.6); FER = rk.material("ferrule", (0.70, 0.70, 0.72), 1.0, 0.35)
    WOODP = mat("pencil_wood", "#E8C99A", 0.0, 0.6); LEAD = mat("lead", "#2B2C2E", 0.0, 0.45)
    pen = empty("PENCIL"); pen.location = (170.0, -20.0, 4.0)
    c = cyl(4.6, 120.0, (0, 60.0, 0), PEN, 6, rot=(PI / 2, 0, 0), parent=pen); c.rotation_euler = (PI / 2, 0, PI / 6)
    cyl(4.4, 10.0, (0, 125.0, 0), FER, 32, rot=FY, parent=pen); cyl(4.3, 9.0, (0, 134.0, 0), ERA, 32, rot=FY, parent=pen)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=4.6, depth=16.0, location=(0, -8.0, 0), rotation=(PI / 2, 0, 0)); cn = bpy.context.active_object; cn.data.materials.append(WOODP); cn.parent = pen
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=1.4, depth=4.5, location=(0, -14.2, 0), rotation=(PI / 2, 0, 0)); ld = bpy.context.active_object; ld.data.materials.append(LEAD); ld.parent = pen
    W["pivot"] = (170.0, 4.0 + 4.6 * math.cos(PI / 6))     # flat-down hexagon: top of pencil = apothem above axis
    # ruler: 220 x 26 x 3, pivot point = underside centre at x = 170 (left arm 150, right arm 70)
    RUL = wood("ruler", "#E3C79C", "#D4B486", scale=0.03, rough=0.5); TICK = mat("tick", "#3A3530", 0.0, 0.6)
    rul = empty("RULER"); rul.rotation_mode = "XYZ"
    box((220.0, 26.0, 3.0), (-150.0 + 110.0, 0, 1.5), RUL, bev=0.4, parent=rul)
    for k in range(0, 221, 5):
        L = 7.0 if k % 10 == 0 else 4.0
        box((0.5, L, 0.12), (-150.0 + k, -13.0 + L / 2 + 0.3, 3.06), TICK, bev=0.0, parent=rul)
    W["ruler"] = rul
    # matchbox: 52 x 36 x 28, drawer slightly out
    MB = mat("matchbox", "#A9443E", 0.0, 0.6); MBL = mat("matchlabel", "#EDE3C8", 0.0, 0.55); MBS = mat("striker", "#5A4636", 0.0, 0.85)
    box((52.0, 36.0, 28.0), (290.0, 0.0, 14.0), MB, bev=0.8); box((30.0, 0.3, 14.0), (290.0, -18.1, 14.0), MBL, bev=0.0)
    box((44.0, 0.4, 20.0), (290.0, 18.15, 14.0), MBS, bev=0.0)
    W["matchbox"] = (290.0, 0.0, 28.0)
    # cheese wedge on the can (triangular prism with holes)
    CH = mat("cheese", "#E9C55E", 0.0, 0.55, sss=0.12, bump=0.04, bscale=8); CHC = mat("cheese_cut", "#F0D277", 0.0, 0.6)
    ch = empty("CHEESE"); ch.location = (cx, cy, W["can_top"])
    vs = [(-22, -15, 0), (22, -15, 0), (-22, 15, 0), (22, 15, 0), (-22, -15, 24), (-22, 15, 24)]
    fs = [(0, 1, 3, 2), (0, 2, 5, 4), (0, 4, 1), (2, 3, 5), (1, 4, 5, 3)]
    wedge = mesh("cheese", vs, fs, CH, ch, split=30); wedge.data.materials.append(CHC)
    bev = wedge.modifiers.new("b", "BEVEL"); bev.width = 1.2; bev.segments = 3
    holes = []
    for (hx, hy, hz, hr) in ((-12, -15, 8, 4.0), (4, -15, 5, 3.0), (-16, 15, 14, 3.5), (-22, 0, 12, 4.5), (8, 15, 4, 2.6), (-6, -15, 15, 2.4)):
        hs = sphere(hr, (hx, hy, hz), CHC, ch, seg=24, rings=12); hs.hide_render = True; holes.append(hs)
        bo = wedge.modifiers.new("h", "BOOLEAN"); bo.object = hs; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
    W["cheese"] = ch; W["cheese_mesh"] = wedge; W["CHC"] = CHC
    # background props: mug, thread spool, screws
    MUG = mat("mug", "#C9D6E6", 0.0, 0.42, coat=0.3); COCOA = mat("cocoa", "#5B3B2E", 0.0, 0.25)
    lathe("mug", [(0.0, 0.01), (0.0, 38.0), (95.0, 40.0), (95.0, 36.0), (6.0, 34.0), (6.0, 0.01)], MUG, ax="z", n=96).location = (-170.0, 170.0, 0)
    cyl(35.0, 2.0, (-170.0, 170.0, 80.0), COCOA, 64, rot=(0, 0, 0))
    torus(18.0, 5.0, (-210.0, 170.0, 50.0), MUG, None, rot=(PI / 2, 0, 0), seg_=48)
    SP = wood("spoolwood", "#D6B98F", "#C4A27A", 0.05); TH = mat("thread", "#6E5AA8", 0.0, 0.7, sheen=0.4, bump=0.3, bscale=200)
    lathe("spool", [(0, 0.01), (0, 22), (5, 22), (5, 15), (43, 15), (43, 22), (48, 22), (48, 0.01)], SP, ax="z", n=64).location = (320.0, 150.0, 0)
    lathe("thread", [(5, 15), (43, 15), (43, 20.5), (5, 20.5)], TH, ax="z", n=64).location = (320.0, 150.0, 0)
    for (sx, sy, a) in ((80.0, -70.0, 0.4), (230.0, -60.0, 1.9), (-90.0, -40.0, 2.6)):
        s = empty("screw"); s.location = (sx, sy, 2.2); s.rotation_euler = (0, PI / 2, a)
        cyl(2.0, 16.0, (0, 0, 0), STL, 16, rot=(0, 0, 0), parent=s); cyl(4.0, 2.2, (0, 0, 8.5), STL, 24, rot=(0, 0, 0), parent=s)
    # lights: window key from the left, soft fill, rim; world = soft daylight
    KEY = rk.area_light(sc, (-700.0, -350.0, 650.0), 2.2e7, 900, (60.0, 40.0, 40.0)); KEY.data.color = (1.0, 0.97, 0.92)
    FIL = rk.area_light(sc, (650.0, -600.0, 250.0), 5.0e6, 900, (60.0, 40.0, 40.0)); FIL.data.color = (0.92, 0.95, 1.0)
    RIM = rk.area_light(sc, (250.0, 600.0, 450.0), 6.0e6, 600, (60.0, 0.0, 40.0)); RIM.data.color = (1.0, 0.98, 0.95)
    for Lt in (KEY, FIL, RIM): Lt.visible_camera = False
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*hexcol("#DDE6E8"), 1); bg.inputs[1].default_value = 0.6
    return W
