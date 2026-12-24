"""Geometry + model of two interleaved books (CAE-B50-DS007). World unit = 1 mm. x = pull axis, y = across the page, z = up.
Book A (blue cover) is bound at the left (x = -85), book B (green cover) at the right (x = +85). Each book: 2M = 60 sheets + 2 cover
sheets = 62 layers. Near the spine the layers of one book touch (spacing EPS); in the overlap zone the layers of A and B alternate,
so every layer of a book has to move 2x farther from the middle: it bends on the fan-out length D (smootherstep, C2).
Drawn sheet spacing EPS = 0.30 mm (real paper ~0.10 mm: drawn x3 thicker so layers are visible)."""
import math
M = 30                        # sheets on each side of a book's middle (2M = 60 sheets per book)
NL = 2 * M + 2                # layers per book incl. the two soft covers
EPS = 0.30                    # drawn layer spacing (mm)
TS = 0.24                     # drawn sheet thickness (mm), leaves 0.06 mm air at the spine
XO = 35.0                     # overlap zone x in [-XO, XO]
D = 30.0                      # fan-out length (clamp edge -> contact zone), the model's "d"
XC = 20.0                     # clamped length at the spine
LS = XO + D + XC + XO         # sheet length = 120 mm
WY = 45.0                     # half width of a page (y in [-45, 45])
ZC = 18.62                    # middle plane of the stack (stack bottom 18.62 - 61.5*0.3 - 0.12 = 0.05 mm above the table)


def q(j): return j - (NL - 1) / 2.0                     # -30.5 ... 30.5 (layer 0 = bottom cover)
def z_spine(j): return ZC + q(j) * EPS
def z_over(j, book): return ZC + (2 * q(j) + (0.5 if book == "A" else -0.5)) * EPS
def S(u): u = max(0.0, min(1.0, u)); return u * u * u * (10 - 15 * u + 6 * u * u)
def dS(u): return 0.0 if u <= 0 or u >= 1 else 30 * u * u * (1 - u) ** 2


def zpath(x, j, book):
    """centre-line height of layer j of a book at x (book frame: A as built, B is the mirror x -> -x)."""
    xa = x if book == "A" else -x
    u = (xa - (-XO - D)) / D
    return z_spine(j) + (z_over(j, book) - z_spine(j)) * S(u)


def slope(x, j, book):
    xa = x if book == "A" else -x
    u = (xa - (-XO - D)) / D; s = (z_over(j, book) - z_spine(j)) * dS(u) / D
    return s if book == "A" else -s


def xs_samples(book):
    """x samples along a sheet: dense in the fan-out, sparse elsewhere."""
    a0, a1 = -XO - D - XC, XO
    xs = [a0, a0 + XC * 0.5, -XO - D] + [-XO - D + D * k / 24 for k in range(1, 24)] + [-XO + 2 * XO * k / 8 for k in range(0, 9)]
    xs = sorted(set(round(v, 4) for v in xs))
    return xs if book == "A" else [-v for v in reversed(xs)]


# ---------------------------------------------------------------- force model (Alarcon et al., PRL 116, 015502, 2016)
def gain(alpha):
    """total traction / (2M T*) = sqrt(pi/(4 alpha)) e^alpha erf(sqrt(alpha))"""
    return math.sqrt(math.pi / (4 * alpha)) * math.exp(alpha) * math.erf(math.sqrt(alpha))


def tension_profile(alpha, n):
    """T(z)/T* = exp(alpha (1 - z^2)), z = n/M (n = 1 middle ... M outer sheet)."""
    z = n / M; return math.exp(alpha * (1 - z * z))


if __name__ == "__main__":
    # ---------------- interpenetration test: every pair of neighbouring layers (A-A in the fan, A-B in the overlap)
    worst = 1e9; where = None
    for book in ("A", "B"):
        for j in range(NL - 1):
            for k in range(2001):
                x = (-XO - D - XC) + (LS) * k / 2000
                if book == "B": x = -x
                z0, z1 = zpath(x, j, book), zpath(x, j + 1, book)
                s0, s1 = slope(x, j, book), slope(x, j + 1, book)
                # vertical half extent of a tilted sheet of thickness TS = TS/2 * sqrt(1 + s^2)
                gap = (z1 - z0) - TS / 2 * math.sqrt(1 + s0 * s0) - TS / 2 * math.sqrt(1 + s1 * s1)
                if gap < worst: worst, where = gap, (book, j, round(x, 2))
    # overlap zone: A and B layers alternate, constant spacing EPS, flat -> gap EPS - TS
    ovl = []
    for j in range(NL):
        ovl += [z_over(j, "A"), z_over(j, "B")]
    ovl.sort(); og = min(b - a for a, b in zip(ovl, ovl[1:])) - TS
    print("min vertical clearance between neighbouring layers in the fan-out:", round(worst, 4), "mm at", where)
    print("min clearance in the interleaved zone:", round(og, 4), "mm")
    print("stack bottom above table:", round(z_over(0, "B") - TS / 2, 3), "mm; spine bottom:", round(z_spine(0) - TS / 2, 3))
    print("max fan-out slope:", round(max(abs(slope(-XO - D / 2, j, "A")) for j in range(NL)), 3),
          "-> max tilt", round(math.degrees(math.atan(max(abs(slope(-XO - D / 2, j, "A")) for j in range(NL)))), 1), "deg (drawn, x3)")
    # ---------------- model numbers (real paper thickness, not the drawn one)
    mu, eps, d, Ts = 0.7, 1.0e-4, 0.030, 0.01
    for Mx in (15, 30):
        a = 2 * mu * eps * Mx * Mx / d; print(f"M={Mx} (2M={2*Mx} sheets/book): alpha={a:.4f} gain={gain(a):.3f} total={2*Mx*Ts*gain(a):.3f} N (flat sheets {2*Mx*Ts:.2f} N)")
    a1, a2 = 2 * mu * eps * 225 / d, 2 * mu * eps * 900 / d
    print("ratio 60 vs 30 sheets:", round(60 * gain(a2) / (30 * gain(a1)), 2))
    print("real tilt of outer sheet: sin(theta) ~ M eps / d =", round(30 * eps / d, 3), "->", round(math.degrees(math.asin(30 * eps / d)), 2), "deg")
