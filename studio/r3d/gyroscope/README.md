# Gyroscope — "Held at one end only: fall or circle?" (evening Q&A Short, 21 Dec 2026)

Quality reference: `studio/r3d/three_machines/` (owner, 20 Dec). Real 3D Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise,
upscaled to 1080x1920, 60 fps, 33.6 s. Black glossy floor, polished-steel rim, chrome/steel parts with cyan/violet metal accents, cyan (left) and violet (right) rim lights,
soft key + top light, emerald/violet vector arrows — owner palette of 20 Dec 21:08 (cyan #00E5FF, violet #9D4EDD, emerald #00F5A0, no orange).
A first amber/brass version was rendered, then fully re-rendered after reading that newer owner rule (never published).

Files
- `gyro_sim.py` — heavy symmetric top, exact Lagrange equations (theta, phi; L and p_phi conserved), RK4 at 0.1 ms → `gyro_sim.npz`.
- `scene.py` — Blender scene; every part driven per frame from the simulation (`update(t)`): prop pulled away at 2.0 s, slow motion x4
  to 3.4 s, then real time. Cameras: macro → 360° orbit → vector view (L, τ, W arrows + L-tip trail) → follow-cam cutaway of the hub
  bearings (boolean section) → side view with live lap counter → exploded view → low macro → pull-back end card.
- `composite.py` — overlays (view labels, A/B question at frame 0, formulas one at a time synced to the voice, karaoke captions,
  model-limits line, end card) + audio (Edge en-US-AndrewNeural voice, thank-you line, natural SFX: wheel hum at 3000 rpm with bearing
  whine, release clink, whooshes on camera moves, clicks on explode/reassemble; NO music; loudnorm −14 LUFS).
- `render_all.sh` — background chunked render with resume.

## Narration (Edge en-US-AndrewNeural, +4 %)
Held at one end only. Will it fall, or circle? It circles! The wheel spins three thousand times a minute. Gravity pulls down, but its
twist can't tip the spin. It turns the spin sideways. That's precession. Torque is m g r. Spin is I omega. Divide them: two radians per
second. One lap every three point one four seconds. And the mass cancels out. A heavier wheel circles just as fast. Spin it slower, and
it circles faster.
CTA (+6 %): Thank you for watching! If you enjoyed it, a like and a subscribe truly helps us. Thank you!

## Calculations (checked by gyro_sim.py output)
- Steel disc R = 5 cm, h = 1 cm, ρ = 7850 kg/m³ → m = ρπR²h = 0.6165 kg; I₃ = ½mR² = 7.707·10⁻⁴ kg m².
- Spin 3000 rpm → ω = 314.16 rad/s → L = I₃ω = 0.2421 kg m²/s.
- Pivot → wheel centre r = 8 cm → τ = mgr = 0.6165 · 9.81 · 0.08 = 0.4839 N m.
- Ω = τ/L = 1.9985 rad/s ≈ 2.00 rad/s → T = 2π/Ω = 3.144 s. Simulation mean 10–30 s: 1.996 rad/s.
- Mass cancels: T = 2π·½mR²ω/(mgr) = πR²ω/(gr) = π·0.0025·314.16/(9.81·0.08) = 3.144 s.
- Ω ∝ 1/ω: half the spin → twice the precession rate (fast-top approximation, Ω/ω = 0.0064 here).
- Released at rest it first dips: steady dip I₁τ/L² = 2.05° (I₁ = mr² + m(R²/4 + h²/12) = 4.336·10⁻³ kg m²); max 3.9°;
  nutation L/(2πI₁) = 8.9 Hz, damped by illustrative pivot friction (time constant 0.35 s).
- Limits: rigid bodies, axle mass and spin decay ignored, nutation damping illustrative, spin drawn 40× slower (1.2 rev/s on screen).
- Sources: OpenStax University Physics Vol. 1, §11.4 Precession of a Gyroscope (ω_P = rMg/(Iω), valid for ω_P ≪ ω);
  R. Fitzpatrick, UT Austin, "Gyroscopic precession" notes.

## Filter (surprise · first frame · curiosity · 3D · science · originality · motion · SFX · rewatch · clarity)
Before production: 9·8·9·9·9·7·8·6·7·9 = 81.
Finished video: 9·8·9·8·9·7·8·6·7·9 = 80 → publish (3D slightly below the 3-machines reference in part density; SFX limited to hum/clicks/whooshes).
