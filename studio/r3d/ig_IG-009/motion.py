"""Timeline + geometry + kinematics of IG-009 'What really holds a suction cup on glass?' (Instagram Reel), native 60 fps.
Units: millimetres (scene.py scales by MM = 0.1 -> 1 Blender unit = 1 cm). World: glass pane = slab y in [0, 6] spanning x, z;
the cup sits on the y < 0 face, its axis along -y. d = distance from the glass face = -y. Cutaway shots remove the x < 0 half.
Cup = 6 cm rubber suction cup (sealed circle radius RS = 30 mm). Cavity = paraboloid of depth h: V = pi RS^2 h / 2 (V ~ h),
so pressing to h = 2 mm and springing back to h = 4 mm with the rim sealed halves the inside pressure (Boyle): 50.7 kPa (model)."""
import math
import numpy as np

FPS = 60
VOICE = [0.15, 6.55, 9.45, 14.95, 21.00, 29.85, 34.55]
DUR = 42.75
NF = int(round(DUR * FPS))
P0 = 101.325                     # kPa

# ---------------- cup geometry (mm) ----------------
RS = 30.0                        # sealed circle radius (inner edge of the contact lip)
RO = 33.0                        # outer edge of the lip
H_FREE, H_PRESS, H_STUCK = 9.0, 2.0, 4.0
DOT = 0.62                       # air-molecule dot radius (not to scale)
STEM_R, NECK_R, HEAD_R = 6.0, 4.5, 8.0


def thick(r):
    return 1.25 + 2.3 * max(0.0, 1 - r / RS) ** 2


def d_in(r, h, g=0.0, off=0.0):
    """cavity roof height above the glass at radius r (r <= RS)"""
    r = min(abs(r), RS)
    return off + g + h * (1 - (r / RS) ** 2)


def d_out(r, h, g=0.0, off=0.0):
    """outer surface of the rubber (incl. lip taper); stem not included"""
    r = abs(r)
    if r <= RS: return d_in(r, h, g, off) + thick(r)
    if r <= RO: return off + g + 1.25 - 0.55 * (r - RS) / (RO - RS)
    return -1e9


def stem_base(h, g=0.0, off=0.0): return d_out(STEM_R, h, g, off)
def neck_d(h, g=0.0, off=0.0): return stem_base(h, g, off) + 5.75   # hook ring centre


def profile(h, g=0.0, off=0.0, n=40):
    """closed (r, d) outline of the rubber + stem, counter-clockwise, starting at the axis on the cavity roof"""
    off = off + 0.03                                                         # lip sits 0.03 mm off the glass face (no coplanar faces)
    P = [(0.0, d_in(0, h, g, off))]
    for r in np.linspace(0, RS, n)[1:]: P.append((r, d_in(r, h, g, off)))
    P += [(RO - 0.4, off + g), (RO, off + g + 0.35), (RO, off + g + 0.70)]
    for r in [RO - 1.0, RS + 1.5, RS] + list(np.linspace(RS, STEM_R, n)[1:]): P.append((r, d_out(r, h, g, off)))
    s = stem_base(h, g, off)
    P += [(STEM_R, s + 4.0), (NECK_R, s + 4.0), (NECK_R, s + 7.5), (HEAD_R - 0.8, s + 7.5), (HEAD_R, s + 8.3), (HEAD_R, s + 9.7),
          (HEAD_R - 1.0, s + 10.5), (0.0, s + 10.8)]
    return P


def outer_bound(z, h, g=0.0, off=0.0):
    """lowest d a dot of radius DOT may take outside the cup at section coordinate z (x ~ 0 plane), with margin"""
    r = abs(z); m = DOT + 0.35
    if r <= HEAD_R + m: return stem_base(h, g, off) + 10.8 + m
    if r <= STEM_R + m: return stem_base(h, g, off) + 4.0 + m
    if r <= RO + m: return max(d_out(min(r, RO), h, g, off), off + g + 0.7) + m
    return m


# ---------------- timeline ----------------
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
SB = [0.0, 6.35, 14.80, 20.85, 29.70, 33.70, DUR]
T_END = 34.40                    # end-shot camera/swing reference (the shot itself starts at SB[5] = 33.70, 0.3 s after the weight lands)
CUTS = SB[1:-1]
SHOTS = [(SB[0], SB[1], "3D MODEL · 6 cm CUP"), (SB[1], SB[2], "CUTAWAY · TURNED: GLASS BELOW"), (SB[2], SB[3], "CUTAWAY · AIR MOLECULES (DOTS)"),
         (SB[3], SB[4], "FRONT VIEW"), (SB[4], SB[5], "VACUUM JAR · MODEL"), (SB[5], DUR, "")]


