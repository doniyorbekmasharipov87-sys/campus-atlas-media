# IG-021 — The escalator climbs — why don't the steps tilt?

Instagram Reel, producer run trig_01AKMoadGkds88Xv7QHzeknf 00:13 (30 Dec 2026). Real 3D Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered (front views 1 spp, cutaway side views 2 spp — the fine tread ribs alias at grazing angles with 1 spp — both + OpenImageDenoise); Edge TTS en-US-AndrewNeural (+12 %); motion-synced SFX, no music.

**Final:** videos/ig/2027-01-04_IG-021_escalator_steps_stay_level.mp4 — QA 97/100 (qa/QA.md).

**Puzzle:** an escalator climbs at 30°, yet every step stays level (a mug of coffee rides up without spilling). What keeps them level? A a motor tilts each step · B two wheel pairs on two tracks · C gravity. **Answer: B.** Each step is a rigid body carried at two points: the step axle with its chain wheels (pulled by the step chain, teal track 1) and a pair of trailer wheels (gold track 2). On the slope the two tracks run parallel, so the wheel-to-wheel line of every step keeps the same direction → the step cannot rotate → the tread stays level. At the landings the tracks change their spacing (in this model the vertical gap of the two wheel lines goes from 17 cm on the slope to 0 on the flat) and the steps line up into a flat floor before the comb. Under the floor the steps turn around the drive sprocket and ride back upside down. Follow-up: why can't an escalator climb at 60°?

## Number ledger (calc.py → calc_out.txt)
| Number | Value | Source / method |
|---|---|---|
| step pitch / tread depth | 40 cm | KONE Escalator Planning Guide (GB): EN 115-1 horizontal steps — 3 steps = 1200 mm |
| rise per step | 40 cm × sin 30° = 20 cm | calc.py (model geometry) |
| max inclination | 30° (35° only for ≤ 6 m rise and ≤ 0.5 m/s) | EN 115-1 as quoted in KONE planning guides (kone.co.uk GBIR, kone.fi) |
| speed | 0.5 m/s (EN 115-1 max 0.75 m/s) | KONE planning guide |
| flat steps at landings | ≥ 2 (model: 3 = 1.22 m before the top comb) | KONE planning guide (EN 115-1) |
| transition radii | model 1.5 m (EN 115-1 min 1.0 m at ≤ 0.5 m/s) | KONE planning guide |
| track gap | wheel lines 17.3 cm apart vertically on the slope, 0 on the flat (model) | calc.py, V = (0.30, 0.00) m |
| step width | 1.0 m (KONE: 600 / 800 / 1000 mm) | KONE planning guide |

## Mechanism sources
- HowStuffWorks, "How Escalators Work" (escalator1.htm): "Each step in the escalator has two sets of wheels, which roll along two separate tracks." "The tracks are spaced apart in such a way that each step will always remain level." "At the top and bottom of the escalator, the tracks level off to a horizontal position, flattening the stairway."
- KONE Escalator Planning Guide (kone.co.uk, kone.fi): inclination 30°/35° rules, speeds, step widths, horizontal steps, transition radii (EN 115-1).
- Generic step design (cast step with grooved tread, cleated curved riser, step axle + trailer wheels, step chain, combs) — IG/IDEAS.md brief (Transport NSW; US 5219060).

## Model notes / honesty
- Generic escalator, no brand; simplified (no handrail drive, no truss diagonals, no safety switches). On-screen note "simplified generic design · real escalators vary".
- Motion is exact for the model: every step is placed from the chain path, trailer point = axle + constant offset on the working run (tread exactly level, tilt 0°). The curved riser is an arc of radius 40 cm about the step's own rear tread edge, so the neighbour's tread end always sits on it; riser cleats run in the neighbour's grooves.
- Collision check over the whole loop (check_geom.py → check_geom_out.txt): deepest overlap of neighbouring step side outlines ≤ 1 mm (contact of the flush tread ends on the flat), no step point above the landing floor plates under the combs. Turnarounds: the step turns with the chain (linear, over the middle 84 % of the half-turn).
- Real speed 0.5 m/s in every shot (no slow motion).

## Files
motion.py (geometry, chain path, step placement, cameras, timeline from the voice) · scene.py (Cycles scene) · composite.py (overlays, karaoke captions, SFX, mix, encode) · voice.txt / voice.sh / voice/ · calc.py · check_geom.py · render_all.sh (resumable background render to $TC/fr) · commit_parts.sh (600-frame raw parts) · qa_frames.py (native PNG proof) · preview/ (owner preview stills) · qa/QA.md.
