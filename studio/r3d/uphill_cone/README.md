# "It rolls UPHILL?" — double cone on rising, spreading rails — Instagram Reel, 24 Dec 2026 09:00

Real 3D, Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise, **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1320 frames, 22.0 s.
- `geom.py` — exact contact of the cone with round rails (brute force), rolling dynamics (Lagrange, energy check) → `ledger.txt`.
- `motion.py` — shots, playback rates; every shot replays the same simulated run. `scene.py` — Blender scene. `composite.py` — overlays, SFX, mix, encode.
- `voice/` — Edge en-US-AndrewNeural +12 %, word timings. `render_all.sh` — resumable render.

## Calculation ledger (our model)
- Double cone: radius at the middle R = 5 cm, half-length 12 cm → half apex angle ψ = atan(5/12) = 22.62°, tan ψ = 0.4167. Solid, I = (3/10)MR².
- Rails: round rods r = 0.45 cm; they rise θ = 4° (tan 0.0699) and each turns φ = 15° outwards (tan 0.2679); half-gap 2.0 cm at y = 0.
- Centre height ≈ rail height + cone radius at the contact: z = y tan θ + R − w(y) tan ψ, w = w₀ + y tan φ → dz/dy = tan θ − tan φ tan ψ = 0.0699 − 0.1116 = −0.0417 < 0 → the centre goes DOWN while the rails go up.
- Run of the centre 1 → 27 cm (L = 26 cm): rails +L tan θ = +1.82 cm; cone thins under the rails −L tan φ tan ψ = −2.90 cm; centre −1.085 cm (formula) / **−1.087 cm** (brute-force contact with round rails; slope constant −0.0418).
- Condition for "uphill" rolling: tan θ < tan φ · tan ψ (0.070 < 0.112).
- Dynamics from rest, no slip (ω = |v|/r_contact): run takes **1.607 s**, top speed 22.7 cm/s, 18.0 cm/s at the stop pad; energy error < 0.015 %. The cone slows near the end because its contact radius shrinks (4.08 → 1.16 cm) and more energy goes into spin.
- On-screen live numbers (rail height, rail gap, cone radius at the rail, centre height) come from the same simulation that moves the 3D cone.
Limits: ideal rigid parts, rolling without slip (real cones also creep slightly at the contact), no rolling resistance; the rubber stop and its 1 mm rebound are illustrative; slow-motion rates are labelled on screen.

## Sources
- "The ascending double cone: a closer look at a familiar demonstration" — https://core.ac.uk/download/236317449.pdf (rising-while-falling geometry, condition tan θ < tan φ tan ψ)
- SFU Physics demo 1J20.70 "Rolling Uphill (Double Cone on Incline)" — https://sfu.ca/physics/demos/demos-experiments/double-cone-burnaby.html
- Stony Brook physics lab demo "Double cone" (centre of mass) — https://www.stonybrook.edu/commcms/physics-lab-demo/b.-statics/b1.-center-of-mass-statics/double-cone-small.php
