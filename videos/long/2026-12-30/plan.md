# CAE-L-20261230-WING — "WHAT DOES A WING REALLY DO?" (lift: one force, measured two ways)

**Slot:** YouTube @campusatlaseurope, **2026-12-30 11:00 Europe/Helsinki**, regular video, public, madeForKids false, AI content yes.
**Format:** 136.0 s · 1920×1080 · native 60 fps (8160 frames) · voice en-US-AndrewNeural (free Edge TTS, −13 %) · 0 % music · natural SFX · −14 LUFS.
**Status:** 24 Dec 06:35: scene build started (27.12 RESONANCE paused by owner order 24 Dec 05:40, so 30.12 is the earliest free long slot). Style follows the owner's 23.12 rules (matte/semi-matte natural materials, roughness 0.45–0.70, soft medium light, no strong neon/glare) — these replace the glossy-obsidian/chrome look below. Earlier: PLANNED — numbers, narration, voice and word timings done (21 Dec 16:35, 12:13 long run). Scene NOT built. Build it after all 27.12 parts are claimed.
**Brief:** CHATGPT_ALOQA 30.12 (BERNOULLI 82→93) with the corrections at the top of PLANNED.md. Changed by Claude: the 2 → 4 m/s water pipe and the 50 → 60 m/s example are left out (they do not explain a wing); one computed aerofoil flow carries the whole film. Not in POSTED.md: no lift/aerofoil video before (Magnus Reel is only planned, IG 23.12).

## Model and verified numbers — `python3 scenes/flow.py` prints all of them (21 Dec 16:28)
Generic light aircraft: 1100 kg, wing area 16 m², chord 1.6 m, span 10 m, 60 m/s, sea level ρ = 1.225 kg/m³. 2D ideal flow (Joukowski aerofoil, 11.3 % thick, Kutta condition), angle of attack 0.47° chosen so that lift = weight.
| Quantity | Value |
|---|---|
| weight / wing area | 10 791 N / 16 m² = **674 Pa** = 68.75 kg per m² = **0.67 %** of 101 325 Pa (150× smaller) |
| lift per metre, needed | 10 791 / 10 = **1079 N/m**, C_L = 0.306 |
| way 1: circulation | ρUΓ = 1.225 · 60 · 14.68 = 1079.1 N/m |
| way 2: pressure integral over the surface | 1079.1 N/m (drag 0: ideal flow) |
| way 3: vertical momentum of the air through two tall planes (3 m ahead, 5 m behind) | 539.5 + 539.5 = 1079.1 N/m; the split is half upwash ahead, half downwash behind |
| fastest air above / below | 76.8 m/s (at 12 % chord) / 68.4 m/s |
| mean surface pressure above / below (relative to the free air) | **−704 Pa / −30 Pa** → difference 674 Pa |
| lowest / highest pressure | −1404 Pa / +2205 Pa (stagnation) |
| two tracers released one chord ahead, 1 cm above and below the dividing streamline, timed to the trailing edge | 52.3 ms above, 55.3 ms below → top arrives **3.0 ms earlier** (the myth says "at the same time"); 3 ms at 60 m/s = 18 cm |
Honesty labels: "2D ideal flow: no friction, no wing tips" always on; flow angles behind the wing are small (≈ 0.5°) → "vertical flow ×N" when enlarged, numbers true; slow motion factor shown (60 m/s cannot be shown in real time: e.g. ×1/40); stall shot = labelled schematic, not calculated. Never say Bernoulli explains WHY the air speeds up; never add pressure lift and momentum lift; never say half of the lift is Newton's.
Sources: NASA Glenn Beginner's Guide "Bernoulli and Newton" https://www.nasa.gov/aeronautics/aeronautics-stem/bga/bernoulli-and-newton/ · "Equal Transit Theory" https://www.nasa.gov/aeronautics/aeronautics-stem/bga/equal-transit-theory-interactive/ · own calculation scenes/flow.py. Both pages opened 21 Dec 16:36: page 1 says "both Bernoulli and Newton are correct" (integrate pressure or velocity, same force); page 2 calls equal transit time incorrect and says the air over the top reaches the trailing edge first.

## Files
`narration.json` (10 sections) · `voice/make_voice.py` (resumes after dropped connections) · `voice/assemble.py` → `voice/voice.mp3` (136 s) + `voice/w.json` (starts, words[sec,text,start,end], total) · `scenes/flow.py` (class Flow: vel(z), surface(), inv()).

## Storyboard (global time)
| Time | Shot (label) | Content |
|---|---|---|
| 0–11.4 | MACRO → 3/4 ORBIT | titanium light aircraft (own design, no brand) flying over the obsidian floor, propeller turning; title "WHAT DOES A WING REALLY DO?"; weight arrow 10.8 kN and lift arrow the same length |
| 11.4–27.2 | TOP → EXPLODED VIEW | 16 square panels lift out of the wing, one lands on a chrome scale: 68.75 kg; column of glass for 101 325 Pa next to a thin 674 Pa slice (true proportion 150 : 1) |
| 27.2–41.6 | SECTION CUT · SIDE VIEW | wing cut open (ribs, spar); tracer rows from flow.py stream past, colour = speed; probes read 76.8 / 68.4 m/s |
| 41.6–56.9 | MACRO · PRESSURE | arrows normal to the skin ∝ (p − p_atm) from surface(); mean −704 / −30 Pa; difference 674 Pa |
| 56.9–69.3 | SLOW MOTION RACE | two glowing particle rows split at the nose; the top row passes the tail first; live clock 52.3 / 55.3 ms |
| 69.3–87.4 | WIDE SIDE VIEW → REAR VIEW | upwash ahead, downwash behind (vertical ×N, labelled), two glass momentum planes; 540 + 540 = 1079 N per metre |
| 87.4–99.8 | FRONT VIEW · BALANCE | same result from the pressure sum: two emerald columns, "same force", NOT stacked |
| 99.8–114.9 | 3/4 ORBIT | limits: no friction / no tips; wing tilts, flow separates (schematic), lift arrow shrinks: STALL |
| 114.9–124.4 | 360° ORBIT | plane flies on; title "IT BENDS THE AIR DOWN. THE AIR HOLDS IT UP." |
| 124.4–136 | END CARD | like / subscribe / support + sources |

## 6-part breakdown (1360 frames each)
| Part | Frames | Time (s) | Status | Render | File |
|---|---|---|---|---|---|
| 1 | 0–1359 | 0–22.65 | IN_PROGRESS since 24 Dec 06:35 Helsinki (long builder 06:13 run, started by hand 06:22): scene build + part 1 | | parts/part1.mp4 |
| 2 | 1360–2719 | 22.67–45.32 | TODO | | parts/part2.mp4 |
| 3 | 2720–4079 | 45.33–67.98 | TODO | | parts/part3.mp4 |
| 4 | 4080–5439 | 68–90.65 | TODO | | parts/part4.mp4 |
| 5 | 5440–6799 | 90.67–113.32 | TODO | | parts/part5.mp4 |
| 6 | 6800–8159 | 113.33–135.98 | TODO + audio, end card, concat, QA, schedule | | parts/part6.mp4 |

Reuse: 27.12 scenes/resonance.py (camera/stage pattern, box with own origin, floor light exclusion, low emission strengths, `sector_shell`, streak objects) and composite.py (labels, tags, formula panel, `part N f0 f1`). Settings: native 1920×1080, 6 spp + OIDN, light tree OFF. Lessons: chrome bars look black on this set → use the "rail" material; accents above ~1.6 emission wash out to white; anchors mode must unlink heavy meshes; keep the main object left of x = 1270 px.
