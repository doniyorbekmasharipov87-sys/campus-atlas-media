"""HOW CAN 1 kWh OF ELECTRICITY GIVE 4 kWh OF HEAT? — CAE-L-20270102-HEATPUMP — one master Blender Cycles scene (135 s, 8100 frames @ 60 fps).
Usage:  python3 heatpump.py render <f0> <f1> <outdir> [spp]     (global frames, skips existing -> resumable)
        python3 heatpump.py still <t1,t2,...> <outdir> [spp] [scale%]
        python3 heatpump.py anchors <out.json> [f0 f1]
Units: 1 BU = 1 m.  Generic own-design air-to-water heat pump (no brand): outdoor unit 0.95 x 0.36 x 0.80 m with fan, finned
evaporator coil and compressor compartment; two insulated refrigerant lines through the house wall; indoor glass hot-water tank
with the condenser coil inside (simplified split layout, labelled).  Numbers: cycle.py (CoolProp R290, COP 4.05).
Energy is shown as cubes: 1 cube = 1 kWh (emerald = electricity, cyan = heat taken from outside air, violet = heat delivered).
Style (owner 23.12): matte / semi-matte natural materials (roughness 0.45-0.70), soft medium light, no neon, no glare, no orange.
Render setting (= 30.12 WING): 960x540 internal, 6 spp + OpenImageDenoise, AgX, light tree off; lanczos upscale in composite.py.
Built 25 Dec 06:13 run: hook (0-11.64 s) + heater (11.64-24.42 s) = part 1.  Later runs add air / evap / compress / condense / valve /
limit / close sections INSIDE this file; objects of later sections must stay hidden before their start (part 1 frames stay valid).
Never change lights, world, materials of existing objects or the camera before 24.42 s."""
import sys, os, math, json, time
import numpy as np
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/campus-atlas-media/studio/r3d")
sys.path.insert(0, "/home/claude/campus-atlas-media/videos/long/2026-12-24/scenes")
import realkit as rk
from shaft import smooth, lerp, vlerp, seg, link, mesh_obj, cyl, arrow, set_vis, emissive, CYAN, VIOLET, EMERALD

FPS, NF, DUR = 60, 8100, 135.0
RES = (960, 540)
W = json.load(open(os.path.join(HERE, "..", "voice", "w.json")))


def WT(sec, tok, n=1):
    k = 0
    for w in W["words"]:
        if w["sec"] == sec and w["text"].lower().strip(".,;:?!") == tok.lower():
            k += 1
            if k == n: return w["start"]
    raise KeyError((sec, tok))


# ---------------------------------------------------------------- key times (Edge word timings, voice/w.json)
ST = W["starts"]
T_ONE, T_IN, T_FOUR, T_IS = WT("hook", "one"), WT("hook", "in"), WT("hook", "four"), WT("hook", "is")
T_HEATER = ST["heater"]                      # 11.64
T_TURNS, T_EXACT, T_ENERGY, T_SO, T_THREE = WT("heater", "turns"), WT("heater", "exactly"), WT("heater", "energy"), WT("heater", "so"), WT("heater", "three")
T_AIR = ST["air"]                            # 24.42 (part 2 builds from here)
T_EVAP, T_COMP, T_COND, T_VALVE, T_LIMIT, T_CLOSE, T_CTA = ST["evap"], ST["compress"], ST["condense"], ST["valve"], ST["limit"], ST["close"], ST["cta"]
T_CARD = T_CTA - 0.2                         # end card (composite END_T)
T_OUTS, T_ZERO, T_COOL, T_FIVE, T_COLLECT = WT("air", "outside"), WT("air", "zero"), WT("air", "cool"), WT("air", "five"), WT("air", "collect")
T_A2, T_A3, T_A4 = 26.20, 29.20, 34.20           # air-section cuts: macro fins / wide volume / into the coil
T_WARM, T_SO2, T_BOILS, T_COLDER, T_FLOWSIN = WT("evap", "warm"), WT("evap", "so"), WT("evap", "boils"), WT("evap", "colder"), WT("evap", "in")
T_E2, T_E3, T_E4 = T_SO2 - 0.10, T_COLDER - 0.15, T_FLOWSIN + 0.25   # evaporator cuts: magnified tube / end view / orbit
T_SQZ, T_FROM, T_BAR, T_HOT, T_THIS, T_SPENT = WT("compress", "squeezes"), WT("compress", "from"), WT("compress", "bar"), WT("compress", "hot"), WT("compress", "this"), WT("compress", "spent")
T_C2, T_C3, T_C4, T_C5 = T_FROM - 0.20, T_HOT - 0.15, T_THIS - 0.15, T_SPENT + 0.45   # compressor cuts
T_MEETS, T_CONDS, T_3OUT, T_PLUS, T_FOUR2 = WT("condense", "meets"), WT("condense", "condenses"), WT("condense", "three"), WT("condense", "plus"), WT("condense", "four")
T_D2, T_D3, T_D4, T_D5 = T_MEETS - 0.35, T_CONDS - 0.15, T_3OUT - 0.25, T_FOUR2 + 1.20   # condenser cuts
T_NARROW, T_DROPS, T_FLASH, T_MINUS3, T_READY = WT("valve", "narrow"), WT("valve", "drops"), WT("valve", "flashes"), WT("valve", "minus"), WT("valve", "ready")
T_V2, T_V3 = WT("valve", "the", 2) - 0.15, T_READY - 0.20   # valve cuts: flashing close-up / top view of the whole loop
T_YES, T_ALLOWS, T_EIGHT, T_OURM, T_FOUR3, T_HALF, T_COLDER2, T_LIFT, T_FALLS = (WT("limit", "yes"), WT("limit", "allows"), WT("limit", "eight"), WT("limit", "our"),
    WT("limit", "four"), WT("limit", "half"), WT("limit", "colder"), WT("limit", "lift"), WT("limit", "falls"))
T_L2, T_L3, T_L4, T_L5 = T_YES + 0.7, T_OURM - 0.25, T_COLDER2 - 0.55, T_FALLS + 0.35   # limit cuts
T_UPHILL = WT("close", "uphill")

# ---------------------------------------------------------------- layout (m)
UX, UZ0 = -1.50, 0.10                        # outdoor unit centre x, bottom of the casing
UWX, UWY, UWZ = 0.95, 0.36, 0.80             # casing size
FAN = Vector((UX - 0.14, -UWY / 2, UZ0 + 0.40)); FAN_R = 0.245
FAN_RPS = 2.0                                # shown fan speed (real ~10 rev/s -> shown slowed x1/5, labelled)
COMP = Vector((UX + 0.335, 0.03, UZ0 + 0.05))  # compressor shell base (right compartment)
TANK = Vector((1.22, 0.0, 0.0)); TANK_R, TANK_Z0, TANK_Z1 = 0.30, 0.10, 1.40
PBOX = Vector((-0.70, -0.55, 0.0))           # power isolator on a post (electricity in)
HEAT = Vector((2.85, -0.35, 0.0))            # electric panel heater (heater section)
CUBE = 0.16                                  # 1 kWh energy cube edge
# ---- air section (part 2, built 25 Dec 06:13 run): cycle.py -> 3 kWh from air cooled by 5 K = 2149 kg = 1664 m^3 at 0 degC
V_AIR = 1664.0; A_AIR = V_AIR ** (1 / 3)      # 11.85 m cube of air
FACE_V = 1.0                                 # coil face speed, m/s (0.46 m^3/s over 0.45 m^2 at 1664 m^3/h) -> shown at REAL speed
N_AIR = 150
# ---- evaporator section (part 2/3, built 25 Dec 06:13 run): magnified model of one coil tube (x20), refrigerant boiling at -8 degC
STG = Vector((-5.0, 4.0, 0.62))              # centre of the magnified tube model (tube axis along x)
MAG = 20.0; TR_O, TR_I = 0.0048 * MAG, 0.0042 * MAG   # tube 9.6 mm OD, 0.6 mm wall (typical), shown x20
LIQ_Z = -0.012                               # liquid level relative to the axis (about half full: boiling two-phase flow, schematic)
N_BUB = 70
# ---- compressor section (part 3, built 25 Dec 06:13 run): magnified rolling-piston (rotary) compressor, real kinematics
STG2 = Vector((-5.0, 7.6, 0.0))              # centre of the magnified compressor cylinder (axis vertical)
CR, CRR = 0.35, 0.28; CE = CR - CRR          # bore radius, roller radius, eccentricity (shown size; geometry ratio typical)
CH0, CH1 = 0.05, 0.33                        # chamber bottom / top (z)
VANE_TH = math.radians(90.0)                 # vane direction (+y, away from the camera)
P_S, P_D, N_POLY = 3.69, 13.69, 1.10         # bar (cycle.py), polytropic exponent (assumed) -> discharge opens at area ratio (P_D/P_S)^(1/n)
CRPS = 0.5                                   # shown shaft speed rev/s (real ~50 rev/s -> slowed x1/100, labelled)
# ---- condenser section (part 4, built 25 Dec 06:13 run): flow rings along the hot-gas line and the coil, warm water layer, energy balance
RING_V = 0.35                                # shown speed of the flow rings along the pipes (m/s, schematic: marks the direction)
# ---- valve section (part 4/5, built 25 Dec 06:13 run): magnified expansion valve + whole refrigerant loop
STG3 = Vector((-5.0, 1.0, 0.45))            # centre of the magnified valve (flow along +x)
VT_R, VH_R = 0.12, 0.025                     # shown tube bore radius, orifice radius
X_VAP = 0.307                                # vapour mass fraction after the valve (cycle.py)
N_VP = 170
# ---- limit section (part 5, built 25 Dec 06:13 run): 3D bar chart, Carnot limit vs our R290 model, 4 outside temperatures
STG4 = Vector((4.6, 1.2, 0.0)); CH_S = 0.17   # chart centre on the floor; 0.17 m per COP unit
T_OUTS = (7.0, 0.0, -7.0, -15.0)
def chart_x(T): return -0.9 + (7.0 - T) * (1.8 / 22.0)


# ---------------------------------------------------------------- materials
def mats():
    M = {}
    M["case"] = rk.material("case", (0.60, 0.61, 0.60), metal=0.0, rough=0.50)            # painted steel casing (light warm grey)
    M["alu"] = rk.material("alu", (0.80, 0.81, 0.82), metal=1.0, rough=0.45)              # aluminium fins
    M["titan"] = rk.material("titan", (0.42, 0.43, 0.45), metal=1.0, rough=0.50)          # titanium-grey tubes / compressor
    M["steel"] = rk.material("steel", (0.62, 0.63, 0.65), metal=1.0, rough=0.48)
    M["graph"] = rk.material("graph", (0.045, 0.047, 0.052), metal=0.0, rough=0.62)        # graphite plastic / insulation
    M["grille"] = rk.material("grille", (0.10, 0.105, 0.11), metal=0.6, rough=0.55)
    M["floor"] = rk.material("floor", (0.032, 0.034, 0.038), metal=0.0, rough=0.55)        # matte graphite studio floor
    M["plaster"] = rk.material("plaster", (0.20, 0.20, 0.195), metal=0.0, rough=0.70)      # house wall (cut)
    M["paint"] = rk.material("paint", (0.74, 0.75, 0.74), metal=0.0, rough=0.48)           # heater enamel
    M["water"] = rk.material("water", (0.86, 0.92, 0.97), metal=0.0, rough=0.04, trans=1.0, ior=1.33)   # glass tank + water (physics exception)
    M["disp"] = emissive("dispE", (0.0, 0.55, 0.30), 0.5)
    M["cyanE"] = emissive("cyE", CYAN, 0.9); M["violetE"] = emissive("viE", (0.55, 0.25, 1.0), 0.9); M["emE"] = emissive("emE", EMERALD, 0.9)
    # energy cubes: satin coloured glass-like solid with a soft inner glow (low emission)
    for k, col in (("cE", EMERALD), ("cV", (0.50, 0.22, 0.95)), ("cC", CYAN)):
        m = rk.material(k, col, metal=0.0, rough=0.35); b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = 0.8; M[k] = m
    m = rk.material("cGhost", CYAN, metal=0.0, rough=0.35); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*CYAN, 1); b.inputs["Emission Strength"].default_value = 0.6; b.inputs["Alpha"].default_value = 0.28; M["cGhost"] = m
    return M


