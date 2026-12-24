# QA — CAE-B50-DS004 noise-cancelling headphones (from the real MP4, 24 Dec 2026 23:15 Helsinki)

File: videos/2026-12-24_r3d_b50_ds004_noise_cancelling.mp4 (24.2 MB)
- ffprobe (qa/ffprobe.txt): h264 yuv420p 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), 2544 frames, 42.400 s; AAC 48 kHz stereo.
- Loudness (qa/loud.txt, ebur128): −14.1 LUFS integrated, LRA 2.9 LU, true peak −1.4 dBFS (≤ −1).
- freezedetect (n 0.001, 1.5 s) / blackdetect (0.3 s): none.
- Stills: qa/q_0.jpg (frame 0: question + headphones already moving), qa/q_10.jpg (mechanism: section, cone, scope), qa/q_40.jpg (end card); full-length strip every 2 s qa/strip_every2s.jpg; v1 contact sheet qa/contact_v1.jpg (found a 0.2 s text overlap at 14.4–14.6 s → fixed in the overlay and re-encoded; no re-render needed).
- Audio sync: captions are built from the Edge word timings of the same voice files (VOICE offsets in motion.py); SFX at visible events: headphones land 1.45 s (drop ends 1.50 s), ANC on/off clicks 9.4 / 11.3 / 13.0 s = anc(t) ramps; hum level follows anc(t): −14 dBFS (off) → −34 dBFS (on) in the SFX stem.
- Render: native 60 fps, every frame rendered (2544/2544, none < 10 kB), 540×960 Cycles → Lanczos upscale to 1080×1920 (stated as upscaled).

## Scores
- Scientific accuracy 24/25 — every number recomputed in calc.py (λ 1.715 m, λ/10 17 cm, 0.385 µm, ×7 784, ×400, 3.6°/36°, 6.3 %/61.8 %, −24.0/−4.2 dB); 3 sources opened (Elliott et al. 1988, UK HSE, Scientific American); model labels on screen. −1: the delay model is a deliberately simple one-delay model (τ = 50 µs example) and the zone-of-quiet figure is a diffuse-field result, both labelled; the brief's Illinois page could not be opened.
- 3D / material / lighting 24/25 — matte/semi-matte materials (0.45–0.70), real section of cup/driver (cone, surround, coil, magnet, pole, mics, PCB), soft light, no clipping, no orange/neon. −1: 540×960 upscaled; mannequin head is a simple superellipsoid.
- Hook / story 19/20 — question "SOUND AGAINST SOUND?" + moving headphones and air at 0 s; mic → flip → speaker → cancel → wavelength → delay → why hum vs shout → open question. −1: hook wide shot is calm rather than dramatic.
- Motion / camera 15/15 — beads by the travelling-wave formula, cone by the anti-noise signal, ANC state drives both; clearances checked (geomcheck_out.txt); 9 camera moves, a meaningful change every 2–4 s.
- Voice / English 10/10 — Edge en-US-AndrewNeural (AI narration, owner decision), script checked word by word against the timings (voice_timings.txt).
- Export 5/5 — as above.
**Total 97/100, 0 critical errors.** All gates met (≥ 24/24/19/15/10/5).
