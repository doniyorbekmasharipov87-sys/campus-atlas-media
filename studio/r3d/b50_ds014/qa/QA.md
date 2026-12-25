# QA — CAE-B50-DS014 focal-plane shutter (from the real MP4, 25 Dec 2026 05:20 Helsinki)

File: videos/2026-12-25_r3d_b50_ds014_focal_plane_shutter.mp4 (22.3 MB)
- ffprobe (qa/ffprobe.txt): h264 yuv420p 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), 2688 frames, 44.800 s; AAC 48 kHz stereo, 44.800 s.
- Loudness (qa/loud.txt, ebur128): −13.7 LUFS integrated, LRA 2.4 LU, true peak −1.4 dBFS (≤ −1).
- freezedetect (n 0.001, 1.5 s) / blackdetect (0.3 s): none.
- Stills: qa/q_0.jpg (frame 0: "ONE PHOTO." + fan already turning), qa/q_22.4.jpg (mechanism: 1/1000 s, 2nd curtain 1 ms behind), qa/q_35.5.jpg (reveal: simulated photo with bent blades + Δθ formula), qa/q_42.5.jpg (end card); full-length strip every 2 s qa/strip_every2s.jpg; qa/contact_final.jpg.
- Pre-render checks: 3 stills at 540×960 6 spp (hook 0.0 s, mechanism 24.0 s, reveal 35.5 s) + 120-frame trial (trial.mp4, 60/1, 120 frames) before the full render. Found and fixed before final: boolean cutters not moving with the body halves, coplanar spring drums, sensor parallax (sensor moved 1.9 mm behind the plate), chart covering the slit (S5 re-framed, 372 frames re-rendered), off-centre slit and "six millimetres" spoken after the slit closed (S4 re-framed + firing moved 21.0 → 21.6 s, 444 frames re-rendered), text overlaps at 16.0 s and in the chart/end card (overlay only).
- Audio sync: captions from the Edge word timings of the same voice files (VOICE offsets in motion.py). SFX from the same event list as the motion: real-time click 0.50 s; curtain launch ticks / brake hits at every start and end of travel of FIRES (10.2/14.2/12.29/16.29, 21.6/22.6/25.78/26.78, 27.9/28.9/32.08/33.08 s); ratchet ticks during re-cocking 16.7–18.1 and 27.1–27.75 s; whooshes with the explode moves; soft fan air only while the fan is on screen. No music.
- Render: native 60 fps, every frame rendered (2688/2688, none < 10 kB), 540×960 Cycles → Lanczos upscale to 1080×1920 (stated as upscaled).

## Scores
- Scientific accuracy 24/25 — calc.py: v = 24 mm / 4 ms = 6 m/s; 1/125 s → slit 48 mm ≥ 24 mm, full open 4 ms; 1/1000 s → w = 6 mm, row 1 ms, frame 5 ms; fan 20 rev/s → 36°; geomcheck: slit 6.00 mm in every frame of both fast firings. Sources: Wikipedia "Focal-plane shutter" (FM2 3.6 ms / 6.7 m/s, Copal Square 7 ms), Fujifilm X sync speed. Mechanical shutter only (no rolling-shutter conflation); model labels on screen. −1: uniform curtain speed (labelled "simplified"); the brief's Pentax PDF could not be opened.
- 3D / material / lighting 24/25 — matte graphite body with booleaned shell halves, knurled focus ring (60 ridges) and dials, glass front element, slate blades on steel levers/pins/shafts, base plate with lip and screws, ceramic sensor package with 24 row bands, pedestal fan; soft light, no clipping, no orange/neon. −1: 540×960 upscaled; blades are plain flat plates.
- Hook / story 19/20 — 0 s: "ONE PHOTO." over the camera with the fan turning, photo appears on the LCD at 0.7 s, "WHEN?" at 0.9 s; story: two curtains → slow (full open) → 4 ms crossing → fast (moving slit) → row timeline → why the blades bend → open question. −1: the first second is calm (no dramatic motion besides the fan).
- Motion / camera 15/15 — every blade/lever/pin placed from the edge position through θ = asin(...) (parallelogram, blades never rotate); clearances checked over the whole sweep (geomcheck_out.txt, FAILS none); explode order checked; 8 shots + continuous camera moves, a change every 2–3 s.
- Voice / English 10/10 — Edge en-US-AndrewNeural (AI narration, owner decision), script checked against the word timings (voice_timings.txt).
- Export 5/5 — as above.
**Total 97/100, 0 critical errors.** All gates met (≥ 24/24/19/15/10/5).
