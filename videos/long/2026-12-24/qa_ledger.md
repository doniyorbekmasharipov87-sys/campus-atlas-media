# QA ledger — CAE-L-20261224-SHAFT "CAN EMPTY BE STIFFER?"

## Pre-production (21 Dec 2026 00:13–00:40 Helsinki, Claude)
- Numbers re-computed in Python (see plan.md table): A = 144π mm² both ✓, m = 1.7756 kg ✓, Js = 32 572.03 ✓, Jh = 148 383.70 ✓, ratio 41/9 = 4.5556 ✓, θ 0.5497° / 0.1207° ✓, τmax 18.42 / 6.74 MPa ✓ (tube inner 5.39), k 90.96 / 414.37 N·m/° ✓, T = 500 N × 0.1 m ✓. Matches ChatGPT brief and Gemini audit.
- Wording guards: "elastic stiffness only", "not a strength guarantee", wider tube (24 vs 40 mm), buckling + fatigue named; no "experiment"/"FEA" wording; twist ×20 tag continuous, readouts true values.
- Voice: Edge en-US-AndrewNeural −16 %, 263 words, speech ≈ 119 s → ≈ 133 wpm (target 120–130; slightly fast but clear).
- Render settings: Cycles CPU 960×540, 6 spp adaptive + OIDN, bounces 4/2/4/1 → upscaled lanczos 1920×1080 (stated: **upscaled**), native 60 fps, no frame interpolation, no animated stills.
- Stills checked (t = 0.3, 2.6, 3.5, 5, 7.5, 9.5, 11, 13, 16, 18, 20, 22, 24.5, 26.5, 33, 40, 50, 62, 74, 79, 84, 88, 97, 108, 114, 125): bench, chrome/brushed steel/titanium, obsidian floor reflections, cyan/violet/emerald accents, no orange. Fixes applied before part 1: hook camera pulled back, tracking shot starts after the bearing block, orbit raised to z = 24 (clamp block no longer blocks the back half), stage magnification 4→3 and stage camera pulled back (slices were cut off), lever starts outside the bore, tick marks radial.
- Overlay preview (t = 0.6, 1.0, 9.5): view label, ×20 tag, hook title with dark band, formula panel (L, m, T), anchored shaft tags, cyan karaoke captions (no amber).

## Part 1 (frames 0–1499) — DONE 21 Dec 02:12
- Render: 1500 frames, 99.1 min wall, 3.97 s/frame, 960×540 Cycles 6 spp + OIDN → **upscaled** lanczos 1920×1080; €0.
- ffprobe parts/part1.mp4: h264 · 1920×1080 · yuv420p · 60/1 fps · 1500 frames · 25.000 s · CRF 14 · 61.3 MB.
- Stills from the MP4 (2, 6, 11, 17, 22, 24.5 s): hook title + MACRO, MACRO TRACKING grid helices, SIDE VIEW with ×20 tag and formulas L, m, T; 360° ORBIT with anchored tags SOLID r = 12 mm / HOLLOW 20/16 mm, formulas θ(0) = 0, L = 0.5 m, G = 80 GPa; SECTION CUT with slices leaving the free ends. Captions synced (cyan word highlight).
- Notes: tags can overlap where the two shafts line up in depth (orbit, brief); side view 8.6–14 s is calm but moving (load hold/release + drift). No critical error found.
- Interim self-score for this part (rubric weights): accuracy 24/25 · 3D/material/light 21/25 · hook/story 17/20 · motion/camera 12/15 · voice 9/10 · export 5/5 → 88 (final score is given on the full film).

## Part 2 (frames 1500–2999) — DONE 21 Dec 09:20
- Render: 1500 frames, 88 min wall (07:49–09:18), 3.5 s/frame incl. still tests on the same CPU; 960×540 Cycles 6 spp + OIDN → **upscaled** lanczos 1920×1080; €0.
- ffprobe parts/part2.mp4: h264 · 1920×1080 · yuv420p · 60/1 fps · 1500 frames · CRF 14 · 35.3 MB. Frame-difference scan: 0 duplicate frames; jumps only at overlay/shot changes (45.3 s, 47.5 s).
- Seam part 1 → 2: slice speed continuous at frame 1499/1500 (30 px/frame both sides, anchors).
- Checked: area counter = 452.389·φ/2π on both sections (same angle → same area ✓, ends at 144π); balance loads hang below the pivot, swing decays, level at the end ✓; rings 2 mm each, shear arrows ∝ ρ.
- Fixes vs first stills: slices cut off during flight, panel overlap, missing ∝ glyph, "dome" rings, washed-out emission.
- Interim self-score: accuracy 25/25 · 3D 21/25 · hook/story 18/20 · motion/camera 13/15 · voice 9/10 · export 5/5 → 91.

## Part 3 (frames 3000–4499) — DONE 21 Dec 10:45
- Render: 1500 frames, 79.5 min wall, 3.2 s/frame, same settings, **upscaled**; €0.
- ffprobe: h264 · 1920×1080 · yuv420p · 60 fps · 1500 frames · CRF 14. Duplicate frames 0; no unexplained jumps.
- Checked: ring order and shear arrows ∝ ρ, J bar heights 3.0 : 13.67 = 4.556 ✓, lever/torque arrow directions agree (force down at −Y tip → positive rotation about +X) ✓, ×20 tag on whenever load > 0 ✓. Tag clipped at the left edge at 75 s → fixed (pills clamped inside the frame) and re-composited.

## Part 4 (frames 4500–5999) — DONE 21 Dec 12:30
- Render: 1500 frames, 108 min wall, 4.3 s/frame (macro shots with depth of field), same settings, **upscaled**; €0.
- ffprobe: h264 · 1920×1080 · yuv420p · 60 fps · 1500 frames · CRF 14 · 53.0 MB. Duplicate frames 0.
- Checked: θ readouts are true values (0.550° / 0.121°) at every display factor; live tag follows the display factor ×20 → ×1 → ×20; shear arrows tangential, clockwise/anticlockwise consistent, lengths on one scale ✓.

## Part 6 (frames 7500–8999) — DONE 21 Dec 14:24
- Render: 1500 frames, 117 min wall, 4.7 s/frame, same settings, **upscaled**; €0. ffprobe h264 · 1920×1080 · yuv420p · 60 fps · 1500 frames · CRF 14 · 43.5 MB; no jumps; the slow orbit end (last frames ease out) has 1 near-identical frame pair, real render, not a duplicate.
- Title readable on the dark band, captions 126–128 s and CTA synced, end card with source ✓.
