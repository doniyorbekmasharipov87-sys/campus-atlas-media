# CAE-B50-DS002 — Zipper: "Why don't zipper teeth fall apart?" (YouTube Short)

Batch CAE-B50 item 01 (batch/B50/REGISTER.md, brief batch/B50/MASTER_PACK.md §01). Made in the owner's live chat session, 24 Dec 2026.
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, light tree off, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2310 frames, 38.5 s.
Look (owner 23.12): matte/semi-matte — light grey studio (#E8E9E6 floor), graphite woven tape (#303B42, roughness 0.86), anodised-look teeth blue #4C759A / mint #72A99A (metallic 0.65, roughness 0.42), steel slider (roughness ~0.36–0.45); soft key/fill/rim area lights, AgX.

## Files
- `zgeom.py` — kinematics: rigid teeth on inextensible tape edges, placed by arc length from the bottom stop; inside the slider the tape edge follows a circular arc of radius RB = 16 mm up to the open half angle 19°. Tooth outline with bump and hollow.
- `zcheck.py` (+ `zcheck_out.txt`) — 2D collision test (shapely, z = 0 section, where bump and hollow are largest) over slider positions 20–130 mm every 0.5 mm, all tooth pairs.
- `motion.py` — timeline: slider position ys(t) (integrated speed profile), shots, live count of locked elements.
- `scene.py` — Blender scene (teeth, tapes rebuilt every frame from zgeom, slider with Y channel plates, centre wedge computed as the free space between the open rows minus 0.35 mm, pull tab, exploded tooth and exploded locked pair driven by the real relative motion).
- `labels.py` (label anchors through the camera), `composite.py` (overlays, karaoke captions, SFX, mix, encode), `voice.txt`, `voice.sh`, `voice/` (Edge en-US-AndrewNeural +4 %, word timings), `render_all.sh` (resumable).
- Order: `voice.sh`, `render_all.sh`, `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Calculation ledger
- Pitch per row p = 5 mm; the two rows are offset by p/2, so the closed chain has one interlocked element every **2.5 mm** (= about 10 per inch; Wikipedia: Sundback's machines reached "ten or eleven per inch").
- Slider speed 30 mm/s (brief): n = v/p = 30/5 = **6 teeth per second per row**, 12 locks per second in total.
- Fan-out on a bend: a tooth stands out h from the tape edge; on an edge bent to radius R the spacing at height h is p(1 + h/R), so the extra gap is **Δg = p·h/R = 5·4/16 = 1.25 mm** at the bump (h = 4.0 mm). The bump sticks out 0.45 mm (sphere r 0.70 mm, centre 0.25 mm inside the face), the hollow is a sphere r 0.78 mm cut 0.33 mm deep; clearance in the locked state 0.08 mm.
- Collision test (zcheck_out.txt): R = 16 mm (used), 12 mm, 40 mm → **no overlap** at any slider position; nearly straight rows R = 200 mm → overlap 0.0046 mm² (the bump hits the neighbouring tooth). So in this model the bend is what lets the bump in — matching "the two teeth strips must enter at a specific angle" (HowStuffWorks).
- Slider motion on screen: opening 112 → 42 mm (peak 61 mm/s), closing 42 → 88 mm, slow motion ×1/10 = 3 mm/s on screen (30 mm/s real), opening 104 → 40 mm, closing 40 → 125 mm. Labels say REAL TIME / SLOW MOTION ×1/10.
- Honesty notes on screen: "simplified model of a metal zipper · 5 mm pitch per row · not to scale"; "model: rigid teeth on a bending tape · slider wall radius R = 16 mm"; "exploded view: real relative motion of one tooth pair, enlarged ×1.6". No claim about any brand's exact geometry; real teeth also flex elastically (Wikipedia: "contractible jaw") — our rigid model does not need that because of the bend.

## Narration (Edge en-US-AndrewNeural +4 %, AI voice — owner decision 24 Dec)
Why don't zipper teeth fall apart? · Look closer. Every tooth has a bump on one face and a hollow on the other. · Inside the slider, a Y-shaped channel brings the two rows together at an angle. · Bent around the channel, the tips fan open, so each bump can slip into the hollow across from it. · Then the rows straighten. The gaps close, and the bump is trapped. One lock every two and a half millimetres. · Pull the slider back, and its centre wedge tilts each tooth off its neighbour. · No glue. No magnet. Just geometry. · Thanks for watching! Subscribe for a new hidden mechanism every day.

## Sources (opened 24 Dec 2026)
- Wikipedia, "Zipper": slider "contains a Y-shaped channel that, by moving along the rows of teeth, meshes or separates them"; projection/recess teeth; 10–11 elements per inch. https://en.wikipedia.org/wiki/Zipper
- HowStuffWorks, "How Zippers Work" p.2: each tooth "combines a hook and a hollow"; "the two teeth strips must enter at a specific angle"; on opening "the wedge pushes against the slanted edges of the hooks, pivoting each tooth off of the tooth below it". https://science.howstuffworks.com/innovation/everyday-innovations/zipper2.htm
- Brief source (ChatGPT pack): YKK tech page https://www.ykk.com/english/ykk/tech/01.html (not re-read; claims above rely on the two pages opened).
