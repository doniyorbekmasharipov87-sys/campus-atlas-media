# IG-002 QA — scored from the real MP4 (videos/ig/2026-12-29_IG-002/IG-002_fold_paper_20_times.mp4)

Export (ffprobe.txt, loud.txt, detect.txt): h264 High yuv420p 1080×1920, 60/1 CFR, 2460 frames = 41.0 s × 60, AAC LC 48 kHz stereo; −14.1 LUFS, true peak −1.4 dBFS, LRA 2.2; freezedetect (1.5 s) and blackdetect: no events.
Picture: Cycles 540×960, 6 spp + OIDN, **upscaled** (Lanczos) to 1080×1920 — NOT native 1080p (GUIDE §11 #7). Raw frames (frames.txt): 2460 files, contiguous 0–2459, all decode, 540×960; 0 exact duplicates of the previous frame; 108 near-identical neighbours = eased camera starts/stops of the end shot (35.6 s, 39.3–41 s) under the animated end card. Every frame rendered (no interpolation).
Stills checked (q_*.jpg + earlier overlay sheets): 0.0 (sheet already folding + "FOLD IT 20×"), 0.5, 2.0, 5.6 (A · 10 cm / B · 100 m), 8.5 (5 folds, 32 layers, 3.2 mm), 13.0 (macro, 7 folds, "jams"), 19.5 (10.2 cm vs mug), 21.5 (1.64 m vs person 1.75 m), 23.6 (13.1 m vs 4-storey house), 28.5 (104.9 m ✓, "A · 10 cm needs only 10 folds"), 33.5 (57 600 km, formula, record), 38.5 (Moon question + thank-you).

| Category | Score | Evidence / deductions |
|---|---|---|
| Accuracy | 24/25 | every number from calc.py (calc_out.txt): 0.1 mm × 2ⁿ (3.2 mm, 12.8 mm, 10.24 cm, 1.638 m, 13.11 m, 104.86 m, 1 048 576 layers), Gallivan L = 57 570 km = 1.44 × Earth; sources in README (Guinness, Live Science, U Michigan). Ideal model labelled on screen ("IDEAL MODEL · DRAWN AS 2ⁿ SHEETS", note line), "3D animation" not experiment. −1: "jams at ≈ 7 folds" is the usual hand-folding limit, not a fixed law (said as "around"). |
| 3D / material / light | 24/25 | real subdivided paper mesh with separate layers, crease wrap, matte paper with printed grid (thin 0.2 mm lines in macro), slate desk, soft light, no neon/orange, no clipping; labels on dark pills. −1: scale references (mannequin, house, tower) are clean architectural-model blocks, simpler than the paper. |
| Hook / story | 19/20 | object moving at frame 0, question at 0.0 s, A/B at 3.9/5.3 s, clue "each fold doubles" at 6.6 s, one puzzle, visible proof at true scale, answer + twist (A = 10 folds) + follow-up Moon question + thank-you. −1: 16–18 s model opening is calm (slow orbit) before the growth starts. |
| Motion / camera | 15/15 | folding is the exact recursive geometric map (arc length kept, layer order kept, no interpenetration), 8th fold lifts and springs back, height grows exactly 2ⁿ in time with the voice, camera follows the real size (brief overshoot at 20.5 s is the stack outgrowing the frame before the pull-back). |
| Voice | 10/10 | Edge en-US-AndrewNeural, numbers spoken correctly ("thirty-two", "a hundred and five", "fifty-seven thousand"), karaoke from real word timings; on-screen numbers match voice and caption. |
| Export | 5/5 | as above. |
| **Total** | **97/100** | **0 critical errors** — every category ≥ 95 % of its max; total capped at 100, each score has evidence above. |

Render: 2460 frames, Cycles 5.3.1, 2-core CPU; 27 Dec 06:25:08 → 10:24:31 wall (≈ 4 h, incl. one restart at 40 frames to pick up camera/grid fixes, resumed from saved frames), ≈ 5.8 s per frame (desk 6.7–8.3, model set 4–6). Spend €0.
Pinned-comment answer to the end question: 42 folds → 0.1 mm × 2⁴² = 439 805 km > Moon ≈ 384 400 km (41 folds = 219 902 km, not enough).
