"""OPEN DIFFERENTIAL — one engine, two wheel speeds. Campus Atlas Europe YouTube Short, 22 Dec 2026 17:00.
Real 3D, Blender Cycles; every part is driven per frame by update(t) from motion.py / geom.py (spherical-involute bevel gears).
World unit = 2.5 cm (road model at true scale; the differential is drawn larger: 0.6 unit per geom cm).
python3 scene.py still t1,t2 OUT [spp] [WxH]  |  python3 scene.py F0 F1 OUT [spp] [WxH] [step]"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from kit3d import *
import geom as G
from motion import *
U = 1 / 0.025; RT, HT, WB, RWU = G.RTURN * U, G.TRACK * U / 2, G.WBASE * U, G.RW * U     # 300, 30, 108, 14 units
DS_ = 0.6; ZA = RWU

def build(res, spp):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; sc.cycles.denoising_quality = "BALANCED"; sc.cycles.glossy_bounces = 3
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    CH = rk.material("chrome", (0.95, 0.95, 0.97), 1, 0.11); ST = brushed("steel", (0.74, 0.75, 0.78), 0.24, (0.4, 9, 9))
    TI = brushed("titan", (0.27, 0.285, 0.32), 0.34, (0.5, 3, 3)); DK = rk.material("dark", (0.035, 0.035, 0.042), 0.85, 0.26); LT = lathed("lathed", (0.60, 0.61, 0.65), 0.27)
    CM, VM, EMt = rk.material("cm", (0.0, 0.62, 0.85), 1, 0.2), rk.material("vm", (0.42, 0.14, 0.88), 1, 0.2), rk.material("em", (0.0, 0.66, 0.34), 1, 0.2)
    RB = rk.material("rubber", (0.022, 0.022, 0.026), 0, 0.42)
    CE, VE, EE, WE = emis("ce", CYAN, 1.5), emis("ve", (0.42, 0.10, 0.98), 1.9), emis("ee", EMERALD, 1.8), emis("we", (0.75, 0.82, 1), 0.55)
    fl = rk.floor(rk.material("floor", (0.004, 0.004, 0.006), 0, 0.10)); fl.scale = (60, 60, 1)
    # ---------------------------------------------------------------- moving frames
    TURN = empty("TURN"); TURN.location = (-RT, 0, 0)                 # turn centre: rotates the car (shot B)
    CAR = empty("CAR", TURN); CAR.location = (RT, 0, 0)
    ROAD = empty("ROAD"); ROAD.location = (-RT, 0, 0)                 # rotates under the car (shots A, G)
    AX = empty("AX", CAR); AX.location = (0, 0, ZA)                   # rear axle centre
    # ---------------------------------------------------------------- wheels
    def wheel(parent, s, col, colm, tread=44):
        W_ = empty("wh", parent)
        prof = [(-3.6, 9.4), (-4.2, 10.2), (-4.3, 11.8), (-3.7, 13.2), (-2.9, 13.75), (2.9, 13.75), (3.7, 13.2), (4.3, 11.8), (4.2, 10.2), (3.6, 9.4)]
        lathe("tyre", prof, RB, "x", 96, W_)
        vs, fs = [], []
        for k in range(tread):                                        # tread blocks up to the rolling radius 14
            for row, (x0, x1, sh) in enumerate(((-3.5, -1.25, 0), (-0.95, 0.95, 0.5), (1.25, 3.5, 0))):
                a0 = 2 * PI * (k + sh) / tread; a1 = a0 + 2 * PI / tread * 0.74; b = len(vs)
                for q in (13.6, RWU):
                    for a in (a0, a1):
                        for x in (x0, x1): vs.append((x, -q * math.sin(a), q * math.cos(a)))
                fs += [tuple(b + i for i in f) for f in ((4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))]
        mesh("tread", vs, fs, RB, W_, smooth_=False)
        lathe("rim", [(-3.7, 9.5), (3.7, 9.5), (3.7, 9.0), (2.6, 8.5), (-2.6, 8.5), (-3.7, 9.0)], CH, "x", 96, W_)
        o = lathe("glow", [(s * 3.72, 9.42), (s * 3.95, 9.35), (s * 3.95, 9.05), (s * 3.72, 9.0)], col, "x", 96, W_)
        o = lathe("glow2", [(-s * 3.72, 9.42), (-s * 3.95, 9.35), (-s * 3.95, 9.05), (-s * 3.72, 9.0)], col, "x", 96, W_)
        for sd in (-1, 1):
            for k in range(3): lathe("stripe", [(sd * 4.25, 10.9), (sd * 4.42, 10.9), (sd * 4.42, 11.7), (sd * 4.25, 11.7)], col, "x", 14, W_, 2 * PI * k / 3 - 0.36, 2 * PI * k / 3 + 0.36)
        for k in range(5):
            for d in (-0.16, 0.16):
                a = 2 * PI * k / 5 + d; box((1.3, 0.95, 7.2), (s * 1.6, -5.4 * math.sin(a), 5.4 * math.cos(a)), colm if k == 0 else CH, (a, 0, 0), 0.15, W_)
            a = 2 * PI * (k + .5) / 5; cyl(0.38, 0.6, (s * 2.7, -1.75 * math.sin(a), 1.75 * math.cos(a)), CH, 6, (0, PI / 2, 0), 0.04, W_)
        for sd in (1, -1): box((0.25, 1.0, 5.6), (sd * 2.35 + s * 1.6 * (0 if sd * s < 0 else 0) , 0, 5.6), col, (0, 0, 0), 0.05, W_)
        lathe("hub", [(-2.2, 0.01), (-2.2, 2.7), (2.4, 2.7), (2.9, 1.2), (2.9, 0.01)] if s > 0 else [(2.2, 0.01), (2.2, 2.7), (-2.4, 2.7), (-2.9, 1.2), (-2.9, 0.01)], ST, "x", 64, W_)
        lathe("disc", [(-s * 3.2, 2.6), (-s * 3.2, 7.4), (-s * 2.7, 7.4), (-s * 2.7, 2.6)], ST, "x", 72, W_); return W_
    WL, WR = wheel(AX, -1, CE, CM), wheel(AX, 1, EE, EMt); WL.location.x, WR.location.x = -HT, HT
    # ---------------------------------------------------------------- axle tubes and housing (in differential cm, empty DIF scaled 0.6)
    DIF = empty("DIF", AX); DIF.scale = (DS_,) * 3
    TUBES = empty("TUBES", DIF)
    for s in (-1, 1):
        lathe("tube", [(s * 21, 2.5), (s * 21, 3.3), (s * 43, 3.3), (s * 43, 2.5)], TI, "x", 64, TUBES)
        lathe("fl", [(s * 20.4, 2.5), (s * 20.4, 4.8), (s * 21.4, 4.8), (s * 21.4, 2.5)], ST, "x", 64, TUBES); lathe("band", [(s * 22.2, 3.3), (s * 22.2, 3.5), (s * 22.8, 3.5), (s * 22.8, 3.3)], CE if s < 0 else EE, "x", 64, TUBES)
    HF, HB = empty("HF", DIF), empty("HB", DIF); S0, S1 = 14.0, 14.8
    dome = lambda sg, a_end: [(sg * S1 * math.sin(a), S1 * math.cos(a)) for a in np.linspace(0, a_end, 14)] + [(sg * S0 * math.sin(a), S0 * math.cos(a)) for a in np.linspace(a_end, 0, 14)]
    HG = rk.material("hous", (0.30, 0.315, 0.35), 1, 0.30)
    lathe("front", dome(1, math.radians(70)), HG, "y", 96, HF); lathe("ffl", [(0.05, 13.9), (0.05, 16.6), (1.3, 16.6), (1.3, 13.9)], ST, "y", 96, HF)
    lathe("nose", [(12.8, 2.2), (12.8, 5.6), (19, 4.2), (24, 3.9), (24, 2.2)], HG, "y", 72, HF); lathe("noseg", [(23, 3.9), (23, 4.15), (23.6, 4.15), (23.6, 3.9)], VE, "y", 72, HF)
    for s in (-1, 1): lathe("stub", [(s * 13.6, 2.4), (s * 13.0, 5.4), (s * 16.5, 3.9), (s * 20.3, 3.5), (s * 20.3, 2.4)], HG, "x", 64, HF)
    lathe("cover", dome(-1, PI / 2 - 0.001), HG, "y", 96, HB); lathe("cfl", [(-0.05, 13.9), (-0.05, 16.6), (-1.1, 16.6), (-1.1, 13.9)], ST, "y", 96, HB)
    for q in (5.2, 9.0): a = math.acos(q / S1); lathe("rib", [(-S1 * math.sin(a) + 0.2, q - .25), (-S1 * math.sin(a) - 0.35, q - .25), (-S1 * math.sin(a) - 0.35, q + .25), (-S1 * math.sin(a) + 0.4, q + .25)], CE if q < 6 else ST, "y", 96, HB)
    cyl(1.3, 0.9, (0, -15.0, 0), CH, 6, FY, 0.1, HB)
    for k in range(12):
        a = 2 * PI * (k + .5) / 12; cyl(0.75, 0.9, (15.4 * math.sin(a), -1.5, 15.4 * math.cos(a)), CH, 6, FY, 0.08, HB); cyl(0.75, 0.9, (15.4 * math.sin(a), 1.7, 15.4 * math.cos(a)), CH, 6, FY, 0.08, HF)
    # ---------------------------------------------------------------- differential: cage + ring gear, side gears, spiders, drive pinion
    CG, SL, SR = empty("CG", DIF), empty("SL", DIF), empty("SR", DIF); PN = empty("PN", DIF); PNS = empty("PNS", DIF)
    S1_, S2_ = empty("S1", CG), empty("S2", CG); fr = G.frame
    bevelgear("ringg", G.pts(G.ring(), "ring"), fr("ring"), G.LR, 0.74, 8.2, ST, CG)
    lathe("ringb", [(3.0, 8.0), (3.0, 11.3), (4.9, 11.3), (4.9, 8.0)], LT, "x", 128, CG); lathe("ringe", [(4.0, 11.25), (4.0, 11.45), (4.4, 11.45), (4.4, 11.25)], VE, "x", 128, CG)
    bevelgear("sr", G.pts(G.side(), "+x"), fr("+x"), G.LS, 0.60, 1.2, EMt, SR); bevelgear("sl", G.pts(G.side(), "-x"), fr("-x"), G.LS, 0.60, 1.2, CM, SL)
    for s, P_, m, e in ((1, SR, EMt, EE), (-1, SL, CM, CE)):
        lathe("boss", [(s * 2.2, 1.2), (s * 2.2, 3.1), (s * 3.0, 3.1), (s * 3.2, 2.3), (s * 4.5, 2.3), (s * 4.5, 1.2)], m, "x", 72, P_)
        lathe("shaft", [(s * 1.55, 0.01), (s * 1.55, 1.25), (s * 46, 1.25), (s * 46, 0.01)], CH, "x", 48, P_)
        lathe("collar", [(s * 9.6, 1.2), (s * 9.6, 2.5), (s * 11.6, 2.5), (s * 11.6, 1.2)], m, "x", 64, P_)
        for k in range(2): box((2.1, 0.75, 0.6), (s * 10.6, 0, 2.6 * (1 - 2 * k)), e, bev=0.06, parent=P_)
        lathe("dot", [(s * 4.55, 1.3), (s * 4.55, 1.5), (s * 4.6, 1.5), (s * 4.6, 1.3)], e, "x", 64, P_)
    bevelgear("sp1", G.pts(G.spider(), "+z"), fr("+z"), G.LS, 0.62, 0.78, VM, S1_); bevelgear("sp2", G.pts(G.spider(), "-z"), fr("-z"), G.LS, 0.62, 0.78, VM, S2_)
    for s, P_ in ((1, S1_), (-1, S2_)):
        lathe("spb", [(s * 3.7, 0.78), (s * 3.7, 1.95), (s * 4.5, 1.95), (s * 5.35, 1.6), (s * 5.35, 0.78)], VM, "z", 60, P_)
        box((0.5, 1.0, 0.35), (0, -1.55, s * 4.55), VE, bev=0.05, parent=P_)
    cyl(0.75, 14.2, (0, 0, 0), CH, 40, (0, 0, 0), 0.08, CG)
    for s in (-1, 1): cyl(1.15, 0.5, (0, 0, s * 7.0), CH, 6, (0, 0, 0), 0.06, CG)
    TC_ = rk.material("cage", (0.36, 0.38, 0.43), 1, 0.27)
    for s in (-1, 1):
        o = slab("plate", circ(6.7, 96), [circ(2.6, 48)] + [circ(0.95, 24, (4.7 * math.cos(2 * PI * (k + .5) / 6), 4.7 * math.sin(2 * PI * (k + .5) / 6))) for k in range(6)], 4.6, 5.5, TC_, CG); o.rotation_euler = (0, 0, -s * PI / 2)
        lathe("neck", [(s * 5.4, 1.35), (s * 5.4, 3.2), (s * 8.2, 3.0), (s * 8.2, 1.35)], TC_, "x", 64, CG); lathe("bearing", [(s * 6.2, 3.0), (s * 6.2, 4.5), (s * 7.9, 4.5), (s * 7.9, 3.0)], ST, "x", 64, CG)
        for a in (0, PI): lathe("bridge", [(-4.7, 5.75), (-4.7, 6.7), (4.7, 6.7), (4.7, 5.75)], TC_, "x", 16, CG, a - 0.34, a + 0.34) if s > 0 else None
    lathe("flange", [(5.0, 6.4), (5.0, 10.6), (5.7, 10.6), (5.7, 6.4)], TC_, "x", 96, CG)
    for k in range(10):
        a = 2 * PI * k / 10; cyl(0.55, 0.6, (6.0, 9.3 * math.sin(a), 9.3 * math.cos(a)), CH, 6, (0, PI / 2, 0), 0.06, CG)
    bevelgear("pin", G.pts(G.drive(), "+y"), fr("+y"), G.LR, 0.74, 1.0, CH, PN)
    lathe("pinb", [(11.6, 0.9), (11.6, 2.6), (13.5, 2.3), (13.5, 0.9)], CH, "y", 48, PN); lathe("pshaft", [(8.8, 0.01), (8.8, 1.05), (12.5, 1.6), (26, 1.6), (26, 0.01)], CH, "y", 48, PN)
    lathe("pring", [(15.5, 1.55), (15.5, 2.3), (17.5, 2.3), (17.5, 1.55)], VM, "y", 48, PN); box((0.6, 1.9, 0.5), (0, 16.5, 2.4), VE, bev=0.05, parent=PN)
    # ---------------------------------------------------------------- rolling chassis (hidden in the workshop shots)
    BODY = empty("BODY", AX)
    for s in (-1, 1):
        box((2.6, 40, 3.4), (s * 15.5, 6, 9.5), TI, bev=0.3, parent=BODY); box((2.6, 88, 3.4), (s * 15.5, 70, 7.0), TI, bev=0.3, parent=BODY); box((0.35, 88, 0.35), (s * 16.9, 70, 7.0), CE if s < 0 else EE, bev=0.05, parent=BODY)
        cyl(2.1, 5.5, (s * 15.5, 0, 4.8), VM, 32, (0, 0, 0), 0.2, BODY)
        for z in range(4): torus(2.4, 0.42, (s * 15.5, 0, 2.8 + 1.3 * z), CH, BODY, (0, 0, 0), 40)
    for y, z in ((-13, 9.5), (30, 8), (113, 7)): box((33.5, 2.6, 2.6), (0, y, z), TI, bev=0.3, parent=BODY)
    PS = empty("PS", BODY); lathe("prop", [(15.5, 0.01), (15.5, 2.2), (17, 1.5), (52, 1.5), (53.5, 2.2), (55, 2.2), (55, 0.01)], CH, "y", 40, PS); box((0.6, 34, 0.5), (0, 34, 1.55), VE, bev=0.05, parent=PS)
    lathe("gbox", [(54, 0.01), (54, 3.4), (60, 4.2), (72, 7.2), (74, 7.2), (74, 0.01)], TI, "y", 64, BODY)
    box((17, 34, 13), (0, 91, 5.5), DK, bev=0.6, parent=BODY)
    for s in (-1, 1):
        box((7.5, 32, 7), (s * 6.4, 91, 14), TI, (0, s * 0.62, 0), 0.6, BODY); box((5.2, 31, 1.6), (s * 8.7, 91, 17.2), CH, (0, s * 0.62, 0), 0.4, BODY); box((0.7, 28, 0.4), (s * 9.35, 91, 18.05), VE, (0, s * 0.62, 0), 0.08, BODY)
        for k in range(4): cyl(0.95, 7.5, (s * 3.1, 80 + 7.3 * k, 16.5), CH, 28, (0, -s * 0.75, 0), 0.05, BODY)
    box((4.6, 30, 3.2), (0, 91, 20.2), ST, bev=0.7, parent=BODY); PUL = empty("PUL", BODY); lathe("pul", [(109, 0.01), (109, 4.2), (110.6, 4.2), (110.6, 0.01)], CH, "y", 48, PUL); PUL.location.z = 3
    FS = []                                                           # steered front wheels (Ackermann angles)
    for s, e, m in ((-1, CE, CM), (1, EE, EMt)):
        st_ = empty("st", BODY); st_.location = (s * HT, WB, 0); d = math.atan2(WB, RT + s * HT); st_.rotation_euler.z = d; w = wheel(st_, s, WE, CH); FS.append((w, math.hypot(WB, RT + s * HT) / RWU))
        box((HT - 6, 2.2, 2.2), (s * HT / 2, WB, -1.5), TI, bev=0.3, parent=BODY)
    # ---------------------------------------------------------------- road: tyre tracks, edge lines, dashes
    def arc(rad, w, a0, a1, m, parent, z=0.06, n=None):
        n = n or max(2, int(abs(a1 - a0) / 0.012)); vs = []
        for i in range(n + 1):
            a = lerp(a0, a1, i / n); vs += [((rad - w / 2) * math.cos(a), (rad - w / 2) * math.sin(a), z), ((rad + w / 2) * math.cos(a), (rad + w / 2) * math.sin(a), z)]
        return mesh("arc", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m, parent, smooth_=False)
    RD = [arc(RT + s * 62, 1.0, -PI, PI, WE, ROAD) for s in (-1, 1)]; nd = 60
    for k in range(nd): a = 2 * PI * k / nd; RD += [arc(RT + s * 62, 5.0, a, a + 0.045, WE, ROAD, 0.1) for s in (-1, 1)]
    WAKE = [arc(RT + s * HT, 2.6, -1.6, 0.0, e, CAR) for s, e in ((-1, CE), (1, EE))]
    for o in WAKE: o.location = (-RT, 0, 0)
    a0, a1 = math.radians(road(A_)), math.radians(road(B_ - 1e-6)); NS = 150; GROW = []
    for s, e in ((-1, CE), (1, EE)): GROW.append([arc(RT + s * HT, 5.0, lerp(a0, a1, k / NS), lerp(a0, a1, (k + 1) / NS), e, ROAD, 0.09, 1) for k in range(NS)])
    LINE = arc(RT, 78, a0 - 0.0035, a0 + 0.0035, WE, ROAD, 0.08)
    # ---------------------------------------------------------------- workshop: stands and wheel clamp
    STD = empty("STD", AX)
    for s in (-1, 1):
        lathe("st", [(-19.4, 5.4), (-19.4, 0.01), (-18.6, 0.01), (-18.6, 5.4)], TI, "z", 6, STD).location.x = s * 17
        cyl(1.1, 16, (s * 17, 0, -11), CH, 40, (0, 0, 0), parent=STD); box((3.2, 5.2, 2), (s * 17, 0, -2.6), DK, bev=0.3, parent=STD); torus(5.42, 0.16, (s * 17, 0, -18.7), VE, STD, (0, 0, 0), 64)
    CL = empty("CL", AX); CL.location.x = -HT                          # jaws that hold the left wheel from above
    lathe("shoe", [(-4.6, RWU + .05), (-4.6, RWU + 2.6), (4.6, RWU + 2.6), (4.6, RWU + .05)], VM, "x", 40, CL, -0.62, 0.62); lathe("pad", [(-4.0, RWU + .0), (-4.0, RWU + .3), (4.0, RWU + .3), (4.0, RWU + .0)], RB, "x", 40, CL, -0.6, 0.6)
    lathe("led", [(-4.7, RWU + 1.1), (-4.7, RWU + 1.5), (4.7, RWU + 1.5), (4.7, RWU + 1.1)], VE, "x", 40, CL, -0.6, 0.6)
    cyl(1.5, 46, (0, 0, RWU + 25), CH, 40, (0, 0, 0), parent=CL); cyl(2.6, 2.2, (0, 0, RWU + 3.4), ST, 6, (0, 0, 0), 0.12, CL)
    # ---------------------------------------------------------------- lights
    def Lt(loc, en, size, col, tgt=(0, 0, 12)):
        o = rk.area_light(sc, loc, en, size, tgt); o.data.color = col; o.visible_camera = False; return o
    WS = [Lt((-52, -34, 46), 60000, 14, CYAN), Lt((54, -30, 40), 66000, 14, (0.60, 0.33, 1.0)), Lt((4, -70, 66), 70000, 34, (1, 1, 1)), Lt((0, 6, 90), 60000, 44, (0.95, 0.97, 1)), Lt((-24, 66, 50), 52000, 30, (0.85, 0.93, 1)), Lt((60, 40, 26), 34000, 20, EMERALD)]
    st = Lt((-14, -62, 16), 15000, 6, (1, 1, 1)); st.data.shape = "RECTANGLE"; st.data.size_y = 50; WS.append(st)
    CA = [Lt((-30, 90, 130), 210000, 90, (0.92, 0.96, 1), (0, 60, 0)), Lt((-120, 60, 40), 130000, 40, CYAN, (0, 60, 14)), Lt((120, 40, 40), 150000, 40, (0.6, 0.33, 1), (0, 50, 14))]
    TOP = [Lt((-20, 0, 420), 2600000, 260, (0.95, 0.97, 1), (-20, 0, 0)), Lt((-330, 0, 120), 900000, 120, CYAN, (0, 0, 10)), Lt((280, 0, 120), 900000, 120, (0.6, 0.33, 1), (0, 0, 10))]
    KEY = Lt((0, 0, 0), 9000, 7, (1, 1, 1)); KEY.rotation_mode = 'QUATERNION'
    lc = bpy.data.collections.new("nofloor"); par = set()
    for o in sc.collection.objects:
        if o.type == "MESH" and o is not fl: lc.objects.link(o)
    for o in WS[3:6] + CA + TOP: o.light_linking.receiver_collection = lc      # no light patches in the mirror floor
    cam = rk.camera(sc, (0, -60, 0), (0, 0, 0), lens=40); cam.data.sensor_fit = "AUTO"; cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.clip_end = 3000; cam.rotation_mode = "QUATERNION"
    def polar(az, el, d, c):                                          # az 0 = behind the car (-y), positive to the right
        a, e_ = math.radians(az), math.radians(el); return V(c) + V((d * math.sin(a) * math.cos(e_), -d * math.cos(a) * math.cos(e_), d * math.sin(e_)))
    D0 = V((0, 0, ZA)); L0 = (-27, 21, 186)
    def camera(t):                                                    # location, target, lens, focus, f-stop
        if t < A_:
            k = seg(t, 0, A_ + .5); c = V((lerp(0, -5, k), lerp(32, 27, k), 12)); return polar(lerp(L0[0], 34, k), lerp(L0[1], 26, k), lerp(L0[2], 168, k), c), c, 40, V((0, 0, 14)), 5
        if t < B_:
            k = smooth((t - A_) / (B_ - A_)); c = V((-34, lerp(22, 66, k), 0)); return c + V((lerp(40, 10, k), lerp(-110, -60, k), lerp(560, 530, k))), c, 40, V((0, 0, 0)), 16
        if t < C_:
            k = seg(t, B_, C_); return polar(lerp(-46, -24, k), lerp(10, 20, k), lerp(56, 37, k), D0), D0, 40, D0 + V((0, -4, 0)), 5
        if t < D_:
            k = (t - C_) / (D_ - C_); return polar(lerp(-52, -4, smooth(k)), lerp(26, 38, k), lerp(37, 35, k), D0 + V((0, 1.5 * k, 0))), D0 + V((0, 1.5 * k, 0)), 40, D0 + V((0, -2, 0)), 5
        if t < E_:
            u = (t - D_) / (E_ - D_); k = smooth(min(1, u * 2.1)); c = lerp(D0 + V((-0.2, 0, 1.4)), D0, k); return polar(lerp(4, -27, smooth(u)), lerp(12, 5, u), lerp(23, 31, k), c), c, 40, c + V((0, -1.6, 0)), 5
        if t < F_:
            u = (t - E_) / (F_ - E_); k = smooth(u); c = D0 + V((-4.0, 0, 1.0)); return polar(lerp(-37, -24, k), lerp(15, 24, k), lerp(121, 118, k), c), c, 40, D0 + V((-8, -6, 0)), 7
        w = seg(t, F_, DUR); c = V((0, 32, 12)); return polar(lerp(30, L0[0], w), lerp(34, L0[1], w), lerp(186, L0[2], w), c), c, 40, V((0, 0, 14)), 5
    def show(o, on):
        if o.type == "MESH": o.hide_render = not on
        for c in o.children: show(c, on)
    def path(q):                                                       # housing halves: first straight off the axle, then up and out
        a, b = smooth(min(1, q * 1.7)), max(0, q - 0.35) / 0.65; return 22 * a, 95 * b * b
    def update(t):
        rl, th, rr = ang(t); f = -math.radians(1); car = t < B_ or t >= F_; B = A_ <= t < B_; ride = D_ <= t < E_; clampon = E_ <= t < F_
        WL.rotation_euler.x = SL.rotation_euler.x = rl * f; WR.rotation_euler.x = SR.rotation_euler.x = rr * f; CG.rotation_euler.x = th * f
        sp = (rr - th) * G.ZS / G.ZP; S1_.rotation_euler.z, S2_.rotation_euler.z = -sp * f, sp * f; PN.rotation_euler.y = -th * f * G.ZR / G.ZD; PS.rotation_euler.y = PUL.rotation_euler.y = PN.rotation_euler.y
        ps = math.radians(road(t)) if car else 0.0; TURN.rotation_euler.z = ps if B else 0; ROAD.rotation_euler.z = 0 if B or not car else -ps
        dist = {True: math.degrees(ps) if not B else math.degrees(ps) - road(A_)}.get(car, 0)
        for w, q in FS: w.rotation_euler.x = dist * q * f
        for o, on in ((BODY, car), (ROAD, car), (STD, clampon), (CL, clampon), (TUBES, car or clampon or B_ <= t < C_), (HF, car or B_ <= t < 7.95), (HB, car or B_ <= t < 7.75), (PN, not ride)): show(o, on)
        for o in WAKE: o.hide_render = not car or B
        LINE.hide_render = not B; kk = (road(t) - road(A_)) / (road(B_ - 1e-6) - road(A_)) * NS if B else 0
        for row in GROW:
            for i, o in enumerate(row): o.hide_render = not (B and i < kk)
        q = max(0, min(1, (t - 6.45) / 1.05)) if B_ <= t < C_ else 0; a, b = path(q); HB.location = (-0.6 * b * .5, -a, b); HB.rotation_euler = (-0.9 * q * q, 0, 0.5 * q * q)
        q = max(0, min(1, (t - 6.70) / 1.05)) if B_ <= t < C_ else 0; a, b = path(q); HF.location = (0.3 * b, a * 1.25, b)
        hx = 25 if clampon else HT; WL.location.x = CL.location.x = -hx; WR.location.x = hx
        CL.location.z = 34 * (1 - seg(t, 15.75, T_STOP)) ** 2 * 1.0 if t < T_STOP else 0
        fl.location.z = 0 if car else -6.0 if clampon else -14
        for L_, on in ((WS, not B), (CA, car and not B), (TOP, B)):
            for o in L_: o.hide_render = not on
        for o in WS[3:6]: o.hide_render = B
        loc, tgt, lens, foc, fs = camera(t); cam.location = loc; d = tgt - loc
        z = -d.normalized(); up = V((0, 1, 0)) if B else V((0, 0, 1)); x = up.cross(z).normalized(); y = z.cross(x); cam.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
        near = B_ <= t < E_; KEY.hide_render = not near; KEY.location = loc + x * (-7) + y * 6 + z * 2; KEY.rotation_quaternion = (tgt - KEY.location).to_track_quat('-Z', 'Y'); KEY.data.energy = 9000 * ((tgt - loc).length / 37) ** 2 * (0.55 if D_ <= t else 1)
        cam.data.lens = lens; cam.data.dof.focus_distance = (loc - foc).length; cam.data.dof.aperture_fstop = fs / 10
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
