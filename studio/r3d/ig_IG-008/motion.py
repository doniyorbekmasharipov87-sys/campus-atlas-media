"""Timeline + kinematics of IG-008 'Right key, wrong key: what's different inside the lock?' (Instagram Reel), native 60 fps.
Geometry in millimetres (scene.py scales by MM = 0.1 -> 1 Blender unit = 1 cm). Plug axis = +x (key enters along +x), z up,
camera on the -y side; the front half (y < 0) of housing and plug is cut away like a locksmith's training cutaway.
Bitting per Allegion/Schlage service manual 108230: 10 depths (0-9), step .0125 in = 0.3175 mm, cuts .150 in = 3.81 mm apart,
depth 0 = .3187 in = 8.095 mm above the blade bottom. 5 pin stacks (Wikipedia: 'typically five or six').
Right key 3-6-2-7-4, wrong key 3-6-1-7-4 (cut 3 one step shallower -> key pin 3 sits 0.3175 mm above the shear line)."""
import math
import numpy as np

FPS = 60
VOICE = [0.15, 5.00, 10.30, 18.20, 27.30, 32.30, 36.45]
VLEN = [4.11, 3.99, 7.43, 7.17, 4.50, 3.65, 6.34]
DUR = 43.30
NF = int(round(DUR * FPS))

# ---------------- lock geometry (mm) ----------------
RP = 6.35                     # plug radius (0.500 in plug): shear line at z = RP on top
PIN_R = 1.46                  # pin radius (0.115 in pins)
SPACE = 3.81                  # cut spacing
X1 = 5.50                     # first cut from the key shoulder / plug face
XP = [X1 + i * SPACE for i in range(5)]
STEP = 0.3175
ZB = -4.90                    # blade bottom
D0 = 8.095                    # depth 0 height above the blade bottom
ZTOP = ZB + 8.70              # uncut blade top
PLUG_L = 26.0
TOWER_TOP = 21.0
CH_TOP = 19.6                 # top of the pin chambers (spring seat)
DRV_L = 5.20                  # driver (top) pin length
RIGHT = [3, 6, 2, 7, 4]
WRONG = [3, 6, 1, 7, 4]
zcut = lambda d: ZB + D0 - d * STEP
FLAT = 0.40                   # half width of the cut's flat bottom
SLOPE = math.tan(math.radians(50))                 # 100 deg included cut angle
TIP_X = XP[-1] + 3.6          # key tip (fully inserted coords)
PIN_FLOOR = -1.2              # lowest a key pin can drop (no key under it)


def key_profile(x, bit):
    """top edge height of the key blade at key coordinate x (x = 0 at the shoulder, fully-inserted frame)"""
    x = np.asarray(x, float); z = np.full_like(x, ZTOP)
    for xi, d in zip(XP, bit):
        z = np.minimum(z, zcut(d) + np.maximum(0, np.abs(x - xi) - FLAT) * SLOPE)
    z = np.minimum(z, ZTOP - np.maximum(0, x - (XP[-1] + 1.6)) * 1.6)     # tip ramp
    z = np.where((x < 0) | (x > TIP_X), -99, z)
    return z


_U = np.linspace(-PIN_R * 0.97, PIN_R * 0.97, 801)
_TIP = 1.6 - np.sqrt(1.6 ** 2 - _U ** 2)            # rounded key-pin tip (radius 1.6 mm)


def pin_heights(ins, bit):
    """bottom (tip) height of each key pin for a key inserted to depth ins (mm past the plug face; full = 0 offset)"""
    out = []
    for xi in XP:
        zk = key_profile(xi + _U + ins, bit)       # key shoulder at world x = -ins -> key coordinate = world x + ins
        out.append(max(PIN_FLOOR, float(np.max(zk - _TIP))))
    return out


KEYPIN_L = [RP - h for h in pin_heights(0.0, RIGHT)]   # key pins are cut so the RIGHT key puts every gap exactly on the shear line

