# IG-030 — "The pool looks shallow — how deep is it really?" (Instagram Reel)

IG/REGISTER.md row 30. Producer task trig_017ZaPdDp5tfgFNx5dT8U71s, 31 Dec 2026 12:47 run (TikTok slots in the next 36 h held: 01.01 09:00 TT-003 queued, 01.01 16:00 TT-004 rendering). Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, native 60 fps (every frame rendered, no interpolation).

## Story (one puzzle, A/B/C — TRAP QUIZ)
Hook (frame 0 already moving: camera push-in, water rippling): "This pool looks one and a half metres deep. How deep is it really?"
→ A 1.5 m / B 2.0 m / C 1.2 m → the striped pole: above the water each stripe is 25 cm, under water they look squashed (real ray-traced refraction)
→ cutaway side view (true depth): light from the floor bends at the surface; the brain traces it back in a straight line → the floor "looks here", higher
→ straight down: real depth ÷ 1.33 → cutaway: 2.0 m real vs 1.5 m "looks" floor
→ low slant view across the pool: the pole looks bent, the pool even shallower → cutaway 60° ray: looks ≈ 1.0 m
→ answer B, 2.0 m, at the depth sign on the coping ("check the depth sign before you jump") → follow-up "does a fish see you closer or farther?" + thank-you.

## Fact ledger (calc.py → calc_out.txt)
| Claim (screen / voice / caption) | Value | Source |
|---|---|---|
| refractive index of fresh water (20 °C) | n = 1.333 | OpenStax College Physics 2e §25.3, Table 25.1 "Index of Refraction in Various Media" — https://openstax.org/books/college-physics-2e/pages/25-3-the-law-of-refraction |
| looking (near-)straight down, apparent depth = real depth ÷ n ("about 3/4 of the real depth") | 2.0 m ÷ 1.333 = 1.500 m | LibreTexts, Tatum *Geometric Optics* §1.4 "Real and Apparent Depth" — https://phys.libretexts.org/Bookshelves/Optics/Geometric_Optics_(Tatum)/01:_Reflection_and_Refraction/1.04:_Real_and_Apparent_Depth ; schoolphysics "Swimming pool" (2.0 m pool → 1.503 m apparent at the near end) — https://schoolphysics.co.uk/age16-19/Optics/Refraction/text/Swimming_pool/index.html |
| oblique view, meridional rays: h/h' = n cos θw / √(1 − n² sin² θw) | 60° from the vertical in air → 40.5° in water → h' = 0.987 m ("about 1 metre"); 45° → 1.25 m; 30° → 1.40 m | same LibreTexts §1.4 (formula); numbers computed in calc.py. Model: a point seen at that angle (rays near one line of sight); real eyes also see astigmatism, so "about". |
| far end of a pool looks much shallower | schoolphysics table: 2.0 m pool, apparent depth falls from 1.503 m to 0.213 m at 3.9 m and 0.023 m at 8.1 m | schoolphysics "Swimming pool" |
| 25 cm stripe under water, straight down | looks ≈ 18.8 cm | calc.py |
| fish follow-up (pinned comment) | seen from below near-vertically, a point 1.0 m above the water appears n × 1.0 = 1.33 m above → farther | same relation reversed (LibreTexts §1.4) |
| option C 1.2 m | distractor (wrong) | — |

On screen: "REAL RENDER · ray-traced water, n = 1.333" (hero shots: the squashed stripes and bent pole are real Cycles refraction through the rippled surface), "CUTAWAY · side view = true depth" (flat cut face seen square-on: no distortion). Ray diagrams are drawn from the formulas above (2D overlay projected through the render camera). Water colour = absorption model (tile colour × exp(−2·a·depth), a = 0.28/0.085/0.07 per m for R/G/B): look only, not data. Ripples ~1–3 mm (illustrative).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +8 %, word timings) · `motion.py` (timeline from the real voice lengths, cameras, ripples, ray geometry) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic30) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920) · `qa_frames.py`. Preview stills (owner order 29.12 22:30): `preview/`.
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
