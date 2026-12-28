# IG-010 QA — "Why is there a bend under every sink?" (scored from the real MP4, 28 Dec 2026 ~16:50 Helsinki)

File: `videos/ig/2026-12-28_IG-010/IG-010_sink_bend_water_seal.mp4` (15.1 MB)

## Native proof (from the rendered PNG frames, `qa/native_frames_check.txt`)
- 2424 PNG frames f_0000…f_2423, contiguous, every one decodes fully and is **1080×1920**; 0 bad, 0 extra; 2424 = 60 × 40.4 s.
- Blender Cycles 5.3.1 rendered at 1080×1920 directly (`scene.py … 2 1080x1920`); `composite.py` asserts every frame is 1080×1920 and pipes raw RGB to ffmpeg with no scale / fps filter.
- Adjacent-frame difference over the whole timeline: mean 0.20, min 0.005 (frame 1585, slow camera ease at the start of the time-lapse shot — not a duplicate; every frame differs).

## Export (ffprobe / ebur128 / freezedetect on the MP4)
- h264 High, yuv420p, bt709, 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), nb_frames 2424, duration 40.400 s.
- AAC LC 48 kHz stereo, 40.400 s. Loudness **−14.2 LUFS integrated, true peak −1.5 dBTP**, LRA 2.2 LU.
- freezedetect (n = −60 dB, d = 0.5 s): **clean**; blackdetect (0.2 s): **clean**.
- 1st encode FAILED here (freeze 39.78 s → end: CTA camera eased to a stop) → CTA camera keeps its speed to the end; frames 2227–2423 re-rendered natively; 2nd encode clean.

## Stills checked at phone size (`qa/contact_sheet_phone.jpg`, 0.0 / 0.5 / 2.0 / 3.7 / 16.8 / 20.0 / 25.8 / 30.6 / 38.0 / 40.3 s)
- Hook `qa/still_hook_0.5s.png` · mechanism `qa/still_mechanism_16.8s.png` · answer `qa/still_answer_25.8s.png` · end `qa/still_end_40.3s.png`.
- Frame 0: bright, cut-away sink and trap, water already flowing (teal flow markers moving), camera already moving, question on screen.
- All text inside y 250–1500 px, left of the right 15 % (x < 918); captions 56 px bold; key words in #D8A34A / #328F83 / #B94B42.

## Scores (each capped at its maximum; evidence above and below)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | **24/25** | Seal 2–4 in (5–10 cm) = IPC §1002.4 (ICC overview); trap seal keeps sewer gas out, unused drains lose the seal by evaporation, fix = pour water (County of Brant); model seal 7.0 cm recomputed in calc.py (weir 0.4825, dip 0.4125). No evaporation time claimed; sewer air labelled "illustration", comparison and time-lapse labelled. −1: "a trap can also catch a dropped ring" is common plumbing knowledge without a dedicated source in the ledger (worded as "can", shown as a bonus). |
| 3D / material / light | **24/25** | Real-size 1 ½-inch chrome P-trap (40/35 mm) with three slip nuts, drain flange and body, PVC stack + tee, elliptic ceramic basin, stone counter, chrome faucet; consistent cutaway on one plane with #D8A34A wall sections; roughness 0.45–0.70 (water 0.12 = physical); soft key/fill/rim, no clipped highlights, palette background. −1: water is a clean section-view volume (little surface detail); lower part of the frame is plain wall in close shots. |
| Hook / story | **19/20** | Moving at frame 0; spoken + on-screen question by 1.7 s; A/B by 3.4 s with the ring drop as the first clue (3.1 s); new beat every 2–3 s; visible proof (water stays, air blocked, straight-pipe comparison, evaporation → seal open → refill); answer B, follow-up toilet question, thank-you + like/follow. −1: middle section (13–18 s) is mostly one shot. |
| Motion / camera | **15/15** | Levels from a damped U-tube model (T = 0.67 s); ring free-falls, then sinks at 0.3 m/s along the outer wall and rests at the bottom; streams follow g; no interpenetration seen in the checked stills; smooth explanatory camera, hard cuts only at the comparison / time-lapse / CTA. |
| Voice | **10/10** | Edge TTS en-US-AndrewNeural +4 %, 9 lines; karaoke from the TTS word boundaries (word-for-word); numbers on screen = voice = caption ("five to ten centimetres" / 5–10 cm). |
| Export | **5/5** | see Export. |
| **Total** | **97/100** | 0 critical errors. |

## Other checks
- No music; SFX motion-synced: running tap + drain flow follow the valve and the flow, gurgle when the flow ends, drips, ring clink on the flange / plop / tink in the U, soft air hiss while the puffs move, refill.
- Caption: question, answer, numbers, assumptions, sources, "AI-generated 3D animation & AI narration", thank-you, 5 hashtags. AI label on (isAiGenerated true).
- Duplicate check: no sink / trap topic in POSTED.md. Cost €0.