# ---------------- timeline ----------------
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
SB = [0.0, 4.40, 10.25, 18.05, 25.60, 32.10, 36.30, DUR]
CUTS = SB[1:-1]
SHOTS = [(SB[0], SB[1], "TWO KEYS · 3D MODEL"), (SB[1], SB[2], "CUTAWAY · 5 PIN STACKS"), (SB[2], SB[3], "SIDE VIEW"),
         (SB[3], SB[4], "MACRO · PIN 3"), (SB[4], SB[5], "THE RIGHT KEY"), (SB[5], SB[6], ""), (SB[6], DUR, "")]


def shot(t):
    for k in range(len(SB) - 1):
        if t < SB[k + 1]: return k
    return len(SB) - 2


KEY_OUT = 34.0                # shoulder this far in front of the plug = blade completely out


def ins_wrong(t):
    """how far the WRONG key is in: 0 = fully in (shoulder at the plug face); +KEY_OUT = out. Returns offset (mm, key shifted -x)"""
    if t < SB[1]: return None
    if t < 25.70:
        # slides in 4.50 -> 6.35 ("slides all the way in"), with a natural slow-down at the end
        u = (t - 4.50) / 1.85
        if u <= 0: return KEY_OUT
        return KEY_OUT * (1 - min(1.0, 1 - (1 - min(u, 1)) ** 2.2)) if u < 1 else 0.0
    u = (t - 25.70) / 0.80                          # pulled out
    return KEY_OUT * (min(1.0, u) ** 1.6) if u < 1 else None


def ins_right(t):
    if t < 26.45: return None
    u = (t - 26.45) / 1.20
    if u < 1: return KEY_OUT * (1 - (1 - (1 - u) ** 2.2))
    if t < 37.10: return 0.0
    u = (t - 37.10) / 5.0                            # slowly withdrawn during the closing question (pins dance again)
    return KEY_OUT * 0.55 * smooth(u)


T_CLICK = VOICE[4] + 2.91
def plug_angle(t):
    """rotation of the plug about +x (deg, + = top swings toward the camera)"""
    a = 0.0
    for t0 in (7.95, 8.55):                          # wrong key: tries to turn twice, stops after ~1.2 deg of play
        a += 1.2 * math.sin(math.pi * min(1, max(0, (t - t0) / 0.42))) if t0 <= t <= t0 + 0.42 else 0.0
    t0 = VOICE[3] + 6.35                             # "and jams the plug" (macro)
    if t0 <= t <= t0 + 0.5: a += 1.2 * math.sin(math.pi * (t - t0) / 0.5)
    a += 90.0 * seg(t, T_CLICK + 0.05, T_CLICK + 1.45)        # right key: turns 90 deg
    a -= 90.0 * seg(t, 35.4, 36.9)                             # turns back before the closing question
    return a


def keys_state(t):
    """[(which, ins)] of the keys inside the lock"""
    out = []
    w = ins_wrong(t)
    if w is not None and w < KEY_OUT + 1e-6 and t >= SB[1]: out.append(("wrong", w))
    r = ins_right(t)
    if r is not None: out.append(("right", r))
    return out


def stacks(t):
    """per pin: (key-pin bottom z, key-pin top z, driver bottom z, driver top z) in the PLUG frame for the key pin,
    housing frame for the driver; with the plug turned the drivers rest on the plug surface (z = RP)"""
    hs = [PIN_FLOOR] * 5
    for which, ins in keys_state(t):
        if ins >= KEY_OUT - 1e-6: continue
        h = pin_heights(ins, RIGHT if which == "right" else WRONG)
        hs = [max(a, b) for a, b in zip(hs, h)]
    out = []
    turned = abs(plug_angle(t)) > 3.0
    for i, h in enumerate(hs):
        kt = h + KEYPIN_L[i]
        db = RP if turned else kt
        out.append((h, kt, db, db + DRV_L))
    return out