# ---------------------------------------------------------------- geometry helpers
def bx(sx, sy, sz, loc, m, bevel=0.006, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (sx / 2, sy / 2, sz / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    if parent: o.parent = parent
    return o


def boxes(name, items, m):
    """Many boxes in ONE mesh (fins etc.): items = [(cx, cy, cz, sx, sy, sz)]."""
    bm = bmesh.new()
    for cx, cy, cz, sx, sy, sz in items:
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]: v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
    return mesh_obj(name, bm, m, False)


def fillet_path(P, r=0.08, n=8):
    """Polyline with rounded corners -> dense (N,3) array (pipes, cable, cube paths)."""
    P = [np.array(p, float) for p in P]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; d1 = (b - a) / np.linalg.norm(b - a); d2 = (c - b) / np.linalg.norm(c - b)
        rr = min(r, np.linalg.norm(b - a) / 2, np.linalg.norm(c - b) / 2); p0, p1 = b - d1 * rr, b + d2 * rr
        for u in np.linspace(0, 1, n): out.append((1 - u) ** 2 * p0 + 2 * u * (1 - u) * b + u * u * p1)
    out.append(P[-1]); out = [p for i, p in enumerate(out) if i == 0 or np.linalg.norm(p - out[i - 1]) > 1e-9]; Q = [out[0]]
    for q in out[1:]:                       # resample every 1 cm
        L = np.linalg.norm(q - Q[-1]); k = max(1, int(L / 0.01))
        for j in range(1, k + 1): Q.append(Q[-1] + (q - Q[-1]) * (1.0 / (k - j + 1)))
    return np.array(Q)


def path_at(Q, u):
    """Point at fraction u (0..1) of the arc length of path Q."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); s = max(0.0, min(1.0, u)) * d[-1]
    i = min(len(d) - 2, int(np.searchsorted(d, s) - 1)); i = max(0, i); w = (s - d[i]) / max(1e-9, d[i + 1] - d[i]); return Vector(Q[i] * (1 - w) + Q[i + 1] * w)


def tube(name, Q, r, m, res=10):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(Q) - 1)
    p = np.ones((len(Q), 4)); p[:, :3] = Q; sp.points.foreach_set("co", p.ravel().astype(np.float32))
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(m); return o


def torus(R, r, loc, m, rot=(0, 0, 0), seg_=64):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg_, minor_segments=10, location=loc, rotation=rot)
    o = bpy.context.active_object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def blade(m, parent):
    """One fan blade: swept, pitched plate built from a bmesh grid (r 0.05 -> 0.235 m)."""
    bm = bmesh.new(); nr, nc = 10, 6; V = []
    for i in range(nr):
        rr = lerp(0.05, 0.235, i / (nr - 1)); ch = lerp(0.07, 0.13, i / (nr - 1)); sweep = 0.35 * (i / (nr - 1)) ** 1.5; pitch = math.radians(lerp(38, 22, i / (nr - 1)))
        row = []
        for j in range(nc):
            c = (j / (nc - 1) - 0.5) * ch; a = sweep + c / rr
            x, z = rr * math.cos(a), rr * math.sin(a); y = -c * math.tan(pitch) * 0.8 + 0.01 * math.sin(math.pi * j / (nc - 1))
            row.append(bm.verts.new((x, y, z)))
        V.append(row)
    for i in range(nr - 1):
        for j in range(nc - 1): bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    o = mesh_obj("blade", bm, m, True); sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.006; o.parent = parent; return o


# ---------------------------------------------------------------- build
def build(spp, res=RES):
    sc = rk.scene(res=res, samples=spp, fps=FPS); sc.cycles.use_light_tree = False; M = mats()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.011, 0.013, 1)
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.cycles.seed = 0
    bpy.ops.mesh.primitive_plane_add(size=400); fl = bpy.context.active_object; fl.data.materials.append(M["floor"])
    S = {"M": M}
    # --- house wall (cut model): outside x < 0, inside x > 0
    S["wall"] = bx(0.24, 1.9, 1.55, (0.0, 0.15, 0.775), M["plaster"], 0.01)
    # --- outdoor unit: casing panels (front panel with fan opening), feet, grille, fan, finned coil, compressor
    x0, x1, z0, z1, yf, yb = UX - UWX / 2, UX + UWX / 2, UZ0, UZ0 + UWZ, -UWY / 2, UWY / 2
    unit = []
    unit.append(bx(UWX, UWY, 0.02, (UX, 0, z1 - 0.01), M["case"]))                                   # top
    unit.append(bx(UWX, UWY, 0.02, (UX, 0, z0 + 0.01), M["case"]))                                   # bottom
    unit.append(bx(0.02, UWY, UWZ, (x0 + 0.01, 0, (z0 + z1) / 2), M["case"]))                        # left side
    S["rside"] = bx(0.02, UWY, UWZ, (x1 - 0.01, 0, (z0 + z1) / 2), M["case"]); unit.append(S["rside"])   # right side (service side)
    fp = bx(0.675, 0.02, UWZ, (x0 + 0.3375, yf + 0.01, (z0 + z1) / 2), M["case"], 0.004)               # front panel, fan side
    cut = cyl(FAN_R + 0.025, 0.2, (FAN.x, yf, FAN.z), M["case"], v=96, rot=(math.pi / 2, 0, 0)); cut.hide_render = True; cut.hide_viewport = True
    bo = fp.modifiers.new("hole", "BOOLEAN"); bo.object = cut; bo.operation = "DIFFERENCE"; unit.append(fp)
    S["rfront"] = bx(UWX - 0.675, 0.02, UWZ, (x1 - (UWX - 0.675) / 2, yf + 0.01, (z0 + z1) / 2), M["case"], 0.004); unit.append(S["rfront"])  # service panel
    for i in range(7):                                                                                # louvre lines on the service panel
        unit.append(bx(0.20, 0.006, 0.010, (x1 - 0.1375, yf - 0.002, z0 + 0.42 + 0.035 * i), M["grille"], 0))
    unit.append(bx(x1 - (UX + 0.20), 0.02, UWZ, ((x1 + UX + 0.20) / 2, yb - 0.01, (z0 + z1) / 2), M["case"], 0.004))   # back panel of the service compartment
    S["badge"] = bx(0.16, 0.004, 0.035, (x1 - 0.1375, yf - 0.003, z0 + 0.70), M["graph"], 0.002)
    for sx in (-1, 1):
        unit.append(bx(0.06, UWY + 0.08, 0.10, (UX + sx * 0.33, 0, 0.05), M["graph"], 0.008))           # feet rails
    rim = torus(FAN_R + 0.025, 0.012, (FAN.x, yf - 0.004, FAN.z), M["grille"], rot=(math.pi / 2, 0, 0)); unit.append(rim)
    for R in (0.06, 0.12, 0.18, 0.24):
        unit.append(torus(R, 0.0035, (FAN.x, yf - 0.03, FAN.z), M["grille"], rot=(math.pi / 2, 0, 0)))
    for k in range(4):
        a = math.radians(45 + 90 * k); s_ = cyl(0.004, 2 * (FAN_R + 0.02), (FAN.x, yf - 0.03, FAN.z), M["grille"], v=8, rot=(0, a, 0)); s_.rotation_euler = (math.pi / 2, 0, 0)
        s_.rotation_mode = "XYZ"; s_.rotation_euler = (0, a, 0); s_.rotation_euler.x = 0
        # cylinder along z rotated about y by a -> lies in the x-z plane (front grille plane)
        unit.append(s_)
    hub = link(bpy.data.objects.new("fanhub", None)); hub.location = (FAN.x, yf + 0.07, FAN.z); S["fan"] = hub
    hc = cyl(0.05, 0.06, (0, 0, 0), M["graph"], v=32, rot=(math.pi / 2, 0, 0)); hc.parent = hub
    for k in range(3):
        e = link(bpy.data.objects.new("bl", None)); e.parent = hub; e.rotation_euler = (0, math.radians(120 * k), 0); blade(M["graph"], e)
    motor = cyl(0.06, 0.07, (FAN.x, yf + 0.15, FAN.z), M["titan"], v=32, rot=(math.pi / 2, 0, 0)); unit.append(motor)
    # evaporator coil (back + left side), fins every 9 mm (drawn), 8 tube rows with U-bends
    fins = [(UX - 0.455 + 0.009 * i, yb - 0.035, (z0 + z1) / 2, 0.0012, 0.045, UWZ - 0.08) for i in range(int(0.62 / 0.009))]
    S["fins"] = boxes("fins", fins, M["alu"]); unit.append(S["fins"])
    S["coilz"] = [z0 + 0.10 + 0.085 * k for k in range(8)]
    for zz in S["coilz"]:
        unit.append(cyl(0.0048, 0.64, (UX - 0.455 + 0.31, yb - 0.035, zz), M["titan"], v=12, rot=(0, math.pi / 2, 0)))
    for k in range(0, 8, 2):                                  # U-bends (alternate ends)
        for xe, kk in ((UX - 0.47, k), (UX + 0.175, k + 1)):
            if kk + 1 > 7: continue
            zc = (S["coilz"][kk] + S["coilz"][kk + 1]) / 2; torus(0.0425, 0.0048, (xe, yb - 0.035, zc), M["titan"], rot=(math.pi / 2, 0, 0), seg_=24)
    backg = boxes("backgrille", [(UX - 0.14, yb + 0.004, z0 + 0.06 + 0.07 * i, 0.66, 0.004, 0.004) for i in range(11)], M["grille"]); unit.append(backg)
    # compressor (rotary type: shell + accumulator) in the service compartment, hidden behind the service panel in part 1
    S["comp"] = [cyl(0.075, 0.27, (COMP.x, COMP.y, COMP.z + 0.135), M["titan"], v=48)]
    S["comp"].append(cyl(0.035, 0.18, (COMP.x + 0.095, COMP.y - 0.02, COMP.z + 0.17), M["steel"], v=32))
    S["unit"] = unit
    # --- refrigerant lines (insulated, graphite) outdoor unit -> wall -> tank
    gas = fillet_path([(x1 + 0.0, 0.07, 0.36), (-0.45, 0.07, 0.36), (-0.45, 0.07, 1.15), (TANK.x - TANK_R - 0.02, 0.07, 1.15)], 0.10)
    liq = fillet_path([(x1 + 0.0, -0.06, 0.26), (TANK.x - TANK_R - 0.02, -0.06, 0.26)], 0.10)
    S["gasQ"], S["liqQ"] = gas, liq
    S["gas"] = tube("gasline", gas, 0.024, M["graph"]); S["liq"] = tube("liqline", liq, 0.018, M["graph"])
    for x in (-0.13, 0.13):                                    # wall sleeves
        for zz, r in ((1.15, 0.032), (0.26, 0.026)): torus(r, 0.006, (x, 0.07 if zz > 1 else -0.06, zz), M["steel"], rot=(0, math.pi / 2, 0), seg_=32)
    # --- indoor glass tank with the condenser coil inside
    S["tank"] = [cyl(TANK_R, TANK_Z1 - TANK_Z0, (TANK.x, TANK.y, (TANK_Z0 + TANK_Z1) / 2), M["water"], v=96)]
    S["tank"] += [cyl(TANK_R + 0.012, 0.05, (TANK.x, TANK.y, TANK_Z0 - 0.025), M["steel"], v=96), cyl(TANK_R + 0.012, 0.05, (TANK.x, TANK.y, TANK_Z1 + 0.025), M["steel"], v=96)]
    S["tank"].append(cyl(TANK_R - 0.02, 0.06, (TANK.x, TANK.y, 0.03), M["graph"], v=64))
    th = np.linspace(0, 7 * 2 * math.pi, 700); hz = np.linspace(1.12, 0.30, 700)
    helix = np.stack([TANK.x + 0.19 * np.cos(th + math.pi), TANK.y + 0.19 * np.sin(th + math.pi), hz], 1)
    S["coilQ"] = helix; S["coil"] = tube("condcoil", helix, 0.011, M["titan"])
    tube("stub_g", fillet_path([(TANK.x - TANK_R - 0.03, 0.07, 1.15), (TANK.x - 0.19, 0.07, 1.15), (helix[0][0], helix[0][1], 1.12)], 0.04), 0.011, M["titan"])
    tube("stub_l", fillet_path([(helix[-1][0], helix[-1][1], 0.30), (TANK.x - 0.19, -0.06, 0.26), (TANK.x - TANK_R - 0.03, -0.06, 0.26)], 0.04), 0.011, M["titan"])
    # --- power isolator on a post + cable to the unit (electricity in)
    S["pbox"] = [bx(0.05, 0.05, 1.0, (PBOX.x, PBOX.y, 0.5), M["graph"], 0.004), bx(0.17, 0.10, 0.24, (PBOX.x, PBOX.y, 1.05), M["case"], 0.008),
                 bx(0.09, 0.004, 0.035, (PBOX.x, PBOX.y - 0.052, 1.09), M["disp"], 0.0), bx(0.03, 0.03, 0.06, (PBOX.x, PBOX.y - 0.06, 1.0), M["graph"], 0.004)]
    cab = fillet_path([(PBOX.x - 0.085, PBOX.y, 1.00), (PBOX.x - 0.22, PBOX.y, 1.00), (PBOX.x - 0.22, -0.10, 0.60), (x1 + 0.0, -0.10, 0.60)], 0.12)
    S["cabQ"] = cab; S["cab"] = tube("cable", cab, 0.009, M["graph"])
    # --- electric panel heater (heater section) on feet, cable to a floor socket
    hx, hy = HEAT.x, HEAT.y; S["heater"] = []
    for i in range(8):
        S["heater"].append(bx(0.065, 0.11, 0.52, (hx - 0.26 + 0.0743 * i, hy, 0.38), M["paint"], 0.025))
    S["heater"] += [bx(0.58, 0.05, 0.04, (hx, hy, 0.66), M["paint"], 0.01), bx(0.58, 0.05, 0.04, (hx, hy, 0.13), M["paint"], 0.01)]
    for sx in (-1, 1): S["heater"].append(bx(0.05, 0.26, 0.04, (hx + sx * 0.22, hy, 0.03), M["graph"], 0.008)); S["heater"].append(bx(0.03, 0.03, 0.10, (hx + sx * 0.22, hy, 0.09), M["graph"], 0.004))
    S["heater"].append(bx(0.09, 0.012, 0.05, (hx + 0.20, hy - 0.06, 0.58), M["graph"], 0.004))          # thermostat knob plate
    S["heater"].append(cyl(0.018, 0.02, (hx + 0.20, hy - 0.075, 0.58), M["steel"], v=24, rot=(math.pi / 2, 0, 0)))
    hcab = fillet_path([(hx + 0.29, hy, 0.20), (hx + 0.45, hy, 0.20), (hx + 0.45, hy, 0.012), (hx + 0.85, hy + 0.55, 0.012), (hx + 0.85, hy + 0.55, 0.05)], 0.08)
    S["hcabQ"] = hcab; S["heater"].append(tube("hcable", hcab, 0.007, M["graph"])); S["heater"].append(bx(0.10, 0.07, 0.06, (hx + 0.85, hy + 0.55, 0.06), M["case"], 0.008))
    # --- energy cubes (1 cube = 1 kWh)
    S["eIn"] = bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cE"], 0.012)           # electricity cube (heat pump)
    S["eStay"] = bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cE"], 0.012)         # parked "1 kWh in" marker above the isolator
    S["vOut"] = [bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cV"], 0.012) for _ in range(4)]
    S["hE"] = bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cE"], 0.012); S["hV"] = bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cV"], 0.012)
    S["ghost"] = [bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cGhost"], 0.012) for _ in range(3)]
    # --- air section: particles through the coil (real speed), the 1664 m^3 volume of air, solid cyan cubes
    M["airP"] = rk.material("airP", (1, 1, 1), metal=0.0, rough=0.5); nt = M["airP"].node_tree; b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(oi.outputs["Color"], b.inputs["Base Color"]); nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.9
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.008); base = bpy.context.active_object; me = base.data; me.materials.append(M["airP"]); bpy.data.objects.remove(base)
    for p in me.polygons: p.use_smooth = True
    rng = np.random.default_rng(7); S["air"] = []
    for i in range(N_AIR):
        o = link(bpy.data.objects.new("airp", me)); x0 = UX - 0.44 + 0.60 * rng.random(); z0 = 0.20 + 0.64 * rng.random(); ph = rng.random()
        S["air"].append((o, x0, z0, ph)); o.hide_render = True
    M["volF"] = rk.material("volF", (1, 1, 1), metal=0.0, rough=0.5); nt = M["volF"].node_tree; b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(oi.outputs["Color"], b.inputs["Base Color"]); nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.35; b.inputs["Alpha"].default_value = 0.07
    vol = link(bpy.data.objects.new("airvol", None)); S["vol"] = vol
    fillo = bx(1.0, 1.0, 1.0, (0, 0, 0.5), M["volF"], 0.0, vol); fillo.color = (0.55, 0.72, 0.85, 1); S["volfill"] = fillo
    S["voledge"] = []
    for a_ in (-0.5, 0.5):
        for b_ in (-0.5, 0.5):
            for ax in range(3):
                p = [0, 0, 0]; q = [a_, b_]; j = 0
                for k in range(3):
                    if k != ax: p[k] = q[j]; j += 1
                sz = [0.012, 0.012, 0.012]; sz[ax] = 1.0; p[2] += 0.5
                e_ = bx(*sz, tuple(p), M["cyanE"], 0.0, vol); S["voledge"].append(e_)
    vol.hide_render = True
    for o in [fillo] + S["voledge"]: o.hide_render = True
    # --- evaporator: magnified tube model (cut open), fins on its far half, liquid, bubbles, heat arrows, air tracers
    mg = link(bpy.data.objects.new("magtube", None)); mg.location = STG; S["mag"] = mg; S["magobjs"] = []
    bm = bmesh.new(); nth, nx = 72, 2; A = []
    for i in range(nth + 1):
        th = math.radians(lerp(10, 260, i / nth)); A.append([bm.verts.new((x, TR_O * math.cos(th) * 0 + TR_O * math.sin(th) * -1 * -1 * 0 + TR_O * math.cos(th + math.pi / 2) * -1, TR_O * math.sin(th + math.pi / 2))) for x in (-0.45, 0.45)])
    for i in range(nth): bm.faces.new((A[i][0], A[i + 1][0], A[i + 1][1], A[i][1]))
    sh = mesh_obj("tubeshell", bm, M["titan"], True); so_ = sh.modifiers.new("s", "SOLIDIFY"); so_.thickness = TR_O - TR_I; so_.offset = -1; sh.parent = mg; S["magobjs"].append(sh)
    rest = cyl(TR_O, 0.0, (0, 0, 0), M["titan"]); bpy.data.objects.remove(rest)
    fins2 = []
    for i in range(int(0.40 / 0.036)):
        xx = 0.06 + 0.036 * i
        fins2 += [(xx, 0, 0.5 * (TR_O + 0.30), 0.0024, 0.34, 0.30 - TR_O), (xx, 0, -0.5 * (TR_O + 0.30), 0.0024, 0.34, 0.30 - TR_O),
                  (xx, 0.5 * (TR_O + 0.17), 0, 0.0024, 0.17 - TR_O, 2 * TR_O), (xx, -0.5 * (TR_O + 0.17), 0, 0.0024, 0.17 - TR_O, 2 * TR_O)]
    fo = boxes("magfins", fins2, M["alu"]); fo.parent = mg; S["magobjs"].append(fo)
    M["liq"] = rk.material("liq", (0.35, 0.80, 1.0), metal=0.0, rough=0.08, trans=0.85, ior=1.25); b = M["liq"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*CYAN, 1); b.inputs["Emission Strength"].default_value = 0.25
    bm = bmesh.new(); ring = []
    for i in range(49):
        a_ = math.asin(max(-1, min(1, LIQ_Z / TR_I))); th = lerp(math.pi - a_, 2 * math.pi + a_, i / 48)
        ring.append((TR_I * 0.97 * math.cos(th), TR_I * 0.97 * math.sin(th)))
    V0 = [bm.verts.new((-0.44, y, z)) for y, z in ring]; V1 = [bm.verts.new((0.44, y, z)) for y, z in ring]
    for i in range(48): bm.faces.new((V0[i], V0[i + 1], V1[i + 1], V1[i]))
    bm.faces.new((V0[-1], V0[0], V1[0], V1[-1])); bm.faces.new(V0[::-1]); bm.faces.new(V1); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lq = mesh_obj("liquid", bm, M["liq"], False); lq.parent = mg; S["magobjs"].append(lq)
    M["bub"] = rk.material("bub", (0.85, 0.95, 1.0), metal=0.0, rough=0.10, trans=0.6, ior=1.10); b = M["bub"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (0.8, 0.95, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.5
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0); bb = bpy.context.active_object; bme = bb.data; bme.materials.append(M["bub"]); bpy.data.objects.remove(bb)
    for p in bme.polygons: p.use_smooth = True
    rng = np.random.default_rng(11); S["bub"] = []
    for i in range(N_BUB):
        o = link(bpy.data.objects.new("bub", bme)); o.parent = mg; S["bub"].append((o, rng.uniform(-0.42, 0.42), rng.uniform(-0.6, 0.6), rng.random(), rng.uniform(0.7, 1.3)))
    S["harr"] = []
    for k in range(10):
        th = math.radians(200 + 140 * (k % 5) / 4); xx = -0.30 + 0.14 * (k // 5) * 2 - 0.05
        e_ = arrow(0.13, 0.006, M["cyanE"], "harr"); e_.parent = mg; S["harr"].append((e_, xx, th))
    S["air2"] = []
    for i in range(36):
        o = link(bpy.data.objects.new("airp2", me)); o.parent = mg; S["air2"].append((o, rng.uniform(-0.40, 0.42), rng.uniform(-0.28, 0.28), rng.random()))
    mg.hide_render = True
    # --- compressor: base positions of the service panels (exploded view), magnified rolling-piston model
    S["rfront0"], S["rside0"] = S["rfront"].location.copy(), S["rside"].location.copy()
    S["badge0"] = S["badge"].location.copy(); S["louv"] = [o for o in unit if o.name.startswith("Cube") and abs(o.location.y - (yf - 0.002)) < 1e-4]
    S["louv0"] = [o.location.copy() for o in S["louv"]]
    cm = link(bpy.data.objects.new("magcomp", None)); cm.location = STG2; S["cmag"] = cm; S["cobjs"] = []
    bm = bmesh.new(); n_ = 96; slot = math.radians(4.2)
    th_ = [VANE_TH + slot + (2 * math.pi - 2 * slot) * i / n_ for i in range(n_ + 1)]
    for z in (CH0 - 0.04, CH1):
        pass
    I0 = [bm.verts.new((CR * math.cos(a), CR * math.sin(a), CH0 - 0.04)) for a in th_]; I1 = [bm.verts.new((CR * math.cos(a), CR * math.sin(a), CH1 + 0.035)) for a in th_]
    O0 = [bm.verts.new((0.52 * math.cos(a), 0.52 * math.sin(a), CH0 - 0.04)) for a in th_]; O1 = [bm.verts.new((0.52 * math.cos(a), 0.52 * math.sin(a), CH1 + 0.035)) for a in th_]
    for i in range(n_):
        bm.faces.new((I0[i + 1], I0[i], I1[i], I1[i + 1])); bm.faces.new((O0[i], O0[i + 1], O1[i + 1], O1[i])); bm.faces.new((I1[i], O1[i], O1[i + 1], I1[i + 1])); bm.faces.new((I0[i], I0[i + 1], O0[i + 1], O0[i]))
    bm.faces.new((I0[0], O0[0], O1[0], I1[0])); bm.faces.new((I0[-1], I1[-1], O1[-1], O0[-1]))
    M["cast"] = rk.material("cast", (0.22, 0.23, 0.25), metal=0.25, rough=0.55); M["rollM"] = rk.material("rollM", (0.78, 0.79, 0.81), metal=0.30, rough=0.40)
    hs = mesh_obj("cylhousing", bm, M["cast"], False); hs.parent = cm; S["cobjs"].append(hs)
    bp = cyl(0.56, 0.04, (0, 0, CH0 - 0.06), M["titan"], v=96); bp.parent = cm; S["cobjs"].append(bp)          # lower bearing plate
    S["roller"] = cyl(CRR, CH1 - CH0 - 0.004, (0, 0, (CH0 + CH1) / 2), M["rollM"], v=96); S["roller"].parent = cm; S["cobjs"].append(S["roller"])
    S["shaft"] = cyl(0.07, 0.42, (0, 0, (CH0 + CH1) / 2 + 0.05), M["steel"], v=48); S["shaft"].parent = cm; S["cobjs"].append(S["shaft"])
    S["vane"] = bx(0.028, 0.22, CH1 - CH0 - 0.004, (0, 0, (CH0 + CH1) / 2), M["steel"], 0.004); S["vane"].parent = cm; S["cobjs"].append(S["vane"])
    for sg, mat, nm in ((1, M["cyanE"], "suc"), (-1, M["violetE"], "dis")):           # suction port (cyan side) / discharge port (violet side)
        a = VANE_TH + sg * math.radians(22); p_ = cyl(0.035, 0.30, (0.66 * math.cos(a), 0.66 * math.sin(a), (CH0 + CH1) / 2), mat, v=24); p_.rotation_euler = (math.pi / 2, 0, a - math.pi / 2 + math.pi / 2 * 0); p_.rotation_mode = "XYZ"
        p_.rotation_euler = (0, math.pi / 2, a); p_.parent = cm; S["cobjs"].append(p_)
    M["gasC"] = rk.material("gasC", (1, 1, 1), metal=0.0, rough=0.4); nt = M["gasC"].node_tree; b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(oi.outputs["Color"], b.inputs["Base Color"]); nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.9; b.inputs["Alpha"].default_value = 0.70
    S["chS"] = link(bpy.data.objects.new("chS", bpy.data.meshes.new("chS"))); S["chS"].data.materials.append(M["gasC"]); S["chS"].parent = cm; S["chS"].color = (0.0, 0.55, 0.85, 1)
    S["chC"] = link(bpy.data.objects.new("chC", bpy.data.meshes.new("chC"))); S["chC"].data.materials.append(M["gasC"]); S["chC"].parent = cm
    S["cobjs"] += [S["chS"], S["chC"]]
    cm.hide_render = True
    for o in S["cobjs"]: o.hide_render = True
    # --- condenser: flow rings (hot-gas line + coil), warm-water layer that grows from the top, heat arrows from the coil, balance cubes
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.18, major_segments=32, minor_segments=8); tb = bpy.context.active_object; tme = tb.data; bpy.data.objects.remove(tb)
    M["ringM"] = rk.material("ringM", (1, 1, 1), metal=0.0, rough=0.4); nt = M["ringM"].node_tree; b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(oi.outputs["Color"], b.inputs["Base Color"]); nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    tme.materials.append(M["ringM"]); S["rings"] = []
    for i in range(30): o = link(bpy.data.objects.new("ring", tme)); o.hide_render = True; S["rings"].append(o)
    S["condQ"] = np.concatenate([S["gasQ"], S["coilQ"]])
    M["warm"] = rk.material("warm", (0.55, 0.30, 1.0), metal=0.0, rough=0.3); b = M["warm"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (0.55, 0.25, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.35; b.inputs["Alpha"].default_value = 0.22
    S["warmw"] = cyl(TANK_R - 0.012, 1.0, (TANK.x, TANK.y, 0), M["warm"], v=96); S["warmw"].hide_render = True
    M["heatW"] = emissive("heatW", (0.85, 0.72, 1.0), 1.4); S["carr"] = []
    for k in range(12):
        e_ = arrow(0.11, 0.008, M["heatW"], "carr"); e_.hide_render = True; S["carr"].append((e_, k))
    for o in S["carr"]: set_vis([o[0]], False)
    S["bal"] = [bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cC"], 0.012) for _ in range(3)] + [bx(CUBE, CUBE, CUBE, (0, 0, 0), M["cE"], 0.012)]
    for o in S["bal"]: o.hide_render = True
    # --- valve: magnified glass section with orifice plate and needle, liquid -> flash particles; real valve body; whole-loop rings
    vg = link(bpy.data.objects.new("magvalve", None)); vg.location = STG3; S["vmag"] = vg; S["vobjs"] = []
    M["glass2"] = rk.material("glass2", (0.85, 0.92, 0.97), metal=0.0, rough=0.06, trans=1.0, ior=1.45)
    bm = bmesh.new(); nth = 64; A = []
    for i in range(nth + 1):
        th = math.radians(lerp(105, 345, i / nth)); A.append([bm.verts.new((x, (VT_R + 0.008) * math.sin(th) * -1, (VT_R + 0.008) * math.cos(th))) for x in (-0.95, 0.95)])
    for i in range(nth): bm.faces.new((A[i][0], A[i + 1][0], A[i + 1][1], A[i][1]))
    gt = mesh_obj("vglass", bm, M["glass2"], True); sg_ = gt.modifiers.new("s", "SOLIDIFY"); sg_.thickness = 0.008; gt.parent = vg; S["vobjs"].append(gt)
    bm = bmesh.new(); n_ = 64; R0 = [bm.verts.new((x, VH_R * math.cos(2 * math.pi * i / n_), VH_R * math.sin(2 * math.pi * i / n_))) for x in (-0.03, 0.03) for i in range(n_)]
    R1 = [bm.verts.new((x, VT_R * math.cos(2 * math.pi * i / n_), VT_R * math.sin(2 * math.pi * i / n_))) for x in (-0.03, 0.03) for i in range(n_)]
    for i in range(n_):
        j = (i + 1) % n_
        bm.faces.new((R0[i], R0[j], R1[j], R1[i])); bm.faces.new((R0[n_ + j], R0[n_ + i], R1[n_ + i], R1[n_ + j])); bm.faces.new((R0[j], R0[i], R0[n_ + i], R0[n_ + j])); bm.faces.new((R1[i], R1[j], R1[n_ + j], R1[n_ + i]))
    op = mesh_obj("orifice", bm, M["steel"], True); op.parent = vg; S["vobjs"].append(op)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.045, radius2=0.004, depth=0.20, location=(-0.11, 0, 0), rotation=(0, math.pi / 2, 0)); nd = bpy.context.active_object; nd.data.materials.append(M["titan"]); nd.parent = vg; S["vobjs"].append(nd)
    st_ = cyl(0.012, 0.30, (-0.22, 0, 0), M["titan"], v=16, rot=(0, math.pi / 2, 0)); st_.parent = vg; S["vobjs"].append(st_)
    S["vp"] = []; rng = np.random.default_rng(5)
    for i in range(N_VP):
        o = link(bpy.data.objects.new("vp", me)); o.parent = vg; rho = 0.10 * math.sqrt(rng.random()); al = 2 * math.pi * rng.random()
        S["vp"].append((o, rho, al, rng.random(), rng.random() < X_VAP * 1.6)); S["vobjs"].append(o)
    S["vbub"] = []
    for i in range(40):
        o = link(bpy.data.objects.new("vbub", bme)); o.parent = vg; S["vbub"].append((o, 0.09 * math.sqrt(rng.random()), 2 * math.pi * rng.random(), rng.random())); S["vobjs"].append(o)
    vg.hide_render = True
    for o in S["vobjs"]: o.hide_render = True
    vb = [cyl(0.022, 0.06, (x1 - 0.06, -0.06, 0.26), M["titan"], v=24, rot=(0, math.pi / 2, 0)), cyl(0.016, 0.05, (x1 - 0.06, -0.06, 0.30), M["steel"], v=16)]
    S["vbody"] = vb
    for o in vb: o.hide_render = True
    # whole refrigerant loop (top view): compressor -> gas line -> condenser coil -> liquid line -> valve -> evaporator serpentine -> compressor
    zc = S["coilz"]; ev = []
    for r_ in range(8):
        xa, xb = (UX + 0.175, UX - 0.47) if r_ % 2 == 0 else (UX - 0.47, UX + 0.175); ev += [(xa, 0.145, zc[r_]), (xb, 0.145, zc[r_])]
    seg_comp = fillet_path([(COMP.x, COMP.y, COMP.z + 0.30), (COMP.x, 0.07, COMP.z + 0.30), (x1, 0.07, 0.36)], 0.05)
    seg_valve = fillet_path([(x1, -0.06, 0.26), (x1 - 0.06, -0.06, 0.26), (UX + 0.23, 0.03, 0.20), (UX + 0.175, 0.145, zc[0])], 0.05)
    seg_ev = fillet_path(ev, 0.03)
    seg_suc = fillet_path([ev[-1], (UX + 0.22, 0.145, zc[7]), (COMP.x + 0.095, 0.10, 0.62), (COMP.x + 0.095, COMP.y - 0.02, COMP.z + 0.26)], 0.05)
    liq_back = S["liqQ"][::-1]
    parts_ = [("comp", seg_comp), ("gas", S["gasQ"]), ("cond", S["coilQ"]), ("liq", liq_back), ("valve", seg_valve), ("evap", seg_ev), ("suc", seg_suc)]
    S["loop"] = np.concatenate([p for _, p in parts_]); idx = np.cumsum([len(p) for _, p in parts_]); S["loopidx"] = dict(zip([n for n, _ in parts_], idx))
    # --- limit chart: base plate, Carnot bars (glass, emissive edge), model bars (emerald), both curves, half markers
    sys.path.insert(0, HERE); import cycle as CYC
    S["carnot"] = {T: (CYC.T_WATER + 273.15) / (CYC.T_WATER - T) for T in T_OUTS}; S["model"] = {T: CYC.cycle(T - 8.0, CYC.T_CD)["cop"] for T in T_OUTS}
    ch = link(bpy.data.objects.new("chart", None)); ch.location = STG4; S["chart"] = ch; S["cobj2"] = []
    S["cobj2"].append(bx(2.5, 0.85, 0.04, (0, 0, 0.02), M["graph"], 0.01, ch))
    M["glassB"] = rk.material("glassB", (0.70, 0.88, 1.0), metal=0.0, rough=0.10, trans=0.9, ior=1.45)
    S["barC"], S["barM"], S["halfm"] = {}, {}, {}
    for T in T_OUTS:
        x = chart_x(T)
        S["barC"][T] = bx(0.17, 0.17, 1.0, (x, 0.13, 0.5), M["glassB"], 0.006, ch); S["barM"][T] = bx(0.17, 0.17, 1.0, (x, -0.13, 0.5), M["cE"], 0.006, ch)
        S["halfm"][T] = bx(0.24, 0.24, 0.012, (x, 0.13, 0.04 + 0.5 * S["carnot"][T] * CH_S), M["violetE"], 0.0, ch)
        S["cobj2"] += [S["barC"][T], S["barM"][T], S["halfm"][T]]
        S.setdefault("tick", {})[T] = bx(0.022, 0.78, 0.006, (x, 0.0, 0.043), M["cyanE"] if T == 0.0 else M["violetE"], 0.0, ch); S["cobj2"].append(S["tick"][T])
    Tc = np.linspace(10, -20, 61); cc = (CYC.T_WATER + 273.15) / (CYC.T_WATER - Tc); mm = np.array([CYC.cycle(T - 8.0, CYC.T_CD)["cop"] for T in Tc])
    S["curveC"] = tube("curveC", np.stack([[chart_x(T) for T in Tc], np.full(61, 0.13), 0.04 + cc * CH_S], 1), 0.009, M["cyanE"]); S["curveC"].parent = ch
    S["curveM"] = tube("curveM", np.stack([[chart_x(T) for T in Tc], np.full(61, -0.13), 0.04 + mm * CH_S], 1), 0.009, M["emE"]); S["curveM"].parent = ch
    S["cobj2"] += [S["curveC"], S["curveM"]]
    for o in S["curveC"].data.splines: pass
    ch.hide_render = True
    for o in S["cobj2"]: o.hide_render = True
    S["lrings"] = []
    for i in range(56): o = link(bpy.data.objects.new("lring", tme)); o.hide_render = True; S["lrings"].append(o)
    # lights: soft medium studio light (no coloured rims, no glare) — never change after part 1
    def L(loc, e, size, tgt, col=(1, 1, 1)):
        o = rk.area_light(sc, loc, e, size, tgt); o.data.color = col; o.visible_camera = False; o.visible_glossy = True; return o
    L((-5.0, -6.5, 6.0), 800, 5, (0, 0, 0.6))
    L((6.5, -4.5, 4.0), 380, 6, (0.5, 0, 0.6), (0.95, 0.97, 1.0))
    L((1.5, 7.5, 5.0), 500, 7, (0, 0, 0.8), (0.92, 0.95, 1.0))
    L((-3.5, 5.5, 3.0), 280, 5, (UX, 0, 0.5))
    cam = rk.camera(sc, (0, -6, 2), (0, 0, 0.7), 40); cam.data.dof.use_dof = True; cam.data.clip_end = 600; cam.data.dof.aperture_fstop = 8
    return sc, cam, S


# ---------------------------------------------------------------- camera (each shot labelled in composite.py)
def orb(c, r, az, z): a = math.radians(az); return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def lshift(loc, tgt, k):
    """Move the target k metres to the camera's right, so the subject sits left of the formula panel (x < 1270 px)."""
    f = Vector(tgt) - Vector(loc); r = Vector((f.y, -f.x, 0)).normalized(); return tuple(Vector(tgt) + r * k)


T_S2, T_S3, T_S4 = 1.60, 5.90, 8.40
T_H2, T_H3, T_H4 = T_EXACT + 0.62, T_SO - 0.10, 22.00
SHOTS = [  # (t0, label) — the composite reads this list
    (0.0, "MACRO VIEW · OUTDOOR FAN"), (T_S2, "3/4 VIEW · THE WHOLE MACHINE"), (T_S3, "FRONT VIEW · LOW"), (T_S4, "360° ORBIT"),
    (T_HEATER, "3/4 VIEW · ELECTRIC HEATER"), (T_H2, "MACRO VIEW · ONE IN, ONE OUT"), (T_H3, "WIDE 3/4 VIEW · THE MISSING THREE"), (T_H4, "REAR 3/4 VIEW · OUTDOOR COIL"),
    (T_AIR, "REAR VIEW · AIR THROUGH THE COIL"), (T_A2, "MACRO VIEW · BETWEEN THE FINS"), (T_A3, "WIDE VIEW · THE AIR THAT GIVES 3 kWh"), (T_A4, "REAR 3/4 VIEW · 3 kWh INTO THE COIL"),
    (T_EVAP, "MACRO VIEW · COIL TUBES AND BENDS"), (T_E2, "CUTAWAY · ONE TUBE, MAGNIFIED ×20"), (T_E3, "END VIEW · HEAT FLOWS IN"), (T_E4, "3/4 ORBIT · BOILING AT −8 °C"),
    (T_COMP, "EXPLODED VIEW · SERVICE PANELS OFF"), (T_C2, "CUTAWAY · ROTARY COMPRESSOR, MAGNIFIED"), (T_C3, "MACRO VIEW · DISCHARGE PORT"), (T_C4, "3/4 VIEW · WHERE THE 1 kWh GOES"), (T_C5, "TOP 3/4 VIEW · COMPRESSOR"),
    (T_COND, "WIDE 3/4 VIEW · HOT GAS TO THE TANK"), (T_D2, "SIDE VIEW · INSIDE THE TANK"), (T_D3, "MACRO VIEW · CONDENSING COIL"), (T_D4, "FRONT VIEW · ENERGY BALANCE"), (T_D5, "3/4 ORBIT · HOT WATER"),
    (T_VALVE, "CUTAWAY · EXPANSION VALVE, MAGNIFIED"), (T_V2, "MACRO VIEW · THE LIQUID FLASHES"), (T_V3, "TOP VIEW · THE WHOLE LOOP"),
    (T_LIMIT, "WIDE VIEW · IS THERE A LIMIT?"), (T_L2, "FRONT VIEW · THE CARNOT LIMIT"), (T_L3, "FRONT VIEW · OUR MODEL"), (T_L4, "3/4 VIEW · COLDER OUTSIDE"), (T_L5, "3/4 ORBIT · COP vs OUTSIDE TEMPERATURE"),
    (T_CLOSE, "360° ORBIT · REASSEMBLY")]
SYS = (-0.1, 0.0, 0.70)                       # middle of the whole system


def camera_at(t):
    """-> location, target, lens, f-stop.  Cuts at SHOTS times, continuous moves inside every shot (no frozen picture)."""
    if t < T_S2:
        u = seg(t, -0.3, T_S2 + 0.3); return vlerp((FAN.x - 0.55, -1.30, 0.86), (FAN.x - 0.20, -1.12, 0.70), u), vlerp((FAN.x + 0.05, FAN.y, FAN.z + 0.02), (FAN.x + 0.12, FAN.y, FAN.z), u), 40, 4.5
    if t < T_S3:
        u = (t - T_S2) / (T_S3 - T_S2); L_ = orb(SYS, lerp(5.6, 5.1, u), lerp(-122, -108, u), lerp(2.3, 2.05, u)); return L_, lshift(L_, (SYS[0] + 0.1, 0, 1.00), 0.85), 30, 11
    if t < T_S4:
        u = (t - T_S3) / (T_S4 - T_S3); L_ = (lerp(-0.9, -0.5, u), lerp(-5.9, -5.6, u), lerp(0.45, 0.55, u)); return L_, lshift(L_, (lerp(-0.5, -0.3, u), 0, 0.98), 1.05), 30, 10
    if t < T_HEATER:   # title shot: subject centred, formula panel hidden
        u = (t - T_S4) / (T_HEATER - T_S4); return orb(SYS, lerp(5.5, 5.1, u), lerp(-100, -100 + 75, smooth(u) * 0.6 + u * 0.4), lerp(1.7, 2.5, u)), (SYS[0], 0, 0.80), 32, 12
    if t < T_H2:
        u = (t - T_HEATER) / (T_H2 - T_HEATER); c = (HEAT.x + 0.15, HEAT.y); L_ = orb(c, lerp(3.2, 2.6, u), lerp(-128, -112, u), lerp(1.25, 1.05, u)); return L_, lshift(L_, (HEAT.x + 0.2, HEAT.y, 0.50), 0.55), 36, 8
    if t < T_H3:
        u = (t - T_H2) / (T_H3 - T_H2); L_ = (HEAT.x + lerp(-0.45, -0.25, u), HEAT.y - lerp(1.55, 1.40, u), lerp(1.05, 1.00, u)); return L_, lshift(L_, (HEAT.x - 0.02, HEAT.y, lerp(0.70, 0.76, u)), 0.25), 36, 6
    if t < T_H4:
        u = (t - T_H3) / (T_H4 - T_H3); L_ = orb(SYS, lerp(6.1, 5.2, smooth(u)), lerp(-112, -128, u), lerp(2.4, 2.0, u)); return L_, lshift(L_, (lerp(-0.2, -0.9, smooth(u)), 0, lerp(1.0, 0.85, u)), 1.0), 30, 11
    if t < T_AIR:   # 22.0 -> 24.42: orbit to the back of the outdoor unit (part 1 frames; the formula keeps its old end time)
        u = (t - T_H4) / (T_AIR + 2.0 - T_H4); c = (UX, 0.0); L_ = orb(c, lerp(3.3, 2.7, u), lerp(-150, -205, smooth(u)), lerp(1.55, 1.30, u)); return L_, lshift(L_, (UX, 0.05, 0.50), 0.55), 34, 9
    # ---- air section (24.42-39.52), 25 Dec 06:13 run
    if t < T_A2:
        u = seg(t, T_AIR - 0.3, T_A2 + 0.3); L_ = vlerp((UX + 1.05, 2.75, 1.10), (UX + 0.75, 2.35, 0.95), u); return L_, lshift(L_, (UX - 0.10, 0.10, 0.50), 0.45), 34, 9
    if t < T_A3:
        u = seg(t, T_A2 - 0.3, T_A3 + 0.3); return vlerp((UX + 0.10, 2.05, 0.70), (UX - 0.05, 1.85, 0.64), u), vlerp((UX - 0.10, 0.14, 0.56), (UX - 0.16, 0.14, 0.54), u), 85, 11
    if t < T_A4:
        u = smooth((t - T_A3) / (T_A4 - T_A3)); c = (UX, 3.6); L_ = orb(c, lerp(5.5, 34.0, u), lerp(160, 132, u), lerp(1.6, 12.0, u))
        return L_, lshift(L_, vlerp((UX, 0.4, 0.5), (UX, 0.18 + 0.3 + A_AIR / 2, A_AIR / 2 - 0.6), u), lerp(0.4, 4.6, u)), 30, 16
    if t < T_EVAP:
        u = (t - T_A4) / (T_EVAP - T_A4); c = (UX - 0.1, 0.25); L_ = orb(c, lerp(3.0, 2.2, smooth(u)), lerp(118, 92, u), lerp(1.35, 1.00, u)); return L_, lshift(L_, (UX - 0.12, 0.25, 0.55), 0.5), 34, 9
    # ---- evaporator (39.52-53.92), 25 Dec 06:13 run
    if t < T_E2:
        u = seg(t, T_EVAP - 0.3, T_E2 + 0.3); return vlerp((UX - 1.05, 0.95, 0.78), (UX - 0.85, 0.72, 0.64), u), vlerp((UX - 0.42, 0.13, 0.50), (UX - 0.40, 0.13, 0.48), u), 55, 9
    m = STG
    if t < T_E3:
        u = (t - T_E2) / (T_E3 - T_E2); L_ = orb((m.x, m.y), lerp(2.35, 2.00, u), lerp(-72, -56, u), m.z + lerp(0.60, 0.48, u)); return L_, lshift(L_, (m.x - 0.05, m.y, m.z), 0.42), 40, 8
    if t < T_E4:
        u = (t - T_E3) / (T_E4 - T_E3); L_ = (m.x - lerp(1.80, 1.62, u), m.y - lerp(0.62, 0.52, u), m.z + lerp(0.24, 0.20, u)); return L_, lshift(L_, (m.x - 0.40, m.y, m.z), 0.28), 45, 8
    if t < T_COMP:
        u = (t - T_E4) / (T_COMP - T_E4); L_ = orb((m.x, m.y), lerp(2.20, 2.00, u), lerp(-125, -70, smooth(u)), m.z + lerp(0.75, 0.60, u)); return L_, lshift(L_, (m.x, m.y, m.z), 0.40), 38, 9
    # ---- compressor (53.92-70.18), 25 Dec 06:13 run
    if t < T_C2:
        u = seg(t, T_COMP - 0.3, T_C2 + 0.3); c = (UX + 0.2, 0.0); L_ = orb(c, lerp(2.2, 1.8, u), lerp(-112, -96, u), lerp(1.20, 1.02, u)); return L_, lshift(L_, (UX + 0.28, -0.05, 0.42), 0.30), 36, 8
    k = STG2
    if t < T_C3:
        u = (t - T_C2) / (T_C3 - T_C2); L_ = orb((k.x, k.y), lerp(1.75, 1.55, u), lerp(-104, -84, u), lerp(1.55, 1.40, u)); return L_, lshift(L_, (k.x, k.y, 0.15), 0.18), 34, 9
    if t < T_C4:
        a = VANE_TH - math.radians(22); u = (t - T_C3) / (T_C4 - T_C3); L_ = (k.x + lerp(1.05, 1.15, u), k.y - lerp(1.05, 0.90, u), lerp(1.35, 1.25, u)); return L_, lshift(L_, (k.x + 0.35 * math.cos(a), k.y + 0.35 * math.sin(a), 0.18), 0.25), 40, 8
    if t < T_C5:
        u = seg(t, T_C4 - 0.2, T_C5); L_ = orb((-1.0, -0.2), lerp(3.2, 2.8, u), lerp(-142, -128, u), lerp(1.55, 1.35, u)); return L_, lshift(L_, (lerp(-0.85, -1.15, u), -0.25, 0.65), 0.45), 32, 9
    if t >= T_CLOSE: return cam_close(t)
    if t >= T_LIMIT: return cam_limit(t)
    if t >= T_VALVE: return cam_valve(t)
    if t >= T_COND: return cam_cond(t)
    # T_C5 -> T_COND
    u = (t - T_C5) / (T_COND - T_C5); c = (COMP.x, COMP.y); L_ = orb(c, lerp(1.25, 1.05, u), lerp(-70, -100, smooth(u)), lerp(2.05, 1.85, u)); return L_, lshift(L_, (COMP.x, COMP.y, 0.30), 0.18), 34, 8


# ---------------------------------------------------------------- energy-cube choreography
def cube_place(o, p, s=1.0, spin=0.0):
    o.location = p; o.scale = (s, s, s); o.rotation_euler = (0, 0, spin); o.hide_render = s <= 1e-3


def cam_cond(t):
    """Condenser shots (70.18 -> 86.12; the valve section starts at T_VALVE with its own shots in a later run)."""
    tk = (TANK.x, TANK.y)
    if t < T_D2:
        u = seg(t, T_COND - 0.3, T_D2 + 0.3); L_ = orb((0.0, 0.0), lerp(4.8, 4.4, u), lerp(-118, -104, u), lerp(2.2, 2.0, u)); return L_, lshift(L_, (lerp(-0.4, 0.4, u), 0, 0.85), 0.75), 32, 11
    if t < T_D3:
        u = (t - T_D2) / (T_D3 - T_D2); L_ = orb(tk, lerp(3.1, 2.8, u), lerp(-112, -98, u), lerp(1.10, 1.00, u)); return L_, lshift(L_, (TANK.x, TANK.y, 0.80), 0.50), 34, 8
    if t < T_D4:
        u = (t - T_D3) / (T_D4 - T_D3); L_ = orb(tk, lerp(1.20, 1.05, u), lerp(-80, -66, u), lerp(0.95, 0.88, u)); return L_, lshift(L_, (TANK.x, TANK.y, 0.72), 0.16), 45, 6
    if t < T_D5:
        u = (t - T_D4) / (T_D5 - T_D4); L_ = (TANK.x + lerp(-0.35, -0.25, u), TANK.y - lerp(4.6, 4.3, u), lerp(1.45, 1.40, u)); return L_, lshift(L_, (TANK.x, TANK.y, lerp(1.30, 1.35, u)), 0.70), 34, 10
    u = (t - T_D5) / (T_VALVE - T_D5); L_ = orb(tk, lerp(3.9, 3.6, u), lerp(-70, -35, smooth(u)), lerp(1.9, 1.7, u)); return L_, lshift(L_, (TANK.x, TANK.y, 1.15), 0.60), 34, 10


def cam_valve(t):
    """Valve shots (86.12 -> 97.35; the limit section starts at T_LIMIT in a later run)."""
    v = STG3
    if t < T_V2:
        u = seg(t, T_VALVE - 0.3, T_V2 + 0.3); L_ = (v.x + lerp(-0.35, -0.15, u), v.y - lerp(2.6, 2.3, u), v.z + lerp(0.80, 0.68, u)); return L_, lshift(L_, (v.x - 0.05, v.y, v.z), 0.62), 34, 9
    if t < T_V3:
        u = (t - T_V2) / (T_V3 - T_V2); L_ = (v.x + lerp(0.25, 0.45, u), v.y - lerp(1.25, 1.10, u), v.z + lerp(0.38, 0.32, u)); return L_, lshift(L_, (v.x + lerp(0.30, 0.42, u), v.y, v.z), 0.18), 40, 7
    u = (t - T_V3) / (T_LIMIT - T_V3); a = lerp(-96, -76, u); L_ = (-0.15 + 3.4 * math.cos(math.radians(a)), 0.0 + 3.4 * math.sin(math.radians(a)), lerp(5.6, 5.2, u))
    return L_, lshift(L_, (-0.15, 0.05, 0.4), 0.80), 28, 14


def cam_limit(t):
    c = STG4
    if t < T_L2:
        u = seg(t, T_LIMIT - 0.3, T_L2 + 0.3); tg_ = (lerp(1.2, 2.2, u), lerp(0.5, 0.8, u), 0.55); L_ = orb(tg_[:2], lerp(8.4, 7.4, u), lerp(-104, -98, u), lerp(3.6, 3.0, u)); return L_, tg_, 28, 12
    if t < T_L3:
        u = seg(t, T_L2, T_L3); L_ = (c.x + chart_x(0.0) + lerp(-0.35, -0.05, u), c.y - lerp(3.6, 2.9, u), lerp(1.45, 1.15, u)); return L_, lshift(L_, (c.x + chart_x(0.0), c.y, lerp(0.35, 0.9, u)), 0.55), 34, 10
    if t < T_L4:
        u = (t - T_L3) / (T_L4 - T_L3); L_ = (c.x + chart_x(0.0) + lerp(0.05, 0.15, u), c.y - lerp(3.9, 3.7, u), lerp(1.10, 1.05, u)); return L_, lshift(L_, (c.x + chart_x(0.0), c.y - 0.13, 0.85), 0.55), 36, 9
    if t < T_L5:
        u = (t - T_L4) / (T_L5 - T_L4); L_ = orb((c.x, c.y), lerp(5.2, 4.8, u), lerp(-112, -100, u), lerp(1.8, 1.6, u)); return L_, lshift(L_, (c.x, c.y, 0.95), 0.85), 32, 12
    u = (t - T_L5) / (T_CLOSE - T_L5); L_ = orb((c.x, c.y), lerp(4.8, 4.5, u), lerp(-100, -58, smooth(u)), lerp(1.6, 1.5, u)); return L_, lshift(L_, (c.x, c.y, 0.95), 0.80), 32, 12


def cam_close(t):
    """Close + end card: one slow 360-degree orbit of the reassembled machine (115.57 -> 135)."""
    u = (t - T_CLOSE) / (DUR - T_CLOSE); L_ = orb(SYS, lerp(5.2, 6.0, smooth(u)), -150 + 360 * u, lerp(2.0, 2.6, smooth(u))); return L_, (SYS[0] + 0.15, 0, lerp(0.9, 1.0, u)), 30, 12


def limit_pose(S, t):
    on = T_LIMIT - 0.05 <= t < T_CLOSE; S["chart"].hide_render = not on
    for o in S["cobj2"]: o.hide_render = not on
    if not on: return
    for T in T_OUTS:
        tc = T_ALLOWS - 0.4 if T == 0.0 else T_COLDER2 + 0.25 * T_OUTS.index(T)
        tm = T_FOUR3 - 0.3 if T == 0.0 else T_LIFT + 0.25 * T_OUTS.index(T)
        for bar, val, t0, y in ((S["barC"][T], S["carnot"][T], tc, 0.13), (S["barM"][T], S["model"][T], tm, -0.13)):
            dt = (T_EIGHT + 0.5 - t0) if (T == 0.0 and y > 0) else 0.9
            h = max(1e-3, val * CH_S * seg(t, t0, t0 + dt)); bar.scale = (1, 1, h); bar.location = (chart_x(T), y, 0.04 + h / 2); bar.hide_render = h < 2e-3
        S["halfm"][T].hide_render = not (t >= T_HALF - 0.2 and (T == 0.0 or t >= T_FALLS))
    S["curveC"].hide_render = t < T_FALLS - 0.3; S["curveM"].hide_render = t < T_FALLS - 0.3


def loop_color(j, S):
    """State of the refrigerant along the loop (index j): violet hot gas, pale violet warm liquid, cyan cold two-phase / vapour."""
    I = S["loopidx"]
    if j < I["gas"]: return (0.55, 0.22, 1.0, 1)
    if j < I["cond"]: k = (j - I["gas"]) / max(1, I["cond"] - I["gas"]); return (lerp(0.55, 0.80, k), lerp(0.22, 0.70, k), lerp(1.0, 0.95, k), 1)
    if j < I["liq"]: return (0.80, 0.70, 0.95, 1)
    if j < I["valve"] - 4: return (0.80, 0.70, 0.95, 1)
    return CYAN + (1,)


def valve_pose(S, t):
    vb_on = t >= T_COMP; set_vis(S["vbody"], vb_on and t < T_CLOSE + 1.4)
    von = T_VALVE - 0.05 <= t < T_V3; S["vmag"].hide_render = not von
    for o in S["vobjs"]: o.hide_render = not von
    if von:
        L1, L2, L3 = 0.95, 0.30, 0.95; v1, v2, v3 = 0.16, 1.10, 0.48           # shown speeds (schematic): liquid slow, jet fast, two-phase faster than liquid
        per = L1 / v1 + L2 / v2 + (L3 - L2) / v3
        for o, rho, al, ph, vap in S["vp"]:
            tau = ((t - T_VALVE) + ph * per) % per; d1, d2 = L1 / v1, L2 / v2
            if tau < d1: x = -L1 + v1 * tau; r = rho * (1.0 if x < -0.25 else lerp(1.0, 0.22, (x + 0.25) / 0.25)); col = (0.80, 0.70, 0.95, 1); sz = 1.0
            elif tau < d1 + d2: x = v2 * (tau - d1); r = rho * lerp(0.22, 1.0, x / L2) + 0.01 * math.sin(40 * x + al); col = CYAN + (1,); sz = 1.0
            else: x = L2 + v3 * (tau - d1 - d2); r = rho + 0.004 * math.sin(25 * x + 3 * al); col = CYAN + (1,); sz = 1.0
            o.location = (x, r * math.cos(al), r * math.sin(al)); o.color = col; k_ = min(1.0, tau / 0.3, (per - tau) / 0.3) * sz; o.scale = (k_, k_, k_)
        for o, rho, al, ph in S["vbub"]:
            on_ = t >= T_FLASH - 0.2; o.hide_render = not on_
            if not on_: continue
            tau = ((t - T_VALVE) * 0.45 + ph) % 1.0; x = 0.04 + 0.88 * tau; r_ = (0.003 + 0.010 * min(1.0, tau / 0.4)) * seg(t, T_FLASH - 0.2, T_FLASH + 0.6) * min(1.0, (1 - tau) / 0.08)
            o.location = (x, rho * math.cos(al), rho * math.sin(al)); o.scale = (r_, r_, r_)
    lon = (T_V3 - 0.05 <= t < T_L2) or (t >= T_CLOSE + 1.4); Q = S["loop"]; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); Lt = d[-1]
    for i, o in enumerate(S["lrings"]):
        o.hide_render = not lon
        if not lon: continue
        s_ = (i * Lt / len(S["lrings"]) + 0.45 * (t - T_V3)) % Lt; j = min(len(d) - 2, max(0, int(np.searchsorted(d, s_) - 1)))
        tg = Vector(Q[j + 1] - Q[j]); tg = tg.normalized() if tg.length > 1e-9 else Vector((1, 0, 0)); o.location = Vector(Q[j]); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = tg.to_track_quat("Z", "Y")
        r_ = 0.034 if S["loopidx"]["comp"] <= j < S["loopidx"]["liq"] and j >= S["loopidx"]["gas"] - 1 and j < S["loopidx"]["gas"] else (0.022 if S["loopidx"]["gas"] <= j < S["loopidx"]["cond"] else 0.030)
        r_ *= 1.35; o.scale = (r_, r_, r_); o.color = loop_color(j, S)


