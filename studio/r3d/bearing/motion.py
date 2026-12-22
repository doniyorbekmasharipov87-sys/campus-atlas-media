"""Timeline + exact kinematics of the ball-bearing Short (YouTube 23 Dec 2026 09:00). 22.0 s, native 60 fps, 1320 frames.
Physics model (ledger in README.md): solid steel disc Ø240 mm x 20 mm (7.103 kg) on a Ø20 mm shaft, 180 rpm at t = 0,
constant friction moment M = mu*P*d/2 with P = disc weight. Wheel angle theta(t) = w0 t - a t^2/2 until it stops."""
import math
FPS, DUR, NF = 60, 22.0, 1320
A_, B_, C_, D_, E_ = CUTS = [3.85, 6.45, 10.55, 15.75, 19.10]
# 0-A_ race (real time) | A_-B_ exploded bearing (slow x1/10) | B_-C_ cutaway macro (slow x1/10) | C_-D_ the two contacts (real time) | D_-E_ race result | E_- CTA
VOICE = [0.05, 3.95, 6.50, 10.60, 15.85, 19.15]
G, RHO = 9.81, 7850.0
R_DISC, H_DISC, D_SHAFT = 0.12, 0.02, 0.02
MASS = RHO * math.pi * R_DISC ** 2 * H_DISC; I_DISC = 0.5 * MASS * R_DISC ** 2; P_LOAD = MASS * G
W0 = 180 * 2 * math.pi / 60                                   # rad/s
MU_SLIDE, MU_ROLL = 0.42, 0.0015                              # Engineering Toolbox (dry steel on steel, kinetic); NTN Table 11.1 (deep groove ball, upper value)
def alpha(mu): return mu * P_LOAD * D_SHAFT / 2 / I_DISC      # rad/s^2
T_STOP = {mu: W0 / alpha(mu) for mu in (MU_SLIDE, MU_ROLL)}
def wheel(mu, t):                                             # (angle rad, speed rad/s)
    a = alpha(mu); t = min(max(t, 0.0), T_STOP[mu]); return W0 * t - a * t * t / 2, W0 - a * t
def rpm(mu, t): return wheel(mu, t)[1] * 60 / (2 * math.pi)
# 6204 deep groove ball bearing (NSK): bore 20, OD 47, width 14 mm, 8 balls of 7.938 mm; pitch diameter taken as (20 + 47)/2 = 33.5 mm (approximation)
NB, DB, DM = 8, 7.938, 33.5
K_CAGE = 0.5 * (1 - DB / DM)                                  # cage / inner ring, outer ring fixed  = 0.3815
RI = (DM - DB) / 2                                            # inner raceway radius 12.781 mm
K_BALL = -(1 - K_CAGE) * RI / (DB / 2)                        # ball spin relative to the cage / inner ring = -1.9916
def parts(psi):                                               # inner ring angle (rad) -> (cage angle, ball own spin angle)
    c = K_CAGE * psi; return c, c + K_BALL * psi
SLOW = 0.1                                                    # hero bearing: 180 rpm x 1/10
def hero_psi(t): return W0 * SLOW * (t - A_)
if __name__ == "__main__":
    print(f"m={MASS:.3f} kg I={I_DISC:.5f} P={P_LOAD:.2f} N")
    for mu in (MU_SLIDE, MU_ROLL): print(mu, "M", round(mu * P_LOAD * D_SHAFT / 2, 5), "N m  alpha", round(alpha(mu), 5), "stop", round(T_STOP[mu], 3), "s", "turns", round(W0 ** 2 / 2 / alpha(mu) / 2 / math.pi, 2))
    print("cage", K_CAGE, "ball rel", K_BALL, "rpm R at 22 s", rpm(MU_ROLL, 22))
