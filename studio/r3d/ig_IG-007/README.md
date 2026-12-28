# IG-007 — "Two mirrors, one mug — how many copies do you see?" (Instagram Reel)

IG/REGISTER.md row 07 (taken after IG-006 was BLOCKED on science, see ../ig_IG-006/README.md). Producer task trig_01AKMoadGkds88Xv7QHzeknf, 28 Dec 2026 00:13 run. Instagram only.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, glossy bounces 16, native 60 fps (every frame rendered, no interpolation), 2700 frames, 45.0 s.
Every copy of the mug on screen is real mirror ray tracing in Cycles (two framed plane mirrors, reflectance 0.90 per bounce); nothing is painted in. Number tags are placed from the analytic image positions projected through the same camera.

## Story (one puzzle, A/B/C)
Hook: hinged mirrors already closing (120° → 90°) round a mustard mug, "TWO MIRRORS, ONE MUG — how many copies at 60°?" A 4 / B 5 / C 6 →
90°: 1, 2, 3 copies (one in each mirror + one in the corner) → close-up: the mug's word HELLO is flipped in each single mirror (1 bounce) but reads normally in the corner copy (2 bounces) →
60°: 5 copies (B ✓) and the rule copies = 360° ÷ angle − 1 → 45°: 7 → 30°: 11, deeper copies darker (each bounce loses light) → parallel mirrors: an endless, fading tunnel →
answer card + follow-up "Why does a lift's mirror tunnel CURVE away?" + thank-you + like/follow.
Pinned-comment answer: the two lift mirrors are never perfectly parallel. Two mirrors with a small angle between them are just a hinged pair with a huge 'opening': every round trip between them turns the view by twice that small angle, so the copies lie on a giant circle and the tunnel bends away.

## Model (motion.py, scene.py)
Mirrors hinged on the z axis, symmetric about the bisector; opening angle θ(t) keyed 120° → 90° (0–3.2 s), 90° → 60° (18.85–20.15 s), 60° → 45° (25.62–26.85 s), 45° → 30° (27.55–28.85 s).
Mirror glass 400 × 460 mm in a dark-blue (#34495E) frame, metal hinge knuckles; mug Ø 82 mm, 96 mm tall, glaze #D8A34A, roughness 0.45, word HELLO + underline printed on the side facing the hinge; mug centre 0.20 m from the hinge on the bisector; warm light wood table; soft 3-point light invisible in the mirrors.
Parallel set: two of the same mirrors 0.34 m apart facing each other across the mug.
`images()` = the dihedral image group (a copy only spawns from the half-space in front of the mirror that reflects it): 120° → 2, 90° → 3, 72° → 4, 60° → 5, 45° → 7, 36° → 9, 30° → 11 = 360/θ − 1 (calc_out.txt).

## Numbers
- N = 360°/θ − 1: 90° → 3, 60° → 5, 45° → 7, 30° → 11 (valid when 360/θ is an even whole number; for odd 360/θ it depends on where the object stands — not used on screen).
- Copies alternate: odd number of bounces → mirror image (text flipped); even → rotated copy (text reads normally).
- Parallel mirrors: infinite in theory, each copy one bounce dimmer (model reflectance 0.90 per bounce; the render stops after 16 glossy bounces).

## Sources (opened 28 Dec 2026)
- University of Colorado Boulder Physics Lecture Demos, "Hinged Mirror, Multiple Images" (N = 360°/θ − 1, 90° → 3 images) — https://physicslabs.colorado.edu/demos/optics/geometrical-optics/reflection-from-flat-surfaces/hinged-mirror-multiple-images/
- Alloprof, "Plane Mirrors" (N = 360°/θ − 1, 60° → 5 images; parallel mirrors → infinitely many; images of images) — https://www.alloprof.qc.ca/en/students/vl/physics/plane-mirrors-p1043

## Files / order
`voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, angle keys, image group, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic7) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4, CRF 15) · `composite.py audio`, `composite.py video OUT` (overlay projection uses the same camera function; asserts every frame is 1080×1920).
