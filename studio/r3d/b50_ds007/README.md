# CAE-B50-DS007 — "Two books that refuse to separate" (YouTube Short)

Batch CAE-B50 item 03 (batch/B50/REGISTER.md, brief batch/B50/MASTER_PACK.md §03). Producer task trig_01BdCmdRVcopdbFggLxMXYLE, 24 Dec 2026 06:47 run.
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, light tree off, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2400 frames, 40.0 s.
Look (owner 23.12): matte — warm grey table #9E9990 (roughness 0.68), paper #E5DED0 (0.62, sheen 0.25, fibre bump), soft covers blue #4A6F94 / green #5E8C6A (0.62), brushed steel clamps/posts (0.45–0.55), soft key/fill/rim area lights, AgX. No orange/amber, no neon.

## Files
- `bgeom.py` (+ `bcheck_out.txt`) — sheet geometry and force model. Each book = 60 sheets + 2 soft covers = 62 layers. At the spine the layers touch (spacing 0.30 mm); in the overlap zone the layers of A and B alternate, so each layer must move twice as far from the middle → it bends over the fan-out length d = 30 mm (smootherstep, C²). Interpenetration test over 2001 x-samples × every neighbouring pair: min clearance **0.06 mm** (fan-out and overlap), stack bottom 0.05 mm above the table.
- `motion.py` — timeline (gauge extension, single-pair slide, exploded separation, tension-map reveal, arrows), shots, voice start times.
- `scene.py` — Blender scene: 124 swept sheet solids, spines, clamp jaws + screws, cords, helical springs rebuilt every frame (length = rest 46 mm + extension), sliding posts on rails; single-pair rig; force arrows; per-sheet colour = model tension.
- `labels.py` (label anchors through the camera), `composite.py` (overlays, karaoke captions, SFX, mix, encode), `voice.txt`, `voice.sh`, `voice_timings.txt` (Edge en-US-AndrewNeural +4 %, word timings), `render_all.sh` (resumable).
- Order: `voice.sh`, `render_all.sh`, `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Mechanism shown (Alarcón et al., PRL 116, 015502, 2016)
- Sheets fan out between the clamp (spine) and the contact zone; sheet n (counted from the middle) is tilted by sin θₙ ≈ nε/d (paper: H_n = nε/d).
- Part of the pull along a tilted sheet becomes a normal load on the sheets below (Physics Today: "a component of the local traction Tn … results in a local normal force"); friction f ≤ μN then adds to the next sheet's tension: Tₙ − Tₙ₊₁ = 4μHₙTₙ (factor 4 = two books × two faces).
- Continuum solution T(z) = T*·exp[α(1 − z²)], z = n/M, α = 2μεM²/d; total 𝒯/(2MT*) = √(π/4α)·e^α·erf(√α). The middle sheets carry the most tension (shown as the colour map; labelled "model, not a measurement").
- Removing every other sheet → traction scales linearly with the sheet number (Physics Today); a tenfold increase in sheets (M = 12 → 100) → about four orders of magnitude more traction (arXiv abstract page / PRL).

## Calculation ledger (python3 bgeom.py → bcheck_out.txt)
Assumptions (stated on screen): μ = 0.7 (paper-on-paper; the PRL fit for one experiment is 0.73 ± 0.02), real sheet thickness ε = 0.10 mm (PRL value), d = 30 mm (PRL used d₀ = 11–22 mm and varied d), T* = 0.01 N (the PRL fitted microscopic traction).
- 2M = 30 sheets per book (M = 15): α = 2·0.7·1e-4·15²/0.03 = **1.05**, gain = √(π/4.2)·e^1.05·erf(1.025) = **2.107**, total = 30·0.01·2.107 = **0.632 N** (flat sheets 0.30 N).
- 2M = 60 sheets per book (M = 30): α = **4.2** (×4), gain = **28.73**, total = 60·0.01·28.73 = **17.2 N**.
- Ratio 17.238 / 0.632 = **27.3 → "about 27 times"** (voice and screen). The discrete sum of the per-sheet balance gives 0.614 N and 22.6 N (ratio 37) — the continuum formula is the one the paper uses; we quote it and call it "this model".
- Real tilt of the outer sheet: sin θ ≈ Mε/d = 30·0.1/30 = 0.1 → **5.7°**. Drawn: layer spacing 0.30 mm (×3) with the same d → angles drawn ×3 (label "sheets drawn ×3 thicker, angles exaggerated ×3").
- Single pair: N is just the weight of the overlapping paper (a 120×90 mm sheet of 80 g/m² paper weighs ≈ 0.86 g ≈ 0.008 N), so f ≤ μN is tiny — said qualitatively on screen ("tiny"), no number.
- Gauge spring extension in the animation (18 → 26 mm) is illustrative; no force values are attached to it.
- No claim of "impossible" and no unmeasured kN figures (brief QA). The exploded separation at 28.8–33.2 s is labelled "exploded view … not a real pull".

## Narration (Edge en-US-AndrewNeural +4 %, AI voice — owner decision 24 Dec)
Two books, pages shuffled together. Pull hard, and they won't let go. · A single overlapping pair slides apart easily. · But near the spine, every page bends to reach its slot. · So each page is pulled at a slight angle, and part of that pull presses on the pages below. · More pressure, more friction, more load on the next page. The pull feeds itself. · In this model, doubling the pages makes the grip about twenty-seven times stronger. · In lab tests, about ten times more sheets took ten thousand times more force. No glue. Just friction. · Thanks for watching! Subscribe for a new hidden mechanism every day.

## Sources (opened 24 Dec 2026)
- H. Alarcón, T. Salez, C. Poulard, J.-F. Bloch, É. Raphaël, K. Dalnoki-Veress, F. Restagno, "Self-amplification of solid friction in interleaved assemblies", Phys. Rev. Lett. 116, 015502 (2016); arXiv:1508.03290 — https://arxiv.org/abs/1508.03290 (model, α, erf formula, ε = 0.10 mm, μ = 0.73, T* = 0.01 N, tenfold → four orders of magnitude).
- K. Dalnoki-Veress, T. Salez, F. Restagno, "Why can't you separate interleaved books?", Physics Today 69(6), 74 (2016) — https://physicstoday.aip.org/quick-study/why-cant-you-separate-interleaved-books (mechanism wording, linear scaling with every other sheet removed). Note: its sheet thickness "0.01 mm" disagrees with the PRL's 0.10 mm; we use the PRL value.
