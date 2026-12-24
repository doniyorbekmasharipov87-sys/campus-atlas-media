"""Timeline of the noise-cancelling headphones Short (CAE-B50-DS004). 42.4 s, native 60 fps, 2544 frames. World unit = 1 mm."""
import math
FPS, DUR = 60, 42.4
NF = int(round(DUR * FPS))
VOICE = [0.25, 3.6, 7.4, 11.5, 16.3, 22.8, 31.6, 36.8]
shot_bounds = [0.0, 3.4, 7.2, 11.2, 16.0, 22.4, 26.6, 31.4, 36.4]
CUTS = shot_bounds[1:]
SHOTS = [(0.0, 3.4, "3/4 VIEW · AIR MOTION SLOWED"), (3.4, 7.2, "CUTAWAY · EAR CUP"), (7.2, 11.2, "CUTAWAY · SPEAKER MACRO"),
         (11.2, 16.0, "MACRO · AIR AT THE EAR"), (16.0, 22.4, "SIDE VIEW · WAVELENGTH"), (22.4, 26.6, "CUTAWAY · ELECTRONICS"),
         (26.6, 31.4, "MACRO · DELAY MODEL"), (31.4, 36.4, "3/4 VIEW"), (36.4, DUR, "3/4 VIEW")]
CUTAWAY = (3.4, 31.4)                    # right cup shown cut open in this time range
F_REAL, SLOW = 200.0, 400.0              # 200 Hz hum, drawn slowed x400 -> 0.5 Hz on screen
F_VIS = F_REAL / SLOW
LAM = 343000.0 / F_REAL                  # real wavelength in mm (1715 mm); only time is slowed, space is true
AMP_OUT, AMP_IN = 3.0, 3.0               # drawn bead amplitude (mm); real 0.385 um for 0.2 Pa -> exaggerated x7784 (calc.py)
CONE_AMP = 1.4                           # drawn cone excursion (mm), exaggerated
RESID = 0.0628                           # 200 Hz residual with a 50 us delay (calc.py): drawn inner amplitude when ANC is on
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
def drop(t): return 40.0 * (1 - seg(t, 0.0, 1.5))                  # headphones slide down onto the test head (mm)
def anc(t):                                                          # 0 = off, 1 = on
    return seg(t, 9.4, 10.6) * (1 - seg(t, 11.3, 11.8)) + seg(t, 13.0, 14.4)
def phase(t, x): return 2 * math.pi * F_VIS * t + 2 * math.pi * x / LAM   # wave travelling toward -x (into the right ear)
def noise_disp(t, x): return AMP_OUT * math.sin(phase(t, x))        # displacement along -x is positive
X_EAR = 75.0
def inner_disp(t, x):
    """air inside the cushion: leaked noise + anti-noise. Anti-noise = -(1-RESID)*noise when ANC fully on (model)."""
    return AMP_IN * math.sin(phase(t, x)) * (1 - (1 - RESID) * anc(t))
def cone_x(t):                                                       # cone offset (+x = away from the ear); pushing toward the ear (-x) makes +pressure
    return CONE_AMP * math.sin(phase(t, X_EAR)) * anc(t)            # anti-noise: cone moves opposite to the incoming air motion
if __name__ == "__main__":
    print(NF, LAM)
    for t in (0, 1, 1.5, 9.4, 10.6, 11.5, 12, 14.4, 30): print(t, round(drop(t), 2), round(anc(t), 3), round(inner_disp(t, 85), 3), round(cone_x(t), 3))
