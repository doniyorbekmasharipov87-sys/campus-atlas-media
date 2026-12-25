# QA — CAE-B50-DS001 chain fountain (from the real MP4, 25 Dec 2026 12:55 Helsinki)

File: videos/2026-12-25_r3d_b50_ds001_chain_fountain.mp4 (33.9 MB)
- ffprobe (qa/ffprobe.txt): h264 yuv420p 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), 2340 frames, 39.000 s; AAC 48 kHz stereo, 39.000 s.
- Loudness (qa/loud.txt, ebur128): −13.9 LUFS integrated, LRA 2.7 LU, true peak −1.3 dBFS (≤ −1).
- freezedetect (n 0.001, 1.5 s) / blackdetect (0.3 s): none.
- Stills: qa/q_0.jpg (frame 0: chain already arching out of the cup, "FALLING UP?"), qa/q_12.jpg (mechanism: highlighted link leaving the coiled pile, ×40), qa/q_28.jpg (reveal: h₂ ≈ 14 cm bracket + formula), qa/q_36.jpg (end card); full length every 2 s: qa/strip_every2s.jpg.
- Pre-render checks: stills of every shot at 270×480 (4 rounds) and hook/mechanism/model/reveal at 540×960 6 spp; 120-frame trial (frames 0–119, 60/1, 120 frames) checked before the full render continued. Found and fixed before/while rendering: overexposure, chain material not reaching the instanced balls (white plastic look), hook/S5 framing (cup cut, pile hidden), model shot framing under the captions (S4 372 frames re-rendered), pile-push arrow hidden inside the pile and pull arrow pointing sideways (S5 frames re-rendered), text panels covering the arch apex (overlay only).
- Geometry (geomcheck_out.txt): every one of the 2340 frames — no ball overlap (min centre distance 4.50 mm = ball diameter), link length 4.50–6.07 mm, no bead in the cup wall or plinth. FAILS 0.
- Audio sync: captions from the Edge word timings of the same voice files (VOICE offsets in motion.py); formulas appear on the spoken words (3.6 m/s at 6.95 s, α ≈ 0.12 at 21.85 s, 0.14 m at 28.6 s). SFX from the model: bead clicks at the on-screen pickup rate v/p/slow (thinned to ≤ 22/s), chain hiss bed in the ×4 and real-speed shots, link ticks in the model shot, soft whooshes on cuts; SFX ≈ 13 dB under the voice. No music.
- Render: native 60 fps, every frame rendered (2340/2340, none < 10 kB), 540×960 Cycles → Lanczos upscale to 1080×1920 (stated as upscaled).

## Scores
- Scientific accuracy 24/25 — calc_out.txt: v = √(9.81 × 1/0.77) = 3.57 m/s; h₂ = 0.12 × 1 × (1 − sin 5.52°)/0.77 = 0.141 m (= c − a check); vertical legs 0.156 m; rod model R = TT/5 = m a/6 → α = 1/6; values α = 0.12, β = 0.11 from Biggins (EPL 2014) for a 4.5 mm ball chain; equations from Biggins & Warner (Proc. R. Soc. A 2014). Brief's "no arbitrary h₂ claim" respected: h₂ comes from the published model with measured α, β, labelled as model. −1: kinematic steady-state animation (beads follow the computed arch, not a full dynamic simulation); coiled piles and separate real-speed take simplified (labelled).
- 3D / material / lighting 24/25 — 4333 instanced satin-nickel balls + rods, matte blue ceramic lathe cup with rounded rim, stone plinth and floor, light stone backdrop, velocity motion blur on the fast shots, soft key/fill/rim/top light, no clipping, no orange/neon. −1: 540×960 upscaled; model-shot set is plain.
- Hook / story 19/20 — 0 s: the chain is already leaping out of the cup ("FALLING UP?"); story: real-speed 1 m drop + speed → macro pickup → one stiff link (free vs on pile) → R = αλv² → 14 cm → gravity pays → open question. −1: the real-speed wide shot is a thin, blurred chain on a phone.
- Motion / camera 15/15 — every bead placed by arc length on the computed path one pitch apart; link pickup from the rigid-body equations; no interpenetration (all frames); 7 shots + continuous camera moves, a change every 2–3 s.
- Voice / English 10/10 — Edge en-US-AndrewNeural (AI narration, owner decision), script checked against the word timings (voice_timings.txt).
- Export 5/5 — as above.
**Total 97/100, 0 critical errors.** All gates met (≥ 24/24/19/15/10/5).
