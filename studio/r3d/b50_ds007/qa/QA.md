# QA ledger — CAE-B50-DS007 (from the real MP4 videos/2026-12-24_r3d_b50_ds007_interleaved_books.mp4)

## Export (ffprobe.txt, loud.txt)
- H.264 yuv420p 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), 2400 frames counted by decoding, 40.000 s; AAC 48 kHz stereo.
- Loudness: integrated −14.3 LUFS, true peak −1.5 dBTP, LRA 4.0 LU. Full decode: no errors. freezedetect (1.5 s) / blackdetect (0.3 s): 0 events.
- 540×960 Cycles frames **upscaled** (Lanczos) to 1080×1920; every one of the 2400 frames rendered at 60 fps (no interpolation). Encoder: the sandbox ran x264 veryfast CRF 17.
- Stills checked at phone size from the MP4: 0 s (hook, frame 0 has the question and the rig), 2.5, 6.2, 10.5, 15.5 (mechanism: T and N arrows), 20.5 (tension map), 26, 31, 33.5 (reveal: separated books), 38 (end card), last frame.

## Audio / sync
- Edge en-US-AndrewNeural +4 %: word timings match the script word for word in all 8 lines (count + text). Lines placed at 0.15/4.6/8.0/11.6/17.0/22.6/28.2/35.6 s, no overlaps, each inside its shot; karaoke captions from the same timings (y 1404–1482, inside the UI-safe area).
- SFX procedural, no music: paper rustle while the single pair slides (4.9–7.45 s, loudness ∝ sheet speed) and while book B slides out (28.8–33.2 s), cord/spring take-up 0.2–2.6 s, small steel ticks at the clamp start/stop (4.95, 7.45 s) and when the pull is raised (23.05 s), soft whooshes at cuts. Not judged by a human ear.

## Scores (bar ≥ 95 % per category, 0 critical errors)
- Scientific accuracy **24/25**: mechanism, formulas (sin θₙ ≈ nε/d, Nₙ ≈ Tₙ sin θₙ, Tₙ − Tₙ₊₁ = 4μ(nε/d)Tₙ, α = 2μεM²/d, erf solution) and the lab result (tenfold sheets → four orders of magnitude) from Alarcón et al. PRL 2016; numbers recomputed in bgeom.py (α 1.05 / 4.2, 0.63 N / 17.2 N, ×27.3, θ 5.7°); assumptions on screen; "model, not measurement", "×3" and "exploded view, not a real pull" labels. −1: μ and d are illustrative choices, and the continuum formula differs from the discrete sum at M = 30 (noted in README).
- 3D / material / lighting **24/25**: Cycles, 124 swept sheet solids with real fan-out geometry (min clearance 0.06 mm, tested), matte paper/covers/table, brushed steel, soft three-light studio, AgX, no clipping, no neon/orange. −1: fine sheet edges show slight moiré after denoise + upscale.
- Hook / story **19/20**: moving rig + question at 0 s, contrast (one pair slides) at 4.4 s, mechanism, proof map, numbers, lab result, answer, CTA; a change every 2–4 s. −1: single-pair shot is white-on-grey with low contrast.
- Motion / camera **15/15**: springs rebuilt each frame from post travel (books static), single pair sliding with B stepping off A's edge, rigid exploded slide-out that cannot interpenetrate, labelled shots, smooth dollies/orbits.
- Voice / English **10/10**: script checked against sources, word-exact timings, natural pace (+4 %), AI narration labelled.
- Export **5/5**: as above.
- Total **97/100**, critical errors 0 → PASS.

## Render measurement
- Trial 90 frames (1200–1289) then full render 07:15:24 → 10:18:14 Helsinki (3 h 03 min) on the 2-core server, incl. 191 frames re-rendered after a camera fix of the macro shot; mean 4.37 s/frame, p95 5.12 s (log). Composite + encode ≈ 6 min. Cost €0.
