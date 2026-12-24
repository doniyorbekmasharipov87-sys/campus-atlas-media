# QA ledger — CAE-B50-DS018 freehub Reel (from the real MP4 videos/2026-12-24_b50_ds018_freehub.mp4, 24 Dec 2026 ~09:45 Helsinki)

## Export (ffprobe / ffmpeg on the final file)
- h264 1080×1920 yuv420p, r_frame_rate = avg_frame_rate = 60/1 (CFR), nb_frames 2496 (count_frames 2496 on the first encode; same pipeline), duration 41.600 s; AAC 48 kHz stereo 41.600 s; 57.1 MB.
- Loudness (ebur128): I = −14.0 LUFS, LRA 3.8 LU, true peak −1.5 dBFS (≤ −1 dBTP). freezedetect (n 0.001, 1.0 s): 0 freezes.
- Encoder note: the sandbox ran x264 at -preset veryfast -crf 15 instead of medium/crf 18 (larger file, quality equal or better).
- Render: 2496 frames 540×960 Cycles 6 spp + OIDN, every frame rendered at 60 fps, Lanczos UPSCALE to 1080×1920 (said honestly in README/caption, not called native).

## Checks
- 18 stills (0, 1.5, 4.5, 6.9, 8.0, 9.5, 13.5, 16.8, 18.62, 21, 23.6, 26.5, 29, 32.3, 34, 35.8, 38.5, 41.5 s) viewed at phone size; frame 0 = hook with the bike and "PEDALS STOP."; fixed after the first encode: freehub tag hidden under the caption (9.5 s), cassette leader pointing at empty space (6.9 s), freehub leader on a pawl (10.2 s) → re-encoded and rechecked.
- Mechanism: geom.py no-overlap check (all 3 pawls, 20° of coasting, overlap area 0, min gap 0.03 mm); trial frames 706–717 show the ramp pressing the pawl, the spring compressing and the snap at frame 712–713 = simulated snap 11.873 s.
- Audio sync: the 25 SFX clicks in the macro coasting shot are within 2.0 ms of the simulated snaps (sfx.wav); in the final mix the click detector gives median 1.1 ms (one 28 ms outlier where the voice masks it). Catches 23.53 s and 35.61 s land on the words "catches" / "drive" (Edge word timings). Captions are made from the same Edge word timings.
- UI-safe area: captions and cards inside x ≤ 918 px (right 15 %), y ≥ 236 px (top 12 %), y ≤ 1480 px (bottom 20 % free).
- Palette: beige #EEE9DF, steel, green pawls, blue hub shell; roughness 0.45–0.70; no neon, no orange/amber, no clipped highlights seen in stills.

## Score (≥ 95 % per category required)
| Category | Score | Evidence / deductions |
|---|---|---|
| Scientific accuracy | 24/25 | 36 → 10° verified (DT Swiss, BikeRadar); speeds computed; free play 9.85° simulated; simplified hub labelled "model, not measurement"; −1: the wheel's speed step at a catch is a rigid-body idealisation. |
| 3D / material / lighting | 24/25 | matte/semi-matte, soft camera-relative studio light; −1: 540×960 upscaled, frame tubes leave the picture, dense cassette look in the exploded shot. |
| Hook / story | 19/20 | moving bike + question at 0 s, exploded → cutaway → coast → drive → 10° demo → recap → CTA; −1: hook card covers part of the frame top. |
| Motion / camera | 15/15 | every part set per frame from the ratchet simulation and geometry (pawl angle by no-overlap bisection, chain on an exact 92-link pitch line, cog phase locked to the rollers, pedals level); labelled slow-motion factors; no interpenetration found. |
| Voice / English | 10/10 | Edge en-US-AndrewNeural +4 %, natural pace, script word-for-word in the timings; AI narration declared. |
| Export | 5/5 | see above. |
| **Total** | **97/100** | **0 critical errors** |
