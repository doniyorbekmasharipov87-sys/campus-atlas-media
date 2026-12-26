# IG idea bank — Instagram only (225 distinct ideas)

Owner order 26 Dec 2026 (live chat, Uzbek → English): *no video at all for YouTube; Instagram only; interesting videos about things people see every day, amazing, with a puzzle; made for free; use the 70+ ideas saved in the Google Docs and follow ChatGPT's guides on how videos must be made.*
Built 27 Dec 2026 by deep reading of: CHATGPT_ALOQA (16–27 Dec, ChatGPT + Gemini entries), CHATGPT_TAVSIYA 18/19/20/21/23/24/25/26 Dec, the 24 Dec ChatGPT master pack (`batch/B50/MASTER_PACK.md`, identical to the Drive doc), Gemini's "22 ta Video G'oya" doc (22 + DS-051…054), "Taklif rejalar", HAMKORLIK_QOIDALARI, PLANNED.md IDEA rows and batch/B50/REGISTER.md.

**The "70+ ideas" the owner means** = the 50 DeepSeek-named ideas (DS-001…DS-050, 40 scripted + 10 not selected) + ChatGPT's own 10 (O01…O10) in the master pack, plus Gemini's 22 (doc 1sswqMx2…, which ChatGPT could not open on 24.12 — "72 ideas") and Gemini's DS-051…054. All of them are in the tables below, merged with every other ChatGPT/Gemini idea from the last 10 days and with PLANNED.md.

How to read it
- **Status:** `TODO` (free for an IG producer run) · `POSTED_IG` (on Instagram or already queued there — never remake) · `POSTED_YT_ONLY` (done on YouTube; may go to IG only as the existing file, not remade) · `REJECTED(reason)`.
- **Wow fact / key number:** the number and source ChatGPT/Gemini/Claude gave. Briefs are advice, not verified facts — the maker re-checks every number before render (GUIDE §6). "needs source" = no reliable source given yet.
- **Origin codes:** MP §n = master pack 24.12 (ChatGPT, DeepSeek names) section n · G22 = Gemini "22 ta Video G'oya" 23.12 · ALQ = CHATGPT_ALOQA entry (date, author) · T18…T26 = CHATGPT_TAVSIYA_2026-12-18…26 · PLANNED = PLANNED.md IDEA row (written by Claude from ChatGPT/Gemini briefs).
- **Rank score** (TODO only, each 0–10): F = everyday familiarity (people see it daily) · W = wow · P = puzzle strength (a real A/B prediction the viewer can make) · B = feasibility as a 30–45 s Blender Cycles Reel on one 2-core CPU in a few hours (simple rigid geometry high; fluids, crowds, crystals low). Ties: F, then B.
- Merged duplicates are listed in the Origin cell (several sources → one row).

## 1. TODO ideas, ranked (133)

