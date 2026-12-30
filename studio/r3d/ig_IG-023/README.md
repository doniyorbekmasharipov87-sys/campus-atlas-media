# IG-023 — Why don't train wheels need a differential?

Instagram Reel, producer run trig_01AKMoadGkds88Xv7QHzeknf 06:13 (30 Dec 2026). Real 3D Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered (1 spp + OpenImageDenoise); Edge TTS en-US-AndrewNeural (+8 %); motion-synced SFX (wheel-on-rail rumble, sleeper ticks, flange touch), no music.

**Puzzle:** both wheels of a railway wheelset are fixed to one solid axle, so they must turn together — yet on a curve the outer rail is longer. A: the wheels slip · B: the flanges push · C: the wheel shape. **Answer: C.** The treads are cones (classic 1:20), fatter near the flange. In a curve the wheelset drifts outward a few millimetres; the outer wheel then rolls on a bigger radius, the inner on a smaller one, and the extra length is covered without slip. On straight track the same cones steer it back to the centre (in a gentle wave); on tight curves the cone runs out, the flange touches the rail and some slip happens. Follow-up: what if the cones pointed the other way? (They would steer the wheelset outward into the flange — unstable.)

## Number ledger (calc.py → calc_out.txt)
| Number | Value | Source / method |
|---|---|---|
| curve | R = 1 000 m, 1 km of curve | model choice |
| rolling contacts | 1.5 m apart (b = 0.75 m) | standard gauge 1 435 mm + rail head; textbook value |
| outer rail longer | 1 000 m × 1.5 / 1 000 = **1.5 m** per km | geometry |
| wheel | r0 = 460 mm (920 mm wheel) | typical new freight/passenger wheel |
| cone | 1 : 20 (γ = 0.05) | classic coned tread; real profiles are curved, ~1:20–1:40 near the rolling line (on screen note) |
| shift for pure rolling | y = r0·b/(γ·R) = **6.90 mm** | kinematic wheelset theory (Wickens; the-contact-patch.com) |
| rolling radii | **460.345 / 459.655 mm** (ratio 1.0015011 = (R+b)/(R−b)) | calc.py |
| per turn | 2.8924 m vs 2.8881 m | 2π·r |
| flange contact | at ≈ 9.8 mm shift in this model → pure rolling only for R ≳ 700 m | motion.FLANGE_Y (2D section check of the modelled profiles) — labelled "model" |
| straight-track wave | Klingel λ = 2π√(r0·b/γ) = 16.5 m | Klingel formula (Hunting oscillation) |

## Sources
- Wikipedia, "Wheelset (rail transport)" (coned wheels, self-centring, curving by rolling-radius difference) and "Hunting oscillation" (Klingel's formula).
- The Contact Patch (Prof. S. Iwnicki et al.), rail chapter "Wheelset hunting / conicity" — the-contact-patch.com/book/rail/r0418-hunting.
- Practical Engineering (G. Hawkins), "Why Are Rails Shaped Like That?" (3 Oct 2023) — coned wheels and canted rails.
- US 4294482 A "Railway wheel tread profile" (historic 1:20 tapered tread).

## Model notes / honesty
- Generic wheelset, no brand; bogie hidden; slow model speed 3 m/s. Ideal cones on canted rails (contact stays on the rail crown, moves on the wheel by the shift). No creep, suspension or profile wear.
- The cutaway shots use a planar cut at the axle plane (camera clipping plane at exactly the camera–axle distance); the gold/grey faces are the cut faces of wheel and rail, true size.
- Straight-track shot: the 3D wheelset moves its true few millimetres; the drawn path is exaggerated ×20 (labelled).
- Geometry checks: wheel shift never exceeds the flange-contact shift; axle height and roll follow the two rolling radii (no interpenetration with the rail crown).

## Files
scene.py · motion.py · composite.py · voice.txt / voice.sh / voice/ · calc.py · render_all.sh (resumable, $TC/fr) · commit_parts.sh · qa_frames.py · preview/ · qa/QA.md.
