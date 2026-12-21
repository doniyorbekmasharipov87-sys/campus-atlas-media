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
