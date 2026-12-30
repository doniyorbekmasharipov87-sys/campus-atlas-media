# QA — IG-024 "How does a tiny ball control the ink in a ballpoint pen?" (from the real MP4)

File: videos/ig/2027-01-05_IG-024_ballpoint_ball_valve.mp4 · SHA-256 b2d24bb7eccac4e81d5d45f070a936450e44918de6a5a868c5b94075a09da512 · 20 353 048 bytes. Checked 30.12.2026 20:05–20:20 Helsinki.

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg_frame_rate 60/1 (CFR), nb_frames 2504, `-count_frames` read 2504 → 41.733 s (= 2504 / 60).
- Audio: AAC LC, 48 kHz, stereo, 41.733 s.
- Loudness (ebur128): integrated −14.0 LUFS, true peak −1.4 dBFS, LRA 2.4 LU.
- freezedetect (n = 0.001, d = 0.5 s) and blackdetect (d = 0.3 s): no events.
- Encoded straight from the rendered PNGs (rawvideo pipe, no scale/fps filter; composite.py `video`).

## Native proof (qa_frames.py on the 2504 rendered Cycles PNGs) — qa/qa_frames_out.txt
`frames 2504, bad 0, extra 0, all 1080x1920 PNG` (frame numbers 0–2503 contiguous, every PNG decodes fully, Blender Cycles 5.3.1, 2 spp + OIDN).
Adjacent-frame difference (270×480 grey, whole timeline): mean 0.53, min 0.021 (frame 2482), 0 pairs < 0.02.
- First full pass (07:55–16:29) had real camera holds at the keyframes (min 0.000–0.003 at 10.6 s, 13.8 s, 16.2 s, 27.4 s, 29.6 s, 34.2 s and a stalled end shot 37.5–41.7 s). Fixed: an orbit drift (12°/s at each key, zero outside ±0.55–0.75 s) keeps the camera moving through every key, and the pen turns slowly about its axis in the end shot; the 1070 affected frames were re-rendered (16:33–20:02).
- Note: 681 adjacent pairs are still below 0.15 (the IG-022 threshold): these are smooth slow moves over large flat matte surfaces (paper, brass cut face, plain backdrop) where a few px of motion changes little of the frame; each of them has camera and/or ball motion by construction (motion.py), and none is a hold (min 0.021, freezedetect clean).

## Stills (phone size) — qa/still_f0.jpg (0.0 s hook), qa/still_f1252.jpg (20.9 s rolling + counter), qa/still_f2503.jpg (41.7 s end), qa/full_length_every_2s.jpg (whole video, 1 frame / 2 s), qa/trial_0_45_89.jpg (90-frame trial), preview/ (4 stills shown before the full render).

## Scores (each capped at its maximum)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | 1.0 mm ball (standard size; range 0.28–1.6 mm), tungsten carbide in a brass socket (Wikipedia "Ballpoint pen", "Bic Cristal"), ball seals the ink from air so it does not dry, thick ink + right socket fit = no leak, gravity feed → most ballpoints fail upside down (Wikipedia; HowStuffWorks); π × 1.0 mm = 3.14 mm per turn → 3.18 ≈ 3.2 turns/cm (calc.py → calc_out.txt); the on-screen counter is the integrated motion (3.2 mm ↔ 1.0 turn checked on frame 1220). Honesty notes on screen: "cutaway model · ink film shown thicker", "teal dots = markers (illustrative)", "slowed ×5". −1: rim/socket proportions are a model (no measured part drawing); "air can't reach the ink" is simplified (the reservoir is vented at its top end, the ball seals the tip). |
| 3D / material / light | 24/25 | real Cycles models in mm: generic hexagonal stick pen (no brand) with round cone, end plug, refill tube, lathe-built brass tip with spherical seat, ink channel and rolled-in rim (inner r 0.444 mm < ball r 0.5 mm), ink paste column touching the ball, 1.0 mm carbide ball, ruled paper with fibre bump and the ink line laid exactly behind the contact point; separate cut-face materials; roughness 0.32 (polished carbide) – 0.70, soft warm key / cool fill / rim, AgX, palette #E8E8E3 / #34495E / #328F83 / #D8A34A / #B94B42. Seamless full pen while the cutaway is closed (no shading seam). −1: the end shot background is plain (wall/desk/paper bands) and the brass cut faces read flat. |
| Hook / story | 19/20 | frame 0: pen already writing at 22 mm/s, question "Why doesn't a pen LEAK — or DRY OUT?" on screen from frame 0, voice at 0.1 s; A/B at 5.0 / 7.3 s; push-in to the ball (gold ring) at 8.3 s; new beat every ≤ 3 s (cutaway slides open → 1.0 mm carbide ball → brass socket → rim → ink paste → rolling + live counter → 1 turn = π × 1 mm card → ink film → STOP → plug → paste → air blocked → answer → cutaway closes → pen lifts and turns tip-up → follow-up "why does it quit UPSIDE DOWN?" → thank-you + like/follow). −1: the first visual clue (ball ring) arrives at 8.3 s, just after the 8 s target. |
| Motion / camera | 15/15 | ball rolls without slipping (rotation integrated per frame from the path: axis = z × v, angle = ds / r), ink line revealed exactly up to the contact point; lip lowest point 45 µm above the paper at the 60° tilt (no contact), front halves slide in the cut plane away from the back halves (no interpenetration), cone outer radius clears the refill tube; camera always moving (fix above), smooth push-ins/orbits, no cuts; pen lift/flip with smootherstep, ball turns with the pen. |
| Voice | 10/10 | Edge TTS en-US-AndrewNeural +8 %, 7 lines, word timings (voice/v*/w.json) drive the karaoke captions word by word and every on-screen beat; "one-millimetre", "tungsten carbide", "centimetre" pronounced correctly. |
| Export | 5/5 | see export evidence above. |
| **Total** | **97/100** | 0 critical errors. |

Caption ≤ 5 hashtags (5) + "AI-generated 3D animation & AI narration"; isAiGenerated true; duplicate check: no ballpoint topic in POSTED.md (IG-028 click pen is a different mechanism, still TODO); €0.
Render: pass 1 2504 frames 07:54:43–16:28:45 (8 h 34 min, 12.3 s/frame), pass 2 1070 frames 16:33–20:02:17 (3 h 29 min, 11.7 s/frame); 2-core cloud CPU, Blender 5.3.1 Cycles CPU.
