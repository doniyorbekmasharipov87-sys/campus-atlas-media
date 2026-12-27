"""Timeline of IG-002 'Fold a sheet 20 times: 10 cm or 100 m?' (Instagram Reel): 41.0 s, native 60 fps, 2460 frames.
Desk set (S0, S1): a real sheet mesh folded recursively (fold k halves the stack; layers wrap round the crease).
Model set (S2..S4): ideal model, the stack drawn as 2^n A4 sheets (0.1 mm each) beside scale references."""
import math
FPS, DUR = 60, 41.0
NF = int(round(DUR * FPS))
T_SHEET = 0.1e-3
VOICE = [0.15, 6.55, 12.15, 17.95, 24.95, 31.0, 35.75]
shot_bounds = [0.0, 9.3, 16.0, 31.0, 35.6, DUR]
CUTS = shot_bounds[1:-1]
SHOTS = [(0.0, 9.3, "REAL SPEED · ONE SHEET, 0.1 mm"), (9.3, 16.0, "MACRO · SIDE VIEW"), (16.0, 31.0, "IDEAL MODEL · DRAWN AS 2ⁿ SHEETS"),
         (31.0, 35.6, "ORBIT · IDEAL MODEL, TRUE SCALE"), (35.6, DUR, "")]
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0.0, min(1.0, u)))
seg = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, k: a + (b - a) * k
# fold j (1..7): theta 0 -> pi over (start, end); fold 1 is already moving at frame 0
FOLDS = [(-0.6, 1.0), (1.3, 2.7), (3.0, 4.4), (4.7, 6.1), (7.3, 8.7), (9.6, 11.3), (11.6, 13.3)]
JAM = (13.6, 15.7)                      # fold 8 attempt: lifts ~20 degrees, springs back (stack too thick and small)
def shot(t):
    for k in range(len(shot_bounds) - 1):
        if t < shot_bounds[k + 1]: return k
    return len(shot_bounds) - 2
def fold_state(t):
    """(completed folds k, angle of fold k+1 in rad)"""
    k = 0
    for j, (a, b) in enumerate(FOLDS):
        if t >= b: k = j + 1
        elif t > a: return j, math.pi * seg(t, a, b)
        else: return j, 0.0
    a, b = JAM
    if a < t < b:
        u = (t - a) / (b - a)
        if u < 0.4: return 7, 0.36 * smooth(u / 0.4)
        if u < 0.6: return 7, 0.36 * (1 - smooth((u - 0.4) / 0.2))
        return 7, 0.05 * abs(math.sin((u - 0.6) / 0.4 * 2 * math.pi)) * (1 - (u - 0.6) / 0.4)
    return 7, 0.0
# ideal model: n(t) holds on integers, ramps (exponential height) when the voice names the next count
RAMPS = [(17.95, 18.45, 7, 10), (20.15, 20.65, 10, 14), (22.10, 22.60, 14, 17), (24.75, 25.35, 17, 20)]
def nfold(t):
    n = 7.0
    for a, b, n0, n1 in RAMPS:
        if t >= a: n = n0 + (n1 - n0) * seg(t, a, b)
    return n
def ncam(t):
    """camera framing count: lags the stack a little (stack grows out of frame, camera catches up)"""
    n = 7.0
    for a, b, n0, n1 in RAMPS:
        if t >= a: n = n0 + (n1 - n0) * seg(t, a + 0.05, b + 0.35)
    return n
def height(n): return T_SHEET * 2 ** n
if __name__ == "__main__":
    for t in (0, 0.5, 5, 9, 12, 13.5, 14.5, 15, 16):
        print(t, fold_state(t))
    for t in (17, 18.2, 19, 20.4, 21, 22.4, 23, 25, 26, 30):
        print(t, round(nfold(t), 2), round(height(nfold(t)), 4))
