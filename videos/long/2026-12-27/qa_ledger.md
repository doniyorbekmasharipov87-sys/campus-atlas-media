# QA ledger — CAE-L-20261227-RESONANCE

## Part 1 (frames 0–1439) — DONE 21 Dec 19:58 (07:40 run)
- **Native 1920×1080** Cycles, 6 spp + OIDN, light tree off (not upscaled). First pass 1440 frames in 4.13 h (10.3 s/frame); then 450 frames (912–1361) rendered again in 73 min after a camera fix. €0.
- Files: parts/part1_0_911.mp4 + parts/part1_912_1439.mp4 (CRF 14). Joined test: h264 · 1920×1080 · yuv420p · 60 fps · 1440 frames.
- Found and fixed: the picture was completely frozen 17.0–20.3 s (177 identical frames, only captions moved) → camera keeps drifting 15.2–22.7 s. Left: 16 near-identical frames at 23.7–24.0 s, where part 2's slow orbit starts.
- Frame-difference scan: one jump, the planned cut at 11.7 s. Lesson: after any camera change run `resonance.py anchors` again before compositing, otherwise the tags sit beside the object.
- Checked in stills: +8.7…8.9 mm midspan readout, m = 20 000 kg, k = 3.158 MN/m, sag → 0.0887 mm, ×100 / ×5000 tags. NOT checked: sound (no mix yet).
