# QA — IG-004 "The wheel spins forwards — why does the video show it going backwards?"
File: `videos/ig/2026-12-28_IG-004/IG-004_wagon_wheel_backwards.mp4` (sha256 4651d704f2aa377b…). Checked 28 Dec 2026 01:45–02:00 Helsinki from the real MP4 and the raw frames.

## Export / native proof (evidence files in this folder)
- `ffprobe.txt`: h264 High, yuv420p, 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), 2598 frames, duration 43.300 s; AAC LC 48 kHz stereo.
- `frames.txt`: decoded frame count (count_frames) = 2598 = 60 × 43.3.
- `qa_frames.txt`: all 2598 raw Cycles PNG frames decode fully, every one 1080×1920, numbers 0…2597 contiguous, none extra → rendered natively; the MP4 is encoded from those PNGs with no scale or fps filter (composite.py asserts 1080×1920 per frame). Adjacent-frame difference over the whole timeline: mean 2.14, min 0.189 (frame 1354, photo slide-show hold with a slow camera push), 0 frames below 0.15 → no duplicate/frozen frames.
- `loud.txt`: integrated −14.1 LUFS, LRA 2.2 LU, true peak −1.4 dBTP (≤ −1).
- `detect.txt`: freezedetect (0.5 s) and blackdetect (0.3 s) → 0 events over the full 43.3 s.

## Scores (each capped at its maximum, evidence beside it)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | calc.py → calc_out.txt: 205/55 R16 → C = 1.9852 m; 80 km/h = 11.19 turns/s → 67.16°/frame → nearest spoke −4.84° ("five degrees", "−5°"); freeze 12 turns/s = 85.76 km/h (spoken "eighty-six", readout 85.8, panel 86); 92 km/h → +5.24°/frame forward; 30 fps gives the same apparent motion (2 spokes per frame); 6 spokes → 71.5 km/h (pinned answer). Wagon-wheel / temporal-aliasing explanation per Wikipedia; tyre size per carwhere.com + recomputed. Model labels on screen (shutter, slow ×174 / ×100, "no slip"). −1: freeze speed for a nominal (unloaded) tyre size; a loaded tyre rolls a few % smaller (stated in README/caption as an assumption, not on screen). |
| 3D / material / light | 24/25 | stills q_0.0, q_22.5, sheet.jpg: detailed 16" 5-spoke alloy (flared dished spokes, 5 hex lug nuts on 114.3 mm circle, centre cap, valve, machined lip), 205/55 tyre with 4 tread grooves, vented disc + fixed caliper visible behind the spokes, arch lip and liner, asphalt with lane dash; palette #34495E / #A3A9AD / #E8E8E3, roughness 0.45–0.80, 3 soft area lights, no clipping, no black background. −1: car body is a simplified panel (crease, door seam, sill, window block) rather than a full car. |
| Hook / story | 19/20 | frame 0 already moving (wheel + road), "CAR → FORWARDS / WHEEL ← BACKWARDS?" on frame 0 (q_0.0), spoken question by 3.2 s, A/B choice (spins back faster / STOPS) by 7.3 s, explanation with gold +67° arc, ghost spokes, red −5° spoke, photo slide-show, freeze proof (B correct) with orbit, forwards creep, true motion slowed ×100, 6-spoke follow-up question, thank-you + like/follow. −1: 12.5–15.4 s the true-motion slow-mo is calm (purposeful, but slower than the 2–3 s beat rhythm). |
| Motion / camera | 15/15 | every frame is the exact rolling state (θ = 360·X/C, no slip) at its own instant, i.e. the backwards look is real sampling; contact sheet trial_frames_0-30.jpg (−4.84°/frame backwards), frozen pattern frames 1500–1503 identical spokes while the road moves; 1/1000 s shutter blur from true keyframes; camera moves are slow push-ins / one orbit, no jumps or interpenetration (tyre sits 4 mm into the road = contact patch). |
| Voice | 10/10 | Edge en-US-AndrewNeural +4 %, 8 lines, word timings from the TTS WordBoundary events drive the karaoke captions (same json), numbers spoken match the screen (sixty, sixty-seven, five, eighty-six, six); no music; SFX: road roar following the real speed (keeps roaring while the wheel looks frozen), shutter clicks on each shown photo, soft whooshes on cuts, pings on +67°, −5°, Frozen. |
| Export | 5/5 | see above. |
| **Total** | **97/100** | 0 critical errors. |

Captions/text inside y = 250–1530, x ≤ 920 (right 15 % and bottom 20 % clear). Caption ≤ 5 hashtags, "AI-generated 3D animation & AI narration", AI label on (isAiGenerated). Duplicate check: no wagon-wheel/stroboscope topic in POSTED.md. Cost €0.
