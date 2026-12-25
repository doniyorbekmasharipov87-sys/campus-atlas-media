# CAE-B50-DS001 — "Why a falling chain rises above its cup" (YouTube Short)

Batch CAE-B50 item 07 (batch/B50/REGISTER.md, brief batch/B50/MASTER_PACK.md §07). Producer task trig_01BdCmdRVcopdbFggLxMXYLE, 25 Dec 2026 06:47 run.
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2340 frames, 39.0 s.
Look (owner 23.12 + 24.12 lessons): light stone backdrop #E6E1D6, satin nickel ball chain (metal, roughness 0.45), matte dark-blue ceramic cup #2C4566 (0.50), stone plinth #ADA597 (0.62), muted violet #7D70B4 (pile push R, highlighted link) and teal #5F95A3 (chain pull T) arrows, grey-blue gravity arrows. Soft key/fill/rim/top area lights, AgX Base Contrast. No orange/amber, no neon. Motion blur (velocity attribute, shutter 0.25–0.5 frame) only in the ×4 and real-speed shots.

## Files
- `calc.py` → `calc_out.txt` — v, h₂, catenary arch (a, b, w, take-off angle), tensions, rigid-link pickup model, bead rates per frame.
- `chain.py` — kinematic steady-state model: fixed inverted catenary from the pickup point to the floor, beads one pitch (6 mm) apart sliding along it at v; coiled pile in the cup (stacked Archimedean spirals, top layer first) and coiled floor pile; tangent-continuous Bézier pieces from the take-off bead to the arch and from the arch to the lay point.
- `geomcheck.py` → `geomcheck_out.txt` — every frame: no ball overlap (centre distance ≥ 4.5 mm), link length range, no bead inside the cup wall or the plinth.
- `motion.py` — timeline, shots and slow-motion factors, D(t) (chain pulled out), highlighted link.
- `scene.py` — set (plinth, lathe cup, floor, backdrop), geometry-node instanced balls + rods (4333 each) with velocity attribute, model set for the one-link shot (free link vs link on a pile, rigid-body equations), arrows, cameras.
- `labels.py` (projected anchors), `composite.py` (overlays, formulas synced to the voice, dimension brackets, karaoke, SFX, mix, encode), `voice.txt`, `voice.sh`, `render_all.sh` (resumable).
- Order: `voice.sh`, `render_all.sh`, `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Physics shown (Biggins & Warner steady state)
- Pile push R = α λ v², tension above the pile (1 − α) λ v², tension at the floor β λ v². In the moving chain T − λv² obeys the static equations, so the steady fountain is an inverted catenary: compression λ g (c − z) with c = α v²/g.
- v² = g h₁/(1 − α − β); h₂ = α h₁ (1 − sin θₚ)/(1 − α − β). With the fitted α = 0.12, β = 0.11 (4.5 mm brass ball chain, 1.72 m drop, Biggins 2014) and our h₁ = 1 m: v = 3.57 m/s; vertical legs h₂ = 0.156 m; our arch (a = 15 mm, take-off 5.5° from vertical) h₂ = 0.141 m — both from c − a and from the (1 − sin θ) formula (calc_out.txt). B&W's first experiment fitted h₂ ≈ 0.14 h₁.
- Why the pile pushes: a link is a stiff rod. Lifted at one end, a free rod turns so its far end moves down (3-bead link, I = m b²/6: far end at −0.5 × centre speed). On the pile the far end cannot go down, so the pile pushes up: TT + R = m a, (TT − R) b/2 = I ω̇, far end at rest → R = TT/5 = m a/6 → α = 1/6 (model; measured 0.12, lower). Shown with these equations in the model shot (arrow lengths R = T/5).
- Not claimed: exact heights for other chains, rope behaviour (left as the end question), any "anti-gravity". The falling side's weight drives everything (energy bound α + β < 1/2 holds: 0.23).
- Simplifications (labelled on screen): coiled piles instead of a random heap; the real-speed wide shot is a separate take (pile starts again); the pickup point is fixed while the pile level drops.

## Sources (opened 25 Dec 2026)
- J. S. Biggins & M. Warner, "Understanding the chain fountain", Proc. R. Soc. A 470: 20130689 (2014) — https://arxiv.org/pdf/1310.4056 (h₂/h₁ = α/(1−α−β), v² = g h₁/(1−α−β), rod pickup model R = ½ m a (1 − I/(¼ m b²)), 3-bead α = 1/6; 4.5 mm balls, 2 mm rods, 50 m chain, 1 L beaker; fit h₂ = 0.14 h₁).
- J. S. Biggins, "Growth and shape of a chain fountain", EPL 106, 44001 (2014), DOI 10.1209/0295-5075/106/44001 — https://arxiv.org/pdf/1401.5810 (inverted catenary, (T − λv²) y'' = gλ(1 + y'²), fitted α = 0.12, β = 0.11, h₂ = α h₁ (1 − sin θₚ)/(1 − α − β)).
- Wikipedia "Chain fountain" — https://en.wikipedia.org/wiki/Chain_fountain (journal reference, link stiffness explanation).
