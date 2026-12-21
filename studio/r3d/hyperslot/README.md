# Straight rod, curved slot (hyperbolic slot) — Instagram Reel, 22 Dec 2026 09:00

Real 3D, Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise, **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1320 frames, 22.0 s, seamless loop.
- `geom.py` — exact line geometry + ledger + numerical collision check (`python3 geom.py`). `motion.py` — turntable angle phi(t), cuts, voice starts.
- `scene.py` — Blender scene (involute 96:16 gear drive, titanium plate, chrome rods, 48-rod lattice). `composite.py` — overlays, SFX, encode. `render_all.sh` — resume render.
- `voice.txt` — narration, one segment per line (Edge en-US-AndrewNeural +8 %, `studio/edge_words.py` → v0..v8).

## Calculation ledger (cm)
- Rod axis: nearest point a = 5 from the axis, lean β = 45°. Turned by φ: x = a cos φ − z tan β sin φ, y = a sin φ + z tan β cos φ.
- Distance from the axis: r² = x² + y² = a² + z² tan² β = 5² + z² → hyperbola in any plane through the axis. r(0) = 5.00; r(±10) = √125 = 11.18.
- The rod axis crosses the plate plane (y = 0) in exactly one point at a time: z = −a tan φ / tan β; tip (z = 10) enters at φ = −63.43°.
- Slot = path offset by rod radius 0.45 + clearance 0.20 (normals of a surface of revolution lie in meridian planes, so the offset is exact). Plate 0.8 thick.
  Collision check of the solid rod, 0.5° steps over a full turn: smallest gap 0.183 cm > 0 → never touches.
- Vertical straight slot of the same width (also at 5 cm): solid-rod contact at φ = −67.72° (this is the "BLOCKED" frame). The best straight line misses the curve by up to 2.79 cm, so no straight slot of this width works.
- Drive: table 96 teeth, pinion 16 teeth, module 2.5 mm, centre distance 14 cm, ratio 6:1.
- Both lattice families (24 rods leaning +45°, 24 leaning −45°) lie on the same surface r² = 5² + z², so all pass the same slots. Where rods cross they are drawn joined (simplified lattice).
Limits: ideal rigid bodies; turntable speed varied for clarity; rebound at the straight slot is illustrative.

## Sources
- Rod through a curve / ruled surface: https://www.mathsworlduk.com/touring-exhibition/rod-through-a-curve/ · Exploratorium "hyperbolic slot": https://annex.exploratorium.edu/xref/exhibits/hyperbolic_slot.html
- First hyperboloid structure, V. Shukhov, 1896 Nizhny Novgorod exhibition, 37 m: https://en.wikipedia.org/wiki/Shukhov_Tower_in_Polibino · straight bars: https://en.wikipedia.org/wiki/Hyperboloid_structure
The demonstration itself is a classic museum exhibit; machine, scene, script and extension to the tower are our own.
