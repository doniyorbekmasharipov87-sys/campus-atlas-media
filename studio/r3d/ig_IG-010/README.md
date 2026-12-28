# IG-010 — "Why is there a bend under every sink?" (Instagram Reel)

IG/REGISTER.md row 10. Producer task trig_01BdCmdRVcopdbFggLxMXYLE, 28 Dec 2026 06:47 run. Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, native 60 fps (every frame rendered,
no interpolation), 2424 frames, 40.4 s.

## Story (one puzzle, A/B)
Hook (frame 0 already moving: tap running, water flowing through the cut-away trap, camera pushing in): "Why is there a BEND under every sink?"
→ A · catch dropped rings / B · stop something unseen (a gold ring is dropped and sinks into the U)
→ tap off: the water STAYS in the bend (damped U-tube slosh, T = 0.67 s) → a water plug, 5–10 cm deep (bracket weir → dip, 7 cm in this model)
→ sewer air (illustration) from the stack is blocked at the water surface
→ comparison (hard cut, same sink): without the bend the smell rises straight up into the room
→ Answer B: a water seal; the ring caught at the bottom is just a bonus
→ time-lapse: in a drain nobody uses the water evaporates, the seal opens, the smell comes back → fix: pour in water (refill, real time)
→ follow-up: where is the bend in a toilet? (answer for the pinned comment: it is built into the toilet bowl — the trapway) + thank-you + like/follow.

## Numbers (calc.py → calc_out.txt)
- Plumbing code: every fixture trap has a liquid seal of **not less than 2 in (51 mm) and not more than 4 in (102 mm)** — IPC §1002.4 (ICC overview).
  Shown as "5–10 cm" (2 in = 5.08 cm, 4 in = 10.16 cm).
- 3D model: 1 ½-inch trap, 40 mm OD / 35 mm ID, U-bend centre-line radius 45 mm; crown weir z = 0.4825 m, dip z = 0.4125 m → **seal 7.0 cm** (inside 5–10 cm).
- Water held in the seal ≈ 0.22 L (not shown). Slosh period of the water column (L = 0.226 m): T = 2π√(L/2g) = 0.67 s (motion only, not on screen).
- Evaporation time is NOT given (varies with room, trap, humidity); the time-lapse is labelled, no duration claimed.
- Assumptions/labels on screen: "3D model", "sewer air shown as an illustration", "comparison", "TIME-LAPSE", "real time".

## Sources (opened 28 Dec 2026)
- ICC Building Safety Journal, "An overview of plumbing trap requirements under the International Plumbing Code" (seal 2–4 in; traps protect occupants from sewer gases; traps subject to evaporation need seal protection) — https://www.iccsafe.org/building-safety-journal/bsj-technical/an-overview-of-plumbing-trap-requirements-under-the-international-plumbing-code/
- County of Brant, Wastewater odours ("The trap provides a seal to keep out sewer gas"; "If your basement floor drain is rarely used, water evaporates from the trap over time … allowing sewer gas (and smell) into your house"; "pour water into the drain") — https://www.brant.ca/water-wastewater-and-stormwater/wastewater/odours/
- Toilet follow-up (pinned comment): a toilet's trap is moulded into the bowl (water in the bowl = its seal) — same County of Brant page context ("All drains to a sewer system have a 'P' shaped trap").
- Idea brief: ChatGPT CAE-RSV-TRAP (CHATGPT_ALOQA 21.12) — avoid hazardous-gas claims and installation advice (none given).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, water levels, ring, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic10) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
