# IG-029 — "One handle: how does a single-lever tap mix hot and cold?" (Instagram Reel)

Producer run 31 Dec 2026 12:13 Helsinki (trig_01AKMoadGkds88Xv7QHzeknf). Real 3D, Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered, 1 spp + OIDN. Edge TTS en-US-AndrewNeural (+14 %), no music, €0. Units in the scene = millimetres. Idea IG/IDEAS.md #29 (ALQ 21.12 Hidden Engineering #5); not in the IG20/Gemini list (no Gemini audit needed). Duplicate check: no tap / faucet / mixer topic in POSTED.md.

## Story (44.1 s, 2647 frames)
1. 0–6.3 s — tall single-lever basin mixer behind a round ceramic vessel basin, water already running at frame 0 and the lever already lifting; "ONE HANDLE. TWO JOBS?"; live model readout (FLOW bar + °C): lift → more flow, turn left → 53 °C, right → 17 °C.
2. 6.5–11.4 s — A: two hidden valves / B: one plate that slides + turns; camera moves in to the lever.
3. 11.8–19.0 s — lever closes (stream detaches and falls), cutaway: the viewer-side half of body, spout and cartridge housing slides away; cartridge, 2 ceramic discs; exploded view lifts the upper disc + slider + stem + lever; FIXED disc with HOT / COLD / OUT holes.
4. 19.3–26.6 s — the upper disc comes back (outline view: rim white, hollow gold); top view; lever lift (slowed) slides the disc 5 mm → the hollow opens both inlets (open areas light up red/blue, live mm²).
5. 27.0–34.6 s — lever turn −25° rotates the disc: hot 13.5 mm² / cold 2.2 mm² → 53 °C; back to centre: half and half, (60 + 10) ÷ 2 = 35 °C, model assumptions on screen.
6. 34.9–40.3 s — Answer B "one plate, two motions"; assembly returns, cutaway closes, water runs; follow-up "Why does your shower turn HOT when someone flushes?"
7. 40.7 s – end — thank-you + like/follow.

## Numbers and facts (calc.py → calc_out.txt, discs.py)
| Quantity | Value | Source |
|---|---|---|
| principle | a fixed ceramic disc with hot and cold inlet holes; a moving ceramic part whose cavity can span both holes; moving it changes how much of each hole is open; smoothed flat faces seal, no seals between the moving parts | Zucchetti patent US4163460A "Single-control type of hot cold water mixer" (priority IT 26.07.1976, granted 07.08.1979) — https://patents.google.com/patent/US4163460 ; KWC patent US5341845A (lower ceramic control disc fixed to the housing, upper disc moved) — https://patents.google.com/patent/US5341845 |
| two ceramic discs, holes for cold, warm and mixed water | "two ceramic discs, each with three holes" (paraphrase) | BLANCO "Single-lever taps" — https://www.blanco.co.uk/taps/variants/single-lever-tap/ |
| lift = flow, turn = temperature | "lift the handle … to start the flow and turn to control water temperature" | Victorian Plumbing "How a bathroom tap works" — https://www.victorianplumbing.co.uk/bathroom-ideas-and-inspiration/how-a-bathroom-tap-works |
| hot 60 °C, cold 10 °C (example) | hot water stored ≥ 60 °C; cold kept below 20 °C | HSE "Hot and cold water systems" (Legionella) — https://hse.gov.uk/Legionnaires/hot-and-cold.htm |
| mixing | T = (Q_h·60 + Q_c·10)/(Q_h + Q_c); equal flows → 35 °C | energy balance, calc.py |
| model disc | hot/cold holes 22.7 mm² each, OUT 82.4 mm²; full lift 19.5° → slide 5.0 mm (stem 15 mm below the pivot) → open hot 9.7 + cold 9.7 mm² → 35 °C; turn −25° → 13.5 / 2.2 mm² → 52.9 °C; +25° → 17.1 °C | own model (discs.py, shapely), flow ∝ open area at equal supply pressure — labelled "model" |
| follow-up | a flush draws cold water, the cold-side pressure drops and a mixer without pressure balancing runs hotter | Wikipedia "Pressure-balanced valve" — https://en.wikipedia.org/wiki/Pressure-balanced_valve |

## Honesty notes
Generic cartridge of our own design (hole and hollow shapes, 19.5° lift, ±25° turn are model values; real cartridges differ in shapes, travel and in which motion is a slide or a turn — some, like the KWC design, use rotation for both). Temperatures are the model's mixing of 60 °C and 10 °C at equal pressure with flow ∝ open area, shown as "model readout". The lift in the top view is slowed (labelled). The exploded view separates parts that are pressed together in the real tap. Water stream: falling front/tail from free fall (g = 9.81 m/s²), width from flow continuity (illustrative). No brand, no repair/disassembly instructions.

## Files
scene.py (Cycles scene), discs.py (disc geometry + open areas), motion.py (timeline from the voice word timings, lever keys, stream, camera, projection), composite.py (overlays, karaoke, SFX, mix, encode), voice.txt / voice.sh / voice/, calc.py, render_all.sh (resumable background render into $TC/fr), commit_parts.sh, qa_frames.py, preview/ (stills before the full render), qa/QA.md.
