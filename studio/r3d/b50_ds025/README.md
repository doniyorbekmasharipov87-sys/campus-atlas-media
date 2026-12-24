# CAE-B50-DS025 — "Why your washing machine doesn't shake itself apart" (Instagram Reel)

Batch CAE-B50 item 04 (batch/B50/REGISTER.md, brief batch/B50/MASTER_PACK.md §04). Producer task trig_017ZaPdDp5tfgFNx5dT8U71s, 24 Dec 2026 12:47 run.
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, light tree off, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2592 frames, 43.2 s.
Look (owner 23.12 + 24.12 review lessons): matte white cabinet #E6E8E7 (0.50), grey tub #8C979D (0.60), brushed stainless basket (0.45) with a staggered grid of 5.2 mm punched holes, light-grey ring #C7CDD1 (0.55), slate-blue towel #5F7FA3 (0.70 + sheen), salt water teal #4FAFA5 (transmission 0.55, IOR 1.34 — tinted for visibility, labelled), soft key/fill/rim/top area lights, AgX, background #E3E7E8. No orange/amber, no neon.

## Changes against the brief (verified, see ledger)
- The pack's numbers (0.05 kg at 0.20 m → 39.5 N) are arithmetically right but 50 g is not a "lump of wet laundry". We use a wet towel of **0.5 kg** at 0.20 m → **394.8 N**.
- The pack only says "at suitable operating speeds". The mechanism is stated explicitly: **above the suspension resonance** the basket spins about the combined centre of mass, its geometric centre shifts away from the load, so liquid (pushed outward from the real spin axis) collects on the far side. Below resonance it does not oppose the load and can make the wobble worse (Green et al. 2008 for automatic balancers; our model shows ×1.44 at 120 rpm).
- Brief's human-VO line replaced by Edge en-US-AndrewNeural (owner decision 24 Dec); IG ending says "follow".

## Model (wmodel.py → wmodel_out.txt)
- Steady synchronous whirl (Jeffcott rotor): displacement of basket centre Z = H(ω)·U / M, H = r²/(1 − r² + 2iζr), r = ω/ωₙ; U = towel m·r + first moment of the liquid about the basket centre (complex, basket frame). Solved by damped fixed-point iteration.
- Liquid: in the rotating frame the potential g·z − ω²d²/2 is constant on the free surface, so the liquid fills z < z₀ + ω²d²/(2g), d = distance from the real spin axis; z₀ found from the fixed volume (0.6 L) by bisection on a 160 × 56 grid of the ring channel. The mesh in the video is built from the same surface every frame (true size, never exaggerated).
- Assumptions (on screen): towel 0.5 kg at r = 0.20 m; drum + wet laundry 15 kg; suspension resonance 2.5 Hz (150 rpm), damping ratio ζ = 0.2; ring channel 228–262 mm radius × 50 mm high; salt water 1200 kg/m³, 0.6 L (0.72 kg).

## Calculation ledger (python3 wmodel.py)
- ω = 2π·600/60 = **62.83 rad/s** = 10 rev/s.
- F = m r ω² = 0.5 · 0.20 · 62.832² = **394.8 N** = weight of 394.8/9.81 = **40.2 kg**. (300 rpm → 98.7 N, ¼.)
- Salt water 0.6 L → 0.72 kg; still depth 11.5 mm; mean layer at full speed 7.4 mm.
- Small-offset liquid "stiffness" ρ·H·π·R² = 12.6 kg (moment per unit offset).
- Wobble (orbit radius of the basket centre), no liquid → with liquid: 60 rpm 1.21 → 1.24 mm (×1.03); 120 rpm 8.57 → 12.33 mm (**×1.44, worse**); 150 rpm 16.13 → 7.54; 200 rpm 12.16 → 5.02; 300 rpm 8.31 → 4.07; 450 rpm 7.18 → 3.74; **600 rpm 6.84 → 3.64 mm (×0.53, "about half")**.
- At 600 rpm: liquid first moment 0.044 kg·m at 176.6° from the towel (towel 0.100 kg·m); layer thickness ≈ 4.0 mm on the towel side, ≈ 10.8 mm opposite.
- Drawn exaggerations: whirl orbit ×5 (6.84 mm → 34 mm drawn; tub–cabinet clearance 37 mm in the cabinet shots, the cabinet is removed during the run-1 spin-up through resonance); spin shown in slow motion ×20 (600 rpm → 0.5 rev/s on screen, avoids 60 fps strobing); spin-ups compressed in time. All labelled.

## Narration (Edge en-US-AndrewNeural +8 %, AI voice)
Why doesn't a spinning washing machine shake itself apart? · Inside: a wet towel, half a kilo, twenty centimetres off centre. · At 600 RPM, that's ten turns a second. · Its pull is m r omega squared: about 395 newtons, the weight of 40 kilograms. · So, the top of the basket hides a sealed ring, partly filled with salt water. · Above the suspension's resonance, the drum spins about the combined centre of mass, and its own centre shifts away from the towel. · So the water collects on the far side, opposite the towel, and pulls back. · In this model, the wobble drops by about half. At low speed it can do the opposite, so sensors and springs help too. · Add a second towel. Where would the water go? Thanks for watching, and follow for more!

## Files / order
`voice.sh` (voice.txt → $TC/v*/), `wmodel.py`, `motion.py`, `scene.py`, `render_all.sh` (resumable), `labels.py` (anchors + state.json), `composite.py audio`, `composite.py video OUT`. $TC = /home/claude/wm.

## Sources (opened 24 Dec 2026)
- GE Appliances, "Top Load Washer – Balance Ring": ring attached to the inner clothes basket, partially filled with a salt water solution, lets the basket spin smoothly with an uneven load — https://products.geappliances.com/appliance/gea-support-search-content?contentId=16836
- Whirlpool product help, "Water heard in washer but not seen – balance ring": fluid-filled ring at the top of the tub offsets uneven loads — https://producthelp.whirlpool.com/Laundry/Washers/Product_Info/Washer_Product_Assistance/Water_Heard_in_Washer%2C_but_not_Seen_-_Balance_Ring_Information
- S. Bae, J. M. Lee, Y. J. Kang, J. S. Kang, J. R. Yun, "Dynamic analysis of an automatic washing machine with a hydraulic balancer", J. Sound Vib. (2002) 3–18: the balancer's force depends on the fluid's centroidal distance, which changes with the eccentricity of the balancer centre from the rotation axis — https://manuscript.isc.ac/Inventory/10/1392648.htm
- K. Green, A. R. Champneys, M. I. Friswell, A. M. Muñoz, "Investigation of a multi-ball, automatic dynamic balancing mechanism for eccentric rotors", Phil. Trans. R. Soc. A 366 (2008) 705–728: above the first resonance the balancing masses go to the side opposite the imbalance, below it they are pushed toward it and can make things worse — https://core.ac.uk/download/357609728.pdf
- CIPO patent 2349392 "Improved balance ring": the remaining fluid balances the load at or above the critical speed — https://brevets-patents.ic.gc.ca/opic-cipo/cpd/eng/patent/2349392/summary.html
- Brief's source US5735006A (Google Patents) could not be opened in this run (fetch rate limit); not used for any claim.
