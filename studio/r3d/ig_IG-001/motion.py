"""Timeline of IG-001 'Cold plate, fast melt?' (Instagram Reel): 44.4 s, native 60 fps, 2664 frames.
Model time tm (s since the ice touched the plates) per shot; S1 is a separate take (before the ice). Melt fractions and temperature
fields come from calc.py (melt.json)."""
import json, os, math, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, DUR = 60, 44.4
NF = int(round(DUR * FPS))
VOICE = [0.15, 4.45, 10.35, 17.85, 26.80, 29.90, 39.10]
shot_bounds = [0.0, 4.3, 10.2, 17.7, 29.75, 38.9, DUR]
CUTS = shot_bounds[1:-1]
SHOTS = [(0.0, 0.45, "SLOW MOTION ×4"), (0.45, 4.3, "REAL SPEED · BOTH PLATES AT 20 °C"), (4.3, 10.2, "BEFORE THE ICE · THERMOMETER"),
         (10.2, 17.7, "TIME-LAPSE ×30 · MODEL"), (17.7, 29.75, "CUTAWAY · MODEL REPLAY ×30"), (29.75, 38.9, "TIME-LAPSE ×30 · MODEL"), (38.9, DUR, "")]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
DROP_H, T_LAND = 0.050, 0.40                # cubes fall 50 mm; real fall 0.101 s shown slowed x4 -> land at 0.40 s
def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2
def tmodel(t):
    """model seconds since the ice landed (None = no ice in this take)"""
    k = shot(t)
    if k == 0: return max(0.0, t - T_LAND)
    if k == 1: return None
    if k == 2: return (shot_bounds[1] - T_LAND) + (t - shot_bounds[2]) * 30
    if k == 3: return (t - shot_bounds[3]) * 30
    return 361.5 + (t - shot_bounds[4]) * 30
def drop(t):
    """height of the cube bottom above the plate (m): free fall slowed x4 until T_LAND"""
    if t >= T_LAND: return 0.0
    tr = (t - T_LAND) / 4.0                                     # real seconds before contact (negative)
    v_land = math.sqrt(2 * 9.81 * DROP_H)
    return max(0.0, -v_land * tr - 0.5 * 9.81 * tr * tr)
_M = None
def model():
    global _M
    if _M is None:
        p = os.path.join(HERE, "melt.json")
        if not os.path.exists(p): subprocess.run([sys.executable, os.path.join(HERE, "calc.py")], check=True)
        d = json.load(open(p)); _M = {}
        for n, rec in d.items():
            ts = np.array([r[0] for r in rec]); f = np.array([r[1] for r in rec])
            fi = [(r[0], np.array(r[6])) for r in rec if r[6] is not None]
            _M[n] = (ts, f, [a for a, _ in fi], [b for _, b in fi])
    return _M
def frac(name, tm):
    ts, f, _, _ = model()[name]; return float(np.interp(tm, ts, f))
def field(name, tm):
    _, _, ft, fv = model()[name]; i = int(np.searchsorted(ft, tm))
    if i <= 0: return fv[0]
    if i >= len(ft): return fv[-1]
    u = (tm - ft[i - 1]) / max(1e-9, ft[i] - ft[i - 1]); return fv[i - 1] * (1 - u) + fv[i] * u
if __name__ == "__main__":
    print(NF, [(round(t, 1), tmodel(t)) for t in (0.2, 4.0, 10.5, 17.6, 17.8, 29.7, 29.8, 38.8, 44.3)])
    for t in (4.0, 17.6, 29.7, 38.8, 44.3): tm = tmodel(t); print(t, round(tm, 1), round(frac("aluminium", tm), 3), round(frac("acrylic", tm), 3))
