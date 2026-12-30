# QA — IG-022 "23 people: is a shared birthday more likely than not?" (from the real MP4)

File: videos/ig/2027-01-04_IG-022_shared_birthday_23_people.mp4 · SHA-256 14ac3920d43bfd896f4765976efde710e7f6cd59820ff0935245ca5fbe9025bd · 37 151 356 bytes. Checked 30.12.2026 06:28–06:40 Helsinki.

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg_frame_rate 60/1 (CFR), nb_frames 2419, `-count_frames` read 2419 → 40.317 s (= 2419 / 60).
- Audio: AAC LC, 48 kHz, stereo, 40.316 s.
- Loudness (ebur128): integrated −14.1 LUFS, true peak −1.5 dBFS, LRA 2.7 LU.
- freezedetect (n = 0.001, d = 0.5 s) and blackdetect (d = 0.3 s): no events.
- Encoded straight from the rendered PNGs (rawvideo pipe, no scale/fps filter; composite.py `video`).

## Native proof (qa_frames.py on the 2419 rendered Cycles PNGs) — qa/qa_frames_out.txt
`frames 2419, bad 0, extra 0, all 1080x1920 PNG` · `adjacent diff mean 0.80, min 0.179 at 875, frames < 0.15: 0` (frame numbers 0–2418 contiguous, every PNG decodes fully). The first full pass had 156 near-identical frames (1393–1548, static macro hold) → fixed with a slow macro orbit/push and frames 1346–1604 re-rendered; re-check 0.

## Stills (phone size) — qa/still_f0.jpg (0.0 s hook), qa/still_f1210.jpg (20.2 s calendar), qa/still_f2418.jpg (40.3 s end), qa/full_length_every_2s.jpg (whole video, 1 frame / 2 s), qa/trial_0_45_89.jpg (90-frame trial)

## Scores (each capped at its maximum)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | all numbers recomputed in calc.py (calc_out.txt): 50.73 %, 253 pairs, 70.63 %, 97.04 %, 99.01 % (57), 253 others for "your" birthday (252.65 → 253), 365/2 = 182.5; gauge values = exact p(n) after every marble; assumptions on screen ("365 equally likely days, 29 Feb ignored · marbles = one random example") and in the caption; 3 sources (Wikipedia "Birthday problem", Scientific American, HMC Math Fun Facts). −1: the 3 mm cords are an illustration of pairs (not a measurement). |
| 3D / material / light | 24/25 | real Cycles models: 23 lathe-built stoneware mugs with handles set into the wall and coffee surface, brass pins, flat-sawn oak desk, beech day tray with 365 recessed cells and walnut plugs for non-existing days (incl. 29–31 Feb), engraved month/day labels, walnut gauge with gold bar and teal ½ inlay, ceramic marbles; roughness 0.42–0.70, soft warm key / cool fill / rim, no clipping (AgX), palette #E8E8E3 / #328F83 / #D8A34A / #34495E. −1: the gold gauge bar reads paler than #D8A34A under AgX; the hook frame centre is empty until the web grows. |
| Hook / story | 19/20 | frame 0: camera already orbiting, question "23 people. Do two share a BIRTHDAY?" on screen from frame 0, voice at 0.1 s; A/B by 3.5–6 s; clue (first pair thread) at 2.5 s; new beat every ≤ 3 s (pairs count → 253 web → cut to calendar → marbles + live % → MATCH macro → 50.7 % → 30/50 people → web retracts → gold "your" threads → follow-up "Why so many?" → thank-you). −1: frame-0 motion is camera only. |
| Motion / camera | 15/15 | marbles fall 0.30 m under g = 9.81 m/s² (t = 0.247 s) with 2 damped bounces (e = 0.30), SFX on the same times; marble 23 rests against the cell wall on marble 19 (computed contact, centre 2.5 mm off-axis, +16.8 mm); threads run pin to pin inside r = 0.475 m, mugs start at r = 0.519 m → no thread touches a mug; cords sit at 12.8–15.0 mm heights (sub-pixel crossings only); camera orbits / push-ins with smootherstep, 2 straight cuts on voice boundaries; no frozen frame (min adjacent diff 0.179). |
| Voice | 10/10 | Edge TTS en-US-AndrewNeural +8 %, 8 lines, word timings (voice/v*/w.json) drive the karaoke captions word by word and every on-screen beat; numbers pronounced correctly ("twenty-three", "two hundred and fifty-three", "fifty point seven percent"). |
| Export | 5/5 | see export evidence above. |
| **Total** | **97/100** | 0 critical errors. |

Caption ≤ 5 hashtags (5) + "AI-generated 3D animation & AI narration"; isAiGenerated true; duplicate check: no birthday topic in POSTED.md; €0.
