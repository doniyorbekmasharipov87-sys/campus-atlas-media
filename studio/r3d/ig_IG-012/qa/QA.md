# IG-012 QA — "Can you drink through a 20-metre straw?" (from the real MP4, 29 Dec 2026 04:30 Helsinki)

File: `videos/ig/2026-12-30_IG-012/IG-012_20m_straw.mp4` · SHA256 1ea9d20c5b956b71552095898396e3bf282f00e14bbd70c681a590a1c015d9b7 · 13.76 MB

## Native proof (rendered PNG frames, /home/claude/ic12/fr)
- 2434 PNG frames f_0000…f_2433, contiguous, every one decodes fully (PIL load), every one 1080×1920; 0 bad, 0 extra.
- Adjacent-frame duplicates (md5 of every PNG, adjacent compare): 0. ffmpeg freezedetect (n 0.001, d 0.5 s) and blackdetect (d 0.3 s) on the MP4: no events.
- 2434 = 60 × 40.57 s. MP4 encoded from those PNGs piped as raw RGB 1080×1920 at 60 fps (composite.py asserts the size, no scale or fps filter).
- Render: Blender Cycles 5.3.1 CPU, 2 spp + OIDN, start 28.12 13:18:36 → done 29.12 04:22:17 Helsinki = 54 221 s / 2434 = 22.3 s/frame (2-core cloud CPU; glass shots ~25–38 s/frame, mast shots ~13–19 s/frame).

## ffprobe / loudness (real MP4)
h264, yuv420p, 1080×1920, r_frame_rate 60/1 = avg_frame_rate 60/1 (CFR), nb_frames 2434 (counted 2434), duration 40.567 s; AAC 48 kHz stereo 40.57 s.
EBU R128: integrated −14.0 LUFS, true peak −1.3 dBTP (≤ −1). No music (voice + synthesized SFX only).

## Stills checked at phone size (qa/still_*.jpg, qa/contact_every2s.jpg)
0.0 s: glass + straw + mast, blue column already in the straw, camera moving (frame 0→1 mean pixel diff 0.34), question panel "20 m STRAW — could you drink through it?" ·
1.0 s: A pill on, B at 1.5 s · 20.5 s: column at 10.2 m beside the "10" mark, "air gives only 101.3 kPa" · 27 s: macro, vapour bubbles at the column top · 38 s: end card (answer, trees question, thank-you) over the glass (loops to frame 0).
Text inside y 250–1530 and x ≤ 900 (right 15 % clear), karaoke at y 1398–1476.

## Rubric (capped at each maximum; evidence above and in README.md)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | ρgh 9.8/49.0/98.1/196.1 kPa, P0/ρg = 10.33 m, 20 °C (2.3388 kPa, 998.2 kg/m³) → 10.11 m recomputed (calc_out.txt); LibreTexts + SciAm sources; assumptions on screen (sea-level air, ρ = 1000, perfect vacuum, rising speed illustrative). −1: the live "needs" gauge uses ρ = 1000 throughout (simple model) while the 20 °C settle uses 998.2. |
| 3D / material / light | 24/25 | real refraction of glass (1.50), dyed water (1.333) and straw (1.49), meniscus, vapour bubbles, survey mast with numbers/ticks, clips, vacuum pump with gauge; matte mast/floor/coaster 0.55–0.62; soft sun key + fill, no clipping; HIGH denoise removed the water speckle. −1: climb/dive shots are sparse (large plain mast and background). |
| Hook / story | 19/20 | moving at frame 0, question on screen at 0 s, A/B by 1.5 s, cutaway clue at 7 s, proof (column stops at the gold 10.33 m ring, empty straw above, dive from the pump), answer + trees follow-up + thank-you. −1: title panel stays ~6 s. |
| Motion / camera | 15/15 | column height = model function (monotonic rise, smooth stop at 10.33, settle to 10.11); no interpenetration (water annulus 0.3 mm clear of the straw; column inside the bore); smooth orbit/crane/dive moves, hard cuts on voice lines only. |
| Voice | 10/10 | Edge en-US-AndrewNeural +4 %, numbers checked ("ninety-eight", "a hundred and one", "ten point three"), karaoke from the real word timings. |
| Export | 5/5 | see ffprobe / loudness above. |
| **Total** | **97/100** | 0 critical errors. |

Duplicate check: POSTED.md has no straw / air-pressure-column Reel (only the PLANNED 28.12 YT idea, never made). Caption ≤ 5 hashtags, "AI-generated 3D animation & AI narration". Cost €0.
