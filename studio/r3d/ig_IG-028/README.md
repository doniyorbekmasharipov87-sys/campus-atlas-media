# IG-028 — "How does a click pen remember: out, then in?" (Instagram Reel)

Producer run 31 Dec 2026 06:47 Helsinki (trig_01BdCmdRVcopdbFggLxMXYLE). Real 3D, Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered, 2 spp + OIDN. Edge TTS en-US-AndrewNeural (+10 %), no music, €0. Units in the scene = millimetres. ChatGPT reserve brief O02 (CHATGPT_ALOQA, 29–31.12: generic cam/follower, model-specific, no universal claim, no interpenetration, real desk, tip retracting) followed; no Gemini audit for O02 exists in the Drive folder (searched 31.12 07:00).

## Story (≈ 44.5 s, 2668 frames)
1. 0–6.8 s — macro of a generic click pen's nose (no brand) in a lab clamp over paper on an oak desk, camera already moving at frame 0, question "SAME CLICK. OPPOSITE RESULT?" from frame 0, voice from 0.1 s; click → tip pops out (1.1 s), click → tip hides (2.8 s); crane up past the clamp to the button and fingertip: two more clicks (button sinks / rises). Live badge TIP OUT / TIP IN from the solved mechanism.
2. 7.2–12.4 s — A: a tiny latch flips / B: a hidden part turns.
3. 12.9–18.9 s — cutaway (front half of barrel, its rib and the clamp ring half slide away): return spring near the tip pushes the refill up (arrow), camera rises to the rotator (gold, 2 fins) under the button (teal, 4 saw teeth, 2 keys).
4. 19.4–24.6 s — 3D "inside wall, unrolled" relief appears below the mechanism; slow-motion click: the button's teeth twist the rotator +45° at the bottom of the press, the barrel's rib slopes twist it +45° more on release → the fins seat in the short NOTCH → tip OUT.
5. 25.0–31.2 s — notch = tip out; next click (slowed): fins slide up the long CHANNEL → tip IN.
6. 31.7–40.5 s — Answer B; 90° per click (Parker patent US3205863, filed 1953); four real-speed clicks with a counter 0→4, 0°→360°: 4 clicks = 1 full turn; cutaway closes; follow-up "How many turns did YOUR pen make today?"
7. 41.0 s – end — thank-you + like/follow (one more click).

## Numbers and facts (calc.py → calc_out.txt)
| Quantity | Value | Source |
|---|---|---|
| rotation per click | 90° (quarter turn) | Parker Pen Co. patent US3205863A "Writing instrument" (N. K. Rhoades, filed 29 Dec 1953, granted 14 Sep 1965): after one actuation the cam is "rotated through an angle of 90 degrees and will be in their projected positions"; after the retract it is "displaced by one-half a revolution"; "each successive time the writing unit is advanced to its writing position it is turned through an angle of 180 degrees" — https://patents.google.com/patent/US3205863 |
| clicks per full turn | 360 / 90 = 4 | calc.py |
| principle | a cam body turned by the plunger's fingers and held by stop members in a projected or retracted position, spring returns | same patent; makezine "How Does a Retractable Pen Work?" (cam body, tubular plunger, stop members, springs) — https://makezine.com/article/craft/retractable-pen-work/ |
| Jotter context (caption only) | introduced 1954; over 750 million sold | Wikipedia "Parker Jotter" — https://en.wikipedia.org/wiki/Parker_Jotter |
| model geometry (illustrative) | tip travel 3.0 mm; button travel 5.0 mm from IN, 2.1 mm from OUT; twist split +45° teeth / +45° slopes | own model (calc.py), labelled "generic model, not a specific brand" |

## Honesty notes
The mechanism is our own generic push-push design (2 fins, ribs with ramp–notch–ramp, a channel every 180°, plunger with 4 saw teeth); real pens differ in part shapes and in how the 90° is split. The 90° per click and 4 clicks per turn are stated "as in Parker's 1953 design" (patent). Slowed clicks are labelled "slow motion". The unrolled wall is a schematic relief of the same parts at 1.2× scale. All heights are solved from contact (motion.mech / plunger_z), so no part passes through another.

## Files
scene.py (Cycles scene), motion.py (timeline from the voice word timings, mechanism kinematics, camera, projection), composite.py (overlays, karaoke, SFX, mix, encode), voice.txt / voice.sh / voice/, calc.py, render_all.sh (resumable background render into $TC/fr), commit_parts.sh, qa_frames.py, preview/ (stills before the full render), qa/QA.md.
