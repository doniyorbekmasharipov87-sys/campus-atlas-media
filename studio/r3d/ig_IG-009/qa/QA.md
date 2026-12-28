# IG-009 QA — "What really holds a suction cup on glass?" (from the real MP4)

File: `videos/ig/2027-01-04_IG-009/IG-009_suction_cup_air_pushes.mp4` · SHA-256 7628a5636c4f9d8b4df22d5c28a68fb368d3e41140cf243181803d7efaf96f35 · checked 28 Dec 2026 15:45–16:00 Helsinki.

## Export evidence (ffprobe.txt, loud.txt, detect.txt)
- h264 High, yuv420p, 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), nb_frames 2565 (counted by decoding: 2565), duration 42.750 s = 2565 / 60.
- AAC LC 48 kHz stereo, 192 kb/s. Integrated −14.0 LUFS, LRA 2.3 LU, true peak −1.4 dBTP.
- blackdetect (d 0.3 s) and freezedetect (−60 dB, 1 s) over the full length: 0 events.

## Native proof (qa_frames.txt, static_ranges.txt)
- 2565 rendered Cycles PNGs f_0000…f_2564, contiguous, every one decodes fully and is 1080×1920 (0 bad, 0 extra). composite.py asserts the size of
  every frame and pipes them unscaled into x264 at -r 60 (no scale or fps filter anywhere). No interpolation, no upscaling.
- Adjacent-frame difference over the whole timeline: mean 0.97, min 0.002 (frame 1491); md5 of all PNGs: 0 identical frames;
  runs of ≥ 10 frames with diff < 0.01: none (the first full render had one, frames 1486–1597, static camera in the front view → fixed with a
  gentle push-in and frames 1492–1595 re-rendered; the end shot was also moved 0.7 s earlier so the dropped weight is not held on screen,
  frames 2022–2063 re-rendered).
- Raw native frames are committed as `parts/raw_p0…p4.mp4` (600-frame blocks) for resuming.

## Stills checked at phone size (q_*.jpg, sheet.jpg)
0.0 s (moving: weight swing + camera push-in; NO GLUE. NO MAGNETS. + A/B on screen) · 0.5 · 2.0 · 7.6 (PRESS, air escaping under the lip) ·
12.9 (LET GO · SEALED, seal ring) · 18.0 (OUTSIDE 101 kPa, push arrows) · 24.2 (286 N) · 25.9 (≈ 29 kg) · 31.0 (jar, gauge 86 kPa) ·
33.3 / 33.42 (lets go at 51.4 kPa, falls with motion blur) · 35.2 (NOTHING SUCKS) · 38.5 / 41.5 (Moon question, thank-you, like & follow) · 42.7 (loops to frame 0).
All text inside y 250–1550 and x 60–900 (right 15 % free); captions at y 1398 (hook 1448).

## Scores (each capped at its maximum, evidence above / in README)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24 / 25 | p₀ 101.325 kPa → 10.33 t/m²; A = 28.27 cm²; ideal 286.5 N = 29.2 kg; model Boyle 2 mm → 4 mm cavity = 50.7 kPa, 143 N; jar release 51.4 kPa with 200 g; all recomputed in calc.py and matched to Tiwari & Persson 2019 (ideal πr²pₐ, real cups below ideal) and Purdue 2A-01. On screen: "ideal maximum · real cups keep some air and leak", "model", dots "not to scale". −1: the jar sequence is a model of the classic demo (labelled), not a measurement. |
| 3D / material / light | 24 / 25 | Cycles native; matte rubber (rough 0.52) with pale cut faces, brushed steel hook, brass weight, glass pane in an aluminium frame, bell jar with readable edges, gauge with ticks and needle; 3 soft area lights, no clipping, owner palette (#E8E8E3 background, #34495E molecules, #D8A34A numbers, #328F83 / #B94B42 accents). −1: rubber and weight are clean CG surfaces without wear detail. |
| Hook / story | 19 / 20 | Frame 0 moving, the question and A/B on screen at 0.0 s, spoken by 2 s; first clue (press, air escapes) at 6.6–8 s; one puzzle; visible proof (jar: it drops at 51.4 kPa); answer B, Moon follow-up, warm thank-you + like/follow; loops to the opening shot. −1: the opening shot holds 6.3 s with small beats (labels, swing) before the first cut. |
| Motion / camera | 15 / 15 | Cup states follow the model (approach, squeeze 9 → 2 mm, lip lift 1.85 mm, reseal, spring back to 4 mm); molecules: clip_check.py 0 violations in 1 445 940 dot positions (min clearance 0.218 mm); weight swing T ≈ 0.36 s damped; free fall 70 mm in 0.119 s (real time) with motion blur; gauge needle = p_out(t); no static stretch, no jumps (continuity checked at every cut-adjacent frame). |
| Voice | 10 / 10 | Edge TTS en-US-AndrewNeural +4 %, 7 lines, numbers spoken correctly ("two hundred eighty-six newtons", "twenty-nine kilos", "six-centimetre"); karaoke captions from the real word timings (w.json), gold highlight per word. |
| Export | 5 / 5 | see Export evidence. |
| **Total** | **97 / 100** | every category ≥ 95 % of its maximum; 0 critical errors. |

Other gates: no music (voice + procedural SFX only: rubber squeeze, air hiss under the lip, seal thup, spring-back, pump motor + chug, release pop, weight landing on foam); caption ≤ 5 hashtags + "AI-generated 3D animation & AI narration"; AI label on (isAiGenerated true); duplicate check: no suction-cup topic in POSTED.md (Instagram or YouTube) or the Metricool queue; €0 spent.
