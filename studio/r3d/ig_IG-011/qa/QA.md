# IG-011 QA — "Will melting ice overflow a full glass?" (scored from the real MP4, 29 Dec 2026 03:25 Helsinki)

File: videos/ig/2026-12-29_IG-011/IG-011_melting_ice_full_glass.mp4 (sha256 f74867a99fe17b5e…, 14.1 MB). Evidence: qa/check_out.txt (qa/check.py, qa/clip_check.py), stills qa/still_*.jpg.

## Native / export proof (qa/check_out.txt)
- Raw Cycles PNG frames: 2606 = 60 × 43.43 s, numbers contiguous 0–2605, 0 decode errors, every frame 1080×1920; 0 identical frames (md5); adjacent-frame luma diff min 0.056 (no frozen frames; max 29.8 = the 3 hard cuts).
- MP4 encoded straight from those PNGs (composite.py: overlay drawn at 1080×1920, asserts every frame is 1080×1920; no scale/fps filter).
- ffprobe: h264 High, yuv420p, 1080×1920, r 60/1, avg 60/1 (CFR), 2606 frames, 43.44 s; AAC 48 kHz stereo.
- Loudness (ebur128): −14.0 LUFS integrated, true peak −1.4 dBTP. freezedetect 0, blackdetect 0.
- Interpenetration: ice never closer than 9.4 mm to the glass wall, 0 violations (every 2nd frame checked).

## Scores (max → given, evidence)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | 24 | calc_out.txt: 100 g ice = 109.1 mL, 100.0 mL below (91.7 %), 9.1 mL above; meltwater 100 mL → Δlevel 0; 1/0.917 = +9 % on freezing; sea-ice follow-up 2.6 % (Reading 2015 / Noerdlinger & Brower 2007). Float height solved by Archimedes every frame; the teal/gold cut-face split sits exactly on the water line (fixed in QA: it had been 4 mm low; frames 778+ re-rendered). Assumptions on screen ("ideal: same temperature, no evaporation", "real glasses can shift by a hair") and in the caption. −1: idealised model (rounded-cube shape, uniform melt). |
| 3D / material / light | 25 | 24 | Ray-traced glass (IOR 1.50), water (1.333), clear ice (1.31, frosted skin, cool absorption, air bubbles), matte wood table and felt coaster (roughness 0.55–0.62), soft key/fill/rim, light neutral background #E8E8E3, no clipping; subject fills the frame (stills 0.0/21.7/28.0 s). −1: cutaway faces are deliberately flat diagram colours, and a ~10 px dark sliver at the bottom-right corner of the water cut (shots 1–4). |
| Hook / story | 20 | 19 | Frame 0: camera already moving, cube drifting, "FULL GLASS + ICE — melts → will it OVERFLOW?" on screen; A/B/C labels by 1.5 s; cutaway clue at 7.4 s; new beat every 2–3 s (cutaway, +9 %, 91.7 %, weight, 100 mL, 109 mL, 9 mL, time-lapse, ice-left counter, brim-full, B ✓, sea-ice question, thank-you). −1: the "still brim-full" hero shot (32.7–36.1 s) is visually plain. |
| Motion / camera | 15 | 15 | Continuous camera moves (orbit/push-in/pull-back), 3 hard cuts only; cube drifts 5°/s and keeps floating at its Archimedes height while it melts and rounds; water line constant; no interpenetration (9.4 mm min clearance). |
| Voice | 10 | 10 | Edge en-US-AndrewNeural +4 %, natural, numbers read correctly ("a hundred and nine", "nine percent"); karaoke 4-word chunks from the real Edge word timings, current word gold; captions y 1388–1476 (safe zone), notes y 1492–1530, nothing in the right 15 % / bottom 20 %. |
| Export | 5 | 5 | see native/export proof. |
| **Total** | **100** | **97** | every category ≥ 95 % of its maximum; 0 critical errors |

Critical errors: 0 (no wrong number, no misleading hook, no clipping/interpenetration, no music, AI label set in the post).
SFX (no music): ice clinks against the glass at 0.05/1.9 s, soft melting crackle + trickle following the real melt rate in the time-lapse, whooshes on the 3 cuts, room tone.
Cover: 1.6 s (question + A/B/C + glass with ice). Caption: ig_caption.txt (question, answer, numbers, assumptions, sources, AI line, follow-up, thank-you, 5 hashtags).
