"""Falling slinky — real simulation (no faked outcome) for the realistic-3D short of 20 Dec 2026.
Model: N point masses (one per coil), neighbour springs that only pull when the gap exceeds the closed pitch d0
(T = k_seg * (gap - d0)), stiff inelastic contact when coils close, gravity g = 9.81. Starts in exact static equilibrium
hanging from the top coil; at t = 0 the top is released. Writes z[t, coil] at 240 Hz to slinky_sim.npz.
Known result reproduced: the bottom coil does not move until the collapse front reaches it (t_c = sqrt(M/k) * ... ~ 0.3-0.5 s)."""
import numpy as np, sys

N, M, K_TOTAL, D0, G = 50, 0.25, 1.2, 0.0018, 9.81       # coils, kg, N/m (whole spring), m closed pitch, m/s^2
m = M / N; ks = K_TOTAL * (N - 1)
# static equilibrium: gap i (between coil i and i+1, i=0 top) carries the weight of coils i+1..N-1
w_below = m * G * (N - 1 - np.arange(N - 1))
gaps = D0 + w_below / ks
z0 = 1.80                                                 # top coil height (m)
z = z0 - np.concatenate([[0], np.cumsum(gaps)])
v = np.zeros(N)
FLOOR = z[-1] - 0.55                                      # floor 55 cm below the bottom coil
KC, CC = 2e6, 300.0                                        # contact stiffness / damping (inelastic clack)
dt, T_END, OUT_HZ = 1e-6, 0.95, 240
steps_per_out = int(round(1 / (OUT_HZ * dt)))
rec, clacks, t, floor_t = [z.copy()], [], 0.0, None
closed = np.zeros(N - 1, bool)
nsteps = int(T_END / dt)
for s in range(1, nsteps + 1):
    gap = z[:-1] - z[1:]                                  # positive, top coil first
    T = np.where(gap > D0, ks * (gap - D0), 0.0)
    pen = np.minimum(gap - D0 * 0.98, 0.0)
    C = -KC * pen - CC * np.where(pen < 0, (v[:-1] - v[1:]), 0.0) * (pen < 0)
    F = -m * G * np.ones(N)
    F[:-1] += -T + C                                      # upper coil pulled down by tension, pushed up by contact
    F[1:] += T - C
    # floor
    v += F / m * dt; z += v * dt; t = s * dt
    below = z < FLOOR + 0.0009 * np.arange(N)[::-1] * 0   # perfectly inelastic floor
    below = z < FLOOR
    z[below] = FLOOR; v[below] = np.maximum(v[below], 0.0)
    nowc = gap < D0 * 1.02
    for i in np.where(nowc & ~closed)[0]: clacks.append((t, int(i)))
    closed = nowc
    if floor_t is None and below.any(): floor_t = t
    if s % steps_per_out == 0: rec.append(z.copy())
rec = np.array(rec)
bot = rec[:, -1] - rec[0, -1]
moved = np.argmax(np.abs(bot) > 1e-4)                     # first sample where bottom moved > 0.1 mm
print("hanging length %.3f m, closed stack %.3f m" % (rec[0, 0] - rec[0, -1], D0 * (N - 1)))
print("bottom starts moving at t = %.3f s; floor hit %.3f s" % (moved / OUT_HZ, floor_t or -1))
print("top falls %.3f m by then" % (rec[0, 0] - rec[moved, 0]))
np.savez(sys.argv[1] if len(sys.argv) > 1 else "slinky_sim.npz", z=rec, hz=OUT_HZ, clacks=np.array(clacks), floor=FLOOR,
         t_bottom=moved / OUT_HZ, floor_t=floor_t or -1, N=N, D0=D0)
