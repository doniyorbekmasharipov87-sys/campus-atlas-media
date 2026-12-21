"""Exact 2D (meridional-plane) ray trace of a laser beam through a bent glass rod: Snell + Fresnel (unpolarised).
A meridional ray stays in the bend plane, so this 2D trace is exact for it.
Rod centreline (x, z) in cm: straight z = Z0 from x = X_IN to 0, half-circle of radius RB about (0, Z0 + RB), straight back to x = X_OUT.
Half-thickness A. At each wall hit: angle of incidence i (from the normal); i > theta_c -> total internal reflection (100 %);
otherwise a refracted ray escapes with Fresnel transmittance T and the reflected beam keeps R = 1 - T.
Output: list of segments (p0, p1, intensity, kind) + hit list, saved as JSON."""
import math, json, sys
N_GLASS = 1.50
TH_C = math.degrees(math.asin(1 / N_GLASS))


def fresnel_R(i_deg, n1, n2):
    i = math.radians(i_deg); s = n1 / n2 * math.sin(i)
    if s >= 1: return 1.0
    t = math.asin(s); ci, ct = math.cos(i), math.cos(t)
    rs = ((n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)) ** 2; rp = ((n1 * ct - n2 * ci) / (n1 * ct + n2 * ci)) ** 2
    return 0.5 * (rs + rp)


def refract(d, nrm, n1, n2):
    """d unit direction, nrm unit normal pointing against d. Returns refracted direction or None (TIR)."""
    c = -(d[0] * nrm[0] + d[1] * nrm[1]); r = n1 / n2; k = 1 - r * r * (1 - c * c)
    if k < 0: return None
    f = r * c - math.sqrt(k)
    return (r * d[0] + f * nrm[0], r * d[1] + f * nrm[1])


def trace(RB, A=0.8, Z0=4.0, X_IN=-14.0, X_OUT=-9.0, entry_z=None, entry_deg=26.0, X_LASER=-19.0, card_x=-11.5):
    ZC = Z0 + RB; Z1 = Z0 + 2 * RB
    ez = Z0 - 0.35 if entry_z is None else entry_z
    segs, hits = [], []
    # laser beam in air up to the entry face, then refraction into the glass
    d0 = (math.cos(math.radians(entry_deg)), math.sin(math.radians(entry_deg)))
    p_l = (X_IN - (X_IN - X_LASER), ez - (X_IN - X_LASER) * math.tan(math.radians(entry_deg)))
    segs.append((p_l, (X_IN, ez), 1.0, "air"))
    d = refract(d0, (-1.0, 0.0), 1.0, N_GLASS); p = (X_IN, ez); I = 1.0 - fresnel_R(entry_deg, 1.0, N_GLASS)
    for _ in range(200):
        best = None
        x, z = p; dx, dz = d
        # straight walls of the lower leg (x in [X_IN, 0]) and the upper leg (x in [X_OUT, 0])
        for zw, x0, x1, nz in ((Z0 - A, X_IN, 0, 1), (Z0 + A, X_IN, 0, -1), (Z1 - A, X_OUT, 0, 1), (Z1 + A, X_OUT, 0, -1)):
            if abs(dz) > 1e-12:
                tt = (zw - z) / dz
                if tt > 1e-7 and x0 - 1e-9 <= x + tt * dx <= x1 + 1e-9:
                    if best is None or tt < best[0]: best = (tt, (0.0, float(nz)), "wall")
        # circular walls (x >= 0)
        for rr, sgn in ((RB + A, -1), (RB - A, 1)):
            fx, fz = x - 0.0, z - ZC; b = fx * dx + fz * dz; c = fx * fx + fz * fz - rr * rr; disc = b * b - c
            if disc >= 0:
                for tt in (-b - math.sqrt(disc), -b + math.sqrt(disc)):
                    hx, hz = x + tt * dx, z + tt * dz
                    if tt > 1e-7 and hx >= -1e-9 and (best is None or tt < best[0]):
                        nr = ((hx) / rr, (hz - ZC) / rr); best = (tt, (sgn * nr[0], sgn * nr[1]), "wall")
        # exit face of the upper leg
        if dx < 0:
            tt = (X_OUT - x) / dx
            if tt > 1e-7 and Z1 - A - 1e-9 <= z + tt * dz <= Z1 + A + 1e-9 and (best is None or tt < best[0]): best = (tt, (1.0, 0.0), "exit")
        if dx < 0 and z < Z0 + A + 1e-6:
            tt = (X_IN - x) / dx
            if tt > 1e-7 and (best is None or tt < best[0]): best = (tt, (1.0, 0.0), "back")
        if best is None: break
        tt, nrm, kind = best
        q = (x + tt * dx, z + tt * dz); segs.append((p, q, I, "glass"))
        if nrm[0] * dx + nrm[1] * dz > 0: nrm = (-nrm[0], -nrm[1])            # normal against the ray
        cosi = -(dx * nrm[0] + dz * nrm[1]); inc = math.degrees(math.acos(max(-1, min(1, cosi))))
        if kind in ("exit", "back"):
            out = refract(d, nrm, N_GLASS, 1.0)
            if out:
                T = 1 - fresnel_R(inc, N_GLASS, 1.0); L = (card_x - q[0]) / out[0] if out[0] < 0 else 6.0
                segs.append((q, (q[0] + L * out[0], q[1] + L * out[1]), I * T, "out")); hits.append(dict(p=q, inc=inc, kind=kind, I=I))
            break
        rdir = (dx + 2 * cosi * nrm[0], dz + 2 * cosi * nrm[1])
        if inc > TH_C:
            hits.append(dict(p=q, inc=inc, kind="tir", I=I))
        else:
            out = refract(d, nrm, N_GLASS, 1.0); R = fresnel_R(inc, N_GLASS, 1.0)
            segs.append((q, (q[0] + 7 * out[0], q[1] + 7 * out[1]), I * (1 - R), "leak")); hits.append(dict(p=q, inc=inc, kind="leak", I=I))
            I *= R
            if I < 0.01: break
        p, d = q, rdir
    return segs, hits


if __name__ == "__main__":
    out = {}
    for name, rb in (("A", 5.0), ("B", 1.1)):
        s, h = trace(rb)
        out[name] = dict(RB=rb, segs=s, hits=h)
        print(name, "RB", rb, "hits:", [(k["kind"], round(k["inc"], 1), round(k["I"], 3)) for k in h])
        print("   min incidence on walls:", round(min(k["inc"] for k in h if k["kind"] in ("tir", "leak")), 1), "theta_c", round(TH_C, 2))
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "tir_paths.json", "w"))
