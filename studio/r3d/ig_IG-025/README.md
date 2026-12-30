# IG-025 — How does your phone feel your finger through glass?

Instagram Reel, producer run trig_01AKMoadGkds88Xv7QHzeknf 12:13 (30 Dec 2026). Real 3D Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered (2 spp + OpenImageDenoise albedo/normal); Edge TTS en-US-AndrewNeural (+8 %); motion-synced SFX, no music.

**Puzzle:** no button, no hole, you barely press — so what does the screen detect? A pressure · B the heat of your skin · C electricity. **Clue:** in a wool glove the same tap does nothing. **Answer: C.** Under the cover glass sits a see-through grid of electrodes (projected-capacitive, mutual-capacitance type): rows (TX) send tiny pulses, columns (RX) listen. At every crossing an electric field couples TX to RX, and part of it fringes up through the glass. A fingertip is a conductor coupled to the body, so it takes ("steals") part of that fringe field and the measured TX–RX coupling at the crossings under it drops. The controller scans all crossings many times a second (touch sampling, typically 120 Hz in current phones), finds the dip and interpolates its centre — finer than the 5 mm grid. A wool glove insulates and keeps the skin away → no change; a snack sausage (salty, wet = conductive) works. Follow-up: why can rain drops make the screen tap by itself? (water conducts too → false touches).

## Number / fact ledger
| Item | Value used | Source |
|---|---|---|
| electrode layout | rows (X / TX) and columns (Y / RX), diamond pattern | Microchip Capacitive Touch Sensor Design Guide §2.2.5 "Surface Sensor Design" (onlinedocs.microchip.com): "A mutual capacitance touch surface consists of 'row' and 'column' electrodes … X and Y"; diamond pattern |
| electrode pitch | model 5 mm; on screen "≈ 5 mm (typical 4–6 mm)" | same page: row/column pitch 4 / 6 / 10 mm (min / typ / max) |
| X–Y gap | model 0.5 mm | same page: XY separation 0.25 / 0.5 / 1 mm |
| touch effect | finger → apparent DECREASE of X–Y (mutual) capacitance | MIT 6.2000 lab doc "touchsensor design" (circuits.mit.edu, Microchip-based): net result is an "apparent decrease in the X–Y capacitance"; body capacitance 100–200 pF; touch capacitance ≈ 0.89 pF example (12 mm electrode, 8 mm fingertip, 1 mm cover) |
| size of the drop | NOT given as a number: meter shows the share of model field lines still reaching RX (100 % → 75 %), labelled "model · illustrative" | — (no single pF value exists: Microchip §2.2.1 "there is no simple way to approximate the expected touch capacitance") |
| scan rate | "over a hundred times a second"; on screen "≈ 120 scans a second", note "touch sampling 120 Hz typical (60–240 Hz)" | Beebom "Screen Refresh Rate vs Touch Sampling Rate": 60 Hz = 16.6 ms, 120 Hz = 8.33 ms (iPhones since iPhone X), 240 Hz = 4.16 ms |
| glove / sausage | wool glove: no response; sausage works | TED-Ed "Why a sausage can do what your gloves cannot" (Wallace & Saini, 2022): Korea winter 2010, sausages used as styluses; Popular Science "Meat the iPhone Sausage Stylus" (Feb 2010) |
| phone size | 71.5 × 147.5 × 7.8 mm, cover glass 0.7 mm (generic model) | generic dimensions of a 6.1-inch phone; not stated as a fact on screen |
| centroid | grid crossings at x = −10 / −5 mm; found touch centre −8.98 mm vs true −9.0 mm (model Gaussian weights) | motion.py centroid() |

## Model notes / honesty
- Generic phone, generic home screen and "Notes" app (no brand, no logo).
- Electrodes are transparent ITO in reality: tinted teal/gold to show ("electrodes tinted to show"); exploded view lifts the glass 12 mm; macro electrode thickness exaggerated; field lines are a model drawing (64 lines, the 16 highest are taken by the finger).
- Scan view: x-ray fingertip, sweep shown slowed down (real full scan ≈ 8 ms).
- Cover glass rendered as a thin glass surface (reflection + faint tint, no refraction through the 0.7 mm sheet); the macro glass block is a refracting solid.

## Files
motion.py (timeline from the voice, geometry, tools, cameras) · scene.py (Cycles scene) · screens.py → tex/ (screen textures) · composite.py (overlays, karaoke, SFX, mix, encode) · voice.txt / voice.sh / voice/ · render_all.sh · commit_parts.sh · qa_frames.py · preview/ · qa/QA.md.
