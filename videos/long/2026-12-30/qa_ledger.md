# QA ledger — CAE-L-20261230-WING "WHAT DOES A WING REALLY DO?"

## Part 1 — frames 0–1359 (0–22.65 s) — 24 Dec 2026, long builder 06:13 run (started by hand 06:22)
- Render: Blender 5.3.1 Cycles CPU, **960×540 internal, 6 spp + OpenImageDenoise, AgX, upscaled (lanczos) to 1920×1080** — not native 1080p. Native 60 fps: every frame rendered, no interpolation.
- Wall clock 06:31 → 09:16 (2 h 45 min) on a 2-core server: 1360 frames + 126 frames re-rendered (front-low shot 348–473 reframed); 1486 frames at an average 6.6 s/frame (5.3–8 s when nothing else ran; up to 14 s while test stills ran).
- File: parts/part1.mp4 — ffprobe h264, 1920×1080, yuv420p, 60/1, 1360 frames, 22.667 s, CRF 14, video only (audio is mixed by the last-part run).
- Stills checked (raw + overlay): 0.2, 0.5, 2.8, 4.5, 5.0, 5.8, 6.0, 6.7, 7.8, 10.0, 11.0, 12.8, 13.0, 16.0, 16.5, 17.8, 19.8, 20.5, 21.8, 22.0, 22.6 s.
- Science (part 1): m 1100 kg, W 10 791 N, S 16 m², 68.75 kg/m², 674.4 Pa, 0.67 % of 101 325 Pa, ratio 150.2 — recomputed by `flow.py` 24 Dec 06:2x (same output as 21 Dec). Tracers and streamlines = computed 2D ideal flow (Joukowski section of flow.py, α 0.474°, Kutta), shown ×1/40 and labelled; scale readout = labelled instrument model (3 Hz, ζ 0.35), settles at 68.75 kg; pressure columns true proportion (6.000 m vs 0.040 m).
- Labels on screen: every camera shot (MACRO, 3/4, FRONT 3/4 LOW, 360° ORBIT, TOP, EXPLODED, MACRO ONE SQUARE METRE, SIDE PRESSURE COLUMNS); slow motion factor; "computed 2D ideal flow (no friction, no wing tips)"; "averages over the wing"; "AI narration". No deformation shown, so no exaggeration label is needed in part 1.
- Look (owner 23.12): satin aluminium / titanium-grey roughness 0.45–0.50, matte graphite floor 0.55, soft white lights, low-emission accents; no orange/amber.
- Notes for the full-film score (done by the last-part run): small denoiser softness on the tiny tracer spheres in wide shots (upscaled); the 360° orbit is a 240° arc in 3.7 s (label says 360° ORBIT — the next run may rename it "ORBIT VIEW" in composite.py LABELS; SHOTS text lives in wing.py and only feeds the overlay, frames are unaffected).

## Part 2 — frames 1360–2719 (22.67–45.32 s) — 24 Dec 2026, same 06:13 run
- Same master scene and settings (960×540, 6 spp + OIDN, upscaled to 1920×1080, native 60 fps). Wall clock 09:29 → 11:48 = 2 h 19 min, 1360 frames, 6.1 s/frame (2-core server).
- Files: parts/part2_1360_2039.mp4 + parts/part2_2040_2719.mp4 — each h264 1920×1080 yuv420p 60/1, 680 frames, CRF 14, video only. They tile part 2 without gap (composite.pieces()).
- Content: columns (101 325 vs 674 Pa, ×150), reassembly of the panel, section cut (exploded: panels 0–2 slide out), section views with the aircraft body hidden (labelled), computed tracer sheet ×1/40, probes 76.8 / 68.4 m/s, Bernoulli along a streamline, start of the pressure arrows (0.3 m per 1000 Pa, labelled).
- Science re-checked: ½·1.225·(60² − 76.8²) = −1404 Pa (flow.py lowest −1404.0); v_max top 76.76 m/s at x/c 0.124; bottom 68.36 m/s; mean −704.0 / −29.6 Pa → 674.4 Pa = W/S.
- Stills checked (raw + overlay): 23.5, 24.5, 26.0, 27.8, 28.6, 29.3, 30.0, 30.5, 32.5, 33.5, 35.2, 37.0, 38.5, 40.0, 43.0, 45.0 s. Note for the final score: the rest of the wing behind the cut shows as a grey wedge under the section in the macro views (real geometry, reads as depth).
