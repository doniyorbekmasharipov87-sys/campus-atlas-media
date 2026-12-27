# IG-005 — "Leave the fridge door open — does the kitchen get colder or warmer?" (Instagram Reel)

IG/REGISTER.md row 05. Producer task trig_01AKMoadGkds88Xv7QHzeknf, 27 Dec 2026 18:13 run. Instagram only.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise (FAST), native 60 fps (every frame rendered,
no interpolation), 2256 frames, 37.6 s. Owner visual standard palette (#E8E8E3 wall, #D8CFBF tiles/foam, #34495E cabinets/compressor,
#328F83 / #D8A34A / #B94B42 markers), matte/semi-matte 0.45–0.70, key/fill/rim soft area lights.

## Story (one puzzle, A/B)
Hook (frame 0, door already swinging): "FRIDGE OPEN ALL DAY — kitchen colder or warmer?" A · colder / B · warmer
→ floor view: cold, dense air spills out low ("feels like A") → camera goes round the back → cutaway (right side panel slides out):
evaporator cold plate inside, compressor in the machine recess, wire-and-tube condenser on the back, refrigerant beads circulating
→ "it pumps heat": room heat (gold) drawn in at the front, hot air (red) rising from the coils → budget: compressor 100 W, −200 W from the room
in front, +300 W at the back (heat out = heat in + work) → whole kitchen: −200 + 300 = +100 W → B · warmer ✓, "a 100 W bulb that never
switches off" (the pendant lamp switches on) → question: how does an air conditioner cool a room? + thank-you + like/follow.
Pinned-comment answer: an air conditioner is the same heat pump, but its hot side (condenser) sits OUTSIDE the room, so the room only gets the
cold side; the extra heat (heat in + work) goes outdoors.

## Numbers (calc.py → calc_out.txt)
- Model fridge: W = 100 W compressor input while running, COP = 2 → Qc = 200 W (taken from the room at the front), Qh = Qc + W = 300 W (back).
- Net to the closed kitchen = Qh − Qc = W = +100 W for any COP (COP 3: −300/+400; COP 6: −600/+700). 24 h → 2.4 kWh = 8.64 MJ.
- 100 W running input and COP 2 are an example inside the usual ranges (OpenStax: real refrigerators COP 2–6); shown on screen as "example".
- Assumptions: closed kitchen, door left open, compressor runs nonstop (steady state); dots are a model of the flows.

## Sources (opened 27 Dec 2026)
- OpenStax College Physics §15.5 "Applications of Thermodynamics: Heat Pumps and Refrigerators" (Qh = Qc + W; "Real air conditioners and refrigerators … COPref ranging from 2 to 6") — https://openstax.org/books/college-physics/pages/15-5-applications-of-thermodynamics-heat-pumps-and-refrigerators
- OpenStax University Physics Vol. 2 §4.3 (household refrigerator removes heat from the food while exhausting heat to the surrounding air; W = Qh − Qc) — https://openstax.org/books/university-physics-volume-2/pages/4-3-refrigerators-and-heat-pumps
- University of Illinois Physics Van, "Open Refrigerator" (opening a fridge in a closed room does not cool it; the room ends up warmer) — https://van.physics.illinois.edu/ask/listing/1790
- EnergySage, "How many watts does a refrigerator use?" (running wattage much lower than the rated figure; e.g. a 500 W rating ≈ 167 W running) — https://www.energysage.com/electricity/house-watts/how-many-watts-does-a-refrigerator-use-3/

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, door, cameras, cutaway) ·
`scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic5) · `commit_parts.sh` (600-frame raw blocks →
parts/raw_pN.mp4, CRF 15, for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
