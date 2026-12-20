# THREE MACHINES. THE PHYSICS BEHIND THEM. — Campus Atlas Europe

60 s · 1080×1920 · 60 fps · H.264 yuv420p · real 3D (Blender 5.3 Cycles, CPU) · no music · free Edge voice (en-US-AndrewNeural) + procedural, event-synced mechanical SFX · cost €0.

## English narration script (timings in the final video)
| Time | Narration |
|---|---|
| 0.4–6.3 s | Three machines. One engineering question: how do force, motion, and material limits interact? |
| 6.7–13.0 s | At twenty-five megapascals, an eighty-millimeter piston produces nearly one hundred twenty-six kilonewtons. |
| 13.0–23.2 s | But contact pressure matters too. At just two hundred fifty newtons, Hertz theory predicts approximately one gigapascal. Real materials may yield, so this is an elastic estimate. |
| 23.7–39.0 s | A twenty-tooth pinion drives a sixty-tooth gear. Speed drops from nine hundred to three hundred revolutions per minute. At ninety-five percent efficiency, twelve newton-meters becomes thirty-four point two. Torque increases, but energy is not created. Some power is lost. |
| 39.6–54.7 s | Half a kilogram at twelve meters per second carries thirty-six joules. If it stops in two milliseconds, mean force is three kilonewtons. Cracks can grow when stress intensity exceeds fracture toughness. This fracture pattern is illustrative, not a computed failure. |
| 55.0–56.7 s | Engineering means knowing the limits. |

Voice ≈ 145 words in 56.3 s ≈ 145 wpm.

## Scenes and camera system
1. **0–3 s Hook — Macro View:** camera pushes in on the steel ball while the ram descends. Text "ENGINEERING IN MOTION".
2. **3–23.4 s Hydraulic press:** 360° Orbit View; at 4.3 s a quarter of the cylinder slides away (**Cutaway View**) showing the chrome piston, seal rings, rod and the pressurised fluid column (cyan) shrinking/growing with the stroke, emerald pressure arrows; ram contacts the ball at 13.05 s; **Macro View** of the contact with the theoretical Hertz pressure disc p(r) = p₀√(1 − r²/a²) (violet edge → cyan centre), labelled "Magnified view"; low macro sweep; **Side View**.
3. **23.4–39.3 s Gear transmission:** exact involute teeth (Z₁ = 20, Z₂ = 60, m = 2 mm, α = 20°, a = 80 mm), ω₂ = −ω₁/3 with correct mesh phase, cyan and violet ball bearings with orbiting balls, chrome shafts, hex hubs. **Macro View** at the mesh, orbit pull-back, **Side View** with force vectors Fₜ (emerald, tangential) and Fᵣ (violet, radial) at the pitch point, then **Exploded View** (gears, bearings, shafts slide apart along the axes) and smooth **reassembly**. Labelled "Slow motion 1/60".
4. **39.3–60 s Impact:** **tracking camera** beside the 0.5 kg steel ball ("Slow motion ×120"), ball stops at the glass face (2 ms assumption, no rebound), 3D radial + cone cracks grow through the plate thickness, spall fragments fly; orbit around the cracked plate (refraction), pull-back, end card "FORCE. TORQUE. FRACTURE." + CAMPUS ATLAS EUROPE. Labelled "Illustrative fracture model — not FEA, not a computed failure".

## Calculations (all checked)
**Hydraulic press**
- A = πD²/4 = π·0.08²/4 = 0.00502655 m²
- F = P·A = 25×10⁶ · 0.00502655 = 125 664 N = 125.66 kN = 12.81 tonne-force (÷ 9.80665) — theoretical maximum, no back-pressure, no friction.
- Q = A·v = 0.00502655 · 0.01 = 5.027×10⁻⁵ m³/s = 3.016 L/min; hydraulic power P·Q = 1.257 kW.

**Hertz contact (sphere on flat, steel/steel, F = 250 N, R = 25 mm)**
- 1/E* = 2(1 − ν²)/E → E* = 210/(2·0.91) = 115.38 GPa
- a = (3FR/4E*)^(1/3) = (3·250·0.025 / 4·115.38×10⁹)^(1/3) = 3.437×10⁻⁴ m = 0.344 mm
- p₀ = 3F/(2πa²) = 750/(2π·1.181×10⁻⁷) = 1.01 GPa
- Elastic estimate only; not extrapolated to 125.66 kN (steel would yield).

