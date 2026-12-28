# IG-013 QA — "An EMPTY lift going down — why does the motor have to work?"

File: `videos/ig/2026-12-29_IG-013_empty_lift_going_down.mp4` (41 707 939 B, sha256 07d5020ec2c01fd671c89ec2cdcacad4efbf10aa211a6339fb925e36fe3a11b5).
Checked 29 Dec 2026 01:45–01:54 Helsinki from the real MP4 and the raw Cycles frames (18:13 producer run, trig_01AKMoadGkds88Xv7QHzeknf).

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, bt709, **1080×1920**, r_frame_rate = avg_frame_rate = **60/1** (CFR), nb_frames 2643, counted (`-count_frames`) **2643** = 44.05 s × 60.
- Audio: AAC LC, 48 kHz, stereo, 44.05 s.
- Loudness (ebur128): **−14.1 LUFS** integrated, LRA 3.4 LU, true peak **−1.4 dBFS** (≤ −1 dBTP).
- `freezedetect=n=0.001:d=0.5` and `blackdetect=d=0.3`: no events over the whole 44.05 s.
- Encoded by `composite.py video` straight from the PNG frames: no `scale` filter, no `-r`/fps conversion (frame() asserts 1080×1920 for every frame).

## Native proof (qa/native_frames_check.txt, qa_frames.py on $TC/fr)
- 2643 PNG frames f_0000…f_2642, contiguous, **all decode fully, all 1080×1920**, 0 extra, 0 bad.
- Adjacent-frame difference over the whole timeline: mean 1.33, min 0.280 (frame 1255, slow counterweight tracking shot), frames < 0.15: **0** → no frozen/duplicate frames; md5 over all 2643 PNGs: **0 identical**.
- Render: Blender Cycles 5.3.1, 2 spp + OIDN (fast prefilter), 2-core cloud CPU, no GPU. Full pass 28.12 18:46:12 → 29.12 01:44:50 (6 h 59 min wall), 2821 frames rendered incl. 178 answer-shot frames re-rendered with a better camera, mean 8.9 s/frame. Cost €0.

## Stills (qa/, taken from the MP4 at 1080×1920; contact_sheet_phone.jpg = one frame every 2 s at phone size)
- still_0.0.png / still_0.5.png — hook: empty lit car already moving (0.3 m/s at frame 0, camera pulling back), "EMPTY lift going DOWN — does the motor WORK?"
- still_22.5.png — counterweight rising, "+500 kg must go up", red ↑ arrow; still_25.5.png — machine room, sheaves turning, meter "MOTOR DRIVES +4.9 kW", "≈ 5 kW at 1 m/s".
- still_36.8.png — full car (test weights) going down, answer B table; still_44.0.png — last frame: CTA panel, car and counterweight crossing, camera still moving.

## Rubric (owner categories, capped at maximum; total ≤ 100)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | **24** | All numbers recomputed in calc.py (calc_out.txt): CW = 1000 + 50 % × 1000 = 1500 kg (TK Elevator: car + 40–50 % of rated load); unbalance 500 kg; P = 500 × 9.81 × 1.0 = 4.9 kW ≈ 5 kW; full car 2000 > 1500 → motor brakes / regenerates (Otis ReGen "travels down with a heavy load"; ASME). On screen: "3D model", "model: 50 %", "ideal model: no friction, rope mass and losses left out", "model: 500 kg × 9.81 m/s² × 1.0 m/s". The motor (not the mechanical brake) is shown as braking — the brake-caliper highlight was removed for that reason. −1: car mass 1000 kg and 1.0 m/s are model values (stated in caption, not proven for any specific lift); the corner label says "1.0 m/s" during the first 1.2 s while the car is still accelerating. |
| 3D / material / light | 25 | **24** | Native 1080×1920 Cycles; detailed models: cab with cut faces in #D8A34A, ceiling light, handrail, COP, sling + crosshead + guide shoes + rope hitch, T-section rails with brackets, counterweight frame with 14 filler plates, 4 steel ropes with moving helical strands, grooved spoked traction + deflector sheaves, motor with fins, disc brake, bedplate, rope holes in the machine-room floor, 40 test weights with handles. Palette #E8E8E3/#C9CBC7/#D8CFBF/#34495E/#D8A34A/#B94B42/#A3A9AD, roughness 0.45–0.70, soft key/fill/rim following the camera; no black background, no neon, no clipping (checked stills). −1: building walls/floors are plain blocks; the 16–23 s counterweight shot is visually simple. |
| Hook / story | 20 | **19** | Frame 0 moving; question on screen at 0.0 s and spoken 0.12–3.0 s; A/B at 3.3–5.5 s; first clue (ropes → counterweight) at 8.1–12.3 s; visible proof (crossing, +500 kg up, meter +4.9 kW, full car −4.9 kW); answer B with 4-case table; follow-up question + thank-you + like/follow. −1: first clue starts at 8.1 s (guide target ≤ 8 s), 6 s on the counterweight alone. |
| Motion / camera | 15 | **15** | Trapezoid ride profile (0.6 m/s², 1.0 m/s), 1:1 roping: counterweight z = const − car z, both sheaves turn = rope travel / radius in the right direction, rope stripes fixed to the rope's material coordinate; ropes pass through the floor holes; no interpenetration found in 22 contact-sheet frames + 30 inspected stills; cuts only on shot changes; CTA camera keeps moving to the last frame (freezedetect clean). |
| Voice | 10 | **10** | Edge TTS en-US-AndrewNeural +4 %, 8 lines, numbers pronounced as words ("a thousand kilos", "fifteen hundred", "five kilowatts"); karaoke captions from the Edge word timings, one phrase at a time, y 1330–1418, inside the safe zone; no music; motion-synced SFX: machine hum/inverter whine following rope speed and load, regeneration tone while braking, rope/shoe noise, whoosh as the counterweight passes. |
| Export | 5 | **5** | See export + native evidence above. |
| **Total** | 100 | **97** | 0 critical errors. |

Safe zone: all text inside y 250–1500 and x ≤ 900 (right 15 % free). Caption: 5 hashtags, "AI-generated 3D animation & AI narration". Duplicate check: no lift-counterweight Reel in POSTED.md (only the 17.12 "lifts waiting time" trap quiz, a different topic). €0 spent.