def warm_h(t):
    """Height of the warm (35 degC) water layer, growing down from the top of the tank."""
    return (TANK_Z1 - TANK_Z0 - 0.02) * seg(t, T_MEETS, T_FOUR2 + 2.0)


def cond_pose(S, t):
    on = T_COND <= t < T_VALVE + 0.5
    # flow rings: along the hot-gas line and down through the coil (direction of the flow; spacing 0.35 m, schematic speed)
    Q = S["condQ"]; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); Ltot = d[-1]
    for i, o in enumerate(S["rings"]):
        s_ = (i * Ltot / len(S["rings"]) + RING_V * (t - T_COND)) % Ltot; o.hide_render = not on
        if not on: continue
        j = min(len(d) - 2, max(0, int(np.searchsorted(d, s_) - 1))); p = Vector(Q[j]); tg = Vector(Q[j + 1] - Q[j]).normalized()
        in_coil = j >= len(S["gasQ"]); r_ = 0.020 if in_coil else 0.032
        o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = tg.to_track_quat("Z", "Y"); g = min(1.0, (t - T_COND) / 0.5); o.scale = (r_ * g, r_ * g, r_ * g)
        k = 0.0 if not in_coil else min(1.0, (j - len(S["gasQ"])) / (len(S["coilQ"]) * 0.8))   # violet hot gas -> pale violet liquid at the coil end
        o.color = (lerp(0.55, 0.80, k), lerp(0.22, 0.70, k), lerp(1.0, 0.95, k), 1)
    h = warm_h(t); won = t >= T_COND and h > 0.01; S["warmw"].hide_render = not won   # the water stays warm to the end
    if won: S["warmw"].scale = (1, 1, h); S["warmw"].location = (TANK.x, TANK.y, TANK_Z1 - 0.01 - h / 2)
    a_on = on and T_CONDS - 0.1 <= t < T_D4 + 0.3
    for e_, k in S["carr"]:
        set_vis([e_], a_on)
        if not a_on: continue
        q = S["coilQ"][int((k % 6 + 0.5) / 6 * (len(S["coilQ"]) - 1))]; ang = math.atan2(q[1] - TANK.y, q[0] - TANK.x); dd = (t * 0.7 + k * 0.37) % 1.0
        r0 = 0.20 + 0.07 * dd; e_.location = (TANK.x + r0 * math.cos(ang + 0.3 * (k // 6)), TANK.y + r0 * math.sin(ang + 0.3 * (k // 6)), q[2] + 0.03 * (k // 6))
        aa = ang + 0.3 * (k // 6); dv = Vector((math.cos(aa) * 0.6, math.sin(aa) * 0.6, 0.8)); e_.rotation_mode = "QUATERNION"; e_.rotation_quaternion = dv.to_track_quat("Z", "Y")   # out of the coil and upwards (warm water rises)
        e_.location = e_.location + Vector((0, 0, 0.10 * dd)); s2 = seg(t, T_CONDS - 0.1, T_CONDS + 0.5) * min(1.0, (1 - dd) / 0.2, dd / 0.2); e_.scale = (s2, s2, s2)
    # balance: 3 cyan cubes slide in on "three from outside", the emerald cube on "plus one", all turn violet on "four" = the 4-stack
    for k, o in enumerate(S["bal"]):
        b_on = T_D4 - 0.2 <= t < T_FOUR2 + 0.6
        if not b_on: cube_place(o, Vector((0, 0, 0)), 0.0); continue
        t0 = (T_3OUT + 0.15 * k) if k < 3 else T_PLUS + 0.1; u = seg(t, t0, t0 + 0.7)
        src = stack_pos(k) + (Vector((-1.2, 0, 0.25)) if k < 3 else Vector((1.0, 0, 0.25)))
        o.material_slots[0].material = S["M"]["cV"] if t >= T_FOUR2 else (S["M"]["cC"] if k < 3 else S["M"]["cE"])
        cube_place(o, src.lerp(stack_pos(k), u), min(1.0, u * 3.0), 0.0)


def stack_pos(k): return Vector((TANK.x, TANK.y, TANK_Z1 + 0.10 + CUBE / 2 + k * (CUBE + 0.025)))


def make_update(sc, cam, S):
    def update(t):
        f = int(round(t * FPS)); sc.frame_set(0)
        L_, T_, lens, fst = camera_at(t); cam.location = L_; rk.look_at(cam, T_); cam.data.lens = lens; cam.data.dof.aperture_fstop = fst
        cam.data.dof.focus_distance = (Vector(T_) - Vector(L_)).length
        set_vis(S["heater"], T_HEATER <= t < T_H3)
        S["fan"].rotation_euler = (0, 2 * math.pi * FAN_RPS * t, 0)
        # hook: one electricity cube rides the cable into the unit (T_ONE+1.3 .. T_IN+0.4), a copy stays above the isolator
        a0, a1 = T_ONE + 1.30, T_IN + 0.40
        if t < a0: cube_place(S["eIn"], path_at(S["cabQ"], 0) + Vector((0, 0, 0.0)), seg(t, T_ONE + 0.6, a0))
        elif t < a1: u = seg(t, a0, a1); cube_place(S["eIn"], path_at(S["cabQ"], u) + Vector((0, 0, 0.0)), 1.0 - 0.9 * seg(t, a1 - 0.25, a1), u * 2.0)
        else: cube_place(S["eIn"], Vector((0, 0, 0)), 0.0)
        cube_place(S["eStay"], Vector((PBOX.x, PBOX.y, 1.32)), seg(t, a1 - 0.1, a1 + 0.35) if t < T_HEATER else (1.0 if t >= T_H3 else 0.0), 0.25 * t)
        # four heat cubes rise out of the tank top, one per word beat, and stack (stay for the hook and from T_H3)
        for k, o in enumerate(S["vOut"]):
            s0 = T_FOUR + 0.05 + 0.30 * k
            if t < T_HEATER:
                u = seg(t, s0, s0 + 0.55); p = Vector((TANK.x, TANK.y, TANK_Z1 - 0.15)).lerp(stack_pos(k), u); cube_place(o, p, min(1.0, u * 3.0))
            else: cube_place(o, stack_pos(k), 1.0 if (t >= T_H3 and not (T_D4 - 0.2 <= t < T_FOUR2 + 0.6)) else 0.0)
        # heater: one electricity cube along the cable on "turns", one heat cube rises out of the heater on "exactly one"
        b0, b1 = T_TURNS - 0.20, T_TURNS + 1.20
        if T_HEATER <= t < T_H3 + 0.1:
            if t < b0: cube_place(S["hE"], path_at(S["hcabQ"], 1.0) + Vector((0, 0, 0.10)), seg(t, T_HEATER + 0.3, b0))
            elif t < b1: u = seg(t, b0, b1); cube_place(S["hE"], path_at(S["hcabQ"], 1.0 - u) + Vector((0, 0, 0.10)), 1.0 - 0.95 * seg(t, b1 - 0.3, b1))
            else: cube_place(S["hE"], Vector((0, 0, 0)), 0.0)
            c0 = T_EXACT - 0.25; u = seg(t, c0, c0 + 0.9); cube_place(S["hV"], Vector((HEAT.x, HEAT.y, 0.55 + 0.42 * u)), min(1.0, u * 3.0), 0.3 * max(0, t - c0))
        else:
            cube_place(S["hE"], Vector((0, 0, 0)), 0.0); cube_place(S["hV"], Vector((0, 0, 0)), 0.0)
        # the missing three: ghost cubes appear behind the outdoor coil on "three" (stay into part 2: they enter the coil there)
        for k, o in enumerate(S["ghost"]):
            g0 = T_THREE + 0.1 + 0.2 * k; bob = 0.02 * math.sin(2 * math.pi * 0.5 * t + k)
            home = Vector((UX - 0.30 + 0.30 * k, UWY / 2 + 0.55, 0.62 + bob))
            if t < T_AIR: cube_place(o, home, seg(t, g0, g0 + 0.4), 0.2 * t + k); continue
            home = home + Vector((-0.95, 0.35, 0.30)) * seg(t, T_AIR + 0.2, T_AIR + 1.8)   # step aside, out of the air stream
            # part 2: on "collect" the cubes turn solid (heat now counted) and fly into the coil one by one, then vanish into it
            o.material_slots[0].material = S["M"]["cGhost"] if t < T_COLLECT - 0.1 else S["M"]["cC"]
            f0_ = T_COLLECT + 0.45 + 0.35 * k; u = seg(t, f0_, f0_ + 1.0); dst = Vector((UX - 0.30 + 0.25 * k, UWY / 2 - 0.02, 0.50))
            cube_place(o, home.lerp(dst, u), 1.0 - seg(t, f0_ + 0.75, f0_ + 1.0), 0.2 * t + k)
        # air particles: real speed 1.0 m/s to the fins, through the unit, out of the fan at 3 m/s (shown T_AIR .. T_COMP)
        on = T_AIR <= t < T_COMP; cx, cz = UX - 0.14, 0.52
        for o, x0, z0, ph in S["air"]:
            o.hide_render = not on
            if not on: continue
            P0 = Vector((x0, 1.55, z0)); P1 = Vector((x0, UWY / 2 - 0.035, z0)); P2 = Vector((FAN.x + (x0 - cx) * 0.45, -0.10, FAN.z + (z0 - cz) * 0.45)); P3 = Vector((FAN.x + (x0 - cx) * 1.1, -2.4, FAN.z + (z0 - cz) * 1.1))
            d1, d2, d3 = (P1 - P0).length / FACE_V, (P2 - P1).length / 1.5, (P3 - P2).length / 3.0; per = d1 + d2 + d3; tau = (t + ph * per) % per
            if tau < d1: p = P0.lerp(P1, tau / d1); col = (0.30, 0.42, 0.52, 1)
            elif tau < d1 + d2: p = P1.lerp(P2, (tau - d1) / d2); col = CYAN + (1,)
            else: p = P2.lerp(P3, (tau - d1 - d2) / d3); col = CYAN + (1,)
            o.location = p; o.color = col; sc_ = min(1.0, tau / 0.25, (per - tau) / 0.25); o.scale = (sc_, sc_, sc_)
        # the volume of air (shot T_A3 .. T_A4): grows from the back of the coil to 11.85 m (V = 1664 s^3 m^3), turns colder on "five"
        von = T_A3 <= t < T_A4; S["vol"].hide_render = not von
        for o in [S["volfill"]] + S["voledge"]: o.hide_render = not von
        if von:
            sv = max(1e-3, vol_scale(t)); a = A_AIR * sv; S["vol"].location = (UX, UWY / 2 + 0.30 + a / 2, 0.0); S["vol"].scale = (a, a, a)
            k_ = seg(t, T_FIVE - 0.1, T_FIVE + 0.9); S["volfill"].color = (lerp(0.55, CYAN[0], k_), lerp(0.72, CYAN[1], k_), lerp(0.85, CYAN[2], k_), 1)
        # evaporator: magnified tube (shown from T_E2 - 0.05), bubbles from "boils", heat arrows from "colder" (heat flows in), air tracers x1/20
        mon = T_E2 - 0.05 <= t < T_COMP; S["mag"].hide_render = not mon
        for o in S["magobjs"]: o.hide_render = not mon
        bon = mon and t >= T_BOILS - 0.3; g = seg(t, T_BOILS - 0.3, T_BOILS + 0.8)
        for o, x0, ph0, ph, sp in S["bub"]:
            o.hide_render = not bon
            if not bon: continue
            per = 0.9 / sp; tau = ((t + ph * per) % per) / per          # life: born on the hot wall, rise, grow, burst at the surface
            ang = math.radians(270 + 55 * ph0); r0 = TR_I * 0.93
            y0, z0 = r0 * math.cos(ang), r0 * math.sin(ang); zl = LIQ_Z - 0.004
            o.location = (x0 + 0.05 * tau, y0 * (1 - tau), lerp(z0, zl, tau)); rb = (0.004 + 0.009 * tau) * g * min(1.0, (1 - tau) / 0.08); o.scale = (rb, rb, rb)
        hon = mon and t >= T_COLDER + 0.3; hg = seg(t, T_COLDER + 0.3, T_COLDER + 1.0)
        for e_, xx, th in S["harr"]:
            set_vis([e_], hon)
            if not hon: continue
            d = (t * 0.6 + xx) % 1.0; r = TR_O + 0.20 - 0.13 * d          # arrows creep inwards: air (0 degC) -> tube wall (-8 degC)
            e_.location = (xx, r * math.cos(th), r * math.sin(th)); e_.rotation_euler = (th + math.pi / 2, 0, 0); s_ = hg * min(1.0, (1 - d) / 0.15, d / 0.15); e_.scale = (s_, s_, s_)
        for o, x0, z0, ph in S["air2"]:
            o.hide_render = not mon
            if not mon: continue
            tau = (t * 0.25 + ph) % 1.0; o.location = (x0, lerp(0.34, -0.34, tau), z0 + (0.0 if abs(z0) > TR_O + 0.02 else math.copysign(TR_O + 0.03, z0 if z0 else 1) * math.sin(math.pi * tau) ** 2))
            o.color = (0.30, 0.42, 0.52, 1) if tau < 0.5 else CYAN + (1,); k_ = min(1.0, tau / 0.1, (1 - tau) / 0.1) * 1.3; o.scale = (k_, k_, k_)
        # compressor: service panels slide off (exploded view) from T_COMP, back on T_CLOSE (reassembly, close section)
        po = seg(t, T_COMP + 0.1, T_COMP + 1.3) - seg(t, T_CLOSE + 0.2, T_CLOSE + 1.4)
        S["rfront"].location = S["rfront0"] + Vector((0.10, -0.55, 0.12)) * po; S["rside"].location = S["rside0"] + Vector((0.55, 0.0, 0.10)) * po
        S["badge"].location = S["badge0"] + Vector((0.10, -0.55, 0.12)) * po
        for o, l0 in zip(S["louv"], S["louv0"]): o.location = l0 + Vector((0.10, -0.55, 0.12)) * po
        con = T_C2 - 0.05 <= t < T_C4; S["cmag"].hide_render = not con
        for o in S["cobjs"]: o.hide_render = not con
        if con: comp_pose(S, t)
        # the parked electricity cube rides the cable into the compressor on "this is where ... spent"
        if T_C4 <= t < T_COND:
            u = seg(t, T_THIS + 0.2, T_SPENT - 0.1); q = path_at(S["cabQ"], u) if u < 1 else path_at(S["cabQ"], 1.0)
            dst = Vector((COMP.x, COMP.y, COMP.z + 0.30)); p = Vector((PBOX.x, PBOX.y, 1.32)).lerp(q, seg(t, T_THIS + 0.0, T_THIS + 0.35)) if u <= 0 else q.lerp(dst, seg(t, T_SPENT - 0.3, T_SPENT + 0.3))
            cube_place(S["eStay"], p, 1.0 - seg(t, T_SPENT + 0.1, T_SPENT + 0.45), 0.25 * t)
        elif t >= T_COND: cube_place(S["eStay"], Vector((0, 0, 0)), 0.0)
        cond_pose(S, t); valve_pose(S, t); limit_pose(S, t)
    return update


def roller_rho(th, psi):
    """Distance from the bore centre to the roller surface in direction th (roller touches the bore at angle psi)."""
    d = th - psi; return CE * np.cos(d) + np.sqrt(CRR ** 2 - (CE * np.sin(d)) ** 2)


def chamber_area(a, b, psi, n=400):
    th = np.linspace(a, b, n); return float(np.trapezoid(0.5 * (CR ** 2 - roller_rho(th, psi) ** 2), th))


A0_COMP = chamber_area(VANE_TH, VANE_TH + 2 * math.pi, VANE_TH)
R_OPEN = (P_D / P_S) ** (1 / N_POLY)          # area ratio at which the discharge valve opens


def comp_state(t):
    """Shaft angle phi (0..2pi from the vane), contact angle psi, compression-chamber pressure (bar)."""
    phi = (2 * math.pi * CRPS * (t - T_C2) + 0.35) % (2 * math.pi); psi = VANE_TH + phi
    A = chamber_area(psi, VANE_TH + 2 * math.pi, psi); p = min(P_D, P_S * (A0_COMP / max(A, 1e-6)) ** N_POLY)
    return phi, psi, A, p


def prism(me, a, b, psi, n=60):
    th = np.linspace(a, b, n); Pb = [(CR * 0.995 * math.cos(x), CR * 0.995 * math.sin(x)) for x in th]; rr = roller_rho(th, psi) * 1.004
    Pr = [(r * math.cos(x), r * math.sin(x)) for x, r in zip(th[::-1], rr[::-1])]; P = Pb + Pr; m_ = len(P)
    V = [(x, y, CH0 + 0.003) for x, y in P] + [(x, y, CH1 - 0.003) for x, y in P]
    F = [tuple(range(m_))[::-1], tuple(range(m_, 2 * m_))] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)]
    me.clear_geometry(); me.from_pydata(V, [], F); me.update()


def comp_pose(S, t):
    phi, psi, A, p = comp_state(t); S["cstate"] = (phi, p)
    S["roller"].location = (CE * math.cos(psi), CE * math.sin(psi), (CH0 + CH1) / 2)
    S["shaft"].rotation_euler = (0, 0, psi)
    tip = float(roller_rho(np.array([VANE_TH]), psi)[0]); S["vane"].location = ((tip + 0.11) * math.cos(VANE_TH), (tip + 0.11) * math.sin(VANE_TH), (CH0 + CH1) / 2)
    gap = math.radians(3.0)
    if phi > 2 * gap: prism(S["chS"].data, VANE_TH + gap, psi - 0.02, psi)
    else: S["chS"].data.clear_geometry()
    if phi < 2 * math.pi - 2 * gap: prism(S["chC"].data, psi + 0.02, VANE_TH + 2 * math.pi - gap, psi)
    else: S["chC"].data.clear_geometry()
    k = (p - P_S) / (P_D - P_S); S["chC"].color = (lerp(0.0, 0.55, k), lerp(0.55, 0.18, k), lerp(0.85, 1.0, k), 1)


def vol_scale(t):
    """Edge factor s of the air cube (volume = 1664 s^3 m^3): grows from 'cool' to 'metres'."""
    return seg(t, T_COOL + 0.1, WT("air", "metres") + 0.4)


def wpt(x, y, z): return Vector((x, y, z))


ANCHORS = {   # name -> function(S, t): world points for overlay labels
    "fan": lambda S, t: wpt(FAN.x, FAN.y, FAN.z + FAN_R + 0.05),
    "eIn": lambda S, t: S["eIn"].location + Vector((0, 0, 0.14)), "eStay": lambda S, t: wpt(PBOX.x, PBOX.y, 1.50),
    "stack": lambda S, t: stack_pos(3) + Vector((0, 0, 0.16)), "tank": lambda S, t: wpt(TANK.x, TANK.y - TANK_R, 0.75),
    "unit": lambda S, t: wpt(UX, 0, UZ0 + UWZ + 0.12), "outside": lambda S, t: wpt(-0.9, -0.9, 0.04), "inside": lambda S, t: wpt(0.9, -0.9, 0.04),
    "heater": lambda S, t: wpt(HEAT.x, HEAT.y, 0.75), "hE": lambda S, t: S["hE"].location + Vector((0, 0, 0.13)), "hV": lambda S, t: S["hV"].location + Vector((0, 0, 0.13)),
    "ghost": lambda S, t: wpt(UX, UWY / 2 + 0.55, 0.85), "coil": lambda S, t: wpt(UX - 0.14, UWY / 2, UZ0 + UWZ + 0.05),
    "airIn": lambda S, t: wpt(UX + 0.05, 1.05, 0.95), "airOut": lambda S, t: wpt(FAN.x, -0.9, FAN.z + 0.45), "fins": lambda S, t: wpt(UX - 0.16, UWY / 2 - 0.03, 0.80),
    "vol": lambda S, t: wpt(UX, UWY / 2 + 0.30 + A_AIR * vol_scale(t) / 2, A_AIR * vol_scale(t) + 0.3), "intoCoil": lambda S, t: wpt(UX - 0.05, UWY / 2 + 0.3, 0.95),
    "tubes": lambda S, t: wpt(UX - 0.19, 0.14, 0.62), "liq": lambda S, t: STG + Vector((-0.30, -0.02, -0.05)), "tAir": lambda S, t: STG + Vector((0.25, -0.20, 0.33)),
    "wall": lambda S, t: STG + Vector((-0.40, -0.06, 0.09)), "bubs": lambda S, t: STG + Vector((0.0, -0.03, LIQ_Z + 0.02)),
    "comp": lambda S, t: COMP + Vector((0, -0.08, 0.36)), "cmag": lambda S, t: STG2 + Vector((0, -0.55, 0.40)),
    "chC": lambda S, t: STG2 + Vector((0.25 * math.cos(VANE_TH + comp_state(t)[0] / 2 + math.pi), 0.25 * math.sin(VANE_TH + comp_state(t)[0] / 2 + math.pi), CH1 + 0.05)),
    "dport": lambda S, t: STG2 + Vector((0.70 * math.cos(VANE_TH - math.radians(22)), 0.70 * math.sin(VANE_TH - math.radians(22)), CH1 + 0.10)),
    "cube": lambda S, t: S["eStay"].location + Vector((0, 0, 0.13)),
    "gasline": lambda S, t: wpt(-0.45, 0.07, 1.25), "water": lambda S, t: wpt(TANK.x - 0.05, TANK.y - TANK_R, 1.25), "ccoil": lambda S, t: wpt(TANK.x - 0.12, TANK.y - 0.19, 0.95),
    "bal3": lambda S, t: stack_pos(1) + Vector((-0.45, 0, 0)), "bal1": lambda S, t: stack_pos(3) + Vector((0.40, 0, 0)), "stack2": lambda S, t: stack_pos(3) + Vector((0, 0, 0.17)),
    "vin": lambda S, t: STG3 + Vector((-0.60, 0, VT_R + 0.10)), "vout": lambda S, t: STG3 + Vector((0.55, 0, VT_R + 0.10)), "vhole": lambda S, t: STG3 + Vector((0.0, 0, VT_R + 0.14)),
    "lEvap": lambda S, t: wpt(UX - 0.15, 0.30, 0.95), "lComp": lambda S, t: COMP + Vector((0, -0.1, 0.45)), "lCond": lambda S, t: wpt(TANK.x, TANK.y - 0.35, 1.45), "lValve": lambda S, t: wpt(UX + 0.47, -0.25, 0.30),
    "c7": lambda S, t: STG4 + Vector((chart_x(7), -0.42, 0.05)), "c0": lambda S, t: STG4 + Vector((chart_x(0), -0.42, 0.05)), "c-7": lambda S, t: STG4 + Vector((chart_x(-7), -0.42, 0.05)), "c-15": lambda S, t: STG4 + Vector((chart_x(-15), -0.42, 0.05)),
    "carn0": lambda S, t: STG4 + Vector((chart_x(0), 0.13, 0.10 + S["carnot"][0.0] * CH_S)), "mod0": lambda S, t: STG4 + Vector((chart_x(0), -0.13, 0.10 + S["model"][0.0] * CH_S)),
    "carn-15": lambda S, t: STG4 + Vector((chart_x(-15), 0.13, 0.10 + S["carnot"][-15.0] * CH_S)), "mod-15": lambda S, t: STG4 + Vector((chart_x(-15), -0.13, 0.10 + S["model"][-15.0] * CH_S)),
    "carn7": lambda S, t: STG4 + Vector((chart_x(7), 0.13, 0.10 + S["carnot"][7.0] * CH_S)), "mod7": lambda S, t: STG4 + Vector((chart_x(7), -0.13, 0.10 + S["model"][7.0] * CH_S)),
    "half0": lambda S, t: STG4 + Vector((chart_x(0) + 0.15, 0.13, 0.04 + 0.5 * S["carnot"][0.0] * CH_S)),
}


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "anchors":
        from bpy_extras.object_utils import world_to_camera_view
        sc, cam, S = build(1); update = make_update(sc, cam, S); out = {}
        f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF - 1
        old = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
        for f in range(f0, f1 + 1):
            t = f / FPS; update(t); bpy.context.view_layer.update(); row = {}
            for k, fn in ANCHORS.items():
                p = world_to_camera_view(sc, cam, fn(S, t)); row[k] = (round(p.x, 4), round(1 - p.y, 4), round(p.z, 2))
            old[str(f)] = row
        json.dump(old, open(sys.argv[2], "w")); print("anchors", f0, f1); sys.exit()
    ia = 3 if mode == "still" else 4
    spp = int(sys.argv[ia + 1]) if len(sys.argv) > ia + 1 else 6
    sc, cam, S = build(spp); update = make_update(sc, cam, S)
    outd = sys.argv[ia]; os.makedirs(outd, exist_ok=True)
    if mode == "still":
        if len(sys.argv) > ia + 2: sc.render.resolution_percentage = int(sys.argv[ia + 2])
        for tt in sys.argv[2].split(","):
            t0 = time.time(); f = round(float(tt) * FPS); update(f / FPS); sc.render.filepath = f"{outd}/f_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
            print("still", tt, round(time.time() - t0, 1), "s", flush=True)
    else:
        for f in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            p = f"{outd}/f_{f:04d}.jpg"
            if os.path.exists(p): continue
            t0 = time.time(); update(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
            print("frame", f, round(time.time() - t0, 2), flush=True)
