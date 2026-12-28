# IG-005 QA — scored from the real MP4 (videos/ig/2027-01-03_IG-005/IG-005_fridge_door_open.mp4, sha256 d881b259…98687, qa/sha256.txt)

Export (qa/ffprobe.txt, qa/loud.txt, qa/detect.txt): h264 High yuv420p 1080×1920, 60/1 CFR, 2256 frames counted (= 37.6 s × 60), AAC LC 48 kHz stereo;
−14.2 LUFS integrated, true peak −1.4 dBTP, LRA 2.2; freezedetect (1.5 s) and blackdetect: 0 events.
Native proof (qa/frames.txt): 2256 Cycles PNG files, contiguous 0–2255, every file fully decoded, all 1080×1920; composite.py asserts 1080×1920 on every frame and
pipes them to x264 with no scale/fps filter. Adjacent-frame check over the whole timeline: 0 exact duplicates, 0 near-identical (smallest mean luma diff 0.085). Every frame rendered (no interpolation).
Clearance (qa/clip_check.txt, clip_check.py): every flow dot in every frame tested against door (real opening angle, bins), shelves, food, cabinet walls, cold plate,
lamp, counters, wall, floor, compressor, coil, brackets → 0 violations (smallest clearance 8.6 mm).
History: the 1st full render (27.12 18:31 → 28.12 02:57) FAILED this QA (dots passed through the door and the top shelf, gold dots through the right wall edge, a hidden
geometry overlap showed a black square in the cutaway, a camera pass brushed the side panel) → fixed (flows.py, recess geometry, arc orbit, panel lifts up) and fully re-rendered.
Stills checked at phone size (q_*.jpg): 0.0 (door swinging, "FRIDGE OPEN ALL DAY — kitchen colder or warmer?"), 0.5, 2.0, 3.9 (A · colder / B · warmer), 6.5 (cold air spills out low),
11.2 (cutaway, "a fridge doesn't make cold"), 13.4 (it PUMPS HEAT, heat IN tag), 17.3 (compressor 100 W), 19.8 (−200 W from the room), 22.2 (300 = 200 + 100 W, +300 W at the coils),
25.5 (−200 + 300), 27.9 (= +100 W, B · WARMER ✓), 29.6 (lamp on, "= a 100 W bulb that never switches off"), 33.5 / 37.5 (air-conditioner question, thank-you, like & follow).

| Category | Score | Evidence / deductions |
|---|---|---|
| Accuracy | 24/25 | Qh = Qc + W and net heat = W for any COP (calc.py → calc_out.txt; OpenStax College Physics §15.5, OpenStax UP2 §4.3, Illinois Physics Van "Open Refrigerator"); COP 2 inside the textbook 2–6 range; "closed kitchen, door open, compressor nonstop" and "dots = model" on screen; numbers on screen = voice = caption (100 / 200 / 300 / +100 W). −1: 100 W and COP 2 are an example fridge, not a measured one (labelled "example"). |
| 3D / material / light | 24/25 | detailed fridge: skin/foam/liner walls with visible foam in the cutaway, gasketed door with bins, shelves, crisper, interior lamp, evaporator plate + tube, wire-and-tube condenser, compressor on grommets, copper lines; tiled kitchen, cabinets, pendant lamp; palette #E8E8E3/#D8CFBF/#34495E/#328F83/#D8A34A/#B94B42, roughness 0.45–0.70, key/fill/rim soft light, no clipping/neon. −1: food items are simple shapes. |
| Hook / story | 19/20 | door already moving at frame 0, question on screen at 0.0 s and spoken by 3.9 s, cold-air clue at 4.7 s, one A/B puzzle, why A tempts, visible proof (cutaway, flows, budget), answer B, follow-up AC question, thank-you + like/follow. −1: the A/B option pills arrive at 3.1/3.9 s (after the 2 s mark; the question itself is there from frame 0). |
| Motion / camera | 15/15 | door swing eased and stops at 100°; cold (dense) air falls out low and spreads on the floor along the open door, warm air rises at the back, room heat flows in above the top shelf, refrigerant beads follow the tubes and vanish inside the insulated wall; 0 interpenetrations (clip_check); camera: push-in, floor view, arc orbit round the side, cutaway panel lifts out of shot, push to the compressor, pull-back to the kitchen; no jumps. |
| Voice | 10/10 | Edge en-US-AndrewNeural (+4 %), numbers spoken correctly ("one hundred / two hundred / three hundred watts"), karaoke from the real word timings; no music; SFX synced (door seal + swing, cold-air rush, compressor hum + refrigerant hiss, panel slide, warm-air rush, lamp click, answer ping). |
| Export | 5/5 | as above. |
| **Total** | **97/100** | **0 critical errors** — every category ≥ 95 % of its max; total capped at 100; each score has evidence above. |

Render (accepted run): 2256 frames, Blender Cycles 5.3.1, 2 spp + OIDN, native 1080×1920, cloud 2-core CPU, 28.12 03:07:04 → 10:23:24 = 7 h 16 min wall, ≈ 11.6 s/frame
(plus the rejected 1st run 27.12 18:31 → 28.12 02:57). Spend €0.
Pinned-comment answer to the end question: an air conditioner is the same heat pump, but its hot side (condenser) sits outside, so the room keeps only the cold side.