| # | IG-ID | Title / hook question (English) | Everyday object / phenomenon | Puzzle / riddle angle (the jumboq) | Wow fact / key number (source) | Origin (doc + date) | Status | F | W | P | B | Score |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | IG-001 | Cold plate, fast melt? Two plates at the same 20 °C — which melts the ice first? | kitchen plates: aluminium vs plastic; ice cube | A/B: the plate that feels colder melts ice faster — why, if both are 20 °C? | Same temperature, ΔT 20 K; aluminium k≈200+ W/m·K vs plastic ≈0.2 (≈1000×, needs source for k). Do NOT invent melt times (U Oregon 'Conduction plates' demo). Alt angle merged: copper vs steel rod 401 vs 16 W/m·K → 8.02 vs 0.32 W (OpenStax UP2) | T26 (ChatGPT 26.12 IG); ALQ 21.12 28-list (copper vs steel) | TODO | 9 | 9 | 9 | 9 | 36 |
| 2 | IG-002 | Fold a sheet 20 times: 10 cm or 100 m tall? | sheet of paper | Guess the height of a 20-fold stack before the reveal | 0.1 mm × 2^20 = 104.86 m (10 folds 102.4 mm, 15 → 3.28 m); ideal model, real paper can't be folded 20× — say so (ChatGPT audit 21.12; arithmetic) | ALQ 21.12 (22.12 IG-B replacement) | TODO | 9 | 9 | 9 | 9 | 36 |
| 3 | IG-003 | Which point of a rolling bike wheel is standing still? | bicycle wheel | Top, centre or bottom dot — one is at rest for an instant | Contact point v = 0, centre v, top 2v (rolling without slipping; OpenStax UP1 §11.1) | T20 (ChatGPT 20.12 YT) | TODO | 9 | 8 | 9 | 9 | 35 |
| 4 | IG-004 | The wheel spins forwards — why does the video show it going backwards? | car / bike wheel on a phone video | Real rotation vs what the camera samples | 60 fps: 59 rev/s looks like −1, 60 frozen, 61 like +1; survives a 30 fps player (UC Davis wagon-wheel notes) | ALQ 21.12 audit (25.12 YT-B); PLANNED 28.12 YT | TODO | 9 | 9 | 8 | 9 | 35 |
| 5 | IG-005 | Leave the fridge door open — does the kitchen get colder or warmer? | refrigerator | A/B: an open fridge cools the room? | Heat out = heat removed + work: example 150 W + 50 W = 200 W to the room → kitchen warms (MP §27 DS024; DOE heat-pump basics). Keep short: HEATPUMP Reel already on IG | MP §27 DS024 (ChatGPT/DeepSeek 24.12) | TODO | 10 | 8 | 9 | 7 | 34 |
| 6 | IG-006 | Broom on your fingertip: heavy end up or down — which is easier? | broom / mop | A/B balance prediction | Heavy end UP is easier: it tips more slowly (larger moment of inertia about the hand); numbers in PLANNED 7 Jan row (Exploratorium 'Balancing stick') | ALQ 22.12 06:00 (ChatGPT); PLANNED 7.1 IG | TODO | 9 | 8 | 9 | 8 | 34 |
| 7 | IG-007 | Two mirrors, one object — how many copies do you see? | two mirrors (bathroom/changing room) | Count the copies as the hinge closes | N = 360°/θ − 1: 90° → 3, 60° → 5, 45° → 7, 30° → 11 (OpenStax UP3 §1.2); Cycles needs ≥14 bounces | ALQ 21.12 (Gemini/ChatGPT 23.12 IG-A); PLANNED 28.12 IG | TODO | 9 | 8 | 9 | 8 | 34 |
| 8 | IG-008 | Right key, wrong key — what's different inside the lock? | door key + pin-tumbler lock | One pin too high: why won't it turn? | Every key-pin/driver-pin split must sit exactly on the shear line (PLANNED 4.1 YT row; combination count needs source). Generic cutaway, no bypass info | PLANNED 4.1 YT (Claude); MP not-selected DS022 padlock (merged) | TODO | 10 | 7 | 8 | 8 | 33 |
| 9 | IG-009 | What really holds a suction cup on glass? | suction cup hook | It doesn't pull — what pushes it? | F = Δp·A: Ø60 mm → at most 286 N (≈29 kg) with perfect vacuum, 143 N at half vacuum (Purdue demo 2A-01) | MP §43 O03; ALQ 21.12 Everyday Wonder #5; PLANNED 2.1 IG | TODO | 9 | 7 | 8 | 9 | 33 |
| 10 | IG-010 | Why is there a bend under every sink? | sink U-bend / P-trap | Why doesn't sewer air come up the drain? | Water plug 5–10 cm (2–4 in, IPC) blocks gas; dries out if unused (County of Brant) | ALQ 21.12 CAE-RSV-TRAP (ChatGPT); PLANNED 3.1 YT | TODO | 9 | 7 | 8 | 9 | 33 |
| 11 | IG-011 | Will melting ice overflow a full glass? | glass of water with ice | A: level rises / B: stays the same | 100 g floating ice displaces 100 mL; melts into 100 mL → Δh = 0 (ideal fresh water; Cornell Phys101) | T26 (ChatGPT 26.12 YT); ALQ 17.12 'Which cup rises' | TODO | 9 | 7 | 9 | 8 | 33 |
| 12 | IG-012 | Can you drink through a 20-metre straw? | drinking straw | How high can you suck water? | Air pushes, not you: limit 10.33 m (101.3 kPa / ρg), ≈10.1 m at 20 °C (OpenStax UP1 ch.14; LibreTexts) | ALQ 21.12 audit (22.12 YT-B); PLANNED 28.12 YT | TODO | 9 | 8 | 8 | 8 | 33 |
| 13 | IG-013 | An EMPTY lift going down — why does the motor have to work? | elevator | Empty down = hard, full down = easy? | Counterweight = car + 40–50 % of rated load (TK Elevator): car 1000 kg, load 1000 kg, CW 1500 kg → empty −500 kg (PLANNED 30.12 YT) | PLANNED 30.12 YT (Claude) | TODO | 9 | 8 | 8 | 8 | 33 |
| 14 | IG-014 | A stopped clock or a slow clock — which is right more often? | wall clock | Stopped clock vs one losing 10 min a day | Stopped: right twice a day; −10 min/day is right again only after 720/10 = 72 days (arithmetic) | ALQ 17.12 ChatGPT YT reserve | TODO | 8 | 7 | 9 | 9 | 33 |
| 15 | IG-015 | A light ball on a heavy ball: can it bounce higher than it fell? | basketball + tennis ball | Drop together — how high does the small one go? | M/m = 9 → v′ = 2.6 v → 6.76× height; limit 9× (elastic, ideal; appstate.edu demo). Simulation, not a home stunt | ALQ 21.12 audit (24.12 YT-A); PLANNED 27.12 YT | TODO | 8 | 9 | 8 | 8 | 33 |
| 16 | IG-016 | Two equal circles — why does one look bigger? | Ebbinghaus illusion (everyday optical trick) | Which centre circle is bigger? | Identical radius; surrounding circles change perceived size (Illusions Index). Prove with an overlay | MP §19 DS016 | TODO | 7 | 8 | 9 | 9 | 33 |
| 17 | IG-017 | Wobbly shelf: why does one diagonal make it rigid? | shelf / gate / bridge truss | Square frame sways — add one bar | Triangles can't change shape (SSS); square frame has a free mechanism (Gemini 20.12) | ALQ Gemini 20.12 IG#1 (flagged dup of a 19.12 idea, never posted) | TODO | 9 | 6 | 8 | 9 | 32 |
| 18 | IG-018 | The kettle clicks off by itself — how does it know? | electric kettle (bimetal disc) | It never touches the water — what does it sense? | Steam → snap bimetal disc; brass vs steel strip 100 mm, +40 K: 76 µm vs 48 µm (OpenStax UP2 §1.3; CMU demo) | MP §10 DS023; T24 (YT R2 bimetal); T18 (YT); PLANNED 2.1 IG kettle | TODO | 9 | 7 | 8 | 8 | 32 |
| 19 | IG-019 | Why does a tape measure stand out straight in mid-air? | tape measure | Same steel: flat strip flops, curved one stands — why? | Curved cross-section raises bending stiffness (Cambridge repository); numbers in MP §41 | MP §41 O01; ALQ 21.12 Everyday Wonder #3 | TODO | 9 | 7 | 8 | 8 | 32 |
| 20 | IG-020 | Why does a seat belt slide slowly but lock on a hard pull? | car seat belt | Same belt, two behaviours | Must lock at 0.7 g before 25 mm of webbing (FMVSS 209 S4.3(j)); ball/pendulum sensor + pawl. Generic, no disassembly | ALQ 21.12 Hidden Engineering #2; PLANNED 29.12 YT | TODO | 9 | 8 | 8 | 7 | 32 |
| 21 | IG-021 | The escalator climbs — why don't the steps tilt? | escalator | Steps go up a slope but stay level | Two wheel pairs on two separate tracks; tracks part at the landings (Transport NSW; patent 5219060) | MP §13 DS003; ALQ 21.12 CAE-RSV-ESCALATOR; PLANNED 2.1 YT | TODO | 9 | 8 | 8 | 7 | 32 |
| 22 | IG-022 | 23 people: is a shared birthday more likely than not? | birthdays / party | Guess the odds for 23 people | 50.7 % (253 pairs); 30 → 70.6 %, 50 → 97.0 % (365 equal days; OpenStax) | T20 (YT); ALQ 21.12 audit 26.12 IG-B | TODO | 8 | 8 | 8 | 8 | 32 |
| 23 | IG-023 | Why don't train wheels need a differential? | train wheelset | One rigid axle, two rail lengths in a curve | Coned wheels 1:20 shift 6.9 mm on R 1000 m → radii 460.345 / 459.655 mm (PLANNED RAILWHEEL; LTU / the-contact-patch) | MP §46 O06; PLANNED 5.1 LONG → 40 s Reel | TODO | 7 | 9 | 9 | 7 | 32 |
| 24 | IG-024 | How does a tiny ball control the ink in a ballpoint pen? | ballpoint pen | Why doesn't it leak — or dry out? | Ball in socket meters ink film (needs source: manufacturer/patent) | ALQ 21.12 Everyday Wonder #6; PLANNED 21.12 notes | TODO | 10 | 7 | 7 | 7 | 31 |
| 25 | IG-025 | How does your phone feel your finger through glass? | smartphone touchscreen | No pressure, no hole — what does it detect? | Finger adds capacitance to an electrode grid (Microchip capacitive touch design guide) | MP §9 DS028 | TODO | 10 | 8 | 7 | 6 | 31 |
| 26 | IG-026 | €5 off or 20 % off — which coupon wins? | shop coupon | The bigger-looking number isn't always better | 20 % of €20 = €4 → €5 wins; tie at €25; above €25 the % wins (arithmetic) | T20 (IG R1) | TODO | 9 | 5 | 8 | 9 | 31 |
| 27 | IG-027 | The lighter weight wins the see-saw — why? | see-saw / balance | 200 g vs 100 g: which side goes down? | Torque = F·d: 0.2·9.81·0.10 = 0.196 N·m < 0.1·9.81·0.30 = 0.294 N·m (OpenStax) | T21 (IG trap) | TODO | 9 | 5 | 8 | 9 | 31 |
| 28 | IG-028 | How does a click pen remember: out, then in? | click ballpoint pen | Same push, opposite result | Rotating cam steps one notch per click: high stop / low stop (patent US3288115A) | MP §42 O02; PLANNED 4.1 IG | TODO | 9 | 7 | 8 | 7 | 31 |
| 29 | IG-029 | One handle: how does a single-lever tap mix hot and cold? | single-lever faucet cartridge | One lever controls flow AND temperature | Two ceramic discs: lift = overlap area (flow), turn = hot/cold port mix (needs source: cartridge design) | ALQ 21.12 Hidden Engineering #5 | TODO | 9 | 7 | 8 | 7 | 31 |
| 30 | IG-030 | The pool looks shallow — how deep is it really? / Why does a straw look broken? | swimming pool / straw in a glass | Real vs apparent depth | Apparent ≈ real / 1.33; n air 1 → water 1.333: 30° → 22.0°, 45° → 32.0° (OpenStax UP3 §1.3) | PLANNED 25.12 IG; ALQ 21.12 audit 22.12 IG-A (Snell straw); MP not-selected DS041 lens | TODO | 9 | 7 | 8 | 7 | 31 |
| 31 | IG-031 | Why does a quartz watch tick exactly once a second? | quartz wristwatch | How does a crystal count seconds? | Tuning fork crystal at 32 768 Hz = 2^15 → 15 halvings → 1 Hz (NIST time FAQ) | MP §22 DS013 | TODO | 9 | 8 | 7 | 7 | 31 |
| 32 | IG-032 | Why can a hot road look wet? | asphalt road in summer | Water on the road that isn't there | Light bends toward denser cool air above hot layer = inferior mirage (UBC/LibreTexts Stull 22.6) | MP §20 DS015 | TODO | 9 | 8 | 8 | 6 | 31 |
| 33 | IG-033 | Does bath water really swirl the other way in Australia? | sink / bath drain | Coriolis myth vs real cause | Drain swirl set by leftover motion, not Earth's spin (Coriolis ~10⁻⁵ s⁻¹ too weak); v grows near drain (Georgia Tech; Harvard demos) | MP §30 DS011 + G22 #13 (Coriolis, merged) | TODO | 9 | 8 | 8 | 6 | 31 |
| 34 | IG-034 | Twice as long — how much more does a shelf sag? | bookshelf / diving board | 2× length → 2×, 4× or 8× bend? | δ = FL³/3EI → 2L = 8×, 3L = 27× (MIT OCW beam bending) | ALQ 21.12 audit 26.12 YT-A (cantilever) | TODO | 8 | 6 | 8 | 9 | 31 |
| 35 | IG-035 | Can ANY straight cut halve this cake? | cake / rectangular tray | Where must the knife pass? | Any line through the centre splits a rectangle 50:50 (180° symmetry): 6×4 cm → 12 + 12 cm² (geometry) | ALQ 21.12 audit 27.12 IG-B | TODO | 8 | 6 | 8 | 9 | 31 |
| 36 | IG-036 | Five heads in a row — is tails now due? | coin flip | Gambler's fallacy | Five heads 1/32, next flip still 1/2 (independence) | ALQ Gemini 20.12 YT#2 | TODO | 8 | 6 | 8 | 9 | 31 |
| 37 | IG-037 | Why don't your two front wheels point the same way? | car steering | Parallel wheels would scrub — what's the fix? | cot δo − cot δi = track/wheelbase; wheelbase 2.7 m, track 1.5 m (PLANNED 6.1 IG) | PLANNED 6.1 IG (Claude) | TODO | 8 | 7 | 8 | 8 | 31 |
| 38 | IG-038 | Why do bridges have metal teeth in the road? | bridge expansion joint (also rail buckling) | Summer vs winter gap | ΔL = αLΔT: 1 km steel, 40 K → 0.48 m free; fully held → 100.8 MPa (OpenStax UP2 §1.3; Gemini 21.12); Golden Gate ≈0.84 m | PLANNED 7.1 YT; ALQ Gemini 21.12 rail buckling (merged) | TODO | 8 | 7 | 8 | 8 | 31 |
| 39 | IG-039 | Why does this toy always stand back up? | roly-poly / weeble toy | Same curved base, which one comes back? | COM 20 mm below centre, 100 g, tilt 60° → Δh 10 mm, ΔU 0.0098 J, τ ≈ −0.017 N·m (OpenStax College Physics 9.3) | T25 (YT R2 'snowman refuses to fall') | TODO | 8 | 7 | 8 | 8 | 31 |
| 40 | IG-040 | Steel sinks — why does a paper clip float? | paper clip + water | Denser than water, yet on top | Wire 1×100 mm: weight 6.05 mN; surface tension up to 2γL = 14.4 mN; buoyancy only 0.77 mN (PLANNED 31.12 IG) | ALQ 21.12 Everyday Wonder #2; PLANNED 31.12 IG | TODO | 8 | 8 | 8 | 7 | 31 |
| 41 | IG-041 | Why do polarised sunglasses make a phone screen go black? | sunglasses + LCD screen | Turn the glasses 90° — screen vanishes | Malus' law I = I0 cos²θ: 90° → 0 (ideal) (OpenStax UP3) | MP §8 DS043 | TODO | 8 | 8 | 8 | 7 | 31 |
| 42 | IG-042 | Why does a spinning coin speed up its sound before it stops? | coin spun on a table | Losing energy but whirring faster | Euler's disk: precession rate rises as tilt angle → 0 (needs source; G22 #6) | G22 #6 (Gemini 23.12) | TODO | 8 | 8 | 8 | 7 | 31 |
| 43 | IG-043 | Why are honeycomb cells hexagons — and why won't pentagons tile a floor? | floor tiles / honeycomb | Which regular shapes close a full 360°? | Pentagon 108°: 3 → 324° gap, 4 → 432° overlap; triangle 6×60, square 4×90, hexagon 3×120 (geometry) | ALQ 21.12 audit 24.12 IG-B | TODO | 7 | 7 | 8 | 9 | 31 |
| 44 | IG-044 | How does a microwave heat food with no flame? | microwave oven | Why is the plate cool but the soup hot? | 2.45 GHz, λ ≈ 12.2 cm; turntable evens hot spots (FDA). No 'resonance with water' myth | MP §14 DS008 | TODO | 10 | 7 | 7 | 6 | 30 |
| 45 | IG-045 | How does a thermos keep tea hot AND ice cold? | vacuum flask | What's between the two walls? | Vacuum stops conduction + convection; silvering cuts radiation (U Sydney thermos tutorial) | MP §45 O05; PLANNED 6.1 YT | TODO | 9 | 6 | 7 | 8 | 30 |
| 46 | IG-046 | No battery, no gas — how does one squeeze make a spray? | trigger spray bottle | Squeeze = mist, release = refill: where do the valves sit? | Inlet ball valve + piston + spring + outlet valve; no invented pressures or droplet sizes (ChatGPT 21.12: aman-pack / t-lordbeauty guides) | ALQ 21.12 CAE-RSV-SPRAYER (ChatGPT); PLANNED 3.1 IG; ALQ 21.12 DeepSeek module request | TODO | 9 | 7 | 7 | 7 | 30 |
| 47 | IG-047 | Double the speed in a turn — how much more grip is needed? | car on a curve | 2× speed → 2× or 4× force? | Fc = mv²/r: 1000 kg, r 50 m, 10/20/30 m/s → 2/8/18 kN (OpenStax). No driving advice | ALQ 21.12 audit 28.12 YT-B | TODO | 8 | 6 | 8 | 8 | 30 |
| 48 | IG-048 | Move the lamp twice as far — half as bright? | desk lamp | 2× distance → ½ or ¼ light? | Inverse square: 100 W at 1/2/3/4 m → 7.96/1.99/0.884/0.497 W/m² (OpenStax) | ALQ 21.12 audit 28.12 IG-B | TODO | 8 | 6 | 8 | 8 | 30 |
| 49 | IG-049 | Why does a guitar string have points that never move? | guitar string | Vibrating string with still points | Standing wave nodes; harmonics f, 2f, 3f (needs source) | ALQ 21.12 audit 29.12–4.1 reserve list | TODO | 8 | 8 | 7 | 7 | 30 |
| 50 | IG-050 | Why does a spinning football curve? | football free kick | Same kick, spin vs no spin | Magnus side force from spin; direction from ω × v (NASA Glenn); no invented force numbers | G22 #2; ALQ Gemini 21.12; PLANNED 23.12 IG | TODO | 8 | 8 | 8 | 6 | 30 |
| 51 | IG-051 | Oranges or coins: which packing wastes less space? | coins on a table / fruit stall | Square grid or hexagonal? | Square π/4 = 78.5 %, hexagonal π/(2√3) = 90.7 % (MathWorld) | ALQ 21.12 audit 24.12 IG-A | TODO | 7 | 6 | 8 | 9 | 30 |
| 52 | IG-052 | Which cube is heavier: 2 cm or 4 cm — 2×, 4× or 8×? | sugar cube / dice | Double the edge — how much more mass? | Volume ×8 (same density) (ChatGPT 17.12) | ALQ 17.12 ChatGPT YT reserve | TODO | 7 | 6 | 8 | 9 | 30 |
| 53 | IG-053 | Why is a roller-coaster loop never a circle? | roller coaster | Circle vs teardrop — same drop | Circle: 6 g at the bottom (5g + 1g); teardrop much less (PLANNED 3.1 YT) | PLANNED 3.1 YT (Claude) | TODO | 7 | 7 | 8 | 8 | 30 |
| 54 | IG-054 | Why do jets from three holes land at different distances — which wins? | bottle with three holes | Top, middle or bottom: which jet goes farthest? | H = 1 m: h 0.25/0.50/0.75 → 0.866/1.000/0.866 m — middle wins (Torricelli, OpenStax UP1 §14.6) | ALQ 21.12 audit 25.12 YT-A; PLANNED 26.12 IG | TODO | 7 | 7 | 9 | 7 | 30 |
| 55 | IG-055 | Why does a sewing machine's top thread get around the bottom one? | sewing machine | The bobbin is closed — how does the loop pass? | Rotary hook carries the needle loop round the bobbin case (PLANNED 5.1 YT; needs source) | PLANNED 5.1 YT (Claude) | TODO | 7 | 9 | 8 | 6 | 30 |
| 56 | IG-056 | Can 31 dominoes cover a chessboard with two corners cut? | chessboard + dominoes | Try to tile 62 squares with 31 dominoes | Opposite corners removed → 32 vs 30 colours; each domino covers one of each → impossible (Gemini 20.12) | ALQ Gemini 20.12 YT#1 | TODO | 5 | 7 | 9 | 9 | 30 |
| 57 | IG-057 | Fairy lights: one bulb dies — why does the whole string go dark? | Christmas / fairy lights | Series vs parallel string | Open series loop I = 0; parallel branches keep voltage (OpenStax College Physics 21.1) | T21 (YT seasonal) | TODO | 9 | 5 | 7 | 8 | 29 |
| 58 | IG-058 | A heavy door closes gently by itself — how? | door closer / hinge | Spring pushes, so why no slam? | Spring stores energy; oil squeezes through adjustable valves: sweep + latch speed (no invented pressures; Bosch hinges / PLANNED) | MP §40 DS017; ALQ Hidden Engineering #3; PLANNED 31.12 IG | TODO | 9 | 6 | 7 | 7 | 29 |
| 59 | IG-059 | How does a toilet tank know when to stop filling? | toilet cistern | Who turns the water off? | Float rises → valve closes (Fluidmaster); buoyancy example 0.49 N (MP §5 arithmetic) | MP §44 O04; ALQ Hidden Engineering #7 | TODO | 9 | 6 | 7 | 7 | 29 |
| 60 | IG-060 | Same siren — why does the pitch drop as it passes? | ambulance siren | Is the driver changing the note? | 440 Hz at 34.3 m/s: 488.9 Hz coming, 400.0 Hz going (OpenStax UP1 §17.7) | G22 #10; ALQ 21.12 audit 24.12 YT-B; PLANNED 5.1 YT | TODO | 9 | 6 | 7 | 7 | 29 |
| 61 | IG-061 | Why are bubbles always round? | soap bubble | Blow through a square frame — still a sphere? | Surface tension minimises area for a given volume (needs source) | ALQ 21.12 Everyday Wonder #7 | TODO | 9 | 6 | 7 | 7 | 29 |
| 62 | IG-062 | Move the lamp, double the shadow? | lamp + object + wall | Which position throws the bigger shadow? | Point lamp 80 cm from wall: object at 40/20 cm from lamp → 2×/4× (similar triangles) | T20 (IG) | TODO | 8 | 5 | 7 | 9 | 29 |
| 63 | IG-063 | Why does a bicycle pump get hot? | bicycle pump | Only air inside — where does the heat come from? | Fast halving of volume: 293 K → 386.6 K (ideal adiabatic, γ 1.4), p × 2.64 (OpenStax UP2 §3.6) | ALQ 21.12 audit 27.12 YT-B; PLANNED 5.1 IG | TODO | 8 | 6 | 7 | 8 | 29 |
| 64 | IG-064 | Why is a car tyre balanced with tiny weights? | car wheel + balancing weights | A few grams shake the whole car? | Off-centre mass force grows with ω² (needs numbers & source) | ALQ 21.12 audit reserve (wheel balancing) | TODO | 8 | 6 | 7 | 8 | 29 |
| 65 | IG-065 | How does a lighter make a spark with no battery? | piezo gas lighter / BBQ igniter | Click = spark — where is the power? | Squeezed crystal makes voltage (direct piezo effect; Oberlin). No voltage values | MP §24 DS006 | TODO | 8 | 7 | 7 | 7 | 29 |
| 66 | IG-066 | What keeps an elevator from falling if the cable breaks? | elevator | No power, still stops — how? | Overspeed governor trips safety gear wedges on the guide rail (KONE manual, generic) | MP §28 DS030 | TODO | 8 | 7 | 7 | 7 | 29 |
| 67 | IG-067 | Why does a clock tick? | pendulum clock | What stops the gear from spinning freely? | Anchor escapement: 30-tooth wheel, 60 ticks = 1 turn; 1 s swing → L = 0.994 m (PLANNED 1.1 YT) | PLANNED 1.1 YT (Claude) | TODO | 8 | 7 | 7 | 7 | 29 |
| 68 | IG-068 | Why does tempered glass shatter into cubes but resist scratches? | car side window / shower glass | Same glass, different strength | Surface compression balances core tension (Southampton; DTU). Prince Rupert's drop is the extreme case | MP §47 O07 | TODO | 8 | 8 | 7 | 6 | 29 |
| 69 | IG-069 | Move the weight to the edge — why doesn't the kitchen scale tip? | kitchen scale (Roberval balance) | Same weight, different spot, same reading | Parallelogram keeps pans upright → equal work mgh anywhere (PLANNED 4.1 YT) | PLANNED 4.1 YT (Claude) | TODO | 7 | 6 | 8 | 8 | 29 |
| 70 | IG-070 | Why does a helicopter need a small tail rotor? | helicopter | Remove it — what happens? | 100 kW at 400 rpm → 2387 N·m; tail arm 5 m → 477 N (PLANNED 30.12 YT) | PLANNED 30.12 YT; ALQ owner refs 21.12 | TODO | 7 | 7 | 8 | 7 | 29 |
| 71 | IG-071 | Hit it and it's solid, touch it and it's liquid — why? (oobleck) | cornstarch + water | Liquid or solid? | Impact-activated jamming front (Jaeger group, Nature 2012); no stunt | MP §12 DS009 | TODO | 7 | 9 | 8 | 5 | 29 |
| 72 | IG-072 | Only three weights — can you weigh every kilo from 1 to 13? | kitchen balance scale | Which three weights? | 1, 3, 9 kg on either pan → all −13…+13 (MathWorld Bachet) | ALQ 21.12 audit 26.12 IG-A; PLANNED 27.12 IG | TODO | 6 | 6 | 8 | 9 | 29 |
| 73 | IG-073 | Same fence: long thin garden or square — which holds more? | garden fence | Perimeter 24 both — area? | 1×11 = 11 vs 6×6 = 36 (×3.27) (OpenStax Calculus 4.7) | T18 (IG trap) | TODO | 6 | 6 | 8 | 9 | 29 |
| 74 | IG-074 | Who wins the tug: 1 finger vs 1 tonne with three turns of rope? | rope round a post / bollard | How can a finger hold a tonne? | Capstan T1/T2 = e^(μφ): μ 0.3, 3 turns → 286× → 1000 kg held by ≈3.5 kg (PLANNED 29.12 IG) | PLANNED 29.12 IG (Claude) | TODO | 6 | 8 | 8 | 7 | 29 |
| 75 | IG-075 | Aim anywhere from this dot — where does the ball go? | elliptical pool table | Every shot from one focus hits the other | a 0.5, b 0.4, c 0.3 m; path F1→wall→F2 always 2a = 1.000 m (MathWorld) | ALQ 21.12 audit 27.12 IG-A; PLANNED 27.12 IG | TODO | 4 | 8 | 8 | 9 | 29 |
| 76 | IG-076 | Spin a T-handle in space — why does it flip? | T-handle / phone / tennis racket | Nobody touches it, it flips | Middle axis unstable: I 1:2:2.6, 1 turn/s → first flip ≈3.2 s then every ≈5.6 s (PLANNED 28.12 IG; G22 DS-052) | G22 DS-052 (Gemini); PLANNED 28.12 IG | TODO | 4 | 9 | 8 | 8 | 29 |
| 77 | IG-077 | Why does a stapler spring back every time? | stapler | Who resets it? | Return spring + anvil folds the legs (patent US2706292) | MP §21 DS021 | TODO | 9 | 5 | 6 | 8 | 28 |
| 78 | IG-078 | How does one sliding ring open a whole umbrella? | umbrella | 8 ribs, one push | Linkage: runner + stretchers, 8 ribs at 45° (EPO EP1243197) | MP §50 O10 | TODO | 9 | 6 | 6 | 7 | 28 |
| 79 | IG-079 | Why does a speaker cone move with electricity? | phone / home speaker | Electric signal → air pressure | Coil in a magnet gap: F = BIL (UNSW animations) | MP §16 DS026 | TODO | 9 | 6 | 6 | 7 | 28 |
| 80 | IG-080 | Why do LEDs come in different colours? | LED lamp / indicator | Same electricity, different colour | Colour from band-gap energy: blue ≈450 nm ≈2.75 eV (Strathclyde thesis) | MP §31 DS020 | TODO | 9 | 6 | 6 | 7 | 28 |
| 81 | IG-081 | Why does an upside-down bottle glug? | water bottle | Why not a smooth stream? | Air must enter as water leaves → periodic bubbles (HK Observatory; MDPI Fluids) | MP §49 O09; ALQ Everyday Wonder #4 | TODO | 9 | 6 | 7 | 6 | 28 |
| 82 | IG-082 | Why does a shock absorber stop the bouncing? | car shock absorber | Spring carries the car — what stops the bounce? | Damper turns motion into heat through oil orifices (needs source) | ALQ owner refs 21.12 | TODO | 8 | 6 | 7 | 7 | 28 |
| 83 | IG-083 | How do three jaws always meet in the centre? | drill chuck | Nobody aligns them | Jaws in guides 120° apart share one threaded ring: 15° slope, 10 mm → 2.68 mm each (MP O08: Δr 1.71 mm) | MP §48 O08; ALQ Hidden Engineering #6; PLANNED 30.12 IG | TODO | 7 | 6 | 7 | 8 | 28 |
| 84 | IG-084 | Why does a guitar's tuning peg hold the string? | guitar tuning peg (worm gear) | The worm turns the wheel — can the wheel turn the worm? | Self-locking if μ > tan(lead): lead 5° locks at μ 0.13 (7.4°), may creep at μ 0.08 (PLANNED 29.12 YT) | PLANNED 29.12 YT (Claude) — everyday angle added | TODO | 7 | 6 | 7 | 8 | 28 |
| 85 | IG-085 | Four ropes: can you lift 100 kg with the force of 25 kg? | pulley / block and tackle | 4 ropes: lift 100 kg with 25? | F = W/4 ideal; rope pulled 4× farther (OpenStax) | PLANNED 25.12 YT | TODO | 7 | 6 | 7 | 8 | 28 |
| 86 | IG-086 | Why does a hot-air balloon rise without wings? | hot-air balloon | What lifts it? | Outside 293 K ρ 1.2, inside 373 K ρ 0.943 → 1000 m³ ≈ 257 kg gross lift (howthingsfly.si.edu) | ALQ 21.12 audit 28.12 YT-A | TODO | 7 | 6 | 7 | 8 | 28 |
| 87 | IG-087 | Why does a hanging chain make the strongest arch when flipped? | hanging chain / arch | Freeze it, flip it — will it stand? | y = a·cosh(x/a): span 2 m, rise 1.5 m → a 0.4757 m (G22 #17; PLANNED 6.1 IG) | G22 #17; PLANNED 6.1 IG | TODO | 6 | 7 | 7 | 8 | 28 |
| 88 | IG-088 | Why does a ball curve on a spinning roundabout? | playground roundabout | Straight throw, curved path | Same path, two frames (Harvard Coriolis demo) | MP §34 DS040 | TODO | 6 | 7 | 7 | 8 | 28 |
| 89 | IG-089 | Two-step or seven-step staircase path — which is longer? | staircase | Same length? | Both 12 + 5 = 17; diagonal 13 (geometry) | T20 (IG) | TODO | 5 | 6 | 8 | 9 | 28 |
| 90 | IG-090 | Can anything fall faster than gravity? | falling stick / chimney | Hinged stick tip vs free ball | Tip acceleration 1.5 g cos θ; vertical part > g below 35.26° (PLANNED 2.1 YT) | PLANNED 2.1 YT (Claude) | TODO | 4 | 8 | 8 | 8 | 28 |
| 91 | IG-091 | Why does a magnet fall in slow motion through a copper pipe? | copper pipe + magnet | Copper isn't magnetic — so why? | Eddy currents oppose motion (Lenz); measured terminal speed in PLANNED 27.12 YT row (OpenStax UP2 §13) | G22 #12; ALQ audit 26.12 YT-B; PLANNED 27.12 YT | TODO | 4 | 9 | 8 | 7 | 28 |
| 92 | IG-092 | Two sliding blocks collide exactly 314 times — why π? | sliding blocks (π collisions) | Count the collisions | 1 kg vs 10 000 kg → 314 collisions (ideal elastic; 3Blue1Brown-type classic) | ALQ 18.12 ChatGPT idea (a) | TODO | 2 | 10 | 8 | 8 | 28 |
| 93 | IG-093 | Why does a pressure cooker have a steam valve? | pressure cooker | Why cook faster under pressure? | Water boils ≈120 °C at ~2 bar abs (UF extension); no operating/safety-device instructions | MP §18 DS019 | TODO | 8 | 6 | 6 | 7 | 27 |
| 94 | IG-094 | Why does a prism split white light? | prism / rainbow / CD | One beam in, seven colours out | Red 38.40° vs blue 39.10° (MP §5 arithmetic; OpenStax UP3) | MP §35 DS042 | TODO | 8 | 7 | 6 | 6 | 27 |
| 95 | IG-095 | Why does a metal window frame need a plastic strip? | window frame thermal break | Same frame — one leaks far less heat | Equal coupons: Al 160 vs PA66 GF25 0.30 W/m·K → 16 W vs 0.03 W (533×) (Gemini 23.12; LBL; ISO 10077-2 table) | ALQ 23.12 09:00 (Gemini thermal break) | TODO | 7 | 6 | 6 | 8 | 27 |
| 96 | IG-096 | Why does wet glass stick together? | two wet glass plates | Slide easy, pull apart hard | Thin water film / capillary pressure; no absolute adhesion claim (needs source) | ALQ 21.12 Everyday Wonder #8 | TODO | 7 | 7 | 6 | 7 | 27 |
| 97 | IG-097 | How does ABS stop a car from skidding? | car brakes | Releasing the brake stops you sooner? | Pulsing keeps wheel slip near the grip peak (Clemson; CVSA); no stopping-distance promise | MP §23 DS005 | TODO | 7 | 7 | 7 | 6 | 27 |
| 98 | IG-098 | Squeeze the bottle — why does the diver sink? | plastic bottle + sauce sachet (Cartesian diver) | Squeeze → sink, release → rise | Boyle p·V const: air pocket shrinks → buoyancy < weight (Exploratorium condiment diver) | ALQ 22.12 04:00 (ChatGPT YT); PLANNED 7.1 YT | TODO | 6 | 7 | 7 | 7 | 27 |
| 99 | IG-099 | How does a car change speed with no gears? (CVT) | scooter / car CVT | No gear change, still a new ratio | Cone pulleys: radii 30/70 → 70/30 mm, 2000 rpm in → 857 … 4667 out (PLANNED 31.12 YT) | PLANNED 31.12 YT; ALQ owner refs 21.12 | TODO | 6 | 7 | 7 | 7 | 27 |
| 100 | IG-100 | Why do two hanging cans move TOWARD the air you blow between them? | two cans / sheets of paper | Blow between — apart or together? | Lower pressure in the faster jet region (Exploratorium 'Uncanny motion'); qualitative only | ALQ 22.12 06:00 ChatGPT reserve #2 | TODO | 6 | 7 | 8 | 6 | 27 |
| 101 | IG-101 | Why does a hard drive head never touch the disk? | hard drive | A head flying nanometres above a spinning disk | Air bearing — gap shown exaggerated (CHM; UC Berkeley) | MP §26 DS027 | TODO | 6 | 9 | 6 | 6 | 27 |
| 102 | IG-102 | Same triangle kit: 3-4-8 or 3-4-6 — which closes? | sticks / straws | Triangle inequality | 3 + 4 = 7 < 8 fails; 3-4-6 works (MathWorld) | T25 (IG R1, seasonal tree version → make year-round) | TODO | 5 | 5 | 8 | 9 | 27 |
| 103 | IG-103 | Do the tips of a five-pointed star add to 180°? | star decoration | Two different stars, same angle sum? | 2×540 − 5×180 = 180° (OIMT 2015) | T24 (IG R1) | TODO | 5 | 6 | 7 | 9 | 27 |
| 104 | IG-104 | How many rectangles hide in a 4×4 grid — 16 or 100? | chocolate bar / grid | Count all rectangles | C(5,2)² = 100 (combinatorics) | ALQ 22.12 04:00 (ChatGPT IG) | TODO | 5 | 6 | 8 | 8 | 27 |
| 105 | IG-105 | Fill to the line: fine. One drop more: the cup empties itself | Pythagorean (greedy) cup | Why does one drop drain everything? | Hidden siphon starts above the bend top (PLANNED 1.1 IG) | PLANNED 1.1 IG (Claude) | TODO | 5 | 8 | 8 | 6 | 27 |
| 106 | IG-106 | Glass drop: hammer can't break it — a snip of the tail explodes it | Prince Rupert's drop | Strong head, fragile tail | Surface compression 400–700 MPa; cracks ≈1.8 km/s (Aben 2016; Purdue) | G22 DS-051; PLANNED 24.12 YT | TODO | 3 | 10 | 8 | 6 | 27 |
| 107 | IG-107 | How does a phone charger lower the voltage with no wires touching? | phone charger / transformer | Two coils, no contact | Vs/Vp = Ns/Np (OpenStax College Physics 23.7); low-energy schematic only | MP §33 DS036 | TODO | 8 | 6 | 6 | 6 | 26 |
| 108 | IG-108 | Why are bridges built as arches, trusses or cables? | bridges | Which shape carries the load in compression vs tension? | Needs numbers (G22 #20 long brief only) | G22 #20 (Gemini) | TODO | 7 | 6 | 6 | 7 | 26 |
| 109 | IG-109 | Why does an engine keep running while the car stands still? | car clutch / torque converter | Wheels stopped, engine turning | Clutch / fluid coupling slips (needs source) | ALQ owner refs 21.12 | TODO | 7 | 6 | 7 | 6 | 26 |
| 110 | IG-110 | Is this pencil 12 cm on a broken ruler? | broken ruler | Starts at 3 | 12 − 3 = 9 cm (arithmetic) | ALQ 17.12 ChatGPT YT reserve | TODO | 6 | 4 | 7 | 9 | 26 |
| 111 | IG-111 | Why does air blowing down hold a disc up? | Bernoulli levitator (spool + card) | Blow harder — it sticks | Δp·A > mg: 5 g, A 0.002 m² → 24.5 Pa (Exploratorium) | ALQ 22.12 06:00 ChatGPT reserve #1 | TODO | 5 | 7 | 8 | 6 | 26 |
| 112 | IG-112 | Endless edge on a tiny snowflake (Koch) | snowflake drawing | Perimeter forever, area finite | P_n = 3(4/3)^n; area → 8A0/5 (HMC Fun Facts) | T23 (IG) | TODO | 4 | 7 | 6 | 9 | 26 |
| 113 | IG-113 | How does a wind turbine keep a steady speed? | wind turbine | Blades twist while the rotor spins | Pitch control; 8 vs 12 m/s → 0.89 vs 2.99 MW wind power example (MP §5; DOE) | MP §29 DS031 | TODO | 7 | 6 | 6 | 6 | 25 |
| 114 | IG-114 | How does an induction motor turn without touching? | fan / washing-machine motor | Magnets never touch the rotor | Sync 1500 rpm at 50 Hz 4-pole; rotor 1440 → 4 % slip (PLANNED 4.1 IG) | PLANNED 4.1 IG (Claude) | TODO | 6 | 6 | 6 | 7 | 25 |
| 115 | IG-115 | How does a laptop move heat with no pump? | laptop heat pipe | Liquid and vapour loop with no moving parts | Evaporate at hot end, condense at cold, wick returns (NASA thermal control) | MP §17 DS037 | TODO | 6 | 7 | 6 | 6 | 25 |
| 116 | IG-116 | How does a turbo push more air into an engine? | car turbocharger | Exhaust powers the intake | Exhaust turbine drives compressor (needs source; no tuning info) | ALQ owner refs 21.12 | TODO | 6 | 7 | 6 | 6 | 25 |
| 117 | IG-117 | What does a snow blower actually do with the snow? | snow blower | Auger and impeller in two stages | Needs source; competitor signal 1.58 M views in 16 h (ChatGPT 21.12) | ALQ 21.12 competitor list; PLANNED notes | TODO | 6 | 7 | 6 | 6 | 25 |
| 118 | IG-118 | How does a planetary gearbox give three speeds? | bike hub gear / automatic gearbox | Hold a different part, get a different speed | S 30, R 90: 4:1, −3:1, 1.333:1 (Willis; PLANNED 29.12 IG) | PLANNED 29.12 IG (Claude) | TODO | 5 | 6 | 6 | 8 | 25 |
| 119 | IG-119 | Can 5 bracelets fit 4 boxes with no shared box? | bracelets / boxes | Pigeonhole | 5 > 4 → at least one shared (logic) | ALQ 17.12 ChatGPT YT | TODO | 4 | 5 | 7 | 9 | 25 |
| 120 | IG-120 | How many cubes hide in this staircase pyramid? | stacked boxes | Count hidden cubes | 16 + 9 + 4 + 1 = 30 (arithmetic) | ALQ 21.12 audit 25.12 IG-B | TODO | 4 | 5 | 7 | 9 | 25 |
| 121 | IG-121 | How can a giant hanging ball calm a swaying skyscraper? | tuned mass damper | A 660 t ball in a tower | 660 t pendulum, max swing 1 m (Guinness, Typhoon Soudelor 2015); no % claim | PLANNED 25.12 YT | TODO | 4 | 8 | 6 | 7 | 25 |
| 122 | IG-122 | A metal that remembers its shape | nitinol glasses frame / wire | Bend it, warm it — it straightens | One-way shape memory (NASA) | MP §15 DS012 | TODO | 4 | 8 | 7 | 6 | 25 |
| 123 | IG-123 | How does a tiny coil move a steel pin? | door lock / washing-machine valve solenoid | Switch on → pin jumps | B = μ0 n I air-core (OpenStax UP2 §12.6) | MP §11 DS032 | TODO | 6 | 5 | 5 | 8 | 24 |
| 124 | IG-124 | Why does a smart ring see your pulse with light? | smart ring / watch sensor | Green light through skin | PPG: blood volume changes reflected light (IEEE); no diagnosis claim | MP §25 DS010 | TODO | 6 | 6 | 5 | 7 | 24 |
| 125 | IG-125 | Why is a carbon-fibre frame strong in one direction only? | carbon fibre | Strong along, weak across | Fibre-direction stiffness (NASA NTRS) | MP §39 DS048 | TODO | 5 | 6 | 6 | 7 | 24 |
| 126 | IG-126 | Same four pieces — taller decoration, more paper? | paper decoration | Same area, different outline | 4 × 6 cm² = 24 cm² both (dissection) | T21 (IG) | TODO | 4 | 5 | 6 | 9 | 24 |
| 127 | IG-127 | How does a butter bell keep butter fresh without a fridge? | butter bell | Water seal, no fridge | Needs source (format signal only, ChatGPT 22.12) | ALQ 22.12 03:00 (competitor signal) | TODO | 4 | 6 | 6 | 8 | 24 |
| 128 | IG-128 | Why is aerogel almost air yet such a good insulator? | aerogel | 99 % air, blocks heat | Nano-pores stop gas conduction (NASA) | MP §38 DS047 | TODO | 3 | 8 | 6 | 6 | 23 |
| 129 | IG-129 | Why is an oloid's whole surface the floor? | oloid toy | A shape that rolls touching every point | Two perpendicular circles, centres one radius apart (PLANNED 25.12 IG) | PLANNED 25.12 IG | TODO | 2 | 7 | 6 | 8 | 23 |
| 130 | IG-130 | Why does a universal joint wobble the output speed? | car drive shaft U-joint | Steady in, uneven out | ω2/ω1 = cos β / (1 − sin²β cos²θ) (PLANNED 26.12 YT) | PLANNED 26.12 YT | TODO | 4 | 5 | 5 | 8 | 22 |
| 131 | IG-131 | How does a capacitor store energy? | camera flash capacitor | Two plates, no contact | 100 µF at 5 V → 1.25 mJ (MP §5) | MP §32 DS035 | TODO | 4 | 5 | 5 | 7 | 21 |
| 132 | IG-132 | Two different metals that measure temperature | oven thermocouple | Two wires, one voltage | Seebeck effect (NIST, BIPM) | MP §36 DS044 | TODO | 4 | 4 | 5 | 7 | 20 |
| 133 | IG-133 | A crystal that moves when voltage is applied | piezo buzzer / actuator | Voltage → nanometre motion | Inverse piezo effect (PI catalog) | MP §37 DS045 | TODO | 3 | 5 | 4 | 7 | 19 |

## 2. Already on Instagram — POSTED_IG (27)

Do not remake. Queued = scheduled in Metricool on Instagram (26.12 23:49 and 26.12 20:06), counted as posted.

| # | IG-ID | Title / hook question | Everyday object | Puzzle angle | Wow fact / key number | Origin | Status |
|---|---|---|---|---|---|---|---|
| 1 | IG-P01 | Why a falling chain rises above its cup (chain fountain) | bead chain | Why does it leap up? | v = 3.57 m/s, h₂ = 0.141 m (Biggins & Warner) | MP §7 DS001 | POSTED_IG (queued 27.12 09:00, Metricool 487368803) |
| 2 | IG-P02 | Two books that refuse to separate | interleaved books | Paper friction beats your pull? | 60 sheets ×27 vs 30 (Physics Today 2016) | MP §3 DS007 | POSTED_IG (queued 27.12 13:00, 487368888) |
| 3 | IG-P03 | How can 1 kWh give 4 kWh of heat? (heat pump) | heat pump | More heat out than power in | COP ≈ 4.05 (CoolProp R290) | ALQ owner refs 21.12; long HEATPUMP | POSTED_IG (queued 27.12 17:00, 487094246) |
| 4 | IG-P04 | Zipper: why don't the teeth fall apart? / one slider closes 200 teeth | zipper | How does the slider lock them? | Y channel, 5 mm pitch (YKK) | MP §1 DS002; ALQ Everyday Wonder #1; PLANNED 7.1 IG | POSTED_IG (queued 28.12 09:00, 487368930) |
| 5 | IG-P05 | How noise-cancelling headphones make sound disappear | ANC headphones | Add sound to remove sound? | 200 Hz −24 dB at 50 µs delay (model) | MP §5 DS004 | POSTED_IG (queued 28.12 13:00, 487368964) |
| 6 | IG-P06 | Bicycle freehub: pedals stop, wheel turns (also 'ratchet clicks one way') | bike freehub | Why the clicking? | 36 teeth → ≤10° (DT Swiss) | MP §2 DS018; ALQ Hidden Eng. #4; PLANNED 30.12 IG | POSTED_IG 24.12 17:00 |
| 7 | IG-P07 | Why your washing machine doesn't shake itself apart (also 'drum suspension') | washing machine | Liquid balance ring | 394.8 N at 600 rpm (model) | MP §4 DS025; ALQ Hidden Eng. #8 | POSTED_IG 25.12 17:00 |
| 8 | IG-P08 | Why a fast camera shutter is a moving slit | camera | 1/1000 s with a 6 mm slit | 6 m/s curtains | MP §6 DS014 | POSTED_IG 26.12 17:00 |
| 9 | IG-P09 | How a wing makes lift (Bernoulli + Newton) | airplane wing | Equal transit myth | — | G22 #7; MP not-selected DS039; ALQ 21.12 long | POSTED_IG 26.12 20:45 (487093884) |
| 10 | IG-P10 | Venturi tube: narrow = faster, lower pressure | pipe | More or less pressure in the narrow part? | ΔP 6 kPa example | ALQ Gemini 21.12 22.12 YT-B; PLANNED 24.12 IG | POSTED_IG 26.12 09:00 |
| 11 | IG-P11 | A drill that cuts a square hole (Reuleaux) — also robot-vacuum idea | drill / robot vacuum | Square hole from a rotating bit | 98.77 % of the square | PLANNED 22.12 IG; ALQ competitor #1 | POSTED_IG 25.12 09:00 |
| 12 | IG-P12 | This cone rolls UPHILL | double cone on rails | Up or down? | COM sinks | ALQ audit 23.12 YT-A; PLANNED 24.12 IG | POSTED_IG 24.12 09:00 |
| 13 | IG-P13 | Tusi couple: circles make a straight line | gears | Only circles, straight line | R = 2r | ALQ Gemini 20.12 | POSTED_IG 23.12 09:00 |
| 14 | IG-P14 | Straight rod through a curved slot | rod / slot | Fits every turn | hyperboloid | PLANNED 22.12 IG | POSTED_IG 22.12 09:00 |
| 15 | IG-P15 | Light only goes straight — how does it turn? (TIR glass rod / fiber) | glass rod / fiber | Bent light | θc 41.8° | G22 #16; ALQ Gemini 21.12 | POSTED_IG 21.12 17:00 |
| 16 | IG-P16 | Falling slinky: the bottom stays still | slinky | Why doesn't the bottom fall? | 0.27 s | Claude (owner ANTI-BORING) | POSTED_IG 20.12 19:23 |
| 17 | IG-P17 | Six sticks → four triangles (tetrahedron) | sticks | Four triangles from six | — | T19 IG-1 | POSTED_IG 19.12 19:15 |
| 18 | IG-P18 | Ribbon round three tins: row vs triangle | cookie tins | Which needs more ribbon? | +10 cm row | T19 IG-2 | POSTED_IG 19.12 14:20 |
| 19 | IG-P19 | Coin stacks: one big number moves the mean, not the median | coins | Mean vs median | 16 vs 4 | T19 IG-3 | POSTED_IG 19.12 21:20 |
| 20 | IG-P20 | Galton 8 vs 12 rows: smaller middle share | Galton board | More rows, less middle | 27.3 % vs 22.6 % | T18 | POSTED_IG 17.12 19:40 |
| 21 | IG-P21 | Snowflake arms: why six? | snowflake | 6, 5 or 8? | 60° | T18 | POSTED_IG 18.12 18:50 |
| 22 | IG-P22 | Gift wrap: cube vs flat box | gift box | Which needs more paper? | 96 vs 112 | ALQ 19.12 ChatGPT | POSTED_IG 20.12 09:52 |
| 23 | IG-P23 | Pizza 1×18 in vs 2×12 in | pizza | Which is more pizza? | — | ALQ 17.12 | POSTED_IG 17.12 09:20 |
| 24 | IG-P24 | Hot-cocoa mugs: tall vs wide | mugs | Which holds more? | 339 vs 402 ml | ALQ 20.12 | POSTED_IG 20.12 21:12 |
| 25 | IG-P25 | Gingerbread unit price | shop boxes | Which box is cheaper per piece? | 0.80 vs 0.85 | ALQ 20.12 | POSTED_IG 20.12 18:01 |
| 26 | IG-P26 | Rope around the Earth +1 m | rope / globe | How big is the gap? | 16 cm | ALQ 17.12 | POSTED_IG 18.12 09:35 |
| 27 | IG-P27 | Lifts: one big vs two together vs two spread | lifts | Which gives the shortest wait? | 30/30/15 s | ALQ 17.12 | POSTED_IG 17.12 21:25 |

## 3. Done on YouTube only — POSTED_YT_ONLY (26)

Owner 26.12: nothing new for YouTube. These topics are NOT remade for Instagram; a run may only re-cut the existing finished file (9:16 files from `videos/`, longs via `studio/ig_adapt.py`) if a slot is empty, with a fresh QA check and an IG caption.

| # | IG-ID | Topic | Everyday object | Origin of the idea | Status / existing file |
|---|---|---|---|---|---|
| 1 | IG-Y01 | Gyroscopic precession: why a spinning wheel doesn't fall | bike wheel / gyroscope | G22 #4; MP not-selected DS033 | POSTED_YT_ONLY 21.12 (videos/2026-12-21_r3d_gyroscope_precession.mp4) |
| 2 | IG-Y02 | Pendulum: double the string, √2 the time / pendulum wave | pendulum | MP not-selected DS034; ALQ Gemini 21.12 | POSTED_YT_ONLY 16.12 / 18.12 |
| 3 | IG-Y03 | Brachistochrone race / cycloid | ramp | G22 #1; ALQ Gemini 21.12 27.12 IG-B | POSTED_YT_ONLY 16.12 |
| 4 | IG-Y04 | Tautochrone | ramp | PLANNED / owner 20.12 | POSTED_YT_ONLY 20.12 |
| 5 | IG-Y05 | Lorenz attractor / butterfly effect | weather | G22 #21 | POSTED_YT_ONLY 16.12 |
| 6 | IG-Y06 | Möbius strip / marker on one side | paper loop | ALQ audit 25.12 IG-A; T21 YT | POSTED_YT_ONLY 16.12 |
| 7 | IG-Y07 | Cardioid from a circle (×2) | string art | ALQ Gemini 20.12/21.12 | POSTED_YT_ONLY 16.12 |
| 8 | IG-Y08 | Figure skater spin / spinning ornament weights | skater / ornament | G22 #11; T18; T23 YT | POSTED_YT_ONLY 18.12 |
| 9 | IG-Y09 | Rolling race: sphere vs hoop / ring vs disc / bauble race | balls, rings | G22 #18; ALQ audit 22.12 YT-A; T21 YT | POSTED_YT_ONLY 17.12 |
| 10 | IG-Y10 | Hydraulic press: force vs travel / two pistons (THREE MACHINES) | hydraulic press | G22 #15; ALQ 21.12; T21 IG | POSTED_YT_ONLY 21.12 (long 16:9) |
| 11 | IG-Y11 | Coin rotation paradox 3 or 4 turns / same-size coin 2 turns | coins / gears | ALQ Gemini 20.12; T19 reserve | POSTED_YT_ONLY 22.12 (videos/2026-12-22_r3d_coin_rotation.mp4) |
| 12 | IG-Y12 | Euler buckling: 13 t steel folds at 104 kg | steel rod | PLANNED 23.12 YT | POSTED_YT_ONLY 26.12 (videos/2026-12-23_r3d_euler_buckling.mp4) |
| 13 | IG-Y13 | Geneva drive in a film projector | film projector | PLANNED 24.12 YT | POSTED_YT_ONLY 24.12 (videos/2026-12-24_r3d_geneva_drive.mp4) |
| 14 | IG-Y14 | Ball bearing vs sleeve: which spins longer | wheel bearing | PLANNED 23.12 YT | POSTED_YT_ONLY 23.12 (videos/2026-12-23_r3d_ball_bearing.mp4) |
| 15 | IG-Y15 | Hollow vs solid shaft 4.56× (long) | drive shaft | ALQ 20.12 V3 §9 | POSTED_YT_ONLY 24.12 (16:9 long) |
| 16 | IG-Y16 | Gear puzzles: idler / three gears jam / compound quarter / 12 gears 10¹² | gears | T19 YT-2; ALQ 17.12; T20 YT | POSTED_YT_ONLY 19–20.12 (compound-quarter variant never made → not needed) |
| 17 | IG-Y17 | Block overhang 25/24 / harmonic series | stacked blocks | T19 YT-1; ALQ audit reserve | POSTED_YT_ONLY 19.12 |
| 18 | IG-Y18 | Missing square 64 = 65 | puzzle pieces | ALQ audit 28.12 IG-A | POSTED_YT_ONLY 20.12 |
| 19 | IG-Y19 | Monty Hall | doors | ALQ 19.12 | POSTED_YT_ONLY 19.12 |
| 20 | IG-Y20 | Two dice: 7 vs 8 | dice | T18 YT | POSTED_YT_ONLY 18.12 |
| 21 | IG-Y21 | −20 % then +20 % / +50 % −50 % | prices | T19 YT-3 | POSTED_YT_ONLY 17.12 |
| 22 | IG-Y22 | Round trip 30/60 km/h = 40 not 45 | car trip | ALQ 19.12 | POSTED_YT_ONLY 19.12 |
| 23 | IG-Y23 | Flat vs folded steel strip 400× stiffer | paper bridge / strip | ALQ 18.12 | POSTED_YT_ONLY 17.12 |
| 24 | IG-Y24 | Christmas lights on a cone tree 19 m | tree lights | ALQ 17.12 | POSTED_YT_ONLY 17.12 |
| 25 | IG-Y25 | Roll-off vs drop from 1 m land together | table edge | owner 20.12 | POSTED_YT_ONLY 20.12 |
| 26 | IG-Y26 | Car open differential: one engine, two wheel speeds | car differential | ALQ 21.12 Hidden Eng. #1 / CAE-R-DIFF-01 | READY FILE, NEVER PUBLISHED (YT 25.12 upload ERROR) — videos/2026-12-22_r3d_car_differential.mp4 may go to IG as the existing file after QA re-check |

## 4. Rejected (39)

| # | IG-ID | Idea | Origin | Status |
|---|---|---|---|---|
| 1 | IG-R01 | Double pendulum chaos | G22 #3 | REJECTED(not everyday; chaos already on YT (Lorenz)) |
| 2 | IG-R02 | Foucault pendulum proves Earth spins | G22 #5 | REJECTED(not everyday; needs hours of motion to show) |
| 3 | IG-R03 | Tacoma Narrows: tiny vibrations destroy bridges | G22 #8 | REJECTED(factually risky framing (flutter ≠ simple resonance, PLAYBOOK/PLANNED correction 21.12); RESONANCE long paused by owner) |
| 4 | IG-R04 | Golden ratio in nature and architecture | G22 #9 | REJECTED(dubious architecture/galaxy claims; golden angle already on IG 16.12) |
| 5 | IG-R05 | Fourier series: drawing with circles | G22 #14 | REJECTED(not everyday object) |
| 6 | IG-R06 | Orbital mechanics: Hohmann transfer & slingshot (long) | G22 #19 | REJECTED(not everyday; long format) |
| 7 | IG-R07 | Quantum tunnelling & fusion in the Sun (long) | G22 #22 | REJECTED(not everyday; abstract) |
| 8 | IG-R08 | Superfluid helium climbs out | G22 DS-053 | REJECTED(not everyday (2.17 K lab only)) |
| 9 | IG-R09 | Acoustic levitation | G22 DS-054 | REJECTED(not everyday (lab ultrasound rig)) |
| 10 | IG-R10 | Meissner effect (superconductor) | MP not-selected DS038 | REJECTED(not everyday; cryogenic) |
| 11 | IG-R11 | Shape-memory transformation (2nd) | MP not-selected DS046 | REJECTED(duplicate of DS012) |
| 12 | IG-R12 | Kevlar chain | MP not-selected DS049 | REJECTED(not everyday; molecular render unverifiable) |
| 13 | IG-R13 | Graphene mobility | MP not-selected DS050 | REJECTED(not everyday; microscopic) |
| 14 | IG-R14 | Expansion valve | MP not-selected DS029 | REJECTED(inside DS024 fridge / HEATPUMP Reel) |
| 15 | IG-R15 | Padlock ward | MP not-selected DS022 | REJECTED(merged into pin-tumbler lock idea) |
| 16 | IG-R16 | Stewart platform hexapod | PLANNED 31.12 YT | REJECTED(not everyday) |
| 17 | IG-R17 | Peaucellier straight-line linkage | PLANNED 1.1 IG | REJECTED(not everyday) |
| 18 | IG-R18 | Swash-plate piston pump | PLANNED 1.1 YT | REJECTED(not everyday) |
| 19 | IG-R19 | Oldham coupling | PLANNED 5.1 IG | REJECTED(not everyday) |
| 20 | IG-R20 | Strain-wave (harmonic) gear | PLANNED 26.12 YT | REJECTED(not everyday) |
| 21 | IG-R21 | Steinmetz solid | PLANNED 26.12 IG | REJECTED(pure geometry, not everyday) |
| 22 | IG-R22 | Chain polygon (chordal) effect | PLANNED 6.1 YT | REJECTED(weak puzzle, not everyday) |
| 23 | IG-R23 | Hydraulic ram pump | PLANNED 3.1 IG | REJECTED(not everyday) |
| 24 | IG-R24 | Flywheel energy (long) | PLANNED 8.1 LONG | REJECTED(not everyday; long format; overlaps bearing) |
| 25 | IG-R25 | RESONANCE long 'Why bridges need vibration control' | ALQ audit 21.12 long | REJECTED(owner paused (24.12); YouTube-only long) |
| 26 | IG-R26 | Sierpiński triangle: infinite perimeter, zero area | ALQ Gemini 21.12 | REJECTED(close to Pascal tree already on IG) |
| 27 | IG-R27 | Six people guarantee a trio (Ramsey) | ALQ 17.12 | REJECTED(not everyday; hard to visualise in 3D) |
| 28 | IG-R28 | Which wire gets hotter? (series vs parallel) | ALQ Gemini 21.12 | REJECTED(ChatGPT itself replaced it (narrow, risk of equating power and temperature)) |
| 29 | IG-R29 | Capacitor RC charging 63 % | ALQ Gemini 21.12 | REJECTED(replaced by ChatGPT audit (73 pts, not everyday)) |
| 30 | IG-R30 | Binary counter 8 switches | ALQ Gemini 21.12 | REJECTED(replaced by ChatGPT audit (74 pts)) |
| 31 | IG-R31 | Carnot efficiency limit | ALQ Gemini 21.12 | REJECTED(replaced by ChatGPT audit (abstract)) |
| 32 | IG-R32 | Terminal velocity light vs heavy sphere | ALQ Gemini 21.12 | REJECTED(replaced by ChatGPT audit (old skydive topic got 94 views)) |
| 33 | IG-R33 | Wheatstone bridge | ALQ Gemini 21.12 | REJECTED(replaced by ChatGPT audit (narrow audience)) |
| 34 | IG-R34 | Shadow length: twice the height? | ALQ 21.12 weekly | REJECTED(flagged duplicate idea; weak) |
| 35 | IG-R35 | Gear ratio: speed vs torque | ALQ 21.12 weekly | REJECTED(4th gear video; already on YT) |
| 36 | IG-R36 | Engine fluid paths / two engines same RPM sound different | ALQ owner refs 21.12 | REJECTED(too complex for 30–45 s; needs real engine audio (cannot be verified)) |
| 37 | IG-R37 | Holiday comedy bank (gift robot, snowman race, robot vs midnight clock, …) | ALQ 25.12 CAE-SEASONAL / V4 / V5 | REJECTED(character comedy is a separate (cancelled) series; season over; not science puzzles) |
| 38 | IG-R38 | One-stroke drawing (Euler path) | ALQ audit 25.12 IG-A | REJECTED(rejected by the 21.12 team run as low-value; not everyday) |
| 39 | IG-R39 | Which six squares fold into a cube? (cube nets) | ALQ 21.12 audit 23.12 IG-B | REJECTED('net of a cube' rejected by the 21.12 team run (PLANNED); not everyday) |

## 5. Totals

- Distinct ideas: **225** — TODO 133 · POSTED_IG 27 · POSTED_YT_ONLY 26 (one of them a never-published ready file: car differential) · REJECTED 39.
- Top 30 TODO → `IG/REGISTER.md`. Production rules → `IG/GUIDE.md`.
- Notes on merging: PLANNED.md IDEA rows that were already made became POSTED rows; ChatGPT/Gemini briefs of the same topic were merged (e.g. kettle + bimetal strip + thermostat = IG row 'kettle clicks off'; Snell straw + apparent depth + lens = one row; rail buckling + bridge joints = one row; copper-vs-steel rod merged into 'cold plate').

