# IG-002 — "Fold a sheet 20 times: 10 cm or 100 m?" (Instagram Reel)

IG/REGISTER.md row 02. Producer task trig_01AKMoadGkds88Xv7QHzeknf, 27 Dec 2026 06:13 run. Instagram only (owner 27.12 00:00).
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2460 frames, 41.0 s.

## Story (one puzzle)
Hook: a graph-paper sheet already folding, "FOLD IT 20× — how tall is the stack?" A · 10 cm / B · 100 m → live counter (folds, layers, thickness), h = 0.1 mm × 2ⁿ → macro side view: folds 6 and 7, the 8th fold lifts and springs back ("real paper jams at ≈ 7 folds") → ideal model at true scale: the stack (drawn as 2ⁿ A4 sheets) beside a mug (10 folds = 10.2 cm), a 1.75 m mannequin (14 folds = 1.64 m), a 4-storey house (17 = 13.1 m), a 30-storey tower (20 = 104.9 m, B ✓; "A · 10 cm needs only 10 folds") → orbit: strip needed ≈ 57 600 km (Gallivan), record 12 real folds with 1.2 km of tissue → end question "How many folds to reach the Moon?" (answer for the pinned comment: 42 folds = 439 805 km > 384 400 km; 41 folds = 219 902 km) + thank-you.

## Folding model (scene.py)
The sheet (210 × 297 mm, 0.1 mm, 290 × 410 grid, top and bottom surface at 6 % / 94 % of the thickness so layers stay visibly separate) is folded recursively: in fold j (stack thickness h = t·2^j) every point on the moving half with depth ρ = h − z below the stack top travels along an arc of radius ρ round the crease line and then straight on (arc length preserved). Layers keep their order, so nothing passes through anything; outer layers wrap round a bulge of radius up to h (real crease behaviour). Folds alternate long/short side and side, like hand folding. 7 folds → 18.6 × 26.3 × 12.8 mm.

## Numbers (calc.py → calc_out.txt)
- h = 0.1 mm × 2ⁿ: 5 → 3.2 mm, 7 → 12.8 mm, 10 → 102.4 mm, 14 → 1.638 m, 17 → 13.11 m, 20 → 104.86 m (1 048 576 layers); 30 storeys × 3.5 m = 105 m.
- Gallivan, single direction: L = πt(2ⁿ + 4)(2ⁿ − 1)/6 → n = 20, t = 0.1 mm: 57 570 km = 1.44 × Earth's circumference (40 075 km).
- Paper 0.1 mm: 80 g/m² copy paper (500-sheet ream ≈ 50 mm).
- Not claimed: a real sheet folded 20 times; the "≈ 7 folds" jam is the usual hand-folding limit (Live Science); the record is 12 (Guinness).

## Sources (opened 27 Dec 2026)
- Guinness World Records, "How many times can you actually fold a piece of paper?" (Gallivan, 12 folds, tissue 4 000 ft = 1 219 m; each next fold needs 4× the length) — https://www.guinnessworldrecords.com/news/2025/10/how-many-times-can-you-actually-fold-a-piece-of-paper-student-busts-myth
- Live Science, "How many times can you fold a piece of paper in half?" (common belief 7–8 folds; record 12) — https://www.livescience.com/how-many-times-can-paper-be-folded
- University of Michigan, "paper folding" (L = πt(2ⁿ + 4)(2ⁿ − 1)/6) — https://public.websites.umich.edu/~rsc/Resources/paper-folding.html
(Guinness gives the record year as 2001, Live Science as 2002 → no year on screen.)

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline) · `scene.py` (Cycles scene) · `render_all.sh` (resumable, TC=/home/claude/ic2) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4, restore with ffmpeg -start_number) · `labels.py` (projected anchors → $TC/labels.json) · `composite.py audio`, `composite.py video OUT`.
