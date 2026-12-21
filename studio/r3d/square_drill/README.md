# A drill that cuts a square hole (Reuleaux triangle) — Instagram Reel, 22 Dec 2026 17:00

Real 3D, Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise (quality BALANCED, light tree off), **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1362 frames, 22.7 s, loop.
- `geom.py` — exact geometry, ledger, numerical checks (`python3 geom.py`, needs shapely). `motion.py` — timeline, angle, height, hole depth.
- `scene.py` — Blender scene (uses `../realkit.py`, `../differential/kit3d.py`). `labels.py` — label pixel tracks. `composite.py` — overlays, SFX, encode.
- Order: `voice.sh`, `render_all.sh` (resumes), `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Calculation ledger (square side s = 20 mm)
- Reuleaux triangle: three arcs of radius s, each centred on one tip. Width = s in every direction (checked every 0.1°: 20.000 mm).
- Ordinary triangle with the same tips: width between jaws 17.32–20.00 mm (s·√3/2 to s).
- In the square the centre is placed so that all four sides are touched (largest gap found: 0.002 mm, polygon rounding). Centre 1.547–1.631 mm from the middle; 3 loops per drill turn, in the opposite direction (numerical: −3.00). Its path is four elliptical arcs, not a circle.
- Hole outline = path of one tip over a full turn. Area / s² = 2√3 + π/6 − 3 = 0.98770 → 395.08 mm² of 400; (1 − 0.98770)·400/4 = 1.23 mm² left in each corner; the straight sides end (2 − √3)·s/2 = 2.68 mm from the corner.
- Checks: tip path 0.98770, swept union of 480 positions 0.98744 (0.25° steps); hole outside the square: 0.
- Oldham coupling: disc centre P = (c·u)u, u = direction of the driving tongue, c = drill centre; spindle, disc and drill turn at the same speed.
- Top view: the hole grows as the true union of all drill positions so far; full after 120° of turn.
- Render: 2 h 08 min for 1362 frames on 2 CPU cores (19:32–21:40, incl. about 20 min lost to an accidental duplicate process), plus 98 frames re-rendered (8 min).
Limits: ideal rigid parts, guide clearance 0.06 mm; 300 rpm shown at ×0.2; feed and chip size exaggerated; the Oldham coupling is our own choice of floating joint (historical and other designs use a floating chuck or a universal joint).

## Sources
- https://mathworld.wolfram.com/ReuleauxTriangle.html (constant width, 0.98770…, centre on four elliptical arcs, Harry Watts drill bit, US patent 1,241,176, 25 Sep 1917)
- https://en.etudes.ru/etudes/drilling-square-hole/ (tips trace a nearly square outline, rounded corners ≈ 2 %, guide frame, floating drive)