def shot(t):
    for k in range(len(SB) - 1):
        if t < SB[k + 1]: return k
    return len(SB) - 2


# section-rig cup (S1-S3): approach, squeeze (air escapes under the lifted lip), reseal, release
T_APP0, T_APP1 = 6.35, 6.80
T_SQ0, T_SQ1 = 6.80, 8.40
T_LIFT0, T_LIFT1, T_SEAL = 7.00, 7.40, 8.45
T_REL0, T_REL1 = 10.45, 11.30
G_LIFT = 1.85


def sec_state(t):
    """(h, g, off) of the cutaway cup"""
    if t < T_APP1:
        return H_FREE, 0.0, lerp(14.0, 0.0, seg(t, T_APP0 - 0.4, T_APP1))
    if t < T_REL0:
        h = lerp(H_FREE, H_PRESS, seg(t, T_SQ0, T_SQ1))
        g = G_LIFT * seg(t, T_LIFT0, T_LIFT1) * (1 - seg(t, T_SQ1 - 0.15, T_SEAL))
        return h, g, 0.0
    return lerp(H_PRESS, H_STUCK, seg(t, T_REL0, T_REL1)), 0.0, 0.0


# ---------------- air molecules (section rig) ----------------
RNG = np.random.default_rng(9)
N_IN = 16                        # inside the free cup (same density as outside)
N_KEEP = 4                       # left after the squeeze: V_press / V_free = 2/9 of 16 ~ 3.6
OUT_BOX = (-62.0, 62.0, 105.0)    # z range and max d of the outside region in the section
AREA_IN_FREE = 2 / 3 * H_FREE * 2 * RS
DENS = N_IN / AREA_IN_FREE
N_OUT = int(DENS * (OUT_BOX[1] - OUT_BOX[0]) * OUT_BOX[2] * 0.93)
inside_par = RNG.random((N_IN, 2)); inside_ph = RNG.random((N_IN, 4)) * 6.28
inside_par[:N_KEEP, 0] = 0.14 + 0.22 * inside_par[:N_KEEP, 0]       # the molecules that stay sit on the camera side of the section
out_par = RNG.random((N_OUT, 2)); out_ph = RNG.random((N_OUT, 4)) * 6.28
ESC = list(range(N_KEEP, N_IN))  # these escape during the squeeze
esc_t0 = {i: lerp(T_LIFT1 - 0.05, T_SQ1 - 0.75, k / (len(ESC) - 1)) for k, i in enumerate(ESC)}
ESC_DUR = 0.55
esc_side = {i: (1 if inside_par[i, 0] > 0.5 else -1) for i in ESC}
esc_target = {i: (esc_side[i] * RNG.uniform(RO + 5, 58), RNG.uniform(4, 40)) for i in ESC}
X_DOT = -0.95                    # dots sit just in front of the cut face (x = 0)


def wander(par, ph, t, amp=0.10, speed=1.0):
    u = par[0] + amp * (0.6 * math.sin(speed * 1.3 * t + ph[0]) + 0.4 * math.sin(speed * 2.9 * t + ph[1]))
    v = par[1] + amp * (0.6 * math.sin(speed * 1.7 * t + ph[2]) + 0.4 * math.sin(speed * 3.7 * t + ph[3]))
    tri = lambda w: abs(((w % 2.0) + 2.0) % 2.0 - 1.0)                        # reflect into [0, 1]
    return 1 - tri(u), 1 - tri(v)


def inside_pos(i, t, h, g, off, nkeep_zone=False):
    u, v = wander(inside_par[i], inside_ph[i], t, 0.12, 1.4)
    m = DOT + 0.25
    # usable |z|: cavity height above the dot clearance
    need = 2 * m
    zmax = RS * math.sqrt(max(0.0, 1 - max(0.0, need - g) / h)) * 0.95 if h > need - g else 0.0
    if nkeep_zone: zmax = min(zmax, RS * 0.62)
    z = (2 * u - 1) * zmax
    lo = off + m; hi = d_in(z, h, g, off) - m
    return z, lo + v * max(0.0, hi - lo)


