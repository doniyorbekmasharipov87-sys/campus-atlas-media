# IG-011 — "Will melting ice overflow a full glass?" (Instagram Reel)

IG/REGISTER.md row 11. Producer task trig_01AKMoadGkds88Xv7QHzeknf, 28 Dec 2026 12:13 run. Instagram only.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, transmission bounces 10, native 60 fps
(every frame rendered, no interpolation), 2606 frames, 43.43 s.

## Story (one puzzle, A/B/C)
Hook (frame 0, camera already moving, the cube already drifting): a brim-full rocks glass with one ice cube, "FULL GLASS + ICE — melts → will it OVERFLOW?"
A overflows / B stays level / C drops (labels by 1.5 s) → cutaway (same model cut by the plane y = 0): water expands ~9 % when it freezes, 91.7 % of the
cube below the surface (cut face teal) → it pushes aside its own weight: 100 g of ice → 100 mL of water → the cube itself is 109 mL: 100 below + 9 above
(cut face gold) → time-lapse melt in the cutaway, the cube shrinks and rounds while it floats, the water line never moves (level change 0.0 mm) → hero:
still brim-full, B ✓ → follow-up "Why does melting SEA ice still raise the ocean a little?" + thank-you + like/follow.
Pinned-comment answer: sea water is denser (≈1.026 g/mL) than the fresh meltwater, so 100 g of sea ice displaces only 97.5 mL of sea water but melts into
100 mL of fresh water: ≈ 2.6 % more (Noerdlinger & Brower 2007) — small, and partly offset by the cold meltwater contracting.

## Model (motion.py, scene.py)
Glass: rocks tumbler, outer Ø 84 → 90 mm, 100 mm tall, wall 3 mm, base 10 mm, IOR 1.50. Water: IOR 1.333, water line 1.5 mm under the rim.
Ice: one 100 g cube = 109.1 mL, superellipsoid |x|^p+|y|^p+|z|^p = a^p (p = 8, 48.8 mm), IOR 1.31, frosted skin + faint milky core, a few air bubbles.
Float height solved numerically from Archimedes (91.7 % of the volume below the water line); while melting, p goes 8 → 3 (rounder) and the volume
shrinks to 0 (time-lapse), the cube keeps floating at its new equilibrium; the water line stays at the same height (meltwater exactly fills the
displaced volume — ideal: same temperature, no evaporation, fresh water). Cutaway: glass, water and cube cut by y = 0 (near half removed), cube cut
face teal below / gold above the water line. Soft 3-point light (key, fill, rim), lights invisible in reflections/refractions; light neutral
background #E8E8E3, warm wood table, dark-blue felt coaster.

## Numbers (calc.py → calc_out.txt)
- ice 0.917 g/mL, water 1.000 g/mL → 100 g ice = 109.1 mL; floating: 100.0 mL below (91.7 %), 9.1 mL above (8.3 %).
- meltwater 100 g = 100.0 mL → level change 0.
- 1/0.917 = 1.090 → water expands ≈ 9 % on freezing.
- Sea ice (follow-up): displaces 100/1.026 = 97.5 mL of sea water, melts into 100 mL fresh → +2.5 mL (2.6 %).
- Real glasses: the level can shift by a hair as the water temperature changes (UIUC answer) — noted on screen.

## Sources (opened 28 Dec 2026)
- University of Illinois Physics Van, "Ice Cube Floating in a Glass of Water" — floating ice displaces exactly its weight; the melt fills the same volume; small temperature effects — https://van.physics.illinois.edu/ask/listing/1650
- University of Reading, "Melting of floating ice and sea level" (2015): ice 917, fresh water 1000, sea water 1026 kg/m³; (ρsea − ρfresh)/ρfresh ≈ 2.6 %; cites Noerdlinger & Brower 2007 — https://blogs.reading.ac.uk/weather-and-climate-at-reading/2015/melting-of-floating-ice-and-sea-level
- Noerdlinger & Brower (2007), "The melting of floating ice raises the ocean level", Geophys. J. Int. 170, 145 — https://academic.oup.com/gji/article-pdf/170/1/145/5920279/170-1-145.pdf

## Files / order
`voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline from the real voice lengths, ice pose, cameras) ·
`composite.py times` → `composite_times.py` (highlight times used by scene.py) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh`
(resumable, TC=/home/claude/ic11) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4, CRF 15) · `composite.py audio`, `composite.py video OUT`.
