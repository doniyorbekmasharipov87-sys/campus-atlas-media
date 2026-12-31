# QA — TT-003 "Finlyandiyada ish qidirishda 3 ta filtr" (TikTok, Uzbek) — from the real MP4
File: videos/tiktok/2027-01-01_TT-003_ish_qidirish_3_filtr.mp4 (41.5 MB). QA 31.12.2026 ~09:20 Helsinki, producer run trig_01WTFQnEDep6hG1eo67e6TjQ 00:47.

## Technical evidence
- ffprobe: h264, 1080×1920, yuv420p, r_frame_rate = avg_frame_rate = 60/1 (CFR), nb_frames 3580, duration 59.667 s (= 3580/60); AAC 48 kHz stereo. Full decode `ffmpeg -v error -f null` → no errors.
- Loudness (ebur128, peak=true): I −14.2 LUFS, LRA 2.9 LU, true peak −1.5 dBTP (≤ −1).
- Native proof (qa/native_proof.txt): 3580/3580 rendered PNG frames decode, all 1080×1920, contiguous f_0000–f_3579 = 60 × 59.667 s; no scaling/interpolation anywhere (Cycles renders at 1080×1920, composite asserts the size). Adjacent-frame luma diff: min 0.042 (frames 225, 885: last/first frame at a shot boundary, still moving), median 0.434, no duplicate/frozen frames. A 7-frame near-hold at the start of the envelope shot (2747–2753) was found in the first pass and fixed (camera given a linear component, frames 2745–3003 re-rendered).
- Stills at phone size checked: qa/still_0.jpg (hook: cards already falling, question on screen), qa/still_29.8.jpg (middle: tray with the 2 matches, 3 filters + "22 e'lon → 2"), qa/still_59.0.jpg (end card: question, share, thank-you, like/follow); plus 20.5 s, 32 s, 46.5 s. Text inside y 250–1500, x < 918.
- No music; SFX synced to motion (each card's landing/launch, gate ticks, tile clacks, typing, envelope).

## Rubric (cap = max; every score with evidence)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy & sources | 25 | 24 | Every claim in README ledger with official sources S1–S3 (Työmarkkinatori) + S4 (InfoFinland), fetched 31.12; puzzle answer derived from S1 (filters narrow + blank-field caveat, "search with and without filters"); asterisk example adapted from S1's "customer*"; job-alert no-login (S3), daily/weekly (S2), 3 months (S3). Card counts labelled "misol" (scene illustration). −1: example occupational group "tozalash ishi" is our wording, not the site's exact group name. |
| 3D quality | 25 | 24 | Real Cycles scene: oak desk, window with snowy blocks of flats at blue hour, lamp, mug, notebook, 22 textured paper cards with thickness, oak gates with signs and lamps, tray, birch letter tiles, phone with per-frame generic UI, envelope; matte 0.45–0.85 materials, soft area lights, DOF. −1: simple box-based gate/desk geometry, slightly pale overall tone. |
| Hook | 20 | 19 | Frame 0 already moving (cards in the air), on-screen question "MOS ISH E'LONLARI yo'qolib qolyaptimi?" from 0 s, voice question 0.25–3.6 s, puzzle A/B/C from 3.75 s. −1: the formal "TOPISHMOQ" starts at 3.75 s, not inside 2 s. |
| Motion | 15 | 15 | Native 60 fps, every frame rendered, continuous camera in all 12 shots (cuts only at line starts), cards fly on eased arcs, no frozen frames (min diff 0.042 > 0). |
| Voice | 10 | 10 | Edge uz-UZ-MadinaNeural +0 % = owner-approved voice (30.12 ~16:45); 16 lines, word timings contiguous, numbers/words in Latin Uzbek, ends 59.17 s; no clipping (TP −1.5). |
| Export | 5 | 5 | 1080×1920, 60/1 CFR, H.264 yuv420p, AAC, −14.2 LUFS, ≤ −1 dBTP, 59.7 s (TikTok guide 50–60 s). |
| **Total** | 100 | **97** | every category ≥ 95 % of max; 0 critical errors |
Critical errors: none (no wrong fact, no clipping, no frozen frames, no real brand UI/logo, no people likeness, AI label on screen + in caption).
