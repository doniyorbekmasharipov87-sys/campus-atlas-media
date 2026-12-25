**Title:** How a Wing Makes Lift: Bernoulli vs Newton Is One Force (3D, Real Numbers)

**Description:**
A 1100 kg plane is held up by a pressure difference of less than 1 % of normal air pressure. So what does a wing really do? We computed the air flow around one wing section and show it in 3D: the air speeds up over the top, the pressure drops, the air behind the wing moves down, and the "equal transit time" idea fails. Then we count the lift twice, by pressure and by momentum, and get the same 1079 newtons per metre both times.

0:00 What does a wing really do?
0:11 16 m², 69 kg per square metre, 674 Pa
0:27 Cut the wing open: the air speeds up above
0:41 Faster air, lower pressure: −704 Pa vs −30 Pa
0:57 The "equal time" myth: the top air arrives first
1:09 The air ahead rises, the air behind moves down
1:27 Pressure and momentum: one force, counted two ways
1:39 Two honest limits: friction, wing tips, stall
1:55 The takeaway, and thank you!

THE CALCULATION
• Generic light aircraft (own design): mass 1100 kg → weight W = mg = 10 791 N; rectangular wing 10 m × 1.6 m = 16 m²
• Needed average pressure difference: W/S = 674 Pa (68.75 kg per m²) = 0.67 % of 101 325 Pa (150 times smaller)
• Lift per metre of span: 10 791 N / 10 m = 1079 N/m, C_L = 0.306 at 60 m/s, sea level (ρ = 1.225 kg/m³)
• Wing section: Joukowski aerofoil (11.3 % thick), 2D ideal flow with the Kutta condition, angle of attack 0.47° (chosen so lift = weight)
• Fastest air: 76.8 m/s above (at 12 % of the chord), 68.4 m/s below; Bernoulli along a streamline: ½ρ(60² − 76.8²) = −1404 Pa (lowest)
• Average skin pressure relative to free air: −704 Pa on top, −30 Pa below → 674 Pa difference
• Two tracers 1 cm above/below the dividing streamline, released 1.6 m ahead: 52.3 ms vs 55.3 ms to the trailing edge → the top air is 3.0 ms (≈ 18 cm) ahead, not "equal time"
• Three ways to the same lift: circulation ρUΓ = 1079.1 N/m; pressure summed around the skin = 1079.1 N/m; vertical momentum through two tall planes (3 m ahead, 5 m behind) = 539.5 + 539.5 = 1079.1 N/m. These are the same force counted twice — never add them.
• Real air: Reynolds number ρUc/μ = 6.5 million; the friction layer on the skin is only about 1.5 cm thick here

ASSUMPTIONS
2D ideal (frictionless, incompressible) flow around one wing section; no wing tips, no friction, no propeller wash. Tracers are shown in slow motion (×1/40, ×1/100, labelled). Arrows and bars are drawn to a stated scale; numbers are never exaggerated. The friction layer is drawn 8× thicker, and the tip vortices and the stall (flow separation at a 15° angle, a typical value) are schematics, not calculated. Nothing here is a wind-tunnel experiment or a CFD/FEA result — it is a textbook ideal-flow calculation.

SOURCES
NASA Glenn Research Center, Beginner's Guide to Aeronautics — "Bernoulli and Newton": https://www.nasa.gov/aeronautics/aeronautics-stem/bga/bernoulli-and-newton/
NASA Glenn Research Center — "Incorrect Lift Theory: Equal Transit": https://www.nasa.gov/aeronautics/aeronautics-stem/bga/equal-transit-theory-interactive/
Own calculation (Python): Joukowski aerofoil, Kutta–Joukowski lift, surface pressure and momentum integrals.

Original 3D animation (Blender Cycles), AI narration, natural sound effects, no music.

Thank you for watching! If you learned something new, a like and a subscribe truly help our small team make the next film. Which part surprised you? Tell us in the comments.

#physics #aerodynamics #engineering

**Tags:** how a wing makes lift, lift, Bernoulli, Newton's third law, aerofoil, airfoil, aerodynamics, equal transit time myth, downwash, pressure difference, Kutta-Joukowski, physics, engineering, 3D animation, how planes fly
