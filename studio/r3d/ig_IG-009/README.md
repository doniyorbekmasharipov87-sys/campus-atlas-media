# IG-009 — "What really holds a suction cup on glass?" (Instagram Reel)

IG/REGISTER.md row 09 (IG20 overlap: B50 O03). Producer task trig_01AKMoadGkds88Xv7QHzeknf, 28 Dec 2026 06:13 run. Instagram only.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 3 spp + OpenImageDenoise, native 60 fps (every frame rendered,
no interpolation), 2565 frames, 42.75 s. Gemini IG20 audit for O03: no audit document found in the shared folder at 28.12 06:20 (searched
"GEMINI", "suction"); the B50 O03 brief in CHATGPT_ALOQA (r = 20 mm, Δp = 30 kPa illustrative, "37.7 N is not a hanging-load claim") was applied:
every force here is labelled ideal/model, and no heavy-load test is shown.

## Story (one puzzle, A/B)
Hook (frame 0 moving: weight swinging, camera push-in): a 6 cm suction cup on a glass pane holds a 200 g brass weight. "NO GLUE. NO MAGNETS.
So what holds it? A · it SUCKS onto the glass / B · the AIR PUSHES it on"
→ cutaway (turned: glass at the bottom): PRESS — the cavity flattens (h 9 → 2 mm), the lip lifts, air molecules escape under it, the lip reseals
→ LET GO — the rubber springs back (h 2 → 4 mm), SEALED, the 4 molecules left now have twice the space: inside ≈ ½ pressure (model)
→ wider: OUTSIDE 101 kPa, dense molecules, gold push arrows: ≈ 10 tonnes per m², "THAT PUSH = THE GRIP"
→ front view: sealed circle Ø 6 cm, area 28.3 cm²; perfect vacuum 101 kPa × 28.3 cm² = 286 N ≈ 29 kg; real cups leak → hold less (this model ≈ 143 N)
→ vacuum jar (model of the classic demo): pump, live gauge 101 → 51 kPa, at 51.4 kPa outside the cup lets go and the weight drops onto foam
→ answer "NOTHING SUCKS. AIR PUSHES." (B) over the opening shot (loop) → "Would it work on the MOON?" + thank-you + like/follow.
Pinned-comment answer: no — the Moon has (almost) no air, so nothing pushes the cup on.

## Numbers (calc.py → calc_out.txt)
- Standard atmosphere p₀ = 101.325 kPa = 10.33 tonnes-force per m² (1.03 kg per cm²).
- Sealed circle radius 30 mm: A = π·0.03² = 28.27 cm². Perfect vacuum: F = p₀·A = 286.5 N = 29.2 kg-force (ideal upper limit).
- Model of this animation: paraboloid cavity, V = πR²h/2 ∝ h; pressed h = 2 mm at p₀, released and sealed h = 4 mm → Boyle: p_in = 50.7 kPa,
  grip (p₀ − p_in)·A = 143 N = 14.6 kg-force (= the brief's "half vacuum" figure).
- Jar: 200 g weight = 1.96 N → the cup lets go when p_out < p_in + W/A = 51.4 kPa. Pump modelled as exponential, τ = 4.35 s (gauge 101 → 51.4 kPa
  in 2.96 s). Fall 70 mm = 0.119 s (free fall, real time).
- Cross-check with the paper: r = 19 mm, 100 kPa → 113 N ideal; measured maximum ≈ 9 kg (≈ 78 % of ideal) on a smooth surface.
- Assumptions (on screen / caption): sea-level air, ideal seal, rigid glass, cavity volume ∝ depth, inside pressure constant while sealed,
  molecule dots not to scale (real air: ~2.5 × 10¹⁹ molecules per cm³).

## Sources (opened 28 Dec 2026)
- Tiwari & Persson, "Physics of suction cups in air and in water", Soft Matter 2019 — arXiv 1905.09042 (pull-off force from the pressure
  difference over the cup area; full vacuum max πr₁²p_a; measured ~9 kg for r₁ = 19 mm) — https://arxiv.org/abs/1905.09042
- Purdue Physics Lecture Demonstrations 2A-01 "suction cups" (air pressure holds them; ideal 3-inch cup with total vacuum = upper limit) —
  https://www.physics.purdue.edu/demos/display_page.php?item=2A-01
- University of Sydney physics tutorial "Suction Cups" (lower pressure between cup and surface; the cup must seal to keep the difference) —
  https://www.physics.usyd.edu.au/super/physics_tut/activities/Properties_of_Matter/Suction_Cups.pdf
- Standard atmosphere 101.325 kPa (ISO 2533 / ICAO standard atmosphere).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, cup states, molecules,
hook/weight, jar, cameras) · `clip_check.py` (dots vs rubber/glass section, every frame ±1/240 s: 0 violations) · `scene.py` (Cycles scene,
native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic9) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4, CRF 15,
for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
