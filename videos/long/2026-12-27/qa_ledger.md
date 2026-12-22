# QA ledger — CAE-L-20261227-RESONANCE

## Part 1 (frames 0–1439) — DONE 21 Dec 19:58 (07:40 run)
- **Native 1920×1080** Cycles, 6 spp + OIDN, light tree off (not upscaled). First pass 1440 frames in 4.13 h (10.3 s/frame); then 450 frames (912–1361) rendered again in 73 min after a camera fix. €0.
- Files: parts/part1_0_911.mp4 + parts/part1_912_1439.mp4 (CRF 14). Joined test: h264 · 1920×1080 · yuv420p · 60 fps · 1440 frames.
- Found and fixed: the picture was completely frozen 17.0–20.3 s (177 identical frames, only captions moved) → camera keeps drifting 15.2–22.7 s. Left: 16 near-identical frames at 23.7–24.0 s, where part 2's slow orbit starts.
- Frame-difference scan: one jump, the planned cut at 11.7 s. Lesson: after any camera change run `resonance.py anchors` again before compositing, otherwise the tags sit beside the object.
- Checked in stills: +8.7…8.9 mm midspan readout, m = 20 000 kg, k = 3.158 MN/m, sag → 0.0887 mm, ×100 / ×5000 tags. NOT checked: sound (no mix yet).

## Part 2b (frames 2160–2879) — DONE 21 Dec 23:25 (07:40 run)
- Native 1080p, 720 frames: 129 min (10.7 s/frame); then 360 frames (2520–2879) rendered again in 71 min after a camera fix. €0.
- ffprobe: h264 · 1920×1080 · yuv420p · 60 fps · 720 frames · CRF 14. One jump: the planned cut to the three-bridge shot at 39.3 s.
- Fixed: the three-bridge shot stood almost still 43.5–46.8 s → one continuous push-in 42–51.5 s. Checked in stills: 1 Hz → 1.33·x_st = 0.118 mm, 3 Hz → 0.80·x_st = 0.071 mm, 2 Hz → 1/(2ζ) = 100×, live 2 Hz readout growing (0.8 → 2.2 mm), labels on the right lanes.

## Part 3a (frames 2880–3479) — DONE 22 Dec 05:15 (00:13 run)
- Native 1920×1080 Cycles, 6 spp + OIDN, light tree off (not upscaled). 600 frames, ≈ 27 s/frame on a slow 2-core server (22–37 s range); wall 00:32→05:14 incl. one server restart (resumed from saved frames, last partial frame deleted and re-rendered). €0.
- Files: parts/part3_2880_3119.mp4, part3_3120_3359.mp4, part3_3360_3479.mp4 (CRF 14). ffprobe each: h264 · 1920×1080 · yuv420p · 60 fps · 240/240/120 frames.
- Frame-difference scan 2160–3479 (part 2b + 3a): joins 2879/2880 (0.75), 3119/3120 (0.92), 3359/3360 (0.42) vs median 0.93 → seamless; jumps only at the planned cuts 39.3 s and 55.2 s; 0 frozen frames.
- Stills checked (48.1, 49.5, 51.0, 52.0, 53.5, 55.0, 55.5, 56.0, 56.8, 57.98 s): camera push-in continuous to 51.5 s; 2 Hz readout grows 0.5 → 1.7 → 3.0 mm; panel 1 Hz 0.118 mm / 3 Hz 0.071 mm / 2 Hz 1/(2ζ) = 100×; ×100 label on; macro slow motion 1/8: F and v arrows point the same way and pass zero together (in phase at resonance), energy counter rises 0.3 → 1.8 J.
- Minor (not fixed, cosmetic): the "2 Hz: x mm" tag sits on the peak of the response curve 49–52 s.

## Part 3b (frames 3480–3599) — DONE 22 Dec 06:15 (00:13 run)
- Native 1080p, 6 spp + OIDN, 120 frames, 05:21→06:12 (≈ 28 s/frame). ffprobe: h264 · 1920×1080 · yuv420p · 60 fps · 120 frames · CRF 14. Join 3479/3480: diff 0.83 vs median 3.11 → seamless; 0 frozen frames.
- Stills 58.5 / 59.98 s: F and v arrows both down while the caption says "already moving down" (in phase); energy counter 1.9 → 3.2 J; slow motion 1/8 and ×100 labels on.

## Part 3c (frames 3600–4319) — DONE 22 Dec 11:57 (06:13 run)
- Native 1920×1080 Cycles, 6 spp + OIDN, light tree off (not upscaled). 720 frames, 06:19→11:54 wall (5 h 35 min, ≈ 27.9 s/frame on a slow 2-core server). €0.
- Files: parts/part3_3600_3839.mp4, part3_3840_4079.mp4, part3_4080_4319.mp4. ffprobe each: h264 · 1920×1080 · yuv420p · 60 fps · 240 frames. Note: this sandbox's ffmpeg wrapper encoded at CRF 11 veryfast instead of CRF 14 medium (higher quality, files 7–15 MB).
- Frame-difference scan 3480–4319: joins 3599/3600 (0.78), 3839/3840 (0.68), 4079/4080 (0.98) vs median 2.72 → seamless; one jump only at the planned cut to the growth shot (frame 4008 = 66.8 s). Frames 4009–4020 move very little (swing starts from rest, camera eases in) but never freeze; motion grows after.
- Stills checked (60.0, 62.0, 64.0, 64.5, 66.0, 67.5, 70.0, 71.5 s): macro slow motion 1/8 with F and v arrows pointing the same way (P = Fv ≥ 0), energy counter 3.2 → 7.6 J, W = πF₀A per step; cut to SIDE VIEW growth: readouts 2 s 1.02 mm / 5 s 2.46 mm / 9 s 3.97 mm (time-integrated response; closed-form envelope 1.05 / 2.39 / 3.83 mm, within 4 %), gain/loss bars match πF₀A and 2πζkA² for the shown A (0.9/0.1 J, 2.2/0.6 J, 3.5/1.6 J); ×100 and "growth time compressed · damping value assumed" labels on.
