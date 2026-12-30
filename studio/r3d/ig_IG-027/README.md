# IG-027 — "The lighter weight wins the see-saw — why?" (Instagram Reel)

IG/REGISTER.md row 27 (IG-026 coupon blocked this run: too close to the −20 %/+20 % discount Reel on IG 30.12 12:00). Producer task trig_017ZaPdDp5tfgFNx5dT8U71s, 30 Dec 2026 12:47 run. Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise (balanced, fast prefilter), native 60 fps (every frame rendered, no interpolation).

## Story (one puzzle, A/B — TRAP QUIZ)
Hook (frame 0 already moving: camera push-in, the 2 kg weight still swinging on its stirrup): "2 kilograms against 1 kilogram. Which side goes down?"
→ A = the heavy side, B = the light side → pull the lock pin → the LIGHT side goes down (real time) → replay slowed ×4
→ front view: the secret is distance, 10 cm vs 30 cm from the pivot → weight × distance: 2 × 10 = 20, 1 × 30 = 30, 30 beats 20
→ slide the 1 kg in to 20 cm, pull the pin: the beam stays level (balanced) → 2 cm farther out: it tips again
→ answer B + follow-up "why is a door handle always far from the hinges?" (pinned comment hint) + thank-you.

## Numbers (calc.py → calc_out.txt)
- Torque τ = m·g·d (force vertical, beam level): 2 kg × 10 cm = 20 kg·cm = 1.962 N·m; 1 kg × 30 cm = 30 kg·cm = 2.943 N·m → light side wins, 1.5×.
- Balance for 1 kg: 2 × 10 / 1 = 20.0 cm. At 22 cm: 2.158 N·m vs 1.962 N·m → tips.
- Motion model: oak beam 800 × 40 × 18 mm (ρ ≈ 700 kg/m³ assumed → 403 g), pivot through its centroid → its own weight gives no torque; I = 0.0215 + 2·0.1² + 1·0.3² = 0.1315 kg·m², α = 0.981 / 0.1315 = 7.46 rad/s² → reaches the 10° rubber stop in 0.216 s (shown real time, then slowed ×4 = 0.87 s). At 22 cm: α = 2.18 rad/s², 0.40 s.
- Hanging weights: stirrup pins run in a slot on the axle line, so each weight acts at its horizontal distance from the axle at any tilt; at exactly 20 cm the system is neutral (stays where released). Weight swing (pendulum L ≈ 0.115 m) after the stop: a few degrees, damped (illustrative).
- Brass hook weights: 2 kg body Ø62 × 80 mm, 1 kg Ø50 × 64 mm (ρ 8.4 g/cm³ → 2.03 / 1.06 kg incl. rounding).
- On screen/caption: model, g = 9.81 m/s², 1 kg·cm ≈ 0.098 N·m, replay slowed ×4.

## Sources (opened 30 Dec 2026)
- OpenStax College Physics 2e §9.2 "The Second Condition for Equilibrium": τ = rF sin θ, "the magnitude of the torque is greater when the lever arm is longer", door near the hinges opens slowly, Example 9.1 seesaw (the heavier child must sit closer) — https://openstax.org/books/college-physics-2e/pages/9-2-the-second-condition-for-equilibrium
- Brass density ≈ 8.4–8.7 g/cm³ (OIML R111 weights are typically stainless steel or brass; illustrative shape only).
- Idea brief: IG/IDEAS.md row 27 (T21 IG trap; brief used 200 g/100 g at 10/30 cm — same ratio, scaled ×10 to kg so the weights read at phone size).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +8 %, word timings) · `motion.py` (timeline from the real voice lengths, θ(t), weight swings, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic27) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920). Preview stills (owner order 29.12 22:30): `preview/`.
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
