# CAE-B50-DS018 — Bicycle freehub: why can the pedals stop while the wheel turns? (Instagram Reel)

Real 3D, Blender Cycles 5.3.1, 540×960, 6 spp + OpenImageDenoise (BALANCED), light tree off, transparent film over a #EEE9DF studio backdrop, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2496 frames = 41.6 s. Voice: free Edge TTS en-US-AndrewNeural (+4 %), AI narration. No music; SFX are synthesised from the simulated events (studio/sfx.py).

Files: `geom.py` (2D ratchet ring, pawls, freehub pockets; pawl angle from a no-overlap bisection; checks) · `pawl_table.json` (pawl angle vs coasting progress) · `motion.py` (timeline + ratchet kinematics simulation, catches solved to land on the spoken words) · `scene.py` (Blender scene; every part set per frame) · `labels.py` (label anchors projected through the camera) · `composite.py` (overlays, captions, audio mix, encode) · `voice.txt`, `voice.sh`, `render_all.sh` (resumable).
Order: `voice.sh` → `python3 geom.py` → `python3 motion.py` → `render_all.sh` → `labels.py` → `composite.py audio` → `composite.py video OUT`.

## Calculation ledger (model, not measurement)
- Ring: N = 36 internal teeth, 3 pawls 120° apart (= 12 teeth, so all three engage in phase). Engagement angle θ = 360° / N = 360° / 36 = **10°** (DT Swiss; BikeRadar gives the same formula: 36 points → 10°, 72 → 5°).
- Model geometry (mm): tooth root radius 16.0, crest 14.9 (tooth depth 1.1), flat crest 1.2°, flat root 1.2°, steep face radial; freehub core radius 14.5; pawl pivot radius 12.9, seated tip radius 15.85. Drawn larger than real only by camera zoom, not distorted.
- No interpenetration: pawl angle = largest spring-side angle with ≥ 0.03 mm gap to the ring (bisection). `geom.py` check over 20° of coasting for all 3 pawls: overlap area 0 with the ring and the freehub body, minimum gap 0.03 mm, body–ring gap 0.40 mm.
- Worst-case free play in the model: **9.95°** (just before a snap; 10° minus the crest edge). In the 'wheel held' shot the cassette is turned back past 2 clicks, stops just before the 3rd, then turned forward **9.85°** until the pawl catches (simulated, shown live).
- Real speed shown: 20 km/h on a 2.10 m tyre circumference → 20/3.6/2.10 = 2.646 rev/s = 952.4°/s; shown ×1/4 (wide shots: 238°/s, 3.97° per frame — below half the 11.25° spoke spacing, so no wagon-wheel illusion) and ×1/40 (macro: 23.8°/s → 2.38 clicks/s). At real speed the 36-tooth ring gives 952.4/10 = 95 clicks/s.
- Drive: cassette 16 T, chainring 32 T, so the pedals turn at half the cassette speed (cadence while driving at 20 km/h ≈ 79 rpm). Chain: 92 links × 12.7 mm = 1168.4 mm loop; the chainring position is solved so the loop is exactly 92 links. Pitch-line radii 16·12.7/2π = 32.34 mm and 64.68 mm.
- Catches (simulated): 23.53 s (word "catches"), 32.245 s (demo), 35.61 s (word "drive"). Snap events drive the click sounds (±1 frame).
- Torque shown only as τ = F · r [N·m]; no force value is claimed.
Limits: simplified pawl hub (many hubs differ: 2–6 pawls, offset pawls, star ratchets); ideal rigid parts; the wheel's speed jump at a catch is a rigid-body simplification; frame drawn partially; slow-motion factors labelled.

## Sources (accessed 24 Dec 2026)
- DT Swiss, Engagement angle: https://www.dtswiss.com/en/wheels/wheels-technology/engagement-angle-technology ("36 points of engagement = 10°"; 54 t → 6.7°; θ = 360° / number of engagement points)
- BikeRadar, Freehubs explained: https://www.bikeradar.com/advice/buyers-guides/freehubs (pawls usually in the freehub pushed outward into teeth in the hub shell; coasting pushes them back → clicking; 2–6 pawls; 360 / points)
