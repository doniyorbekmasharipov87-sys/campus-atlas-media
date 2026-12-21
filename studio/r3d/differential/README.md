# One engine, two wheel speeds (open differential) — YouTube Short, 22 Dec 2026 17:00

Real 3D, Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise (quality BALANCED), **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1356 frames, 22.6 s, loop.
- `geom.py` — spherical-involute bevel gears, ledger, tooth collision check (`python3 geom.py`, needs shapely). `motion.py` — speeds and angles of every part.
- `kit3d.py` — mesh/material helpers. `scene.py` — Blender scene. `labels.py` — label pixel tracks (run before compositing). `composite.py` — overlays, SFX, encode.
- Order: `voice.sh`, `render_all.sh` (resumes), `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Calculation ledger
- Turn radius to the axle centre R = 7.5 m, track t = 1.5 m → outer wheel path radius 8.25 m, inner 6.75 m, ratio 1.2222 (+22 %).
- Cage 100 rpm, rolling radius 0.35 m → 3.665 m/s = 13.2 km/h (side acceleration 1.79 m/s²).
- No slip: n_outer = 100·8.25/7.5 = **110 rpm**, n_inner = 100·6.75/7.5 = **90 rpm**.
- Symmetric open differential: n_left + n_right = 2·n_cage → 90 + 110 = 200 = 2 × 100.
- Side gears 16 teeth, small (spider) gears 10 teeth: relative to the cage each side gear turns ±10 rpm, the spiders 10·16/10 = 16 rpm on their pin. Going straight: 0.
- One wheel held, cage kept at 100 rpm: 0 + n = 200 → **200 rpm**.
- Drive pinion 10 : ring gear 37 → propeller shaft 370 rpm.
- Bevel gears: pitch cones 57.99°/32.01° and 74.88°/15.12°, pressure angle 25°, all tooth lines through one apex. Collision check over one tooth pitch, 49 positions, 4 meshes: overlap 0, gap 0.018–0.020 cm.
- Top view: 65.8° of turn driven in 2.35 s at real speed → 9.47 m / 7.75 m (live counters).
Limits: ideal gears, equal tyres, no slip; differential drawn larger than real; real ring/pinion sets are usually spiral or hypoid, here straight bevel for clarity; bench axle is shorter than the car's; the "held wheel" case assumes the engine keeps the cage speed constant.

## Sources
- https://www.firgelliauto.com/blogs/mechanisms/differential-mechanical-device (nL + nR = 2nC; spiders do not spin going straight; one side stopped → other at twice the carrier speed)
- https://auto.howstuffworks.com/differential.htm/printable (inner wheel slower, outer wheel faster than the cage; pinions start to spin in a turn)
