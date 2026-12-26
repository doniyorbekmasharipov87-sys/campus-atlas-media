# IG-001 — "Cold plate, fast melt?" (Instagram Reel)

IG/REGISTER.md row 01. Producer task trig_01AKMoadGkds88Xv7QHzeknf, 27 Dec 2026 00:13 run. Instagram only (owner 26.12).
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2664 frames, 44.4 s.
Look: medium warm-grey worktop/backdrop, machined aluminium disc (metal, roughness 0.22 with concentric turning marks), matte blue acrylic disc (#3C6187, 0.50), dark felt mats, ice (transmission, IOR 1.31, roughness 0.04–0.22), melt water (IOR 1.33). Cut-face colours = model temperature (0 °C deep blue → 20 °C pale grey, legend on screen). No orange/amber, no neon. Dark flags hidden from the camera give the metal something to reflect.

## Story (one puzzle)
Hook: two cubes drop (slow ×4) on two plates "SAME 20 °C — which melts the ice first?" → thermometer (separate take before the ice): both 20.0 °C, but aluminium feels colder → time-lapse ×30 of the model: puddle on aluminium, almost nothing on plastic → cutaway replay: q = kAΔT/L, k 237 vs 0.20 (≈1200×), the whole Al plate cools to ≈6 °C, plastic only a cold spot → after 1 min: Al 49 % melted, plastic 2 %; the finger meets 20.5 °C vs 28 °C → end question "Why does a metal bench feel HOTTER in summer?" + thank-you.

## Numbers (calc.py → calc_out.txt, melt.json)
- Contact temperature skin/object: T = (e₁T₁ + e₂T₂)/(e₁ + e₂), e = √(kρc). Skin e = 1000, T = 33 °C. Al (k 237, ρ 2700, c 897): e = 23 958 → **20.5 °C**. Acrylic (k 0.20, ρ 1190, c 1470): e = 591 → **28.2 °C**.
- k ratio 237/0.20 = **1185 ≈ 1200×**.
- Ice cube 25 mm: 14.3 g, 4786 J to melt. Al disc 318 g, 285 J/K (its own stored heat ≈ the ice's latent heat → the plate cools a lot).
- Heat model: axisymmetric explicit finite differences (1 mm cells), disc Ø100 × 15 mm, bottom insulated (felt), exposed faces h = 10 W/m²K to 20 °C air, ice footprint held at 0 °C through a water-film contact conductance 6000 W/m²K (≈0.1 mm water), ice also takes heat from air through its 5 open faces; cube shrinks uniformly.
  Results: Al 51 % ice left at 60 s (49 % melted), 5 % left at 5 min, plate average minimum ≈ 5.7 °C (≈6 °C); acrylic 97.8 % left at 60 s (2 % melted), 92 % at 5 min, 86 % at 10 min.
- Check vs real demos: UCSB lecture demo 52.10 photo ≈1 min after placing: aluminium cube "more than half melted", foam "still mostly frozen"; PASCO manual: on aluminium "probably less than 4 minutes". The contact conductance (6000 W/m²K) is the one free assumption; with 1500–3000 the Al melt is slower (calc.py, env HC), with ideal contact much faster than the demos.
- Not claimed: exact real melt times; the plastic plate in demos is often foam (even slower than our acrylic).

## Sources (opened 27 Dec 2026)
- Wikipedia, "Thermal effusivity" — https://en.wikipedia.org/wiki/Thermal_effusivity (skin 1.0, Al 23.7, PVC 0.6 kW·s½/m²K; contact temperature = effusivity-weighted mean).
- Engineering ToolBox, "Plastics – Thermal Conductivity Coefficients" — https://engineeringtoolbox.com/thermal-conductivity-plastics-d_1786.html (acrylic 0.20 W/m·K).
- UCSB Physics Lecture Demonstrations 52.10 "Amazing ice melting blocks" — https://web.physics.ucsb.edu/~lecturedemonstrations/Composer/Pages/52.10.html
- PASCO ice-melting blocks manual — https://cdn.pasco.com/product_document/MELT_Manual_2024-01-03.pdf
- Aluminium k 237 W/m·K, ρ 2700, c 897 (standard handbook values; consistent with the effusivity 23.7 above).

## Files / order
`calc.py` (→ melt.json, regenerated automatically if missing; not committed, 7 MB) · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, model time per shot) · `scene.py` (Cycles scene) · `render_all.sh` (resumable, TC=/home/claude/ic) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming in another run) · `labels.py` (projected anchors → $TC/labels.json) · `composite.py audio`, `composite.py video OUT`.
