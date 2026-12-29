# QA — IG-017 "Wobbly shelf: why does one diagonal make it rigid?" (from the real MP4)

File: `videos/ig/2027-01-02_IG-017/IG-017_wobbly_shelf_one_diagonal.mp4` · SHA-256 dd2aa86d12024869ccd52514a46dd5e4d0dff0271fd62d94acf7d6137ad766c9 · 17 973 315 bytes.
Checked 29 Dec 2026 ~15:45 Helsinki by the 06:47 producer run (trig_01BdCmdRVcopdbFggLxMXYLE).

## Export evidence (ffprobe_loudness.txt, native_frames_check.txt)
- Video: h264 High, yuv420p, **1080×1920**, r_frame_rate = avg_frame_rate = **60/1** (CFR), nb_frames = nb_read_frames = **2378** = 60 × 39.633 s.
- Audio: AAC LC, 48 kHz, stereo, 39.633 s.
- Loudness: integrated **−14.0 LUFS**, LRA 2.5 LU, true peak **−1.4 dBTP** (≤ −1).
- freezedetect (n = 0.0005, d = 0.5 s) and blackdetect (d = 0.3 s): **no events** over the whole 39.6 s.
- **Native proof** (qa_frames.py on the rendered PNGs): 2378 frames f_0000…f_2377, contiguous, 0 broken, all 1080×1920 PNG decoded fully, 0 extra; adjacent-frame difference over the whole timeline: mean 0.25, min 0.082 (frame 800, the slowed macro) → no identical/frozen frame. The MP4 was encoded straight from these PNGs (rawvideo pipe, `-s 1080x1920 -r 60`), no scale or fps filter. Composite asserts every source frame is 1080×1920.
- Render: Blender Cycles 5.3.1 CPU, 2 spp adaptive + OIDN; 2378 frames, 07:13:31 → 15:30:43 = 8 h 17 min wall = **12.6 s/frame**, 2-core cloud server, €0.

## Stills (qa/still_*.jpg, contact_sheet_phone.jpg at phone size)
0.0 s hook (shelf already wobbling, teal sway arrow, "Add ONE bar / Which one stops the wobble?") · 0.5 / 2.0 s (arrow reverses with the sway, caption) · 5.8 s A teal shelf + B gold diagonal previews · 8.9 s A installed, STILL SWAYS, shelves parallel · 12.2 s macro screw = hinge · 14.6 s parallelogram outline, 80 cm / 180 cm unchanged · 19.0 s B: PUSH → HOLDS · 21.8 s two triangles · 27.6 s macro from behind, +4 cm gold extension · 32.0 s B wins · 37.5 s follow-up X question + thank-you · 39.6 s end.

## Scores (each capped at its maximum, evidence required)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | **24** | calc.py → calc_out.txt: diagonal 1969.8 → 2010.0 mm (+40.2 mm, 2.04 %) for 10 cm sway; S235 εy = 235/210 000 = 0.112 % → 2.20 mm; ratio 18×; Maxwell count 4 < 5 (1 free motion), 5 = 5 rigid; option A shelf length stays 800.0 mm at every tilt. Sources in README (Euclid I.8, Maxwell rule refs, EN 1993-1-1 / S235). Model labelled on screen ("pin joints (loose screws)", "slowed ×4", "model"), assumptions in caption. −1: idealised pin joints (real shelves have partly stiff joints; strap buckling in compression not modelled — stated as an assumption). |
| 3D / material / light | 25 | **24** | Real Cycles 3D shelf: 4 pine posts 40×40 with grain, glide feet, rails screwed with cross-head screws, 18 mm boards, books/boxes/basket/vase, 30×3 mm steel strap with screws; matte materials roughness 0.45–0.70; palette wall #D8CFBF, background #E8E8E3, labels #328F83 / #D8A34A / #B94B42, text #262C32 panels; soft 3-point light (key, fill, rim), no clipping, no neon; subject fills ~70 % of the frame height. −1: shelf objects are simple shapes; the top vase is partly behind the hook panel. |
| Hook / story | 20 | **19** | Frame 0: shelf already swaying + question text on screen; spoken question ends 3.3 s; A/B choice by 3.7–6.0 s; first proof (push A) at 7.9 s; mechanism (hinge macro, parallelogram) 11–17 s; proof B (HOLDS, triangles) 17–24 s; number (4 cm vs 2 mm) 24–30 s; answer + follow-up (X wires) + thank-you. New visual beat every 2–3 s (cuts at 3.6, 7.3, 11.3, 13.1, 17.2, 24.4, 30.8 s + stamps/overlays between). −1: spoken question finishes at 3.3 s (text from 0 s). |
| Motion / camera | 15 | **15** | Kinematics from motion.py: posts rotate about their feet by θ(t), every level translates by (h sin θ, h cos θ) — exact parallelogram motion; push → 0.55 s lean → hold → damped release (zero-velocity start); B rigid (θ = 0). Clearances (qa/clearance.txt): board gap 6.0 mm vs 2.25 mm post-face shift; glide 8 mm vs 1.11 mm corner drop; strap plane 0.1 mm behind the board edge — no interpenetration. Cameras only explain (push-in, 3/4, macro, flat front view, view from behind), straight cuts on voice lines; freezedetect clean. |
| Voice | 10 | **10** | Edge TTS en-US-AndrewNeural +8 %, 8 lines, word timings (WordBoundary) drive the karaoke chunks (gold = current word); numbers spoken = numbers on screen (ten centimetres / +4 cm / two millimetres / 2.2 mm); no music. |
| Export | 5 | **5** | See export evidence above. |
| **Total** | 100 | **97** | 0 critical errors. All categories ≥ 95 % of their maximum (24/25, 24/25, 19/20, 15/15, 10/10, 5/5). |

Other gates: caption ≤ 5 hashtags + "AI-generated 3D animation & AI narration"; isAiGenerated true; duplicate check (POSTED.md: no shelf/diagonal/brace post; YT "Strong Shapes #2" stayed in backlog 20.12); text inside y = 250–1500 px, x ≤ 900 px; €0 spent.
