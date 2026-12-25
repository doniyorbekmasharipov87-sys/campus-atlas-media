# CAE-L-20270102-HEATPUMP — "HOW CAN 1 kWh OF ELECTRICITY GIVE 4 kWh OF HEAT?" (heat pump: heat is moved, not made)

**Slot:** YouTube @campusatlaseurope, **2027-01-02 11:00 Europe/Helsinki**, regular video, public, madeForKids false, AI content yes.
**Format:** 135.0 s · 1920×1080 (960×540 Cycles, lanczos upscale — say "upscaled") · native 60 fps (8100 frames, 6 parts × 1350) · voice en-US-AndrewNeural (free Edge TTS, −15 %) · 0 % music · natural SFX · −14 LUFS.
**Status:** part 1 IN_PROGRESS — 25 Dec 06:13 long run (claimed 06:17 Helsinki, render started 06:28). Parts 2–6 free once part 1 is DONE (each next run: build its section first, then render).
**Why this slot:** 24.12 SHAFT published; 27.12 RESONANCE paused by owner (24 Dec 05:40 banner); 30.12 WING part 6 IN_PROGRESS by the 00:13 run → 02.01 was the earliest free long slot.
**Brief:** PLANNED.md 2 Jan row (Claude 21 Dec 15:40, SYSTEM FLOW format: whole machine → cutaway → follow the refrigerant). No newer 02.01 brief in CHATGPT_ALOQA / CHATGPT_TAVSIYA_2026-12-25 (read 25 Dec 06:20). Not in POSTED.md: no heat-pump / refrigeration-cycle video before.
**Style:** owner's 23.12 rules as in 30.12 WING: matte / semi-matte natural materials (roughness 0.45–0.70), soft medium light, graphite floor, low-emission cyan / violet / emerald accents, no orange, no glare.

## Model and verified numbers — `python3 scenes/cycle.py` (CoolProp 8.1, R290 propane; 25 Dec 06:20)
Assumptions (typical, stated in the film): outside air 0 °C, heating water 35 °C, evaporating −8 °C (8 K below the air), condensing 40 °C (5 K above the water), superheat 5 K, subcooling 3 K, compressor isentropic efficiency 0.70. Compressor shaft work only (motor and fan losses left out — say so in the description).
| Quantity | Value |
|---|---|
| pressures | evaporator 3.69 bar abs → condenser 13.69 bar abs (ratio 3.71) |
| temperatures | suction −3.0 °C · discharge **63.1 °C** · liquid 37.0 °C · after the valve −8.0 °C, 30.7 % vapour |
| per kg refrigerant | work 90.3 kJ · heat in 275.8 kJ · heat out 366.2 kJ (balance closes to 0) |
| **COP model** | **4.05** → per 1 kWh of work: 3.05 kWh from outside, 4.05 kWh into the water (film says "four"; IEA: typical COP ≈ 4) |
| Carnot limit T_H/(T_H − T_C) | 308.15/35 = **8.80** at 0 °C outside; 7 °C: 11.0 · −7 °C: 7.34 · −15 °C: 6.16 |
| model COP vs outside | 7 °C 4.79 · 0 °C 4.05 · −7 °C 3.51 · −15 °C 3.04 (44–49 % of Carnot → "about half") |
| air needed | 3 kWh from air cooled by 5 K: 10.8 MJ / (1005 J/kgK · 5 K) = 2149 kg = **1664 m³** at 0 °C (ρ 1.292) → "almost seventeen hundred" |
| electric heater | resistance heater: COP = 1 (all electricity → heat, never more) |
Honesty labels: "generic model, no brand · simplified split layout (condenser coil in the tank)"; "fan shown slowed ×1/5"; "1 cube = 1 kWh"; COP 4 = typical value, model 4.05; flows in slow motion when shown; never "free energy", no savings promise; "half of Carnot" = our model.
Sources: IEA "The Future of Heat Pumps — How a heat pump works" https://www.iea.org/reports/the-future-of-heat-pumps/executive-summary (COP ≈ 4 typical; heat moved, not created) · OpenLearn "Energy in buildings" 4.3.1 heat pumps (ideal COP T_H/(T_H−T_C)) · CoolProp (Bell et al. 2014) property data · own calculation scenes/cycle.py.

## Files
`narration.json` (10 sections, 245 words) · `voice/make_voice.py -15%` (resumable) · `voice/assemble.py` → `voice/voice.mp3` (135 s) + `voice/w.json` · `scenes/cycle.py` · `scenes/heatpump.py` (master scene) · `scenes/composite.py` · `scenes/render_part.sh F0 F1` (frames → /home/claude/work/fr02).
Section starts (s): hook 0.5 · heater 11.64 · air 24.42 · evap 39.52 · compress 53.92 · condense 70.18 · valve 86.12 · limit 97.35 · close 115.57 · cta 123.25 · end card from 123.05 · total 135.

