"""geometry check over the whole loop: deepest penetration between neighbouring step side outlines (mm) + floor poke"""
from motion import *
from matplotlib.path import Path as MP
pr = profile(); worst = (0.0, None)
def segd(p, a, b):
    ab = b - a; u = max(0, min(1, (p - a) @ ab / (ab @ ab))); return np.linalg.norm(p - (a + u * ab))
for t in np.linspace(0, LOOP / SPEED, 600, endpoint=False):
    for k in range(NSTEP):
        for a, b in ((k, (k + 1) % NSTEP), ((k + 1) % NSTEP, k)):
            A1, p1 = step_pts(a, t); A2, p2 = step_pts(b, t)
            W2 = np.array([to_world(A2, p2, q) for q in pr]); W1 = np.array([to_world(A1, p1, q) for q in pr])
            for i in np.where(MP(W2).contains_points(W1))[0]:
                d = min(segd(W1[i], W2[j], W2[(j + 1) % len(W2)]) for j in range(len(W2)))
                if d > worst[0]: worst = (d, (round(float(t), 2), a, b, int(i)))
print(f"deepest neighbour overlap {worst[0]*1000:.1f} mm at {worst[1]} (600 times x 55 steps x 2 directions)")
print(f"highest step point under the landing floor plates: {check_floor()*1000:.1f} mm above tread level (<= 0 = clear)")
