# IG-027 QA — "The lighter weight wins the see-saw — why?" (scored from the real MP4, 30.12.2026 19:40 Helsinki)

File: `videos/ig/2027-01-05_IG-027/IG-027_lighter_weight_wins_seesaw.mp4` (SHA-256 prefix 61f6a274fd0a84e6, 13.8 MB)

## Export evidence (ffprobe / ffmpeg on the MP4)
- h264 High, yuv420p, bt709, progressive, 1080×1920, r_frame_rate 60/1 = avg_frame_rate 60/1 (CFR), nb_frames 2398, duration 39.967 s (2398 / 60 = 39.967 ✓)
- AAC LC 48 kHz stereo; EBU R128 integrated −14.0 LUFS, true peak −1.3 dBTP (≤ −1 ✓), LRA 2.2 LU
- freezedetect (n=0.001, d=1 s): 0 events · blackdetect (d=0.3 s): 0 events
- Native proof (`qa/native_proof.txt`, qa_frames.py on the rendered PNGs): 2398 frames f_0000…f_2397 contiguous, 0 broken, 0 extra, every PNG decodes fully at 1080×1920; MP4 encoded straight from those frames (rawvideo pipe, no scale/fps filter). Adjacent-frame diff min 0.042 (> 0, never identical; low values = slow, smooth camera on a calm bright scene).
- Raw native frames committed as `parts/raw_p0…p3.mp4` (for resuming).

## Stills (qa/, phone size 540×960)
still_0.0s (hook, weights swinging + push-in, question on screen) · still_0.5s · still_2.0s · still_8.5s (pin out, light side down, LIGHT SIDE WINS) · still_20.0s (weight × distance 20 vs 30) · still_29.8s (1 kg at 22 cm tips, readout) · still_39.0s (door-handle question + thank-you). Full-length contact sheet (every 2 s) checked: no jumps, no text under the IG buttons (all text x ≤ 900, y 250–1500).

## Scores (each capped at its maximum, evidence above / in README.md)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | calc.py: 2×10 = 20 kg·cm (1.962 N·m) vs 1×30 = 30 kg·cm (2.943 N·m); balance at 20.0 cm; 22 cm tips; τ = rF sin θ and seesaw example from OpenStax College Physics 2e §9.2 (opened 30.12); model assumptions on screen (pivot at centroid, hanging weights, g = 9.81, replay slowed ×4) and in caption. −1: weight swing amplitudes after the stop are illustrative, not simulated. |
| 3D / material / light | 24/25 | detailed lab lever: oak beam with 1 cm scale + numbers, stirrup slot, steel fork, axle nuts, brass lock pin with ring, rubber stop pads, OIML-style brass hook weights with knob/neck; matte/semi-matte (0.42–0.70), soft 3-point light (lights hidden from camera, no hotspot), palette background #E8E8E3/#D8CFBF, no clipping. −1: the upper wall area is plain in the wide shots. |
| Hook / story | 19/20 | frame 0 already moving (2 kg still swinging, camera push-in) with "2 kg vs 1 kg — Which side goes DOWN?" on screen at 0.0 s; A/B by 4–7 s; proof (pin pulled) at 8.3 s; replay ×4, distance, weight × distance, balance test, answer, follow-up door-handle question, warm thank-you. −1: the spoken question ends at 3.0 s (text carries it from 0 s). |
| Motion / camera | 15/15 | beam angle from θ = ½αt² with α = τ/I (7.46 rad/s², 0.216 s to the 10° stop; 2.18 rad/s² at 22 cm), rubber-pad contact height computed for the exact 10° underside, small damped rebound; pin fully out before every release; stirrups stay vertical (hanging) while the beam tilts; no interpenetration (pads at ±5.8 cm, stirrups at −10/+20…30 cm); explanatory cameras only (push-in, front, 3/4, macro replay, flat front for distances). |
| Voice | 10/10 | Edge TTS en-US-AndrewNeural +8 %, all numbers pronounced correctly ("2 kilograms", "10 is 20", "3,000"→ not used), karaoke from the real word boundaries (merged "10 is 20" boundaries split evenly), no music, SFX synced: pin slide tick, pad thud + stirrup clink at both hits, deeper thud on the ×4 replay, slide rumble while the 1 kg moves, soft cut whooshes. |
| Export | 5/5 | see export evidence. |
| **Total** | **97/100** | 0 critical errors. |

Duplicate check: no lever/see-saw/torque topic in POSTED.md (Instagram or YouTube). Cost €0 (Blender, Edge TTS, FFmpeg). AI label on.
