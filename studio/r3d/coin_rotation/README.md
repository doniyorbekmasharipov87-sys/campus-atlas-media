# Coin rotation paradox — "1 lap = 3 turns or 4?" (YouTube Short, slot 22 Dec 2026 10:12)
Quality reference: `studio/r3d/three_machines/`. Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise, **upscaled** to 1080x1920, native 60 fps, 30.0 s, no music.
- `gearmath.py` — involute gears (Z 36 / 12, module 1/3 cm, 25° pressure angle), a toothed rim of variable curvature (ring ↔ straight rack, exact tooth shape at every curvature), no-slip rolling. Run it for the numeric checks.
- `timeline.py` — shared timing · `scene.py` — 3D scene · `composite.py` — text, captions, bloom, audio · `voice/` — narration + word timings (Edge en-US-AndrewNeural; `make_voice.py` writes to ./<segment>/) · `render_all.sh` — resumable render.
## Calculations
- R = 6 cm, r = 2 cm. The centre of the small gear travels 2π(R + r) = 50.27 cm at speed ωr → turns = 2π(R + r)/(2πr) = R/r + 1 = **4** (numeric integral 4.000).
- Straight rack of the same length 2πR = 37.70 cm → 37.70/(2π·2) = **3** turns. Bending the rack into a circle turns the track direction by 360° → **+1**.
- Tooth interference check (shapely, 40 mesh positions): overlap 0 cm².
- "Turn" = the arrow points in the same fixed direction again. Seen from the rotating arm the answer is 3 — the frame matters.
- Rolling inside a ring gives R/r − 1.
- Earth: 365.24 solar days + 1 = 366.24 rotations (sidereal days) per year; sidereal day ≈ 23 h 56 min 4 s. The 3D Earth is an illustrative 3-days-per-lap model, not to scale.
## Sources
- https://en.wikipedia.org/wiki/Coin_rotation_paradox
- https://www.scientificamerican.com/article/the-sat-problem-that-everybody-got-wrong/ (choices 3/2, 3, 6, 9/2, 9; three of 300 000 test takers reported it; rescored)
