# IG-015 QA — "A light ball on a heavy ball: can it bounce higher than it fell?" (scored from the real MP4, 29 Dec 2026 10:05 Helsinki)

File: `videos/ig/2026-12-31_IG-015/IG-015_tennis_ball_on_basketball.mp4` · 18 795 688 B · SHA-256 ed3df4bacab5071967489a16f635d73514c2cc08ac5423276cadd14c99827ed1
Checked by the 00:47 producer run (trig_01WTFQnEDep6hG1eo67e6TjQ) from the MP4 and the raw Cycles frames.

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, bt709, **1080×1920**, r_frame_rate = avg_frame_rate = **60/1** (CFR), nb_frames 2692, counted (`-count_frames`) **2692** = 44.87 s × 60.
- Audio: AAC LC, 48 kHz, stereo, 44.87 s.
- Loudness (ebur128): **−14.3 LUFS** integrated, LRA 2.1 LU, true peak **−1.4 dBFS** (≤ −1 dBTP).
- `freezedetect=n=0.001:d=0.5` and `blackdetect=d=0.3`: **0 events** over the whole timeline.
- Encoded by `composite.py video` straight from the PNG frames: no `scale` filter, no `-r`/fps conversion (frame() asserts 1080×1920 for every frame).

## Native proof (qa/native_frames_check.txt, qa_frames.py on $TC/fr)
- 2692 PNG frames f_0000…f_2691, contiguous, **all decode fully, all 1080×1920**, 0 extra, 0 bad.
- md5 of every PNG, adjacent compare: **0 identical frames**. Adjacent luma difference (270×480): mean 0.51, min 0.053 (frame 2200, wide shot), so every frame differs. 647 frames are below 0.15: they are the real slow parts, listed with times in native_frames_check.txt — the solo ball turning at the top of each bounce (4.1–8.7 s), the 4 ms floor contact in super slow motion with a slow camera orbit (11.6–14.8 s), the ball near its apex (27.8 s) and the wide shot where only the small ball moves (32.2–37.0 s). No frozen frame (freezedetect clean).
- Render: Blender Cycles 5.3.1, 2 spp + OIDN (prefilter FAST, quality FAST), 2-core cloud CPU, no GPU. Full pass 29.12 01:23:14 → 09:44:41 Helsinki (8 h 21 min wall), 2692 frames, **11.2 s/frame**. Cost €0.

## Stills (qa/, from the MP4 at 1080×1920; checked at phone size)
- still_frame0.jpg / still_hook_00.50s.jpg — frame 0 already moving (stack falling, slow motion ×12, camera pushing in), "1 m DROP · stacked — How high will the TENNIS BALL fly?".
- still_mechanism_17.30s.jpg — super slow motion: basketball rising at v (gold ↑), tennis ball falling at v (teal ↓), "closing 2v".
- still_reveal_36.50s.jpg — wide shot over the 8 m board: perfect 7.0 m (teal line, ball at the top), real ≈ 3.3 m (gold), 1 m drop, "real balls: still > 3× the drop".
- still_end_44.80s.jpg — last frame: CTA panel (third, lighter ball — table-tennis ball 2.7 g), thank-you + heart + like & follow.

## Rubric (owner categories, capped at maximum; total ≤ 100)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | **24** | calc.py → calc_out.txt: M 0.600 kg (FIBA 567–650 g), m 0.058 kg (ITF 56.0–59.4 g), v = 4.43 m/s from 1 m; elastic sequential collisions → tennis 2.65 v, rise 7.01 m; basketball 0.65 v, 0.42 m; energy 6.455 J before = after, 62 % to the tennis ball; limit 3v/9×. Independent 3D spring simulation (motion.py) gives 2.645 v and 7.02 m. Real estimate ≈ 3.3 m from FIBA (e 0.766) and ITF (e 0.745, assumption) bounce tests, labelled "estimate". HyperPhysics source for the 3v/9h principle. Assumptions on screen (perfectly elastic, tiny gap, no air drag, heights from the collision point, slow-motion factors). −1: the voice says "2.65 squared is seven" (7.02; screen shows ≈ 7.0) and the real-ball value is a model estimate, not a measurement. |
| 3D / material / light | 25 | **24** | Native 1080×1920 Cycles; size-7 basketball with 8-panel black seam grooves, pebbled Voronoi bump and panel tone variation; tennis ball with felt bump, sheen and a real 3D seam curve; matte maple plank floor with a court line, plaster wall, 0–8 m height board with 3D ticks and numbers; contact squash from the simulation; palette #E8E8E3/#D8CFBF/#34495E/#328F83/#D8A34A/#262C32, roughness 0.5–0.7, soft key/fill/rim area lights (hidden from camera), no glare or clipping. −1: the denoiser softens the felt fuzz, and in the wide shot the balls are small (ringed overlay). |
| Hook / story | 20 | **19** | Frame 0 moving; question on screen from frame 0 and spoken 0.12–3.9 s; A/B/C at 4.2–6.0 s; first clue (perfect ball alone only returns to 1 m) at 6.8–8.7 s; visible proof in super slow motion (v, v, 2v, 2v + v ≈ 3v, 2.65 v), flight to 7 m along the board, basketball only 0.42 m, wide replay with 7.0 m vs ≈ 3.3 m; answer + follow-up question + warm thank-you. −1: the spoken question ends at 3.9 s (on-screen question covers 0–2 s). |
| Motion / camera | 15 | **15** | Ball heights from the 2 µs spring simulation (no hand keys, no interpenetration: contact flattening = spring compression); time-warps are smooth monotone (PCHIP) curves, slow-motion factors labelled; hard cuts only on voice-line starts; camera moves are explanatory (push-in, orbit around the contact, ride up the board, wide replay). |
| Voice | 10 | **10** | Edge TTS en-US-AndrewNeural +8 %, 10 lines, numbers as words ("two point six five", "seven metres"), "v" read as a letter; karaoke captions from the Edge word timings, one phrase at a time, y 1340–1416 (hook 1404–1480), x ≤ 900; no music; SFX synced to events: rubber pok on each solo bounce (period 0.903 s), pitched-down basketball impact at the floor contact (11.58 s), ball–ball contact (17.10 s), whoosh on the fling, air rush following the climb speed, basketball landing (31.05 s), wide-shot impacts (32.53 s, 34.48 s). |
| Export | 5 | **5** | See export + native evidence above. |
| **Total** | 100 | **97** | 0 critical errors. |

Safe zone: all text inside y 250–1500 and x ≤ 900 (right 15 % free). Caption (ig_caption.txt): question, answer, numbers, assumptions, sources, "AI-generated 3D animation & AI narration", follow-up question, thank-you, 5 hashtags. Duplicate check: POSTED.md has no stacked-ball / double-ball-drop Reel. €0 spent.
