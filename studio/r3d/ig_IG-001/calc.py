"""IG-001 'Cold plate, fast melt?' — every number in the Reel, recomputed here. Writes calc_out.txt and melt.json (melt curves for the animation).
Model (stated on screen as MODEL): axisymmetric explicit finite-difference heat conduction in a disc (R = 50 mm, thickness 15 mm) at 20 °C,
an ice cube (25 mm, -0 °C, melting) on its centre; the contact patch under the ice is held at 0 °C (ideal contact, water film ignored);
exposed plate faces lose/gain heat to 20 °C air with h = 10 W/m²K; the bottom sits on a cork mat (insulated). The ice also takes heat
from the air through its own 5 open faces (same h for both plates). The cube shrinks uniformly (footprint = side²).
Material data: Al (pure) k 237, rho 2700, c 897; acrylic (PMMA) k 0.20, rho 1190, c 1470; ice rho 917, L 334 kJ/kg; skin effusivity 1000."""
import math, json, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
MAT = {"aluminium": (237.0, 2700.0, 897.0), "acrylic": (0.20, 1190.0, 1470.0)}
R, TH, DX = 0.050, 0.015, 0.001
HC = float(os.environ.get('HC', 6000))
T_AIR, H_AIR, SIDE0, RHO_I, LF = 20.0, 10.0, 0.025, 917.0, 334e3
out = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

# ---- 1. touch: contact temperature between skin (33 °C) and a semi-infinite block at 20 °C: Tc = (e1 T1 + e2 T2)/(e1 + e2)
E_SKIN, T_SKIN = 1000.0, 33.0
for n, (k, rho, c) in MAT.items():
    e = math.sqrt(k * rho * c); tc = (e * 20 + E_SKIN * T_SKIN) / (e + E_SKIN)
    P(f"touch {n}: effusivity e = sqrt(k rho c) = {e:.0f} W s^0.5/m²K -> finger surface {tc:.1f} °C")
P(f"conductivity ratio Al/acrylic = {237/0.20:.0f}")

# ---- 2. ice
m_ice = RHO_I * SIDE0 ** 3; Q_ice = m_ice * LF
P(f"ice cube 25 mm: m = {m_ice*1000:.1f} g, latent heat to melt = {Q_ice:.0f} J")
P(f"Al disc heat capacity: m = {2700*math.pi*R*R*TH*1000:.0f} g, C = {2700*math.pi*R*R*TH*897:.0f} J/K")

def sim(name, t_end):
    k, rho, c = MAT[name]; a = k / (rho * c)
    nr, nz = int(R / DX), int(TH / DX); r = (np.arange(nr) + 0.5) * DX
    T = np.full((nz, nr), 20.0)                      # z index 0 = bottom, nz-1 = top
    dt = min(0.2 * DX * DX / a, 0.5); t = 0.0; m = m_ice; rec = []; nxt = 0.0
    rf = np.arange(1, nr) * DX                         # radial faces between cells
    vol = 2 * math.pi * r * DX * DX                    # cell volume (ring)
    while t < t_end and m > 0:
        side = (m / RHO_I) ** (1 / 3); rc = side / math.sqrt(math.pi)      # footprint disc of equal area
        ice = r < rc
        # fluxes (W) into each cell
        q = np.zeros_like(T)
        fr = k * (T[:, 1:] - T[:, :-1]) / DX * 2 * math.pi * rf * DX       # r-faces
        q[:, :-1] += fr; q[:, 1:] -= fr
        fz = k * (T[1:, :] - T[:-1, :]) / DX * 2 * math.pi * r * DX        # z-faces
        q[:-1, :] += fz; q[1:, :] -= fz
        top_area = 2 * math.pi * r * DX
        # top: ice contact (cell centre half a cell below the 0 °C face) or air
        qc = (0.0 - T[-1, :]) / (DX / 2 / k + 1.0 / HC) * top_area      # half cell + contact (water film) resistance
        qa = H_AIR * (T_AIR - T[-1, :]) * top_area
        q[-1, :] += np.where(ice, qc, qa)
        q[:, -1] += H_AIR * (T_AIR - T[:, -1]) * 2 * math.pi * R * DX     # rim
        P_contact = -np.sum(np.where(ice, qc, 0.0))                       # W into the ice from the plate
        P_air = H_AIR * 5 * side * side * (T_AIR - 0.0)
        T += q * dt / (rho * c * vol[None, :])
        m -= (P_contact + P_air) * dt / LF; t += dt
        if t >= nxt:
            rec.append([round(t, 1), round(max(m, 0) / m_ice, 4), round(P_contact, 3), round(P_air, 3), round(float(T[-1, 0]), 2), round(float(T.mean()), 2),
                        T.round(2).tolist() if t <= 700 else None]); nxt += 1.0 if nxt < 700 else 10.0
    return t, m, rec
res = {}
for n in MAT:
    t, m, rec = sim(n, 3 * 3600)
    res[n] = rec
    melt = next((r[0] for r in rec if r[1] <= 0.0001), None)
    P(f"{n}: start power plate->ice {rec[1][2]:.2f} W (+ air {rec[1][3]:.2f} W); after 60 s {next(r[2] for r in rec if r[0] >= 60):.2f} W; "
      f"ice left after 5 min {next(r[1] for r in rec if r[0] >= 300)*100:.0f} %, after 10 min {next((r[1] for r in rec if r[0] >= 600), 0)*100:.0f} %; "
      f"melted at {t/60:.1f} min" + ("" if m <= 0 else " (not finished)"))
json.dump(res, open(os.path.join(HERE, "melt.json"), "w"))
open(os.path.join(HERE, "calc_out.txt"), "w").write("\n".join(out) + "\n")