# ---------------- cameras (mm, world) ----------------
def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return (tgt[0] + dist * math.cos(el) * math.sin(az), tgt[1] - dist * math.cos(el) * math.cos(az), tgt[2] + dist * math.sin(el)), tgt


KEYS_AT = (-150.0, 0.0, 12.0)  # where the two loose keys float for the hook (far from the lock)


def cam(t):
    """((loc, target), lens mm, f-stop)"""
    k = shot(t)
    if k == 0:                                         # hook: two keys, slow push-in + drift
        u = t / SB[1]; c = KEYS_AT
        return orbit(lerp(-14, -4, smooth(u)), lerp(10, 4, u), lerp(250, 222, smooth(u)), (c[0] + 0.5, c[1], c[2] - 2.0)), 50, 11.0
    if k == 1:                                         # cutaway, 3/4 front, follows the key in, settles
        u = seg(t, SB[1], SB[2])
        return orbit(lerp(-32, -20, u), lerp(16, 11, u), lerp(190, 165, u), (lerp(2.0, 9.0, u), 0.0, lerp(3.0, 4.5, u))), 50, 16.0
    if k == 2:                                         # straight side view of the 5 stacks, slow push-in
        u = seg(t, SB[2], SB[3])
        return orbit(lerp(-3, 2, u), lerp(4, 2, u), lerp(150, 120, u), (13.0, 0.0, lerp(7.5, 6.5, u))), 50, 16.0
    if k == 3:                                         # macro on pin 3 at the shear line
        u = seg(t, SB[3], SB[3] + 2.2); v = seg(t, 23.2, SB[4])
        tg = (XP[2], 0.0, lerp(7.0, RP, u)); d = lerp(lerp(70, 34, u), 44, v)
        return orbit(lerp(-6, -12, u), lerp(3, 6, u), d, tg), 50, lerp(16, 22, u)
    if k == 4:                                         # key swap + turn, 3/4 view from the front-low side
        u = seg(t, SB[4], SB[5])
        return orbit(lerp(-24, -36, u), lerp(12, 18, u), lerp(160, 150, u), (lerp(5.0, 11.0, u), 0.0, 4.0)), 50, 16.0
    if k == 5:                                         # orbit: whole cutaway with the plug turned
        u = seg(t, SB[5], SB[6])
        return orbit(lerp(-36, -52, u), lerp(18, 24, u), lerp(150, 158, u), (lerp(11.0, 12.0, u), 0.0, 4.0)), 50, 16.0
    u = seg(t, SB[6], DUR)                             # closing question: slow drift back toward the hook angle
    return orbit(lerp(-52, -30, u), lerp(24, 14, u), lerp(158, 165, u), (lerp(12.0, 6.0, u), 0.0, 4.0)), 50, 16.0


def float_keys(t):
    """hook: two loose keys side by side (wrong left, right right), gently turning; (loc, rot) in mm/rad for each"""
    a = 0.10 * math.sin(t * 1.1) + 0.04 * t
    c = KEYS_AT
    # keys hang blade-down (rotation about y by 90 deg: blade -> -z, cut edge -> +x), wrong key left, right key right
    return [((c[0] - 14.0, c[1], c[2] + 0.5 * math.sin(t * 1.7 + 1.3)), (0.0, math.pi / 2, a * 0.8 + 0.03)),
            ((c[0] + 14.0, c[1], c[2] + 0.5 * math.sin(t * 1.7)), (0.0, math.pi / 2, a))]


if __name__ == "__main__":
    print("NF", NF, "key pins", [round(x, 3) for x in KEYPIN_L])
    for t in (0, 4.5, 5.5, 6.4, 8.2, 12, 20, 25.9, 27.0, 28.0, 30.4, 31.0, 32, 36, 38, 42):
        st = stacks(t); print(t, shot(t), keys_state(t), round(plug_angle(t), 2), [(round(a, 2), round(b, 3), round(c, 3)) for a, b, c, _ in st])
