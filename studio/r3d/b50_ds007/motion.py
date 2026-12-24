"""Timeline of the interleaved-books Short (CAE-B50-DS007). 40.0 s, native 60 fps, 2400 frames. World unit = 1 mm."""
import math
FPS, DUR = 60, 40.0
NF = int(round(DUR * FPS))
VOICE = [0.15, 4.6, 8.0, 11.6, 17.0, 22.6, 28.2, 35.6]
shot_bounds = [0.0, 4.4, 8.0, 11.4, 16.8, 22.4, 28.0, 35.2]
CUTS = shot_bounds[1:]
SHOTS = [(0.0, 4.4, "3/4 VIEW · REAL TIME"), (4.4, 8.0, "ONE PAIR OF PAGES · REAL TIME"), (8.0, 11.4, "SIDE VIEW · FAN-OUT"),
         (11.4, 16.8, "SIDE MACRO · FORCES"), (16.8, 22.4, "CUTAWAY · TENSION MAP"), (22.4, 28.0, "3/4 VIEW · MODEL NUMBERS"),
         (28.0, 35.2, "EXPLODED VIEW"), (35.2, DUR, "3/4 VIEW")]
ALPHA = 4.2                      # 2 mu eps M^2 / d with mu 0.7, eps 0.1 mm, M 30, d 30 mm (see README ledger)
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
def pull_e(t):  return 18.0 * seg(t, 0.2, 2.6) + 8.0 * seg(t, 23.0, 26.0)      # spring extension of the books' gauges (mm)
def pair_u(t):  return 40.0 * seg(t, 4.9, 7.4)                                  # each single sheet moves 40 mm outwards
def pair_e(t):  return 1.2 * seg(t, 4.5, 4.9) * (1 - seg(t, 7.4, 7.8))           # tiny extension: only the friction of one sheet
def sep_x(t):   return 130.0 * seg(t, 28.8, 33.2)                               # exploded view: book B slides out (no pull model)
def tint(t):    return seg(t, 17.2, 21.0) * (1 - seg(t, 33.6, 35.0))
def arrows(t):  return seg(t, 12.2, 13.2) * (1 - seg(t, 16.4, 16.8))
def arrows2(t): return seg(t, 14.0, 14.9) * (1 - seg(t, 16.4, 16.8))
if __name__ == "__main__":
    for t in (0, 1, 2.6, 4.9, 7.4, 17.2, 21, 26, 33.2, DUR): print(t, round(pull_e(t), 2), round(pair_u(t), 2), round(sep_x(t), 1), round(tint(t), 2))
