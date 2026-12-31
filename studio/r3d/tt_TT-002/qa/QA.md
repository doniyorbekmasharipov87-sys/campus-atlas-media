# QA — TT-002 "HSL chiptasi yo'lda tugasa nima bo'ladi?" (TikTok, Uzbek) — 31.12.2026 06:35 Helsinki
File: `videos/tiktok/2026-12-31_TT-002_hsl_ticket_expires.mp4` · SHA-256 4a76d0a1f4fef73c18e450dfda9d9a8a8e05a8f19495cb1bf3a4f7c2c5605fd8 · 82 536 593 bytes
Rubric: IG/GUIDE.md / PLAYBOOK (TT/GUIDE.md: same bar). Every score capped at its maximum; evidence below.

## Export (from the real MP4)
- ffprobe: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1 = avg_frame_rate 60/1 (CFR), nb_frames 3571, counted (-count_frames) 3571 = 59.517 s (TikTok guide 50–60 s ✓).
- Audio: AAC LC 48 kHz stereo, 59.516 s. ebur128: I −14.0 LUFS, true peak −1.5 dBTP, LRA 3.5 LU. No music (voice + procedural SFX only).
- freezedetect (n 0.001, d 0.5 s) + blackdetect (0.3 s): 0 events.
## Native proof (rendered PNG frames, not the MP4)
- 3571 PNGs f_0000–f_3570, contiguous, every file decodes, every size (1080, 1920) — Blender Cycles 5.3.1 at 1080×1920, no `scale=`, no `-r`, no interpolation; count = 60 × 59.517 s.
- Adjacent-frame mean abs diff (whole timeline, 270×480 luma): min 0.143 (frame 418→419), 0 frames < 0.02, 0 identical → no holds/frozen frames.
## Stills (phone size checked): qa/still_f0000.jpg (frame 0: hook text + phone countdown already ticking, tram already moving behind), qa/still_mid_29.75s.jpg (junction from above, bus → tram), qa/still_end_59.3s.jpg (follow-up + thank-you + like/follow). Full-length contact sheets every 2.5 s reviewed (24 frames) + 7 re-checked frames after overlay fixes (empty panels removed).

## Scores
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | 24 | Every claim from hsl.fi pages (README ledger, quotes): 80/90/110 min, "valid when you board the last vehicle you use or enter the payment area", "complete your journey even if the ticket expires". Puzzle arithmetic 75 + 10 > 80 and 82 > 80 consistent with the on-screen phone (countdown drawn from the same `ticket_min`). No prices (change 1.1.2027). −1: the generic phone ticket and 12×-speed countdown are illustrations (labelled "3D illyustratsiya … umumiy telefon chiptasi"). |
| 3D | 25 | 24 | Real Cycles scene, native frames: tram (3 cars, platform-side doors slide open to a lit doorway, pantograph on the wire), oncoming tram, bus with wheels, glass shelter, bench, phone with live screen texture, overhead wire + span wires, lamps, metro pavilion, facades with lit windows, snowfall; matte/semi-matte materials, soft lamp/LED/sky light, AgX, no black background, no clipping (camera paths checked against shelter/poles; two shots re-rendered: lamp pole in the crane shot, snow banks in the finale). −1: city facades and vehicles are simplified (box-like windows), not photoreal. |
| Hook | 20 | 19 | 0–2 s: "CHIPTA YO'LDA tugasa-chi?" + "Jarima bormi?" over a ticking ticket and an approaching tram; puzzle question in the voice at 0.1 s; options A/B/C by 14 s. −1: the full numeric puzzle (80/75) arrives at 3–7 s. |
| Motion | 15 | 15 | Continuous camera in every shot (eased ramps, no holds: adjacent diff > 0 everywhere); new visual beat ≤ 3 s (shot cuts at 3.1, 7.0, 16.1, 26.0, 31.0, 35.7, 43.9, 50.2 s plus overlay beats in between: countdown, doors open/close 7.5/14.4 s, tram departs 16.3 s, ticket hits 00:00 on board 21.5 s, oncoming tram ~24.6 s, bus stops 28.6 s, next tram arrives/stops 42.5 s, leaves 51 s). Physical kinematics: tram braking 1.1 m/s², starting 1.0 m/s², 9–11 m/s; bus 1.3 m/s². |
| Voice | 10 | 10 | Edge TTS uz-UZ-MadinaNeural rate +0 % (owner-approved 30.12 ~16:45), Latin Uzbek, numbers written as words, zone letters read as "A va B" / "A dan C gacha"; karaoke captions from real word timings in y 1330 (phone shots 890) clear of the right 15 % and bottom 20 %; "AI ovoz" label on screen. Not listened to by a human in this run (no audio playback here); word timings show natural continuous delivery (15 lines, 55.5 s of speech). |
| Export | 5 | 5 | See Export + Native proof. |
| **Total** | 100 | **97** | 0 critical errors (no wrong fact, no clipping, no frozen frames, no upscaling, loudness/peak in spec). Every category ≥ 95 % of max. |

## Render
Blender Cycles 5.3.1 CPU (2-core cloud, no GPU), 1 spp + OIDN, NATIVE 1080×1920. 31.12 00:34:23 → 06:20:08 Helsinki (5 h 46 min wall): 3788 frames rendered (3571 kept + 217 re-rendered after fixes: platform-side doors, tracking-shot tilt, crane path, finale), mean 5.45 s/frame; ≈ 30 test stills. Composite + encode ≈ 4 min (twice). Cost €0.
