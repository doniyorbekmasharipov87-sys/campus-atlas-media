"""Calculation ledger for CAE-B50-DS004 (noise-cancelling headphones). python3 calc.py > calc_out.txt"""
import math
c, rho, f, A = 343.0, 1.204, 200.0, 0.2          # speed of sound and air density at 20 degC, example hum 200 Hz, amplitude 0.2 Pa
lam = c / f; print(f"wavelength 200 Hz: lambda = c/f = {c}/{f} = {lam:.4f} m")
print(f"wavelength 2 kHz: {c/2000:.4f} m")
print(f"zone of quiet (>=10 dB) ~ lambda/10 (Elliott, Joseph & Nelson 1988): 200 Hz -> {lam/10*100:.1f} cm, 2 kHz -> {c/2000/10*100:.2f} cm")
w = 2 * math.pi * f; xi = A / (rho * c * w); print(f"air displacement amplitude for 0.2 Pa @200 Hz: xi = p/(rho c omega) = {xi*1e6:.3f} um")
vis_amp_mm, vis_f = 3.0, 0.5
print(f"drawn: bead amplitude {vis_amp_mm} mm -> exaggerated x{vis_amp_mm/1000/xi:,.0f}; drawn frequency {vis_f} Hz -> slowed x{f/vis_f:.0f}")
print(f"sound pressure level of 0.2 Pa amplitude: rms {A/math.sqrt(2):.4f} Pa -> {20*math.log10(A/math.sqrt(2)/20e-6):.1f} dB SPL")
tau = 50e-6
for ff in (200, 2000):
    ph = 2 * math.pi * ff * tau; r = 2 * math.sin(ph / 2)
    print(f"delay tau=50 us, f={ff} Hz: phase error 2*pi*f*tau = {math.degrees(ph):.2f} deg; residual |1-e^(-i phi)| = 2 sin(pi f tau) = {r:.4f} -> {20*math.log10(r):.1f} dB")
# where does the delay stop helping at all? residual = 1 when pi f tau = pi/6
print(f"no reduction at all (residual >= 1) above f = 1/(6 tau) = {1/(6*tau):.0f} Hz (this model)")
