# IG-001 QA — scored from the real MP4 (videos/ig/2026-12-28_IG-001/IG-001_cold_plate_fast_melt.mp4)

Export (ffprobe.txt, loud.txt, detect.txt): h264 High yuv420p 1080×1920, 60/1 CFR, 2664 frames = 44.4 s × 60, AAC LC 48 kHz stereo; −14.1 LUFS, true peak −1.4 dBFS, LRA 2.2; freezedetect (1.5 s) and blackdetect clean. Picture: Cycles 540×960, 6 spp + OIDN, **upscaled** (Lanczos) to 1080×1920; every frame rendered (no interpolation).
Stills checked: q_0.0 (cubes already falling + question), q_0.5, q_2.0, q_8.0 (thermometer), q_14.5 (time-lapse puddle), q_24.0 (cutaway colours), q_33.0 / q_36.5 (results, finger temperatures), q_41.5 / q_43.6 (end question + thank-you). Strip: strip.jpg.

| Category | Score | Notes |
|---|---|---|
| Accuracy | 24/25 | every number from calc.py (calc_out.txt) and sourced (README); model clearly labelled (time-lapse/replay of a heat-conduction model, "not a measurement"); assumptions on screen and in the caption; model checked against the UCSB demo (Al > half melted ≈ 1 min). −1: the water-film contact conductance is a chosen value; cut-face colours are lit, so shades are approximate vs the legend. |
| 3D / material / light | 24/25 | machined aluminium with turning marks, matte acrylic, felt, frosted ice, melt water; soft light, no neon/orange; labels contrasted. −1: the aluminium top reads very bright from the high orbit (33–38 s). |
| Hook / story | 19/20 | cubes moving at frame 0, question at 0.2 s, clue "feels colder" at 6 s, one puzzle, visible proof (puddle vs dry), cutaway explanation, answer + follow-up question + thank-you. −1: 44 s, near the upper length limit. |
| Motion / camera | 15/15 | free fall from 50 mm slowed ×4 (lands 0.40 s), ice size/puddle from the model melt curve, probe touches the surfaces, no interpenetration visible, explanatory orbits/cutaway only. |
| Voice | 10/10 | Edge en-US-AndrewNeural, numbers pronounced correctly, karaoke from real word timings. |
| Export | 5/5 | as above. |
| **Total** | **97/100** | **0 critical errors** — every category ≥ 95 % of its max. |

Render: 2664 frames, Cycles 5.3.1, 2-core CPU; 27 Dec 00:32:46 → 04:13:21 wall (incl. ≈ 9 min session restart at 03:33, resumed from saved frames), mean 4.96 s per frame render (2577 logged). Spend €0.
