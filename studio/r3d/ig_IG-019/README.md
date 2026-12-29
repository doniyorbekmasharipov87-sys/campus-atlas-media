# IG-019 — Why does a tape measure stand out straight in mid-air?

Instagram Reel, producer run trig_017ZaPdDp5tfgFNx5dT8U71s 12:47 (29 Dec 2026). Real 3D Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered; Edge TTS en-US-AndrewNeural (+8 %); motion-synced SFX, no music.

**Puzzle:** same steel, same thickness — one tape stands straight out, the other flops. A harder steel / B a spring in the case / C its shape? **Answer: C.** The blade is curved across its width (a shallow gutter). Bending stiffness depends on how far the steel sits from the bending axis (second moment of area I): a flat 25 × 0.15 mm strip has I = 0.0070 mm⁴; the same strip curved 3 mm deep has I ≈ 3.14 mm⁴ — about 450× stiffer in this model, with no extra steel. Push it too far and the cross-section flattens locally, the stiffness collapses and the tape folds (a tape-spring fold); inside the case the blade is flattened, so it coils on the reel. Follow-up: curve a paper strip into a gutter — how far can it reach?

## Number ledger (calc.py → calc_out.txt)
| Number | Value | Source / method |
|---|---|---|
| blade model | 25 mm wide, 0.15 mm thick, circular arc 3 mm deep (R = 27.5 mm) | MP brief O01 model values (ChatGPT master pack §41); labelled "model" on screen |
| E, ρ steel | 200 GPa, 7850 kg/m³ | standard carbon-steel values (e.g. OpenStax University Physics Vol. 1, Table 12.1 Young's modulus of steel 20 × 10¹⁰ Pa) |
| I flat | w t³/12 = 0.0070 mm⁴ | computed |
| I curved | 3.138 mm⁴ (numerical integration over the arc) | computed |
| ratio | 446× → said "about four hundred and fifty", shown "≈ 450×" + exact "×446" in the note | computed |
| weight | 0.289 N/m (29.4 g/m) | computed |
| flat strip 22 cm out | tip angle 41°, drops 57 mm; 24.5 cm (on screen) 57° | large-deflection elastica under own weight, calc.py / motion.py |
| curved tape 25 cm out | tip drops 0.2 mm (straight) | qL⁴/(8EI) and elastica |

## Mechanism sources
- US 10712142 B2 (Milwaukee Electric Tool), "Tape measure with tape blade profile increasing tape standout": blade cross-section curvature is what lets the blade stand out unsupported; profile changes standout.
- Seffen K.A., Pellegrino S., "Deployment dynamics of tape springs", Proc. R. Soc. Lond. A 455 (1999) 1003–1048 (Cambridge repository): a tape spring keeps its curved section until a local fold forms, where the section flattens and bending is concentrated.
- Walker S.J.I., Aglietti G.S., "A study of tape spring fold curvature for space deployable structures", Proc. IMechE G 221 (2007) (Southampton eprints 39594): fold region is flattened, its curvature ≈ 1/(transverse radius).
- Cambridge University repository bitstream cited in MP §41 (tape spring mechanics).

## Model notes / honesty
- Case design is generic (no brand); blade print is a generic metric scale. Case B ("flat") is a thought-experiment model: same blade flattened.
- Shape of both blades = quasi-static elastica (no wobble added); fold = local flattening at 80 mm from the case + damped rigid swing of the outer part under gravity (labelled "MODEL · fold shown"); the extension length at which a real tape folds is not quantified on screen.
- Cut sections are true size (0.15 mm thickness not exaggerated).

## Files
scene.py (Cycles scene, still / frame-range modes) · motion.py (timeline from the real voice timings, elastica tables, fold) · blade_tex.py (print texture) · composite.py (overlays, karaoke captions, SFX, mix, encode) · voice.txt / voice.sh / voice/ · calc.py · render_all.sh (resumable background render to $TC/fr) · commit_parts.sh (600-frame raw parts for resuming) · qa_frames.py (native PNG proof) · qa/QA.md.
