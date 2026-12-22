# Why ball bearings? — YouTube Short, 23 Dec 2026 09:00 (Helsinki)

Real 3D, Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise (BALANCED), light tree off, **upscaled** (Lanczos) to 1080x1920, native 60 fps, 1320 frames, 22.0 s.
- `motion.py` — timeline, spin-down of both wheels (constant friction moment), 6204 bearing kinematics (cage and ball spin from the inner-ring angle).
- `scene.py` — two rigs (dry steel sleeve | 6204 ball bearing, half housings cut away) with the same steel disc, and a hero 6204 bearing (exploded view, cutaway outer ring). Every part placed per frame by `update(t)`.
- `labels.py` (label anchors projected through the camera), `composite.py` (overlays, karaoke captions, SFX from the motion, encode), `voice.sh` + `voice.txt` (Edge en-US-AndrewNeural +13 %).
- Order: `voice.sh`, `render_all.sh` (resumes), `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Calculation ledger (python3 motion.py)
- Disc: steel ρ = 7850 kg/m³, r = 0.12 m, 0.02 m thick → m = ρπr²h = 7.103 kg; I = ½mr² = 0.05114 kg·m²; load on the shaft P = mg = 69.68 N (model: whole disc weight on one support, shaft mass ignored).
- Shaft d = 0.02 m; start speed 180 rpm = 18.85 rad/s.
- Friction moment M = μ·P·d/2 (NTN handbook eq. 11.1, same form used for plain bearings).
  - dry steel sleeve, μ = 0.42 → M = 0.2926 N·m → α = M/I = 5.72 rad/s² → stops after 18.85/5.72 = **3.29 s** (4.94 turns).
  - 6204 ball bearing, μ = 0.0015 → M = 0.001045 N·m → α = 0.02044 rad/s² → **922 s ≈ 15.4 min** (seals, air drag ignored → upper bound).
  - ratio 0.42/0.0015 = **280**.
- 6204: bore 20, OD 47, width 14 mm, 8 balls Ø7.938 mm (NSK). Pitch diameter taken as (20+47)/2 = 33.5 mm (approximation).
  - outer ring fixed: cage speed = ½(1 − D/d_m)·shaft = **0.3815** (≈ 38 %); ball spin relative to the cage = −(1 − 0.3815)·r_i/(D/2) = −1.99 × shaft (r_i = 12.78 mm); rolling without slip.
- Slow motion in the hero shots: ×1/10 (18 rpm on screen), labelled.
Limits: constant-μ model; real μ of a ball bearing depends on load, speed, lubricant and seals (NTN: 0.0010–0.0015 for deep groove ball bearings); oil-lubricated plain bearings have far less friction than a dry sleeve.

## Sources
- NTN Rolling Bearings Handbook, §11.1 Friction, eq. 11.1 μ = 2M/(Pd) and Table 11.1 (deep groove ball bearings μ = 1.0–1.5 ×10⁻³; rolling bearing μ < 1/100 of a sliding bearing): https://ntn-snr.com/sites/default/files/2017-03/rolling_bearings_handbook_en.pdf
- Engineering Toolbox, friction coefficients, steel on steel clean and dry: static 0.5–0.8, kinetic 0.42: https://engineeringtoolbox.com/friction-coefficients-d_778.html
- NSK 6204 data (8 balls, 7.938 mm, 20/47/14 mm): https://www.nsk.com/am-en/engineering/6204zzc5-apn.html
