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

## Build notes (24 Dec 06:13 run) — read before taking a part
- Master scene `scenes/wing.py` (one scene, one setting for the whole film): 960×540 internal, 6 spp + OIDN, AgX, light tree off; composite.py upscales (lanczos) to 1920×1080 and adds labels, formulas (one at a time, synced to the voice), karaoke captions. **Upscaled, not native 1080p** — say so in the ledger. Render: `scenes/render_part.sh F0 F1` (resumable, frames in /home/claude/work/fr30), then `python3 wing.py anchors /home/claude/work/anchors30.json F0 F1`, then `python3 composite.py part N [f0 f1]`.
- Look (owner 23.12): satin aluminium / titanium-grey semi-matte (roughness 0.45–0.50), matte graphite floor (0.55), soft white area lights, accents cyan/violet/emerald with low emission (≤ 0.9). **Never add or change lights or world settings** — that would change already rendered parts.
- Built and checked with stills: hook (0–11.6 s: macro, 3/4, front-low, 360° orbit; computed tracers ×1/40 at span y = −3.3; weight/lift arrows) and setup (11.6–27.4 s: top view count 16 × 1 m², exploded panel → platform scale 68.75 kg (instrument model 3 Hz, ζ 0.35), 16 pressure arrows lift it (674 N on 1 m², readout → 0), pressure columns 6.0 m vs 0.040 m, true proportion).
- Built for part 2/3, stills checked once at 50 % (no overlay check yet): 27.4 reassembly (panel flies back), 27.5 section cut (panels 0–2 slide out along the span, cut face + spar + ribs), from 31.2 SECTION VIEWS with the aircraft body hidden (labelled), tracer sheet at y = −3.17, probes 76.8 / 68.4 m/s; 41.85–57.1 pressure arrows normal to the skin (0.3 m per 1000 Pa, violet suction / green over-pressure), average arrows −704 / −30 Pa. composite.py has the formulas, tags and notes for these sections.
- ~~Known issues for part 2~~ fixed 24 Dec 09:25 (see the part-2 row). Old note: tracer speed colours are weak on the small tr2 spheres (try emission 1.2 or radius 0.022 for tr2 only — material "tracer" is shared with part 1 tracers, so make a separate material); check every overlay tag position with `composite.py still` (anchors for 1360+ must be generated first); 31.2–36 side view is wide — the wing section could be a bit larger; check the stagnation arrows (+2205 Pa → 0.66 m) do not hide the leading edge.
- Built (code only, one 50 % still check): myth race 57.1–69.6 — two tracers released 1.6 m ahead, ±1 cm from the dividing streamline (RK2 10 µs), shown ×1/100, start + finish (trailing-edge) lines, trails; computed arrivals 52.32 / 55.31 ms (= flow.py); top tracer reaches the edge on the word "first"; camera tracks the top tracer. composite.py has no myth overlay yet (live clock ms, "3.0 ms earlier", "EQUAL TIME? ✗").
- **Built 24 Dec 18:13 run (code + stills + overlays checked):** newton 69.57–87.62 (computed vertical-air-speed arrow field, 0.3 m per 1 m/s, ahead group on "ahead", behind group on "behind"; tracers ×1/40; action/reaction arrows; two momentum planes at −3 m / +5 m rise on "For"; 539.5 N/m bars fly to the wing and stack = 1079 N/m) and same 87.62–99.99 (skin pressure arrows again, pressure bar 1079 beside the momentum stack, "not stacked" move with 2158 ✗ formula, bars merge into one, 1079 × 10 m = 10 791 N = W). Wing stays cut, aircraft body hidden until T_LIMITS = 99.99 s. Part 5 starts in the same section (90.67 s) — anchors for 5440+ must be run; same-section stills from 90.67 on are only checked once (overlay on black, no rendered frames).
- **Known issue (found 24 Dec 18:20, not fixed in parts 1–3):** the old `w2()` maps chord → world with ROT instead of conj(ROT), so tracers / guide lines / skin arrows of parts 1–3 are tilted 2α = 0.95° against the pitched wing mesh (≈ 2.6 cm at the trailing edge). Barely visible; re-render would cost ≈ 7 h. New sections use `w2c()` (correct). Mention in the final QA (accuracy/3D −0.5 at most); fix only if a QA still shows it.
- Not built yet (parts 5–6): limits/stall schematic (100–115.1), close 360° orbit (115.1–124.4), end card (124.4–136) + audio/final in composite.py (copy the 27.12 audio()/final() pattern). Add each section INSIDE wing.py, hidden before its start time.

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
| 1 | 0–1359 | 0–22.65 | **DONE** 24 Dec 09:24 (06:13 run): scene build + part 1, stills + overlay checked, qa_ledger.md | 1360 fr (+126 re-rendered) · 2 h 45 min · 6.6 s/frame (960×540 → upscaled) | parts/part1.mp4 |
| 2 | 1360–2719 | 22.67–45.32 | **DONE** 24 Dec 11:50 (06:13 run): known issues fixed first (closer section cameras, stronger section colour scale on its own material, subject left of the formula panel, ×150 tag), overlay stills checked; two pieces | 1360 fr · 2 h 20 min (09:29 → 11:48) · 6.1 s/frame (960×540 → upscaled) | parts/part2_1360_2039.mp4 + parts/part2_2040_2719.mp4 |
| 3 | 2720–4079 | 45.33–67.98 | **DONE** 24 Dec 15:05 (12:13 run): two shots re-timed before render (54.7–57.1 s new 3/4 ORBIT of the cut wing; 65.8–69.57 s slow 3/4 PULL-BACK, racers hide at their path end 2.6 m), overlay stills checked; two pieces | 1360 fr + 180 re-rendered (3900–4079) · ≈ 2 h 44 min wall (12:21 → 15:05, incl. anchors/stills) · 5.5–7.8 s/frame, ≈ 6.3 avg (960×540 → upscaled) | parts/part3_2720_3399.mp4 + parts/part3_3400_4079.mp4 |
| 4 | 4080–5439 | 68–90.65 | **DONE** 24 Dec 21:31 (18:13 run): newton + same sections built first (stills + overlays checked), anchors 4080–5439; 87.62–89.96 SIDE VIEW pulled back after the check (momentum bar was cut at the frame top) and 5257–5439 re-rendered; two pieces | 1360 fr + 183 re-rendered · 18:27 → 21:31 incl. re-render · ≈ 7.1 s/frame (960×540 → upscaled) | parts/part4_4080_4759.mp4 + parts/part4_4760_5439.mp4 |
| 5 | 5440–6799 | 90.67–113.32 | TODO — **free for the next run.** 90.67–99.99 = rest of the "same" section (already built: two counts, not stacked, one force; run anchors 5440+ and check stills before rendering). From 99.99 the LIMITS section (no friction / no tips; stall schematic, labelled "schematic, not calculated") must be BUILT in wing.py first, hidden before T_LIMITS; decide there whether the wing reassembles (section() returns 0 from T_LIMITS) and whether the body comes back. | | parts/part5*.mp4 |
| 6 | 6800–8159 | 113.33–135.98 | TODO + audio, end card, concat, QA, schedule | | parts/part6.mp4 |

Reuse: 27.12 scenes/resonance.py (camera/stage pattern, box with own origin, floor light exclusion, low emission strengths, `sector_shell`, streak objects) and composite.py (labels, tags, formula panel, `part N f0 f1`). Settings: native 1920×1080, 6 spp + OIDN, light tree OFF. Lessons: chrome bars look black on this set → use the "rail" material; accents above ~1.6 emission wash out to white; anchors mode must unlink heavy meshes; keep the main object left of x = 1270 px.
