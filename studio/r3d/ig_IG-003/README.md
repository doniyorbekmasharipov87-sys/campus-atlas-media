# IG-003 — "Which point of a rolling bike wheel is standing still?" (Instagram Reel)

IG/REGISTER.md row 03. Producer task trig_01AKMoadGkds88Xv7QHzeknf, 27 Dec 2026 12:13 run. Instagram only (owner 27.12 00:00).
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 3 spp + OpenImageDenoise (8 spp in the 1/250 s photo), native 60 fps (every frame rendered, no interpolation), 2550 frames, 42.5 s. Real motion blur from per-frame keyframes (180° shutter; the "photo" uses a 1/250 s exposure of the real 18 km/h motion).

## Story (one puzzle, A/B/C)
Hook: a road wheel already rolling at 18 km/h, "ONE POINT STANDS STILL — which one?" A · TOP / B · HUB / C · BOTTOM → slow motion ×10, side view, arrows to scale: hub 18 km/h; every point rides forward 18 + the spin 18 at the rim → top 18 + 18 = 36 km/h (2 × the bike), bottom 18 − 18 = 0 (C ✓) → follow one gold paint spot: it lands, stops for an instant (×50 near touchdown), lifts straight up, its path traced as a cycloid → a "photo" (1/250 s): top spokes blurred, bottom spokes sharp → closing question: "Which part of a moving TRAIN goes BACKWARDS?" + thank-you + like/follow.
Pinned-comment answer: the bottom of the flange. It reaches about 30 mm below the rail top, i.e. below the contact point, so it moves backwards: at 100 km/h with a 0.46 m tread radius, v = 100 × (1 − 0.49/0.46) ≈ −6.5 km/h.

## Model (scene.py, motion.py)
Rolling without slipping, exact: hub x = X(τ), wheel angle about the axle = X / R (top moves forward). Slow motion is a time map τ(t) (rate 1 → 0.1 → 0.02 near touchdown); the gold spot touches the road at exactly x = 3 turns = 6.333 m at t = 27.75 s. Arrows are fixed in space at the top/hub/bottom, length ∝ speed (18 km/h = 0.17 m). Wheel: tyre 25-622 (outer Ø 672 mm, elliptical gumwall section), box-section rim, 24 radial 2 mm spokes with nipples, Presta valve, hub with flanges, QR axle, dark-blue fork with 35 mm offset, head tube. Train wheel: tread r 0.46 m, flange tip r 0.493 m, 60 kg-class rail profile, concrete sleepers 0.6 m apart.

## Numbers (calc.py → calc_out.txt)
- 18 km/h = 5.000 m/s; R = (622 + 2 × 25)/2 mm = 0.336 m; ω = v/R = 14.88 rad/s = 142 rpm; one turn = 2.111 m.
- v(point) = v(hub) + ω × r: top 10 m/s = 36.0 km/h, hub 18.0 km/h, contact 0.0 km/h. Contact point acceleration v²/R = 74.4 m/s² (upward, so it does not stay at rest).
- Photo 1/250 s: top moves 4.0 cm, hub 2.0 cm, contact point < 0.1 mm → top blurred, bottom sharp. (1/60 s would be 16.7 / 8.3 cm.)
- Assumptions: rigid wheel, no slip, flat road; a real tyre has a contact patch a few cm long where the tread is (almost) at rest.

## Sources (opened 27 Dec 2026)
- OpenStax, University Physics Vol. 1, §11.1 Rolling Motion ("Point P is at rest relative to the surface", v_P = 0, v_CM = Rω) — https://openstax.org/books/university-physics-volume-1/pages/11-1-rolling-motion
- The Physics Classroom, Rotational Kinematics — Rolling ("the point at the top is actually traveling twice as fast as the point in the center"; contact point at rest) — https://www.physicsclassroom.com/class/balance-and-rotation/lesson-1-rotational-kinematics/rolling
- Univ. of Illinois Dynamics Reference, Rolling motion (contact point: zero velocity, centripetal acceleration) — https://dynref.engr.illinois.edu/rko.html
- Sheldon Brown, Tire Sizing Systems (700C = 622 mm bead seat diameter) — https://www.sheldonbrown.com/tire-sizing.html

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, time map, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic3) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4, CRF 15) · `composite.py audio`, `composite.py video OUT` (overlay projection uses the same camera functions; asserts every frame is 1080×1920).