def outside_pos(j, t, h, g, off, speed=1.0, target=None):
    u, v = target if target is not None else wander(out_par[j], out_ph[j], t, 0.07, speed)
    z = OUT_BOX[0] + u * (OUT_BOX[1] - OUT_BOX[0])
    lo = outer_bound(z, h, g, off); hi = OUT_BOX[2]
    return z, lo + v * max(0.0, hi - lo)


def dots(t, speed_out=1.0):
    """list of (z, d) of every molecule in the section rig at time t"""
    h, g, off = sec_state(t); P = []
    for i in range(N_IN):
        if i in esc_t0 and t >= esc_t0[i]:
            s = (t - esc_t0[i]) / ESC_DUR
            if s < 1.0:                                                      # escape: down to mid-gap, out under the lip
                z0, d0 = inside_pos(i, esc_t0[i], *sec_state(esc_t0[i]))
                zs = esc_side[i]; gm = max(g, G_LIFT * 0.999) / 2
                a = smooth(min(1, s / 0.25)); zz = z0; dd = lerp(d0, gm, a)
                if s > 0.25: zz = lerp(z0, zs * (RO + 3.5), smooth((s - 0.25) / 0.75)); dd = gm
                P.append((zz, dd)); continue
            s2 = smooth(min(1.0, (t - esc_t0[i] - ESC_DUR) / 0.7))           # then drift into the open air
            zt, dt_ = esc_target[i]; zz = lerp(zs_ := esc_side[i] * (RO + 3.5), zt, s2); dd = lerp(G_LIFT / 2, dt_, s2)
            zz += s2 * 2.0 * math.sin(1.7 * t + i)
            P.append((zz, dd)); continue
        P.append(inside_pos(i, t, h, g, off))
    for j in range(N_OUT):
        P.append(outside_pos(j, t, h, g, off, speed_out))
    return P


# ---------------- hook + weight (window & jar) ----------------
WIRE = 1.2
RING_R, RING_T = 4.0, 1.0
J_DROP, J_RAD = 30.0, 7.0
W_R, W_H = 14.0, 38.0            # 200 g brass weight: 28 mm x 38 mm (8.5 g/cm3 -> 199.7 g incl. neck)


def hook_path(h=H_STUCK):
    """centre line of the stainless wire hook (x, d, z), in the cup frame (axis at x = z = 0)"""
    dn = neck_d(h); P = []
    for a in np.linspace(-math.pi / 2, -math.pi / 2 - 2 * math.pi * 0.0, 1): pass
    P.append((0.0, dn, -(NECK_R + WIRE + 0.1 + 0.0)))
    for z in np.linspace(-(NECK_R + WIRE + 0.1), -J_DROP, 10)[1:]: P.append((0.0, dn, z))
    for a in np.linspace(math.pi, 2 * math.pi, 22)[1:]: P.append((0.0, dn + J_RAD + J_RAD * math.cos(a), -J_DROP + J_RAD * math.sin(a)))
    for z in np.linspace(-J_DROP, -J_DROP + 7.0, 4)[1:]: P.append((0.0, dn + 2 * J_RAD, z))
    return P


def pivot(h=H_STUCK):
    """lowest point of the J (wire centre) where the weight's ring hangs"""
    return (0.0, neck_d(h) + J_RAD, -J_DROP - J_RAD)


def swing(t):
    """pendulum angle (deg) of the weight about the pivot, in the plane of the glass; L ~ 30 mm -> T ~ 0.35 s, light damping"""
    if t < SB[1]: return 2.6 * math.exp(-t / 5.0) * math.sin(2 * math.pi * t / 0.36 + 0.9)
    if t >= SB[5]: return 1.2 * math.exp(-(t - T_END) / 6.0) * math.sin(2 * math.pi * (t - T_END) / 0.36 + 0.4)
    return 0.0


# ---------------- vacuum jar (S5) ----------------
T_PUMP = 30.30
TAU = 4.35
P_IN = P0 * H_PRESS / H_STUCK    # 50.66 kPa
W_N = 0.200 * 9.80665
A_M2 = math.pi * (RS / 1000) ** 2
P_REL = P_IN + W_N / A_M2 / 1000  # 51.36 kPa
T_DROP = T_PUMP + TAU * math.log(P0 / P_REL)
FALL_H = 70.0                     # weight bottom above the foam pad (mm)
T_LAND = T_DROP + 0.02 + math.sqrt(2 * FALL_H / 9810.0)


def p_out(t):
    if t < T_PUMP: return P0
    return P0 * math.exp(-(t - T_PUMP) / TAU)


