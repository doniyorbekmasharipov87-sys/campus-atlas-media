# Only circles, straight line (Tusi couple) — Instagram Reel, 23 Dec 2026 09:00

Real 3D, Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise, **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1320 frames, 22.0 s, seamless loop.
- `geom.py` — involute planet/ring geometry, ledger, numerical checks (`python3 geom.py`, needs shapely). `motion.py` — arm angle theta(t), cuts, voice starts.
- `scene.py` — Blender scene. `composite.py` — overlays, SFX, encode. `render_all.sh` — resume render. `voice.sh` — Edge en-US-AndrewNeural +12 %, one file per line of `voice.txt`.

## Calculation ledger
- Planet 40 teeth, ring 80 teeth, module 2.5 mm, pressure angle 20°: pitch radii r = 5 cm, R = 10 cm = 2r.
- Rolling without slip: when the arm turns by θ, the planet turns by −θ(R − r)/r = −θ in the fixed frame.
- Pin (on the pitch circle, θ from the vertical): x = r sin θ + r sin(−θ) = **0**; h = r cos θ + r cos θ = **2r cos θ**. Stroke 4r = 2R = 20 cm.
- Numerical check over 360° (0.1° steps): largest sideways deviation 0.0 cm. 8 rim points 45° apart run on 8 lines 22.5° apart, off-line error < 4e-15 cm.
- Only points ON the pitch circle run straight; e.g. a point at half that radius draws an ellipse (half-axes 2.5 × 7.5 cm).
- Tooth collision check (shapely, 73 positions over 4 ring pitches): overlap 0, smallest gap 0.0073 cm.
- On-screen numbers are computed from the same θ(t) that drives the render.
Limits: ideal rigid gears, no slip, no backlash dynamics; speed varied for clarity; the piston unit is our own schematic, not a replica of Murray's engine (steam ports and valves are not shown).

## Sources
- https://mathworld.wolfram.com/TusiCouple.html · https://en.wikipedia.org/wiki/Tusi_couple (Nasir al-Din al-Tusi, 1247; only rim points are straight)
- https://en.wikipedia.org/wiki/Murray%27s_Hypocycloidal_Engine (Matthew Murray, about 1805, built by Fenton, Murray and Wood, Holbeck, Leeds; now at Thinktank, Birmingham)
