# IG-018 — The kettle clicks off by itself — how does it know?

Instagram Reel, producer run trig_01AKMoadGkds88Xv7QHzeknf 12:13 (29 Dec 2026). Real 3D Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered; Edge TTS en-US-AndrewNeural (+8 %); motion-synced SFX, no music.

**Puzzle:** the switch never touches the water — A water temperature / B the sound / C the steam? **Answer: C.** A hidden tube carries steam from the top of the kettle down the handle to a bimetallic snap disc under the floor; when the water boils, steam heats the disc, it snaps inside out, a push rod opens the contacts, power off. Follow-up: why might a kettle with its lid open keep boiling (steam escapes through the top instead of the tube).

## Number ledger (calc.py → calc_out.txt)
| Number | Value | Source |
|---|---|---|
| α brass / α steel | 19 × 10⁻⁶ /K / 12 × 10⁻⁶ /K | OpenStax University Physics Vol. 2, Table 1.2 (thermal expansion coefficients) |
| 100 mm strips, +40 °C | brass +76 µm, steel +48 µm (ΔL = α L ΔT) | computed, calc.py |
| growth on screen | ×200 (brass +15.2 mm, steel +9.6 mm drawn) | labelled "growth shown ×200" |
| bonded strip 2 × 0.25 mm, +40 °C | curvature 0.81 /m, tip of a 100 mm cantilever ≈ 4.0 mm | Timoshenko, "Analysis of bi-metal thermostats", J. Opt. Soc. Am. 11 (1925) 233; E brass 9.0 × 10¹⁰ Pa, steel 20 × 10¹⁰ Pa (OpenStax College Physics Table 5.3) |
| bend on screen | 12 mm drawn on a 2 × 0.6 mm strip | labelled "bend shown ×3" + note with the real 4 mm |
| 100 °C boiling | sea level | Ingenia "How do kettles know when to switch off?" (2019) |

## Mechanism sources
- Ingenia (Royal Academy of Engineering), "How do kettles know when to switch off?", Issue 80, Sept 2019: steam channel in the handle from the top of the interior to the thermostat near the base; bimetallic disc snaps at a set temperature when steam reaches it; John C. Taylor; Strix schematic.
- Explain that Stuff, "How electric kettles work": steam whooshes down a tube, heats the thermostat and makes it flip; the disc pushes a lever that trips the circuit.
- US 4645910 A (1987), steam-responsive thermostatic control for electric kettles (steam tube from above the water level to the thermostat chamber).
- Philips support XC000003396: a kettle may not switch off if the lid is not closed properly (follow-up question).

## Model notes / honesty
- Kettle, tube route and switch unit are an illustrative, simplified model of a Strix-type steam control (no brand, no repair instructions). Disc layer thickness and dome height are exaggerated for visibility; strip growth ×200 and bend ×3 are labelled on screen.
- Steam above the spout/lid/water is a 2D soft overlay projected from the 3D spout, lid gap and water surface; steam inside the tube = small 3D puffs + teal arrows.
- Slow motion in the in-kettle snap macro is labelled.

## Files
scene.py (Cycles scene, `still` / frame-range modes) · motion.py (timeline from the real voice timings) · composite.py (overlays, karaoke captions, SFX, mix, encode) · voice.txt / voice.sh / voice/ · calc.py · render_all.sh (resumable background render to $TC/fr) · commit_parts.sh (600-frame raw parts for resuming) · qa_frames.py (native PNG proof) · qa/QA.md.