## How to run a part
`pip download bpy==5.3.1 --no-deps -d bpywhl && pip install --break-system-packages bpywhl/*.whl` (+ `pip install CoolProp edge-tts` if needed) → `cd scenes` → build your section in heatpump.py (hidden before its start time; never change lights, world, materials or cameras of earlier times) + overlays in composite.py → `python3 heatpump.py anchors /home/claude/work/anchors02.json F0 F1` → stills: `python3 heatpump.py still t1,t2 /tmp/x 6 50` (do NOT write stills into fr02 unless the scene is final) → `nohup ./render_part.sh F0 F1 &` (≈ 5 s/frame on a 2-core server) → `python3 composite.py part N` → check overlay stills → commit.

## Storyboard (global time)
| Time | Shot (label) | Content |
|---|---|---|
| 0–11.64 | MACRO FAN → 3/4 → FRONT LOW → 360° ORBIT | generic outdoor unit (fan, finned coil), wall, glass tank with coil; 1 emerald cube rides the cable in, 4 violet cubes rise out of the tank; title "1 kWh IN. 4 kWh OUT?" **(built)** |
| 11.64–24.42 | 3/4 HEATER → MACRO → WIDE 3/4 → REAR 3/4 COIL | electric panel heater: 1 cube in → 1 cube out (COP 1, E_in = E_out); back to the heat pump: 3 cyan ghost cubes "from where?" behind the coil **(built; camera 22.0–26.42 orbit to the back of the unit is defined)** |
| 24.42–39.5 | REAR VIEW · AIR THROUGH THE COIL | air streams (cyan) through the fins, slow motion; air 0 °C in, −5 °C out; 1664 m³ counter; ghost cubes turn solid as they enter the coil (3 kWh) |
| 39.5–53.9 | CUTAWAY · EVAPORATOR | coil cut open: refrigerant boils at −8 °C (bubbles), heat arrows air → tube (0 °C → −8 °C, warm to cold), T readouts |
| 53.9–70.2 | EXPLODED VIEW → CUTAWAY · COMPRESSOR | service panel lifts off; compressor cut open (rotary piston/crank by real kinematics); p 3.7 → 13.7 bar, T −3 → 63 °C; the emerald cube enters here |
| 70.2–86.1 | INSIDE · CONDENSER COIL IN THE TANK | hot gas in the coil, water warms (violet), condensation drops; 3 cyan + 1 emerald → 4 violet cubes; Q_H = Q_C + W |
| 86.1–97.4 | MACRO · EXPANSION VALVE | narrow orifice; pressure drop; flash to −8 °C, 30.7 % vapour; parcel completes the loop (follow-the-refrigerant tracer around the whole circuit) |
| 97.4–115.6 | TOP VIEW · LIMIT | 3D curve COP vs outside temperature: Carnot 11.0 / 8.8 / 7.3 / 6.2, model 4.8 / 4.05 / 3.5 / 3.0; "about half" |
| 115.6–123.0 | 360° ORBIT | whole machine running; title "IT DOESN'T MAKE HEAT. IT MOVES IT." |
| 123.0–135 | END CARD | like / subscribe / support + sources |

## 6-part breakdown and progress (1350 frames each)
| Part | Frames | Time (s) | Status | Render | File |
|---|---|---|---|---|---|
| 1 | 0–1349 | 0–22.48 | **IN_PROGRESS** 25 Dec 06:13 run (render started 06:28) | | parts/part1.mp4 |
| 2 | 1350–2699 | 22.5–44.98 | TODO — **scene READY** (air + evaporator built and checked at 50 % with overlays, 25 Dec 06:13 run): run anchors 1350 2699, one full-size still, then render | | |
| 3 | 2700–4049 | 45–67.48 | TODO — **scene READY** (evaporator + compressor built, stills + overlays checked at 50 %, 25 Dec 06:13 run) | | |
| 4 | 4050–5399 | 67.5–89.98 | TODO — **scene READY** (compressor + condenser + valve built, checked at 50 % with overlays, 25 Dec 06:13 run) | | |
| 5 | 5400–6749 | 90–112.48 | TODO — valve + whole-loop top view built to 97.35; build the LIMIT section (97.35–115.57) first | | |
| 6 | 6750–8099 | 112.5–135 | TODO + audio mix, end card, final, QA, schedule | | |

