# 13-tonne steel that folds at 104 kg (Euler buckling) — YouTube Short, 23 Dec 2026 17:00

Real 3D, Blender Cycles 5.3.1, 720x1280, 6 spp + OpenImageDenoise (BALANCED), light tree off, **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1464 frames, 24.4 s, loop.
- `geom.py` — exact large-deflection elastica (elliptic functions), ledger. `motion.py` — load and bend of every frame. `scene.py` — scene. `labels.py` — label tracks. `composite.py` — overlays, SFX, encode.
- Order: `voice.sh`, `render_all.sh` (resumes), `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Calculation ledger
- Rod: Ø 10 mm, L = 1 m, both ends pinned (ball ends), spring steel 60SiCrV7 quenched + tempered: Rp0.2 = 1650 MPa, E = 190–210 GPa (210 used; with 190 GPa the loads are 9.5 % lower).
- I = πd⁴/64 = 4.909·10⁻¹⁰ m⁴, A = 78.54 mm². Yield load = 1650·78.54 = 129.6 kN = **13.2 t** (short block of the same steel, no buckling).
- P = π²EI/L² = 1017.4 N = **103.7 kg** (g = 9.81); only 13 MPa of stress. Ratio 127.
- L/2: 4069.6 N = **414.8 kg** = 4×. Ring in the middle of the 1 m rod → second mode n = 2, P = 4π²EI/L² = the same 415 kg.
- Live loads go a little past these (106 / 416 kg): the exact post-buckling load rises slightly with bend (+3.0 % at 150 mm, +0.7 % at 37 mm). Starting bow L/5000.
- Largest bends drawn at true scale: 150 mm (end angle 27.7°, max stress 1614 MPa) and 37 mm (1596 MPa): both under 1650 MPa, so the rod springs back.
- Moment in the middle M = P·y: 1048 N × 0.150 m = 157 N·m. Colours: cyan = stretched side, violet = squeezed side, computed per point as P·x·r/I (the small uniform squeeze of 13 MPa is left out).
- Crane: same bar and steel, hinged pieces 10× shorter → 10² = 100× the Euler load.
Limits: static ideal model, no fatigue or impact; the ring is a rigid sideways support that carries no load up or down; the crane is generic. A piece 10× shorter than this rod would be stocky (L/r = 40), close to the limit (35) where the steel yields first.

## Sources
- P = π²EI/(KL)², K = 1 pinned, bracing shortens the free length: https://eng.libretexts.org/Bookshelves/Mechanical_Engineering/Strength_of_Materials/15%3A_Columns
- Modes P = n²π²EI/L²: https://ocw.mit.edu/courses/16-001-unified-engineering-materials-and-structures-fall-2021/mit16_001_f21_lec33lec34lec35.pdf ; higher modes need lateral braces: https://sites.esm.psu.edu/courses/emch213d/tutorials/animations/buckling.php
- Steel: https://matmatch.com/materials/minfm34915-en-10089-grade-60sicrv7-quenched-and-tempered-qt-
