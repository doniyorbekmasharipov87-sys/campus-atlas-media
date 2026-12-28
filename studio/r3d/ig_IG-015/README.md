# IG-015 — "A light ball on a heavy ball: can it bounce higher than it fell?" (Instagram Reel)

IG/REGISTER.md row 15. Producer task trig_01WTFQnEDep6hG1eo67e6TjQ, 29 Dec 2026 00:47 run. Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise (prefilter FAST), native 60 fps (every frame rendered, no interpolation). 2692 frames = 44.87 s.

## Story (one puzzle, A/B/C — TRAP QUIZ)
Hook (frame 0 already moving: the stack falls in slow motion ×12, camera pushing in): "Drop a tennis ball stacked on a basketball. How high will the tennis ball fly?"
→ A lower / B the same / C much higher; a perfect ball dropped alone only comes back to 1 m (real time, model)
→ super slow motion (model): the basketball hits the floor first and comes back up at v; the tennis ball still falls at v → they meet at 2v
→ the heavy ball flings it back: 2v + its own v ≈ 3v; with the real masses 2.65 v
→ flight (slow motion, camera rides up the 8 m height board): height ∝ speed², 2.65² ≈ 7 → 1 m down, 7 m up
→ the basketball gave its energy away: 0.65 v → only 0.42 m; energy split tennis 62 % / basketball 38 %
→ wide replay ×3 with height lines: perfect 7.0 m, real balls ≈ 3.3 m (estimate with measured bounce losses) = still > 3× the drop
→ follow-up: add a third, lighter ball (table-tennis ball 2.7 g) — how high could it go? (pinned comment: in the ideal limit 7v → 49× the drop) + thank-you.

## Numbers (calc.py → calc_out.txt)
- Basketball M = 0.600 kg (FIBA size 7: 567–650 g), tennis ball m = 0.058 kg (ITF: 56.0–59.4 g), M/m = 10.34; drop 1.0 m → v = 4.43 m/s.
- Ideal elastic, sequential collisions (floor first, then ball–ball; small gap): tennis ball 2.65 v → rises 7.01 m above the collision point; basketball 0.65 v → 0.42 m; energy conserved (6.455 J before/after), 62 % ends in the tennis ball. Limit M ≫ m: 3v → 9×; three balls: 7v → 49×.
- Real-ball estimate: floor–basketball e = 0.766 (FIBA bounce test: 1.8 m drop → 1.2–1.4 m to the top of the ball, d ≈ 0.243 m), ball–ball e = 0.745 (ITF rebound 135–147 cm from 254 cm, used as an assumption) → tennis ball 1.81 v → ≈ 3.3 m (labelled "estimate").
- 3D simulation (motion.py): the same masses with ideal linear-spring contacts (floor 4 ms, ball–ball 1.5 ms, no damping), dt 2 µs, gap 25 mm → 2.645 v, rise 7.02 m above contact, basketball 0.636 v (gravity acts during the 4 ms contact). On screen the calc values are used (2.65 v, 0.65 v, 0.42 m, 7.0 m).
- Assumptions on screen/caption: perfectly elastic model balls, no air drag, small gap between the balls (sequential collisions), heights measured from where the balls collide; real-ball value is an estimate; slow-motion factors labelled.

## Sources (opened 29 Dec 2026)
- HyperPhysics (Georgia State Univ.), "Double Ball Drop": small ball rebounds at nearly 3× the impact speed, rises to 9h when the large ball is much heavier — https://hyperphysics.gsu.edu/hbase/doubal.html
- FIBA Basketball Equipment (2018), ball weight 567–650 g (size 7) and bounce test 1,800 mm → 1,200–1,400 mm — https://refereeing.fiba.basketball/images/docs/doc/5ebfbbb5a9f17da0f62ab2174cebaa85/FIBABasketballEquipment2018.pdf
- ITF Technical Booklet 2023, ball mass 56.0–59.4 g, rebound 135–147 cm from 254 cm — https://www.itftennis.com/media/4420/2023-technical-booklet.pdf
- Idea brief: IG/IDEAS.md row 15 (ALQ 21.12 audit; appstate.edu demo).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +8 %, word timings) · `motion.py` (spring simulation, time-warps from the real voice word times, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic15) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920) · `qa_frames.py`.
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