**Gears**
- d = mZ: d₁ = 40 mm, d₂ = 120 mm; a = (d₁ + d₂)/2 = 80 mm; i = 60/20 = 3; n₂ = 900/3 = 300 rpm
- T₂ = T₁·i·η = 12·3·0.95 = 34.2 N·m
- Fₜ = T₁/r₁ = 12/0.020 = 600 N; Fᵣ = Fₜ·tan 20° = 218.4 N
- P₁ = T₁·ω₁ = 12·(900·2π/60) = 1131 W; P₂ = 34.2·(300·2π/60) = 1074 W (5 % lost). No tooth-strength analysis implied.

**Impact and fracture**
- Eₖ = ½mv² = ½·0.5·12² = 36 J; p = mv = 6 kg·m/s
- F_avg = Δp/Δt = 6/0.002 = 3000 N (assumes it stops in 2 ms without rebound)
- Steel ball of 0.5 kg at ρ = 7850 kg/m³ has R = 24.8 mm (consistent with the 25 mm ball of scene 1)
- K_I = Yσ√(πa) = 1.12 · 40 MPa · √(π·10⁻⁴ m) = 0.794 MPa√m ≥ K_Ic ≈ 0.75 MPa√m → crack growth possible. σ = 40 MPa is an assumed local stress, not derived from the 36 J; the crack pattern is illustrative, not FEA.

## Sources
- K. L. Johnson, *Contact Mechanics*, Cambridge University Press (1985), ch. 4 — Hertz sphere-on-flat formulas.
- Budynas & Nisbett, *Shigley's Mechanical Engineering Design* — involute spur gears, Fₜ/Fᵣ, torque and power; ISO 21771 gear geometry.
- T. L. Anderson, *Fracture Mechanics* — K_I = Yσ√(πa), edge-crack Y ≈ 1.12.
- Soda-lime glass K_Ic: oxide glasses typically 0.5–1.0 MPa·m^½ (Christensen et al., Phys. Rev. Materials 5, 093602, 2021); measured 0.66 MPa·m^½ and up at low loading rate (J. C. Wright, Purdue M.S. thesis, dynamic fracture toughness of soda-lime glass).
- Hydraulics: F = P·A, Q = A·v, power = P·Q (fluid power basics).

## Metadata
**YouTube (Short, public, madeForKids false, category Science & Technology)**
- Title: `Hydraulic Press vs Gears vs Glass: The Physics Behind 3 Machines ⚙️ #engineering #physics #Shorts`
- Description: 125.66 kN from a 25 MPa, 80 mm piston · 1 GPa Hertz contact pressure at only 250 N · a 20:60 involute gear pair turns 12 N·m into 34.2 N·m while losing 5 % power · a 0.5 kg steel ball at 12 m/s (36 J, 3 kN if it stops in 2 ms) and when glass cracks: K_I ≥ K_Ic. Real 3D simulation of the mechanisms; magnified and slow-motion views are labelled; the fracture pattern is illustrative, not FEA. AI narration. #engineering #physics #mechanicalengineering #hydraulics #gears #fracturemechanics #Shorts
- Tags: hydraulic press, hertz contact, gear ratio, involute gear, torque, fracture mechanics, stress intensity factor, glass impact, engineering physics, 3D simulation

**Instagram (Reel)**
- Caption: Three machines. One question: how do force, motion and material limits interact? ⚙️ 25 MPa on an 80 mm piston = 125.66 kN · 250 N on a steel ball already gives ~1 GPa contact pressure (Hertz) · 20:60 gears: 12 → 34.2 N·m, but 5 % of the power is lost · 0.5 kg at 12 m/s = 36 J; cracks grow when K_I ≥ K_Ic. Which machine surprised you most? 👇 (Real 3D simulation; magnified and slow-motion views labelled; fracture pattern illustrative, not FEA. AI narration.) #engineering #physics #mechanicalengineering #hydraulicpress #gears #science
