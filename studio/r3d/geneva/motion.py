"""Timeline of the Geneva-drive Short: 21.9 s, 60 fps. All angles (deg) and film positions come from here; frame NF = frame 0 (loop)."""
import math
from geom import wheel_angle, RS, FRAME
FPS, DUR, NF = 60, 21.9, 1314
A_, B_, C_, D_, E_, F_ = CUTS = [4.20, 7.25, 11.05, 12.60, 16.05, 18.40]
# 0-A_ projector running | A_-B_ exploded | B_-C_ pin in slot, macro | C_-D_ lock (same shot, faster) | D_-E_ film gate | E_-F_ two screens | F_- projector, loop
VOICE = [0.05, 4.25, 7.30, 11.10, 12.65, 16.10, 18.50]
W30, W60, W240 = 288.0, 144.0, 36.0                       # deg/s on screen; real drive 24 rev/s = 8640 deg/s -> 1/30, 1/60, 1/240 speed
TH0 = -70.0
def theta(t):                                             # drive angle, 0 = pin on the line of centres
    if t < A_: return TH0 + W30 * t
    if t < B_: return 100 + W60 * (t - A_)
    if t < C_: return -72 + W240 * (t - B_)
    if t < D_:                                            # speeds up smoothly (0.3 s) from 1/240 to 1/60
        u = t - C_; r = 0.3; th = -72 + W240 * (C_ - B_)
        return th + (W240 * u + (W60 - W240) * u * u / (2 * r) if u < r else W240 * r + (W60 - W240) * r / 2 + W60 * (u - r))
    if t < E_: return -60 + W30 * (t - D_)
    return TH0 + W30 * (t - DUR)
def film(t):                                              # (intermittent film travel, continuous film travel), units
    th = theta(t); return FRAME * wheel_angle(th) / 90, FRAME * (th / 360 + 0.5)
if __name__ == "__main__":
    for c in CUTS: print(c, theta(c - 1e-6), wheel_angle(theta(c - 1e-6)))
    print("loop", theta(0), theta(DUR), "C engaged from", B_ + 27 / W240, "to", B_ + 117 / W240)
    m = [film(i / 1200) for i in range(int(DUR * 1200))]; print("loop slack", min(b - a for a, b in m), max(b - a for a, b in m))
