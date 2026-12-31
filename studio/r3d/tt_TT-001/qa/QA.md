# QA — TT-001 "Helsinkida Yangi yil kechasi uyga qanday qaytasiz?" (from the real MP4)

File: `videos/tiktok/2026-12-31_TT-001_yangi_yil_metro.mp4` · SHA-256 1f203698db2aeed552ac6c79da23cb2d397903a7790214585acaa843a0c08a21 · 79.0 MB
Checked 31.12.2026 ~02:40 Helsinki, run trig_01AKMoadGkds88Xv7QHzeknf 18:13 (30.12).

## Export evidence (ffprobe / ffmpeg on the MP4)
- video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg 60/1 (CFR), nb_frames 3477, **counted frames 3477** (= 57.95 s × 60)
- audio: AAC LC, 48 kHz, stereo, 57.95 s
- loudness (ebur128): **−14.1 LUFS integrated, true peak −1.5 dBTP**
- freezedetect (n 0.001, d 0.5 s): 0 events · blackdetect (d 0.3 s): 0 events
- encoded from the raw PNG frames by composite.py (rawvideo pipe at 1080×1920, `-r 60`, no scale / fps / interpolation filter; the sandbox ran x264 veryfast CRF 15)
- length 57.95 s (TT/GUIDE 50–60 s ✓)

## Native proof (qa_frames.py on the rendered PNGs, $TC/fr)
`frames 3477, bad 0, extra 0, all 1080x1920 PNG` — contiguous f_0000 … f_3476, every file decodes fully.
Adjacent-frame difference over the whole timeline: mean 1.13, min 0.103 (frame 1144); 6 frames < 0.15 (351, 1144, 1145, 1713, 1714, 1716) = the first/last frames of slow camera ease-ins at shot starts, fireworks/snow/second hand still moving (none identical; ffmpeg freezedetect 0).

## Stills checked (qa/, phone size and 100 %)
still_0 (frame 0: fireworks already bursting, camera already moving, "31-DEKABR · 00:00 / YANGI YIL KECHASI / uyga qanday qaytasiz?"), still_0.5, still_6.5 (puzzle, train headlights approaching), still_14.8 (C ✓ 01:00 dan keyin, train braking), still_21/22.8/26 (info screen fully in frame: 01.36 Kivenlahti · 01.38 Mellunmäki · 01.46 Vuosaari, pills synced to the words), still_29.5 (clock macro, har 15 daqiqada), still_37.8 (commuter train, oxirgi P 03.48), still_41.5 (1-yanvar yakshanba jadvali), still_52/56.5/57.9 (question, share line, thank-you, like/follow). Contact sheet every 3 s + 1.5 s sheet of the info-screen shot checked: all text inside y 250–1500 and x ≤ 900, captions never covered, no empty/dark frame.
Fix made after the first full pass: the info screen was cut at the left edge at the end of the push-in → shot re-framed and frames 1143–1714 re-rendered (old frames kept outside the repo).

## Scores (capped at the category maximum, evidence above / in README)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | every time/rule from HSL's official 31.12.2026 page (README ledger S1, cross-check S2): ~2 h longer, 01.36/01.38/01.46 from Rautatientori, 15-min interval, extra I/P trains, last P 03.48, 1 Jan Sunday service; nothing unsourced (no ticket/tram/bus claims). −1: the 3D station is a generic elevated platform (labelled "3D illyustratsiya: umumiy metro bekati"), the info screen shows Rautatientori times |
| 3D / material / light | 24/25 | real Cycles geometry: tiled island platform with edge band + warning line, canopy, steel columns, LED strips, benches, railing, hanging info screen and station clock (ticks, three hands), two tracks with sleepers/rails/covered third rail, viaduct with piers, 4-car metro with doors, bogies, roof gear, cab with headlights and destination display, commuter train, city with lit windows, streets, lamps, spruces, procedural fireworks, snowfall; matte/semi-matte 0.45–0.70; warm canopy light + cool night sky (deep blue-grey, never black). −1: train windows are a lit-interior gradient (no modelled seats), buildings are simple blocks |
| Hook / story | 19/20 | frame 0 moving with fireworks + 3-line question; spoken question done by 3.1 s, puzzle A/B/C by 12.4 s, answer at 14.5 s, then the useful numbers, practical tip (check hsl.fi), follow-up question, share line, thank-you. −1: the spoken hook needs 3.1 s |
| Motion / camera | 15/15 | metro brakes at 1.0 m/s² from 16 m/s to a stop, doors slide 0.62 m open/closed, leaves at 0.9 m/s²; commuter train 20 m/s; fireworks with drag + gravity (2.6 s life); clock hands from the story time (15-min time-lapse); smooth camera ramps, cuts only at voice-line starts, 0 frozen frames |
| Voice | 10/10 | Edge TTS uz-UZ-MadinaNeural, rate +0 % (owner-approved voice), Latin Uzbek, numbers written as words ("bir-u o'ttiz oltida", "uch-u qirq sakkizda"); Edge returned word boundaries for every word of all 16 lines → karaoke from the real timings (voice/v*/w.json); no music; SFX ~12–25 dB under the voice |
| Export | 5/5 | see export evidence |
| **Total** | **97/100** | 0 critical errors |

Caption: hook question, answer, the times, source (HSL), "AI ovoz · 3D illyustratsiya", share line, thank-you, 5 hashtags; `isAigc` true. Duplicate check: no New Year transport video in POSTED.md / TT register. Cost €0.
