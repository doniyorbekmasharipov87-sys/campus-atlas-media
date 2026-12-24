# QA — CAE-B50-DS025 washing-machine balance ring (from the real MP4)

File: videos/2026-12-24_r3d_b50_ds025_washer_balance_ring.mp4 (57.8 MB)

## Export (ffprobe.txt, loud.txt)
- H.264 yuv420p 1080×1920 (rendered 540×960, Lanczos **upscaled**), r_frame_rate = avg_frame_rate = 60/1, vfrdet VFR 0/2591 (CFR), 2592 frames = 43.200 s; every frame rendered in Cycles (render_log.txt), none interpolated.
- AAC 48 kHz stereo, 43.200 s. Integrated −13.9 LUFS, LRA 2.1 LU, true peak −1.3 dBTP (≤ −1 ✓); astats peak −1.33 dB, no clipping. Music: none.
- Voice segments never overlap (each ends ≥ 0.2 s before the next start; last ends 42.71 s < 43.2 s). Captions are built from the same Edge word timings.

## Checks
- Stills at phone size: hook frame 0 (washer open, towel visible, "WHY NO SHAKE?"), 21.6 s (spin-up, below resonance, water not yet opposite), 30.5 s (arrows: towel 0.100 kg·m vs water 0.044 kg·m opposite); contact.jpg = every 2 s over the full length.
- Trial: frames 0–99 encoded and reviewed before the full render → hook camera raised (towel hidden too often); frames 0–179 re-rendered. Mid-render reviews: S3 camera changed to near-top view (towel + force arrow always visible; frames 633+ re-rendered); spin-axis marker removed from the co-rotating macro (overlapped the towel arrow; frames 1641–1893 re-rendered).
- Interpenetration: tub outer r 285 vs cabinet inner half-width 328 (orbit drawn 34 mm in cabinet shots, run 2 drawn 18 mm); cabinet removed while run 1 passes resonance (drawn 80 mm); ring outer 265 < tub inner 279; rods at bracket r 312 vs tub 285; force arrows kept inside the basket (≤ 245 mm) and above the towel/ring; liquid inset 0.25 mm from the channel walls.
- Every motion from the model: basket angle = ∫ω (slow motion ×20), basket/tub centre = whirl Z(ω) ×5, liquid surface = rotating-frame paraboloid with the real offset, suspension rods follow the tub brackets, springs rebuilt per frame.
- Labels on screen: slow motion ×20, wobble drawn ×5, ring cover removed / cutaway, liquid tinted for visibility, model not measurement, assumptions.

## Score (strict)
| Category | Score | Evidence / deductions |
|---|---|---|
| Scientific accuracy | 24/25 | numbers from wmodel.py ledger; mechanism per Green et al. 2008 + Bae et al. 2002; below-resonance caveat shown and spoken. −1: whirl model is a 2D steady-state simplification of a real tub (stated as model). |
| 3D / material / lighting | 24/25 | matte cabinet, punched stainless basket, ring cutaway with water cross-section, suspension rods + springs, soft light, no clipping, no orange/neon. −1: towel is a displaced soft blob rather than folded cloth. |
| Hook / story | 19/20 | familiar washer moving from frame 0 + question; problem → force → hidden ring → why it works → limits → question. −1: towel hides behind the rim for part of the 3 s hook. |
| Motion / camera | 15/15 | kinematics from the model every frame, no interpenetration, camera moves every shot, visual change ≤ 3 s. |
| Voice / English | 10/10 | Edge AndrewNeural +8 %, natural pace, no overlaps, karaoke synced. |
| Export | 5/5 | see above. |
| **Total** | **97/100** | 0 critical errors. All gates passed (≥ 24, 24, 19, 15, 10, 5). |

## Render
2592 final frames, 6 spp + OIDN, Cycles 5.3.1 on 2 CPU cores. Wall 24 Dec 13:24 → 22:25 (9 h 01 min) including 495 re-rendered frames (3087 frame renders in the log, mean 10.49 s per frame render).
