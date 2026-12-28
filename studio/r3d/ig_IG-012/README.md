# IG-012 — "Can you drink through a 20-metre straw?" (Instagram Reel)

IG/REGISTER.md row 12. Producer task trig_017ZaPdDp5tfgFNx5dT8U71s, 28 Dec 2026 12:47 run. Instagram only.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise (HIGH quality in the three glass shots,
BALANCED elsewhere), native 60 fps (every frame rendered, no interpolation), 2434 frames, 40.57 s.

## Story (one puzzle, A/B)
Hook (frame 0, camera already moving, blue water already climbing the straw): a glass of water, a clear straw that rises out of frame beside a
survey mast with 1 m stripes — "20 m STRAW — could you drink through it?" A yes, suck harder / B no, never → cutaway at the glass: you never
pull a drink, sucking lowers the pressure inside, the air outside (101.3 kPa, teal arrows) pushes it up → climb with the column: every metre
needs 9.8 kPa (live gauge h + ρgh), 10 m needs 98.1 kPa → the air gives only 101.3 kPa: even with a perfect vacuum the column stops at 10.33 m
(gold ring) with an empty straw above → macro: at 20 °C the water boils in the vacuum, vapour pushes back, the column settles at ≈ 10.1 m →
dive from the vacuum pump at 20 m down the empty straw: B ✓ (20 m would need 196 kPa) → follow-up "How do the tallest trees lift water over
100 m?" + thank-you + like/follow, loop back to the glass.
Pinned-comment answer: trees do not suck from the top with air pressure — evaporation in the leaves pulls on unbroken water columns in narrow
xylem tubes, held together by cohesion (the water is under tension, negative pressure; cohesion–tension theory). The tallest measured redwoods
are ≈ 112–116 m (Koch et al. 2004, Nature 428: 851).

## Model (motion.py, scene.py)
Glass: rocks tumbler (IG-011 model), outer Ø 84 → 90 mm, 100 mm, wall 3 mm, IOR 1.50; water (lightly blue-dyed so the column is visible) IOR 1.333,
surface = 0 m of the mast. Straw: clear plastic tube Ø 8 mm, wall 0.5 mm, IOR 1.49, from the glass floor to a vacuum pump 20.30 m above the
water surface; clipped every metre to a 5 × 5 cm light-grey survey mast with a dark-blue stripe at every metre, numbers 1–20 and 10 cm ticks.
Column height h(t): model speed (illustrative) 0 → 9.8 m at "ninety-eight", eases to 10.33 m at "ten point three" (P0/ρg, ρ = 1000), then
boiling (vapour bubbles nucleating near the top, rising and popping) and a slow settle to 10.11 m ((P0 − 2.34 kPa)/(998.2 · g)).
Cutaway = the same glass, water, straw and column cut by the plane y = 0. Light: two soft suns (key + fill) + 2 soft disk areas near the glass,
none visible in reflections/refractions; background #E8E8E3, light wooden floor, dark-blue felt coaster. Palette per IG/GUIDE ★.

## Numbers (calc.py → calc_out.txt)
- ρ g h with ρ = 1000 kg/m³, g = 9.80665 m/s²: 1 m → 9.8 kPa, 5 m → 49.0 kPa, 10 m → 98.1 kPa, 20 m → 196.1 kPa.
- Standard sea-level air 101.325 kPa → perfect vacuum limit h = P0/(ρg) = 10.33 m (≈ 34 ft; "about 30 feet" in LibreTexts / SciAm).
- 20 °C: vapour pressure 2.3388 kPa, ρ = 998.2 kg/m³ → h = 10.11 m.
- 20 m straw: needs 196.1 kPa, air gives 101.3 → short by 94.8 kPa.
- Real mouths cannot make a perfect vacuum: people already struggle at ~1 m (3 ft) straws, some manage ~2.4 m (8 ft) (Scientific American / Science Buddies) — not shown as a number on screen.

## Sources (opened 28 Dec 2026)
- LibreTexts, Introductory Chemistry 11.1 "Extra-Long Straws": perfect vacuum → sea-level air pushes water up ≈ 10.3 m; 101,325 N/m² — https://chem.libretexts.org/Bookshelves/Introductory_Chemistry/Introductory_Chemistry_(LibreTexts)/11%3A_Gases/11.01%3A_Extra-Long_Straws
- Scientific American (Science Buddies), "A Really Long Straw": a complete vacuum lifts water about 30 ft; air pushes the drink — https://www.scientificamerican.com/article/a-really-long-straw/
- LibreTexts reference table S3 "Vapor Pressure of Water": 2.3388 kPa at 20 °C — https://chem.libretexts.org/Ancillary_Materials/Reference/Reference_Tables/Solvents/S3%3A_Vapor_Pressure_of_Water
- Koch, Sillett, Jennings & Davis (2004), "The limits to tree height", Nature 428, 851–854 (tallest redwoods 112.7 m; water under tension) — https://link.springer.com/article/10.1038/nature02417

## Files / order
`voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline from the real voice lengths, column
height, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic12) · `commit_parts.sh`
(600-frame raw blocks → parts/raw_pN.mp4, CRF 15) · `composite.py audio`, `composite.py video OUT`.
