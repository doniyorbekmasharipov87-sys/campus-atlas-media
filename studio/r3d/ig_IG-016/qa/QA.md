# IG-016 QA — "Two equal cookies — why does one look bigger?" (from the real MP4)
File: `videos/ig/2027-01-01_IG-016/IG-016_two_equal_cookies.mp4` — SHA-256 73c19348c690f8512629ef34800c2310e6241416c9a67497b9ea578a89ca41e2 (qa/ffprobe_loudness.txt). Checked 29.12.2026 11:15 Helsinki.

## Native proof (owner visual standard ★)
- Raw Cycles frames `$TC/fr/f_0000…f_2423.png`: 2424 frames, **all decode, all 1080×1920 PNG**, contiguous 0–2423, no extra (qa/native_frames_check.txt). 2424 = 60 × 40.40 s.
- md5: **0 adjacent identical frames**; adjacent-frame mean diff 0.72, min 0.027 (frame 798, slow lift of the cookie + slow ortho zoom — not frozen).
- MP4 encoded from those PNGs by `composite.py video` (rawvideo pipe at 1080×1920, `-r 60`, no scale/fps filter; `frame()` asserts 1080×1920).

## Export (5/5)
ffprobe: h264 High, yuv420p, bt709, 1080×1920, r/avg 60/1 (CFR), 2424 frames counted = 40.400 s; AAC LC 48 kHz stereo 40.40 s. Loudness −14.0 LUFS integrated, LRA 2.1 LU, true peak −1.5 dBTP. freezedetect (−60 dB, 1 s) + blackdetect (0.3 s): 0 events. **5/5.**

## Accuracy (24/25)
- Both centre cookies are the same mesh (scene.py `instance(butter…)`), Ø 60 mm; shown with an orthographic top-down camera (equal scale everywhere) and an orthographic side view at azimuth 0 with a ruler: both edges on 0 and 6 cm (still_13.5s / 14.8s). Area π·30² = 2827 mm² (calc_out.txt; not voiced).
- Illusion direction correct: centre among small circles looks larger, among large circles smaller (Wikipedia "Ebbinghaus illusion"); dates 1850–1909 correct; "not everyone sees the illusion equally strongly" on screen (individual differences in the source).
- Plates: perception claim only ("looks smaller on a bigger plate", Delboeuf illusion, Wikipedia) — the disputed eating-amount studies are NOT claimed. Moon illusion is only a question.
- −1: "To most people the bottom one looks bigger" is the standard textbook result, but no survey percentage exists for this exact cookie layout (stated without a number).

## 3D / material / light (24/25)
Realistic baked butter cookies (domed, rounded rim, browned edge, docking holes, crumb bump, displaced surface) and chocolate-chip cookies (cracked displaced top, raised chunks), linen weave cloth #D8CFBF, ceramic plates, steel ruler with mm scale; roughness 0.45–0.72, soft 3-point light, soft contact shadows, no glare/clipping, palette per ★ (gold #D8A34A-family cookies, teal/gold markers). −1: the "alone" shots (≈ 9–13 s) leave a lot of empty cloth; ruler numerals small at phone size (the 60 mm = 60 mm pill carries the number).

## Hook / story (19/20)
Frame 0: neighbours already sliding, camera rotating; question "Which middle cookie is BIGGER?" + A/B tags at 0 s, voiced by 3.1 s; A/B/C row by 2.6 s; clue at 3.7–8 s (gold ring "looks bigger?", "watch the neighbours leave"); visible proof (neighbours leave → lift on top → side view exact match, C ✓ at 14.5 s); explanation giants/minis with push-ins; name card; everyday plate payoff; follow-up (moon) + warm thank-you. A new visual beat every ≈ 2–3 s (contact_sheet_phone.jpg). −1: the side proof holds one composition for ≈ 4 s (slow tilt + zoom only).

## Motion / camera (15/15)
All motion from motion.py: neighbours slide along their radius (intro) and sideways as rigid half-rings (exit/return), minis and big cookies separated in time; the lifted cookie rises 16.5 mm (above the 11 mm big cookies), crosses, lowers onto the stack. clip_check.py: **0 visible interpenetrations in 2424 frames**, min gap 6.0 mm (qa_clip.txt). Smooth eased ortho pans/zooms/rotations, straight cuts on voice lines only (4 cuts). 15/15.

## Voice (10/10)
Edge TTS en-US-AndrewNeural (+8 %), 8 lines, word timings from Edge (voice/v*/w.json) drive karaoke captions word-for-word; numbers spoken = shown ("sixty millimetres" = "60 mm"). No music; SFX: linen friction following the real slide speed, soft taps on stack/table/plate landings, faint ceramic tick, quiet whooshes on cuts. Mix −14.0 LUFS / −1.5 dBTP. 10/10.

## Safe zone / text
Main text y 250–1490, x ≤ 905 (right 15 % clear), captions 1404–1486 (above the bottom 20 %). Compact panels (ChatGPT 29.12 feedback on big dark panels applied). Stills checked at phone size: 0.0, 0.5, 2.0 s (hook), 13.5 / 20.5 s (middle), 34.6 / 39.8 s (end).

## Total: 24 + 24 + 19 + 15 + 10 + 5 = **97/100**, 0 critical errors. Every category ≥ 95 % of its maximum. Caption ≤ 5 hashtags, AI label on, duplicate check done (POSTED.md: no Ebbinghaus/cookie-size topic), €0.
