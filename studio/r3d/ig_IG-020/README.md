# IG-020 — Why does a seat belt slide slowly but lock on a hard pull?

Instagram Reel, producer run trig_01AKMoadGkds88Xv7QHzeknf 18:13 (29 Dec 2026). Real 3D Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered (1 spp + OpenImageDenoise with albedo/normal, filter glossy 1.0); Edge TTS en-US-AndrewNeural (+8 %); motion-synced SFX, no music.

**Puzzle:** pull a seat belt slowly and it glides out; yank it and it locks. How does it know? A speed · B acceleration · C friction. **Answer: B.** Inside the retractor a heavy little inertia disc rides on the spool on a light, pre-loaded spring. A gentle pull: the disc simply turns along (lag 0). A yank: the disc's inertia makes it lag behind; the lag swings a pawl out into a ring of teeth and the spool stops — click, locked. It reacts to how *suddenly* the belt moves (acceleration), not to how fast: at a steady 12 cm/s the acceleration is 0 g and it glides. A second sensor, a steel ball in a cone cup, rolls forward when the car brakes hard and trips the same mechanism through a lever. Follow-up: can a fast but smooth pull slip through?

## Number ledger (calc.py → calc_out.txt)
| Number | Value | Source / method |
|---|---|---|
| no lock below | 0.8 g strap acceleration (type 4 retractor) | UN Regulation No. 16, §6.2.5.3.1.2 (EU Decision 2018/629, OJ L 109, 27.4.2018) |
| must lock at | 3.0 g strap acceleration (multiple-sensitivity retractor incl. strap) | UN R16 §6.2.5.3.2 |
| lock within | 50 mm of strap movement | UN R16 §6.2.5.3.3 |
| vehicle sensor | locked by 0.45 g vehicle deceleration (type 4) | UN R16 §6.2.5.3.1.1 |
| US rule (cross-check) | lock before 25 mm at 0.7 g; webbing-sensitive must not lock before 51 mm at ≤ 0.3 g | 49 CFR 571.209 (FMVSS 209) S4.3(j) |
| model trigger | 1.2 g (disc lag starts; illustrative, inside 0.8–3 g) | model |
| model locks | 6 g yank → lock after 6.0 mm in 13 ms; 3.5 g yank → 2.9 mm in 13 ms | motion.py (pawl swing 6 ms + spool turn to the next tooth face) — labelled "model" |
| gentle pull | 0.06 m/s² = 0.006 g; steady glide 12 cm/s = 0 g | motion.py |
| ball cone | 24° slope → ball climbs above g·tan 24° = 0.45 g | geometry chosen to match the 0.45 g rule |
| webbing | 48 mm × 1.1 mm, spool core r 10 mm | typical values, model |

## Mechanism sources
- UN Regulation No. 16 (safety-belts), definitions 2.14.4 "emergency locking retractor": single sensitivity (vehicle deceleration) or multiple sensitivity (vehicle deceleration + strap movement), EU 2018/629.
- 49 CFR 571.209 (FMVSS 209) S3 / S4.3(j), Cornell LII.
- Generic inertia-disc + pawl and ball-in-cup vehicle-sensor designs: e.g. US 4065069 "Emergency locking retractor", US 3940083 "Vehicle sensitive retractor with bell inertia mechanism", US 4293105 "Bi-level web sensitive retractor" (USPTO full texts).

## Model notes / honesty
- Generic retractor, no brand; simplified: real retractors add a lock cup / steering disc and a main locking pawl; the on-screen note says "simplified, generic design · real retractors vary".
- The two slow-motion passages are labelled "SLOW MOTION"; the real lock takes about 13 ms in the model (note on screen).
- Locks are geometric: the pawl tip may only stop the spool at a ring tooth face; the pawl rides the tooth ramp where it must (no interpenetration, checked per frame: motion.pawl_clear); the lever finger enters a gap of the disc teeth before the flank catches it (checked per frame).
- No safety-device bypass, disassembly or driving advice.

## Files
scene.py (Cycles scene, still / frame-range modes) · motion.py (timeline from the real voice timings, state tables) · composite.py (overlays, karaoke captions, SFX, mix, encode) · voice.txt / voice.sh / voice/ · calc.py · render_all.sh (resumable background render to $TC/fr) · commit_parts.sh (600-frame raw parts for resuming) · qa_frames.py (native PNG proof) · qa/QA.md.
