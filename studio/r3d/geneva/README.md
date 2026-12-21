# Film stops 24 times a second (Geneva drive) — YouTube Short, 24 Dec 2026 09:00

Real 3D, Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise (BALANCED), light tree off, **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1314 frames, 21.9 s, loop.
- `geom.py` — Geneva wheel, locking disc (cut by the swept wheel), pin, exact wheel angle, collision check (`python3 geom.py`, needs shapely). `motion.py` — drive angle and film travel per frame.
- `pictures.py` — the 12 film pictures (own Cycles render of a bouncing ball), the film-strip texture (pictures upside down as in a real projector) and the "film never stops" smear (mean over one frame height).
- `scene.py` — projector scene; film strip rebuilt each frame, loops whose length follows (continuous feed − intermittent pull). `labels.py`, `composite.py` (overlays, SFX from the drive angle, encode).
- Order: `voice.sh`, `pictures.py`, `render_all.sh` (resumes), `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Calculation ledger
- 4 slots, crank radius r = 20 mm, centre distance C = r / sin 45° = 28.284 mm, wheel radius 20.00 mm, lock radius 15.10 mm (model).
- Wheel angle while the pin is in a slot: β = atan(r sin α / (C − r cos α)); 90° of wheel turn per drive turn; moves during 90° of drive turn, rests 270°.
- Peak wheel speed / drive speed = r/(C − r) = 2.414 (checked by integrating: 90.0°).
- 24 pictures/s → drive 1440 rpm, cycle 41.667 ms: moving 10.417 ms, still 31.25 ms = 270/360 × 1/24 s.
- 35 mm film: 4 perforations (4.75 mm pitch) = 1 picture = 19 mm; 16-tooth sprocket, pitch radius 12.096 mm; a quarter turn = 4 teeth = 1 picture. Mean film speed 0.456 m/s, peak during the pull 4.40 m/s (model).
- Collision check over a full turn (0.5° steps): overlap pin/wheel 0, lock/wheel 0; locked wheel play 0.3–1.1° (model clearance 0.08 mm).
- Ball pictures: 12 pictures at 24/s = 0.5 s per bounce, h = g(T/2)²/2 = 0.307 m.
- Shutter: 2 blades of 108° turning once per picture; one hides the pull-down (model).
Limits: ideal rigid parts; slow motion ×1/30, ×1/60, ×1/240 labelled; mechanism drawn larger than real; the "never stops" screen ignores the shutter; digital cinemas no longer use film.

## Sources
- https://en.wikipedia.org/wiki/Geneva_drive (n slots → 360°/n per turn; projectors, 24 per second)
- https://patents.google.com/patent/US6183087 (projectors typically use a 4-slot star wheel, engaged for 90° of 360°, 24 frames/s, two-blade shutter → 48 flashes/s)
- https://patents.google.com/patent/US4863262 (one cam turn = a quarter turn of the star wheel, 24 times each second)
- https://www.firgelliauto.com/blogs/mechanisms/maltese-cross-mechanism (C = r/sin(180°/n), dwell/motion = n − 1)
