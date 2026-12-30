# QA — IG-023 "Why don't train wheels need a differential?" (from the real MP4)

File: `videos/ig/2027-01-04_IG-023_train_wheels_cones.mp4` · SHA-256 982cce961bf18c86cf7a912ae6f9d4ae6384c52440bf68b5a4be1679aae89ccb · 72.6 MB
Checked 30.12.2026 ~15:05 Helsinki, run trig_01AKMoadGkds88Xv7QHzeknf 06:13.

## Export evidence (ffprobe / ffmpeg on the MP4)
- video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg 60/1 (CFR), nb_frames 2680, **counted frames 2680** (= 44.667 s × 60)
- audio: AAC LC, 48 kHz, stereo, 44.666 s
- loudness (ebur128): **−14.1 LUFS integrated, true peak −1.4 dBTP**
- freezedetect (n 0.001, d 0.5 s): 0 events · blackdetect (d 0.3 s): 0 events
- encoded from the raw PNG frames by composite.py (rawvideo pipe at 1080×1920, `-r 60`, no scale / fps / interpolation filter)

## Native proof (qa_frames.py on the rendered PNGs, $TC/fr)
`frames 2680, bad 0, extra 0, all 1080x1920 PNG` — contiguous f_0000 … f_2679, every file decodes fully.
Adjacent-frame difference over the whole timeline: mean 4.59, min 0.241 (frame 826, slow crane hold), frames < 0.15: 0 → no duplicate/frozen frames.
Raw frame parts committed: parts/raw_p0…p4.mp4 (600-frame blocks).

## Stills checked (qa/, phone size and 100 %)
still_0.0 (frame 0: wheelset already rolling, camera already moving, hook text ONE SOLID AXLE / TOGETHER / HOW DO THEY CURVE?), still_0.5, still_2.0 (solid AXLE tag), still_17.8 (section: cone line + 1:20 + FATTER near the flange), still_29.0 (OUTER 460.3 / INNER 459.7 mm, per-turn card), still_39.0 (answer C + follow-up). Full-length contact sheet every 2 s checked (22 frames): no empty/dark frame, all text inside y 250–1500 and x ≤ 900, captions never covered.

## Scores (capped at the category maximum, evidence above / in README)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | every number recomputed (calc.py → calc_out.txt): 1.5 m per km, y = 6.90 mm, 460.345/459.655 mm, 2.8924/2.8881 m per turn, ratio 1.0015011 = (R+b)/(R−b); assumptions on screen (ideal cones, pure rolling, R = 1 000 m, path ×20, tighter curve = model) and in the caption; myth-free (flange role on tight curves stated). −1: idealised 1:20 cone vs real curved profiles (noted on screen) |
| 3D / material / light | 24/25 | real Cycles geometry: revolved wheel profile with flange, hub, web, axle seats, axle boxes; canted 60 kg/m-like rails with crown/gauge corner; concrete sleepers, pads, clips; ~330 k real ballast stones; matte/semi-matte (0.42–0.75); soft sun + sky + camera fill, no clipped highlights; true planar section at the axle plane (gold/grey cut faces). −1: wheel web plain, far ground simple |
| Hook / story | 19/20 | frame 0 moving with the 3-line question; question complete by 4.7 s, A/B/C by 13.5 s; first clue (outer rail longer) at 6–9 s; visible proof (section + contact moving + radii lines + NO SLIP); answer, follow-up ("cones the other way?"), thank-you. −1: 2 s exterior macro before the section is slower |
| Motion / camera | 15/15 | wheelset pose from pose(): rolling spin = s/r0, shift and roll from the two rolling radii (no rail interpenetration; flange stops at the computed contact shift 9.8 mm), straight cuts only on line starts, smooth camera ramps, 0 frozen frames |
| Voice | 10/10 | Edge TTS en-US-AndrewNeural +8 %, numbers read correctly ("four hundred sixty point three"), karaoke from the real word timings (voice/v*/w.json), exact-word anchors for A/B/C/No/So |
| Export | 5/5 | see export evidence |
| **Total** | **97/100** | 0 critical errors |

Caption ≤ 5 hashtags, "AI-generated 3D animation & AI narration" line, AI label (isAiGenerated true). Duplicate check: car differential (posted 27.12) is a different mechanism; no train-wheel video in POSTED.md. Cost €0.
