# IG-013 — "An EMPTY lift going down — why does the motor have to work?" (Instagram Reel)

IG/REGISTER.md row 13. Producer task trig_01AKMoadGkds88Xv7QHzeknf, 28 Dec 2026 18:13 run. Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, native 60 fps (every frame rendered,
no interpolation), 2643 frames, 44.05 s.

## Story (one puzzle, A/B)
Hook (frame 0 already moving: the empty car is leaving floor 10, camera pulling back): "EMPTY lift going DOWN — does the motor WORK?"
→ A · no, gravity does it / B · yes, it works hard
→ follow the ropes: machine room, traction sheave + deflector sheave turning with the real rope travel → a second weight: the counterweight
→ car and counterweight cross half-way: car 1000 kg (model), counterweight 1500 kg = car + ½ of the 1000 kg rated load
→ empty car down = heavier counterweight up: the motor lifts the 500 kg difference → ≈ 5 kW at 1 m/s (meter, ideal model)
→ hard cut: FULL car (40 × 25 kg test weights = 1000 kg) going down: car side 2000 > 1500 kg → the motor only brakes and can feed power back
→ Answer B: empty ↓ and full ↑ = motor drives; empty ↑ and full ↓ = motor brakes (same 500 kg difference)
→ follow-up: when does a lift need almost no power? (pinned-comment answer: when the car is about half full, ≈ 500 kg ≈ 6–7 people,
  car side = counterweight, the motor only overcomes friction) + thank-you + like/follow.

## Numbers (calc.py → calc_out.txt)
- Counterweight = car + 40–50 % of the rated load (TK Elevator); model: car 1000 kg, rated load 1000 kg, 50 % → **1500 kg**.
- Empty car: 1000 vs 1500 kg → **500 kg** unbalance on the counterweight side; going down the motor lifts it: P = m g v = 500 × 9.81 × 1.0 = **4.9 kW ≈ 5 kW**.
- Full car (1000 kg load): 2000 vs 1500 kg → 500 kg unbalance on the car side; going down the motor brakes (−4.9 kW, can be regenerated).
- Half load (500 kg): balanced → only friction/losses (follow-up answer, not shown).
- Ideal model stated on screen: no friction, no rope mass, no drive losses. Speed 1.0 m/s and accel 0.6 m/s² are model values.
- 40 test weights × 25 kg = 1000 kg; each 0.30 × 0.14 × 0.086 m = 3.6 L of cast iron (7.0 kg/L → 25 kg).

## Sources (opened 28 Dec 2026)
- TK Elevator, Classroom on demand — Counterweights: counterweight = cab structural weight + 40–50 % of the rated load; it moves opposite the cab and reduces the work of the machine — https://tkelevator.com/us-en/tools/classroom-on-demand/counterweights.html
- Otis ReGen drive brochure: power is generated when the elevator "travels up with a light load, travels down with a heavy load and during … deceleration" — https://www.otis.com/documents/256045/6552829/Regen_Drive_UK.pdf
- ASME, Energy-efficient elevator technologies: regenerative drives send power back to the building when the motor acts as a generator — https://www.asme.org/engineering-topics/articles/elevators/energy-efficient-elevator-technologies

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline from the voice, rides, cameras, power model) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic13) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
