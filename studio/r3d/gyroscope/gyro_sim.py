"""Heavy symmetric top (gyroscope supported at one axle end) — exact Lagrange equations, RK4.
theta = axle angle from the upward vertical (90 deg = horizontal), phi = precession angle.
Spin angular momentum L = I3*omega is conserved (no spin friction over the 35 s shown); p_phi conserved (=0, released at rest).
Bearing/pivot friction on the nodding (nutation) is illustrative: theta-damping with time constant TD.
Wheel: solid steel disc R = 5 cm, h = 1 cm -> m = 7850*pi*R^2*h = 0.617 kg; pivot-to-centre r = 8 cm; 3000 rpm.
Axle mass neglected. Output: gyro_sim.npz with t, theta, phi at 1 kHz."""
import numpy as np, math, sys
g, R, h, rho, r = 9.81, 0.05, 0.01, 7850.0, 0.08
m = rho * math.pi * R**2 * h
I3 = 0.5 * m * R**2
I1 = m * r**2 + m * (R**2 / 4 + h**2 / 12)            # about the pivot, perpendicular to the axle
w = 3000 / 60 * 2 * math.pi
L = I3 * w; tau = m * g * r
OMEGA = tau / L
TD = 0.35
def deriv(s):
    th, thd, ph = s
    phd = (0.0 - L * math.cos(th)) / (I1 * math.sin(th) ** 2)            # p_phi = 0
    thdd = (I1 * phd**2 * math.sin(th) * math.cos(th) - L * phd * math.sin(th) + tau * math.sin(th)) / I1 - thd / TD
    return np.array([thd, thdd, phd])
if __name__ == "__main__":
    dt, T = 1e-4, 36.0
    s = np.array([math.pi / 2, 0.0, 0.0]); out = []
    for k in range(int(T / dt) + 1):
        if k % 10 == 0: out.append((k * dt, s[0], s[2]))
        k1 = deriv(s); k2 = deriv(s + dt / 2 * k1); k3 = deriv(s + dt / 2 * k2); k4 = deriv(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    a = np.array(out)
    np.savez(sys.argv[1] if len(sys.argv) > 1 else "gyro_sim.npz", t=a[:, 0], theta=a[:, 1], phi=a[:, 2])
    dip = np.degrees(a[:, 1] - math.pi / 2)
    print(f"m={m:.4f} kg I3={I3:.3e} I1={I1:.3e} L={L:.4f} tau={tau:.4f} Omega={OMEGA:.4f} rad/s T={2*math.pi/OMEGA:.4f} s")
    print(f"max dip {dip.max():.2f} deg, final dip {dip[-1]:.3f} deg (theory I1*tau/L^2 = {math.degrees(I1*tau/L**2):.3f}), nutation f = {L/I1/2/math.pi:.2f} Hz")
    i = np.searchsorted(a[:, 0], 30.0); print(f"mean precession rate 10-30 s: {(a[i,2]-a[np.searchsorted(a[:,0],10.0),2])/20:.4f} rad/s")
