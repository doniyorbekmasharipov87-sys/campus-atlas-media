# QA — TT-004 "Ohjaamo: yoshlar uchun bepul maslahat" (from the real MP4)

File: `videos/tiktok/2027-01-01_TT-004_ohjaamo_bepul_maslahat.mp4` · SHA-256 74d47782e384a7d3ca89cc7a771bee6878a2bd6dcc3c259eb8e3edf06ce18306 · 29.7 MB
Checked 31.12.2026 ~15:15 Helsinki, run trig_01AKMoadGkds88Xv7QHzeknf 06:13.

## Export evidence (ffprobe / ffmpeg on the MP4)
- video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg 60/1 (CFR), nb_frames 3526, **counted frames 3526** (= 58.77 s × 60)
- audio: AAC LC, 48 kHz, stereo, 58.77 s
- loudness (ebur128): **−14.0 LUFS integrated, true peak −1.5 dBTP** (two-pass linear loudnorm)
- freezedetect (n 0.001, d 0.5 s): 0 events · blackdetect (d 0.3 s): 0 events
- encoded from the raw PNG frames by composite.py (rawvideo pipe at 1080×1920, `-r 60`, no scale / fps / interpolation filter; x264 veryfast CRF 16)
- length 58.77 s (TT/GUIDE 50–60 s ✓)

## Native proof (qa_frames.py on the rendered PNGs, $TC/fr)
`frames 3526, bad 0, extra 0, all 1080x1920 PNG` — contiguous f_0000 … f_3525, every file decodes fully.
Adjacent-frame difference over the whole timeline: mean 0.84, min 0.075 (frame 185), 0 identical pairs; 45 frames < 0.15 in 5 short runs (185–198, 648, 1081–1086, 1563–1576, 1826–1835) = the first ~0.2 s of shots that open on a calm, low-texture view while the camera is already moving (camera displacement > 0 on every frame, checked from motion.cam) and the next prop is about to fall in.
Fixes made after own QA of the first full pass (old frames discarded): props rose THROUGH the table top (clipping) → all props now drop in from above the frame / lift away (frames 184+ re-rendered); A/B plinths stayed floating in view → lift fully out of frame (640–830); side-on pass of the doorway wall → pull-back move (1166–1282); finale crane showed the window-head underside as a black band and the floor → low dolly along the table (2961+); camera eased to a stop at every cut (208 near-hold frames) → camera keeps 40 % speed through cuts (1015 frames re-rendered). Overlay: grey "29" was dark-on-dark before it lit, the 0 € panel hid the OHJAAMO sign as the door opened → fixed.

## Stills checked (qa/, phone size and 100 %)
still_0 (frame 0: forms already swirling, "QAYERDAN boshlash kerak?"), 0.5, 6.5 (TOPISHMOQ, A/B/C plinths with calendar + coins), 11.8 (C ✓ hech narsa, A/B lifting away), 15.5 (15–29 yosh, ruler + pawn), 19.5 (0 € coin), 20.9 (door open, OHJAAMO sign clear), 23.5 (specialist plates), 28.5 (passport + YASHASH RUXSATI card), 32 (FI/SV/EN bubbles), 36.8 (map, pin on Itäkeskus/Itis), 40.6 (clock 12:00, day tiles), 43.8 (Vantaa/Tampere/Turku signs), 47.6 (two pawns on the first step), 51/55/58.7 (question, share line, thank-you, like/follow over the table dolly). All text inside y 250–1500 and x ≤ 900, captions never covered, no empty/dark frame.

## Scores (capped at the category maximum, evidence above / in README)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | every fact from official City of Helsinki pages (README S1/S2/S3: 15–29, free, no appointment, specialists, residence-permit/immigration advice, FI/SV/EN, Itis Itäkatu 1–7 2nd floor, Mon–Fri 12–16, holiday hours) + municipal pages for Vantaa/Tampere/Turku (S4–S6) + S7 for "next to Itäkeskus metro"; "not a guarantee" caution kept. −1: the map tile is a schematic illustration (labelled), and the specialist list is simplified to four roles |
| 3D / material / light | 24/25 | real Cycles geometry: birch table with grain, oak plinths with engraved letters, desk calendar with rings, gold/silver coin stack, model doorway with hinged leaf/handle/glass and lit interior, ruler with ticks, turned-wood pawns (lathe), embossed 0 € coin, desk plates, passport with hinged cover + pages, ID card, speech bubbles, map tile with blocks/metro line/stations/Itis block/pin, desk clock with three-part hands, day tiles, steps; room with daylight window, snowy blocks and spruces, slat wall, sofa, plant; matte/semi-matte 0.45–0.70, soft 4-light daylight setup. −1: buildings outside are simple blocks; some props are stylised (tabletop model look) |
| Hook / story | 19/20 | frame 0 moving with the "where do I start?" question; puzzle A/B/C from 3.1 s, answer + OHJAAMO at 11.7 s, then one useful fact per 3–5 s, practical tip (check address/time), follow-up question, share line, thank-you. −1: the A/B/C puzzle starts at 3.1 s (spoken hook question first) |
| Motion / camera | 15/15 | every prop moves physically (forms spiral and settle, plinths drop + hop + lift away, door swings 78°, coin spins 2 turns and lands, passport cover opens 168°, card drops onto the page, pin drops with 2 bounces, clock sweeps 12→16, day tiles light in sequence, pawns hop onto the step); camera never stops (40 % speed through cuts), cuts only at voice-line starts, 0 frozen frames (freezedetect 0, 0 identical PNG pairs) |
| Voice | 10/10 | Edge TTS uz-UZ-MadinaNeural, rate +0 % (owner-approved voice), Latin Uzbek, numbers as words ("o'n besh … yigirma to'qqiz", "o'n ikkidan to'rtgacha"); word boundaries for every word of all 16 lines → karaoke from the real timings; no music; SFX well under the voice |
| Export | 5/5 | see export evidence |
| **Total** | **97/100** | 0 critical errors |

Caption: hook + puzzle, answer, facts, address/hours + holiday note, sources, "AI ovoz · 3D illyustratsiya", share line, thank-you, 5 hashtags; `isAigc` true. Duplicate check: no Ohjaamo / youth-guidance topic in POSTED.md or TT register (TT-003 = job filters, different). Cost €0.