## Build notes (25 Dec 06:13 run)
- **Built for part 2/3:** AIR 24.42–39.52 (REAR VIEW: 150 air tracers at REAL speed 1.0 m/s to the fins, 1.5 m/s inside, 3 m/s out of the fan, colour grey-blue → cyan after the coil; MACRO between the fins (85 mm, from behind the stream); WIDE VIEW: wire cube of air grows from the coil back face, edge 11.85 m·s, V = 1664 s³ m³ (counter tag), tint colder on "five"; REAR 3/4: ghost cubes step aside at 24.6 s, turn solid on "collect", fly into the coil). EVAP 39.52–53.92 (MACRO of the coil bends from the left; magnified ×20 tube model at STG = (−5, 4, 0.62): half-cut tube shell, liquid R290 (cyan, ≈ half full, schematic), 70 bubbles from "boils", 10 inward heat arrows from "colder", air tracers ×1/120; END VIEW; 3/4 ORBIT until T_COMP). Overlays: formulas 273 K, Q = m c_p ΔT, 2149 kg, 10.8 MJ = 3 kWh, warm → cold, T_boil −8 °C at 3.69 bar, q_C = 276 kJ/kg.
- **Built (25 Dec 06:13 run): COMPRESSOR 53.92–70.18.** EXPLODED VIEW (service panel slides out −y, right side panel +x; both return over T_CLOSE+0.2…+1.4 = reassembly for the close section); CUTAWAY of a magnified rolling-piston compressor at STG2 = (−5, 7.6, 0): bore 0.35, roller 0.28 (eccentric 0.07) rolling at 0.5 rev/s (×1/100), vane on the roller, suction (cyan) and discharge (violet) ports; the two gas chambers are rebuilt every frame from the exact roller geometry (`roller_rho`, `chamber_area`), pressure p = 3.69·(A0/A)^1.1 capped at 13.69 bar (valve opens), colour cyan → violet, live tag "x.xx bar"; MACRO on the discharge port "63 °C, 13.7 bar"; 3/4 VIEW: the parked emerald cube rides the cable into the compressor on "this is where … spent"; TOP 3/4 VIEW of the compressor until T_COND. Formulas: 3.69 → 13.69 bar, T_out = 63 °C, w = 90.3 kJ/kg.
- **Built (25 Dec 06:13 run): CONDENSER 70.18–86.12.** cam_cond(): WIDE 3/4 hot gas to the tank → SIDE VIEW inside the tank → MACRO condensing coil → FRONT VIEW energy balance → 3/4 ORBIT until T_VALVE. 30 flow rings (torus, emissive, object colour) slide along gasQ + coilQ at 0.35 m/s (labelled schematic), violet → pale violet at the coil end (liquid); warm-water layer S["warmw"] (violet, alpha 0.22) grows down from the top (warm_h); 12 white heat arrows out of the coil, tilted upwards; balance: 3 cyan cubes slide in on "three from outside", emerald on "plus one", all turn violet on "four" exactly where the 4-stack sits (stack hidden T_D4−0.2 … T_FOUR2+0.6). cond_pose() keeps rings / warm water on until T_VALVE+0.5 — the valve builder decides what continues. Formulas: condenses at 40 °C, q_H = 276 + 90 = 366 kJ/kg, Q_H = Q_C + W = 3 + 1 = 4 kWh.
- **Built (25 Dec 06:13 run): VALVE 86.12–97.35.** cam_valve(): CUTAWAY of a magnified expansion valve at STG3 = (−5, 1, 0.45) (cut glass tube, orifice plate r 0.025, needle cone; 170 particles: pale violet liquid → jet through the hole → cyan two-phase; 40 flash bubbles from "flashes", all schematic, labelled) → MACRO "the liquid flashes" → TOP VIEW of the whole loop (56 rings along S["loop"] = compressor → gas line → coil → liquid line → valve → evaporator serpentine → suction; colour by state via loop_color) until T_LIMIT. Small valve body S["vbody"] in the service compartment (visible T_COMP … T_CLOSE+1.4). Formulas: 13.69 → 3.69 bar (h_in = h_out), 37 °C → −8 °C, 31 % vapour, loop Q_C + W = Q_H. Panels are still off in the top view (they return at T_CLOSE).
- Old note — compressor section (part 3 builder): S["comp"] (rotary shell + accumulator, titanium) sits at COMP behind S["rfront"] (service panel) and S["rside"]; lift the panel off as an EXPLODED VIEW, cut the shell (rolling-piston geometry by real kinematics), p 3.69 → 13.69 bar, T −3 → 63 °C, the emerald cube S["eStay"] flies down the cable into it. Keep air tracers on until T_COMP only (they are switched off at T_COMP — extend if the fan should keep running).
- Scene coordinates: outdoor unit centre x = −1.50 (casing 0.95 × 0.36 × 0.80 m from z = 0.10; fan centre FAN, service compartment on the right with compressor S["comp"] already placed, hidden behind S["rfront"] / S["rside"]); fins S["fins"] at the back (y ≈ +0.145), tube rows S["coilz"]; wall at x = 0 (outside x < 0); tank at x = 1.22 (glass r 0.30, z 0.10–1.40) with helix S["coilQ"]; gas line S["gasQ"] (z 0.36 → 1.15), liquid line S["liqQ"] (z 0.26); isolator PBOX + cable S["cabQ"]; heater only visible T_HEATER…T_H3.
- Cubes: S["eStay"] (1 kWh in, above the isolator), S["vOut"] 4-stack above the tank (stack_pos), S["ghost"] 3 cyan ghosts behind the unit (y = 0.73) — part 2 must take them over at T_AIR (they are fully visible at 24.42) and fly them into the coil.
- Helpers: fillet_path / path_at / tube (pipes, cube paths, a follow-the-refrigerant loop can be made from coilz rows + gasQ + coilQ + liqQ).
- Part-1 checks: stills + overlays at 0.8, 3.4, 5.2, 7.2, 10.0, 13.8, 16.6, 18.9, 20.5, 22.4, 23.0 s (fixed: stack cut at the top, formula panel over the tank, heater hidden outside its section).
