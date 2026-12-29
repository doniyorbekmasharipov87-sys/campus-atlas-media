# IG-017 — "Wobbly shelf: why does one diagonal make it rigid?" (Instagram Reel)

IG/REGISTER.md row 17. Producer task trig_01BdCmdRVcopdbFggLxMXYLE, 29 Dec 2026 06:47 run. Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise (balanced, fast prefilter), native 60 fps (every frame rendered, no interpolation).

## Story (one puzzle, A/B — TRAP QUIZ)
Hook (frame 0 already moving: the shelf is wobbling, teal sway arrow): "This shelf wobbles. Add ONE bar: which one stops it?"
→ A = another shelf (teal preview), B = one diagonal (gold preview)
→ try A: push → it still sways; all shelves stay parallel
→ macro: one loose screw per joint = a hinge (slowed ×4) → front view: rectangle folds into a parallelogram, 80 cm / 180 cm unchanged
→ try B (steel strap on the back): push → HOLDS; two triangles; a triangle can't change shape without changing a side
→ macro from behind: to sway 10 cm the strap must stretch +4 cm (true-scale gold extension), steel gives ≈ 2 mm (18×)
→ answer B + follow-up: why do shelves use TWO thin wires in an X? (pinned comment: a thin wire only pulls; each wire stops one direction) + thank-you.

## Numbers (calc.py → calc_out.txt)
- Frame pin to pin: W = 0.80 m, H = 1.80 m; diagonal L0 = √(0.8² + 1.8²) = 1969.8 mm.
- Top sways 10 cm (posts tilt 3.18°): stretched diagonal 2010.0 mm → **+40.2 mm (2.04 %)**; the other diagonal −41.0 mm.
- Steel S235: εy = 235 / 210 000 = 0.112 % → 2.20 mm elastic stretch on 1.97 m → needed/available = **18×**.
- Maxwell's count in the plane (rigid needs bars ≥ 2·joints − 3): rectangle 4 < 5 → 1 free motion; rectangle + diagonal 5 = 5 → rigid; triangle 3 = 3 → rigid.
- Option A (extra shelf pinned to the continuous posts): both pins move by the same (h sin θ, h cos θ), so its length stays 800 mm for every tilt → the sway stays free.
- Assumptions on screen/caption: pin joints (loose screws), feet held by the floor, push in the frame plane, strap screwed at both ends (works in tension and compression at these loads); 3D model, macro slowed ×4.

## Sources (opened 29 Dec 2026)
- Euclid, Elements Book I, Prop. 8 (SSS), D. E. Joyce, Clark University — https://mathcs.clarku.edu/~djoyce/elements/bookI/propI8.html
- Maxwell's rule for pin-jointed frames (b ≥ 2j − 3 in 2D), e.g. Calladine-style statement in the Cambridge excerpt https://assets.cambridge.org/97805214/32740/excerpt/9780521432740_excerpt.pdf and "When is a symmetric pin-jointed framework isostatic?" https://arxiv.org/pdf/0803.2325
- Steel properties EN 1993-1-1 §3.2.6 E = 210 000 N/mm², S235 fy = 235 N/mm² — https://cdn.eurocodeapplied.com/design/en1993/steel-design-properties
- Idea brief: IG/IDEAS.md row 17 (ALQ Gemini 20.12 IG#1; YT "Strong Shapes #2" backlog 20.12, never posted).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +8 %, word timings) · `motion.py` (timeline from the real voice lengths, sway θ(t), cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic17) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
