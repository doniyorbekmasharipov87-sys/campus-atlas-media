# Venturi tube — "Squeeze the pipe. More pressure in the narrow part, or less?" (Instagram Reel, 24 Dec 2026 17:00 Helsinki)

Made by the reserve-builder run of 22 Dec 2026 09:33 (PLANNED.md row 2026-12-24 17:00 Instagram).
Real 3D, Blender Cycles 5.3.1, 540x960, 8 spp + OpenImageDenoise (BALANCED), 8 transmission bounces, light tree off, **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1320 frames, 22.0 s.
- `motion.py` — timeline, tube profile R(x), flow opening v1(t), exact 1D transport of the tracer beads (volume coordinate: each bead keeps its share of the flow, so it speeds up exactly 4× in the throat), piezometer heads from Bernoulli, slow-motion clock tau(t).
- `scene.py` — glass Venturi tube (Ø40 → Ø20 → Ø40 mm, 3 mm wall) filled with water (n = 1.333), 230 glowing tracer beads, three glass piezometer columns with live water levels and violet level rings, scale marks every 50 mm, chrome flanges/bolts, titanium stands, obsidian floor, soft backdrop; cyan / violet / white area lights (floor excluded by light linking), backlight strips that light only the glass.
- `labels.py` (anchors projected through the camera), `composite.py` (overlays, karaoke captions, SFX from the motion, encode), `voice.sh` + `voice.txt` (Edge en-US-AndrewNeural +13 %).
- Order: `voice.sh`, `render_all.sh` (resumes), `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Calculation ledger (python3 motion.py)
- Water ρ = 1000 kg/m³, g = 9.81 m/s². Ideal: incompressible, no friction losses, horizontal tube, same speed over each cross-section (1D).
- Pipe Ø40 mm: A₁ = π·0.020² = 12.566 cm²; throat Ø20 mm: A₂ = 3.142 cm² → A₁/A₂ = 4.00.
- Continuity A₁v₁ = A₂v₂: v₁ = 0.50 m/s → v₂ = 2.00 m/s; flow Q = A₁v₁ = 0.6283 L/s = 37.7 L/min.
- Bernoulli (same height): Δp = ½ρ(v₂² − v₁²) = ½·1000·(4.00 − 0.25) = **1875 Pa**; as a water column Δh = Δp/(ρg) = **191.1 mm** (19.1 cm).
- Columns (height above the axis = gauge pressure / ρg): inlet held at 300 mm → throat 108.9 mm; outlet 300 mm (ideal full recovery; a real tube loses a little in the diffuser).
- At t = 0 the flow is 0.15 m/s (throat column 282.8 mm); it opens smoothly to 0.50 m/s by 5.6 s, so the throat column falls on screen.
- Cones: converging half angle 10.3°, diffuser half angle 6.0° (long, gentle diffuser to avoid separation, as in real Venturi meters).
- Slow motion ×1/10 in the throat macro (7.35–11.05 s), labelled; everywhere else real time.

## Narration (Edge en-US-AndrewNeural +13 %)
Squeeze the pipe. More pressure in the narrow part, or less? · Watch the columns: over the throat, the water drops nineteen centimetres. · Same water every second, a quarter of the area: four times faster. · Speeding up needs a push from behind, so the pressure here is lower. · Eighteen seventy-five pascals. And after the throat, it comes back. · CTA: Thanks for watching! Follow for a new engineering question every day.

## Science checks
- Owner/Claude correction 21 Dec (PLANNED.md): the Venturi tube itself (A₁v₁ = A₂v₂, p + ½ρv² = const along a streamline, ideal incompressible flow) is fine; nothing about aircraft lift is said.
- "Push from behind": a fluid parcel only speeds up if the pressure behind it is higher than in front (Newton's 2nd law along the streamline) — the same statement as Bernoulli.

## Sources
- NPTEL (IIT Kanpur), Fluid Mechanics lecture 15, Venturimeter: continuity + Bernoulli between inlet and throat; "the velocity reaches its maximum value and pressure reaches its minimum value at the throat"; the long diverging part recovers pressure and avoids loss by separation: https://archive.nptel.ac.in/content/storage2/courses/112104118/lecture-15/15-1a_mesure_flow_venturimeter.htm
- Case Western Reserve University physics demos, Venturi tube theory: speed greatest and pressure lowest at the throat; Bernoulli with A·v = const: https://case.edu/artsci/phys/courses/demos/ventthe.htm

## Filter (surprise · first frame · curiosity · 3D · science · originality · motion · SFX · rewatch · clarity)
Before production: 8·8·9·9·9·7·8·6·7·9 = 80 (the falling throat column is the visible result).