def jar_fall(t):
    """(drop mm, tilt deg about the top of the lip, extra d, cup h) of the jar assembly"""
    if t < T_DROP: return 0.0, 0.0, 0.0, H_STUCK
    s = t - T_DROP
    tilt = 9.0 * smooth(s / 0.09)
    hh = lerp(H_STUCK, H_FREE, smooth(s / 0.06))
    tf = max(0.0, s - 0.02)
    tl = T_LAND - T_DROP - 0.02
    if tf < tl: drop = 0.5 * 9810.0 * tf * tf
    else:
        drop = FALL_H; b = tf - tl                                         # soft foam: 1.2 mm sink + tiny rebound
        drop += 1.2 * math.exp(-b * 18) * math.sin(min(b, 0.2) / 0.2 * math.pi) if b < 0.2 else 0.0
    return drop, tilt, 2.0 * smooth(s / 0.12), hh


# ---------------- cameras (mm, world) ----------------
def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return (tgt[0] + dist * math.cos(el) * math.sin(az), tgt[1] - dist * math.cos(el) * math.cos(az), tgt[2] + dist * math.sin(el)), tgt


JX = 900.0                        # the jar set sits at world x = JX (far from the window set)
JZ = -10.0                        # cup centre height in the jar set (z of the cup axis)


def cam(t):
    """((loc, target), lens mm, f-stop)"""
    k = shot(t)
    if k == 0:                                                     # hook: 3/4 front, slow push-in
        u = t / SB[1]
        return orbit(lerp(-30, -22, smooth(u)), lerp(10, 7, u), lerp(640, 600, smooth(u)), (-4.0, -14.0, -9.0)), 50, 14.0
    if k == 1:                                                     # cutaway side view of the section
        u = seg(t, SB[1], SB[2])
        return orbit(-90.0, 0.0, lerp(160, 146, u), (0.0, -15.5, lerp(-15.0, -18.0, u))), 50, 16.0
    if k == 2:                                                     # wider: outside air hammering the cup
        u = seg(t, SB[2], SB[3])
        return orbit(lerp(-90, -86, u), 0.0, lerp(250, 228, u), (0.0, -21.5, lerp(-4.0, 0.0, u))), 50, 16.0
    if k == 3:                                                     # front view: the sealed circle, then 3/4
        u = seg(t, SB[3], SB[3] + 4.0); v = seg(t, 26.6, SB[4])
        bw = seg(t, SB[3] + 4.0, 26.6); bump = 4.0 * bw * (1 - bw)               # gentle push-in and back while the numbers land (no static camera)
        return orbit(lerp(lerp(-6, 2, u), -34, v) + 4.0 * bump, lerp(lerp(6, 3, u), 12, v) + 1.5 * bump, lerp(lerp(450, 420, u), 560, v) - 16.0 * bump, (0.0, -10.0, lerp(-5.0, -10.0, v))), 50, 14.0
    if k == 4:                                                     # vacuum jar
        u = seg(t, SB[4], SB[5])
        return orbit(lerp(-16, -9, u), lerp(9, 6, u), lerp(900, 850, u), (JX + 20.0, -20.0, lerp(-50.0, -58.0, u))), 50, 16.0
    if t < T_END:                                                  # short lead-in push (ends with zero speed where the loop move starts)
        u0 = seg(t, SB[5], T_END)
        return orbit(lerp(-14, -20, u0), lerp(5, 6, u0), lerp(575, 600, u0), (-4.0, -14.0, -9.0)), 50, 14.0
    u = seg(t, T_END, DUR)                                         # loop back toward the opening angle
    return orbit(lerp(-20, -30, u), lerp(6, 10, u), lerp(600, 640, u), (-4.0, -14.0, -9.0)), 50, 14.0


def cam_up(t):
    """camera up vector: the cutaway shots are turned 90 deg (glass at the bottom of the frame, cup dome rising up)"""
    return (0.0, -1.0, 0.0) if shot(t) in (1, 2) else (0.0, 0.0, 1.0)


if __name__ == "__main__":
    print("NF", NF, "N_OUT", N_OUT, "P_IN", round(P_IN, 2), "P_REL", round(P_REL, 2), "T_DROP", round(T_DROP, 3), "T_LAND", round(T_LAND, 3))
    for t in (0, 6.4, 6.9, 7.5, 8.0, 8.5, 9.5, 10.8, 12, 15):
        print(t, [round(x, 2) for x in sec_state(t)])
