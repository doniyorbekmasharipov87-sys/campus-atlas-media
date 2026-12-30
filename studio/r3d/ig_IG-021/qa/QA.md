# IG-021 QA — The escalator climbs — why don't the steps tilt?

Scored from the real MP4 `videos/ig/2027-01-04_IG-021_escalator_steps_stay_level.mp4` (SHA-256 bf2b3c8774538a920484cad602e762cc88cf495821c73bd14768fd9687790362, 63.9 MB), 30 Dec 2026 07:50 Helsinki, run trig_01AKMoadGkds88Xv7QHzeknf 00:13.

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg_frame_rate 60/1 (CFR), nb_frames 2668, counted frames (-count_frames) 2668, duration 44.4667 s = 2668 / 60.
- Audio: AAC LC, 48 kHz, stereo, 44.466 s.
- Loudness (ebur128, true peak): I −14.2 LUFS, LRA 1.8 LU, true peak −1.1 dBTP (≤ −1).
- freezedetect (n 0.001, d 0.5) and blackdetect (d 0.3): 0 events.
- Bitrate 11.5 Mb/s (ABR 11M, maxrate 16M) so the file stays under GitHub's 100 MB limit.

## Native proof (the rendered PNG frames themselves, qa_frames.py → native_proof.txt)
- 2668 PNG frames f_0000…f_2667, contiguous, every one decodes fully, every one 1080×1920, 0 extra frames; count = 60 × 44.4667 s.
- Rendered by Blender Cycles 5.3.1 at 1080×1920 (front views 1 spp, cutaway side views 2 spp, OpenImageDenoise); composite.py asserts 1080×1920 for every frame and pipes RGB at -s 1080x1920 -r 60 with no scale/fps filter.
- Adjacent-frame difference over the whole timeline: mean 2.42, minimum 0.984 (frame 1934, a camera cut boundary area), 0 frames below 0.15 → no frozen or duplicated frames (the escalator moves at 0.5 m/s in every frame).

## Stills checked at phone size (qa/still_*.jpg, contact_sheet_1fps.jpg = one frame per second of the whole MP4)
- 0.0 s: escalator already moving, mug on a step, "It climbs 30° but every step stays LEVEL?" in the safe zone; bright neutral studio, no black frame.
- 0.5 s / 2.0 s: karaoke caption active; mug rising; at 2.65 s the "coffee: still flat" clue tag.
- 17.4 s (mechanism): cutaway side view riding with one step: teal chain wheels on track 1, gold trailer wheels on track 2, "CHAIN pulls", "track 1", "track 2" tags.
- 22.2 s: "2 tracks PARALLEL · same wheel gap → tilt 0°", horizontal gold bars between every visible step's wheel pairs.
- 25.8 s: top transition, the two tracks converge ("gap 17 cm" → "gap 0 → flat"), steps line up flat.
- 33.2 s: under the top floor, steps turning over around the drive sprocket and returning upside down.
- 44.4 s: answer + follow-up card "why can't it climb at 60°?", thank-you, heart, like & follow.

## Rubric (owner categories, PB 21.12 / IG/GUIDE.md §10; each capped at its maximum)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | 40 cm step pitch (KONE: 3 flat steps = 1200 mm), 40 × sin 30° = 20 cm (calc_out.txt), EN 115-1 30° / 35° (≤ 6 m, ≤ 0.5 m/s) and ≥ 2 flat steps quoted from the KONE planning guide; two wheel sets on two tracks, level steps, tracks level off at the landings quoted from HowStuffWorks; 0.5 m/s real speed labelled; model labels "MODEL · generic escalator", "CUTAWAY", "simplified generic design · real escalators vary". −1: the 17 cm track gap and the turnaround details are of this generic model (labelled as simplified, not measured on a real escalator). |
| 3D / material / light | 24/25 | Real Cycles geometry: 55 grooved cast steps (111 ribs, cleated curved risers, yellow demarcation), side yokes, axles, 220 wheels with hubs, roller chain (3 links per step), 24-tooth sprockets, tracks, glass balustrades, moving handrails, combs; matte/semi-matte (roughness 0.45–0.70, glass 0), owner palette (teal #328F83 motion track, gold #D8A34A important track, dark blue #34495E, steel #A3A9AD, neutral #E8E8E3), 3-point soft light, no clipping. −1: the hook mug is small on a phone and the turnaround shot leaves the lower third as plain studio wall. |
| Hook / story | 19/20 | Moving at frame 0, question on screen and spoken by 2 s, clue (coffee stays flat) at 2.65 s, A/B/C prediction 4.2–10 s, side panel removed at 11.2 s, visible proof (parallel tracks, constant wheel bar, tracks converging, steps flatten), answer B at 35.9 s, follow-up "why can't an escalator climb at 60°?", warm thank-you + like/follow. −1: the hook relies on a known everyday sight rather than a surprising image. |
| Motion / camera | 15/15 | All motion from motion.py: steps placed exactly on the chain path, tread exactly level on the working run, wheels rolling (angle = s / r), chain links on the path, sprocket teeth phase-locked to the rollers; check_geom.py: neighbouring steps overlap ≤ 1 mm (flush contact) over 600 times × 55 steps, nothing above the floor plates; cameras on smoothed ramps, cuts only at voice-line boundaries; no jumps, no frozen frames. |
| Voice | 10/10 | Edge TTS en-US-AndrewNeural (+12 %), clear numbers ("thirty degrees", "forty centimetres", "twenty centimetres", "sixty degrees"); karaoke captions from the Edge word boundaries, every word in sync; no music; SFX synced (drive rumble, wheel ticks once per 0.8 s step pitch, comb clacks at the landing shots, sprocket ticks every 0.27 s, panel clank at the cut). |
| Export | 5/5 | See export evidence above (1080×1920, 60/1 CFR, 2668 frames = 44.47 s × 60, H.264 yuv420p, AAC 48 kHz, −14.2 LUFS, −1.1 dBTP, freeze/black 0). |
| **Total** | **97/100** | every category ≥ 95 % of its maximum; 0 critical errors |

Critical-error check: no wrong number, no misleading claim, no brand/logo, no unsafe advice, no music, safe-zone text (y 250–1476, clear of the right 15 % except for short tags), AI label on in Metricool, "AI-generated 3D animation & AI narration" in the caption, ≤ 5 hashtags, duplicate check done (POSTED.md has no escalator), €0 spent.

## Render record
Frames 2668 (+ 68 frames of the turnaround shot re-rendered after a camera fix), Cycles CPU, 2-core cloud server; wall clock 01:09 → 07:34 Helsinki (6 h 25 min) ≈ 8.4 s per rendered frame (front views ≈ 6.5 s at 1 spp, side views ≈ 11 s at 2 spp); composite + encode 3 min; cost €0.
