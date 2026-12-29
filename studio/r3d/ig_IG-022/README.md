# IG-022 — "23 people: is a shared birthday more likely than not?" (Instagram Reel)

Producer run 30 Dec 2026 00:47 Helsinki (trig_01WTFQnEDep6hG1eo67e6TjQ). Real 3D, Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered, 2 spp + OIDN. Edge TTS en-US-AndrewNeural (+8 %), no music, €0.

## Story (≈ 40.3 s, 2419 frames)
1. 0–8.6 s — oak desk, 23 stoneware mugs on a circle (one per person), brass pin in front of each; camera already orbiting at frame 0. Question "23 people. Do two share a BIRTHDAY?" → A more likely than not / B no, ~180 (365 ÷ 2 ≈ 183?). Clue at ~2.5 s: the first teal thread = 1 pair.
2. 8.7–14.5 s — "don't count people (gold rings 1…23), count PAIRS": 253 threads grow person by person (23 × 22 ÷ 2 = 253).
3. 14.6–24 s — beech day tray (12 months × 31 days, 365 open cells; short-month cells plugged with walnut, 29 Feb not counted). One ceramic marble per person drops into its birthday cell (fall 0.30 m, g = 9.81, two damped bounces e = 0.30); a walnut gauge's gold bar shows the exact chance of ≥ 1 shared birthday after each person. Person 23 lands on 15 April = person 19 (one random example, calc.py seed 100) → push-in macro, "MATCH!"; the gauge crosses ½ at 50.7 %.
4. 24.3–30 s — 30 people → 70.6 %, 50 people → 97.0 % (more marbles drop).
5. 30.1–36.6 s — back at the table: Answer A · 50.7 %; only the 22 gold threads that include YOU; to match YOUR birthday with ≥ 50 % you need 253 others. "Why so many?"
6. 36.75 s – end — thank-you + like/follow.

## Numbers (calc.py → calc_out.txt; model: 365 equally likely, independent birthdays, no 29 Feb, no twins)
| Quantity | Value |
|---|---|
| P(shared) 23 people = 1 − ∏(365−i)/365 | 50.73 % (no match 49.27 %) |
| pairs among 23 | 253 |
| P(shared) 30 / 50 / 57 | 70.63 % / 97.04 % / 99.01 % |
| smallest n with P ≥ 50 % | 23 |
| others needed so that someone shares YOUR birthday with P ≥ 50 %: 1 − (364/365)^n ≥ ½ | 253 (exact 252.65; P(253) = 50.05 %) |
| naive guess 365/2 | 182.5 |
Sources: Wikipedia "Birthday problem" (https://en.wikipedia.org/wiki/Birthday_problem — 23 → 50.7 %, 30 → 70.6 %, 50 → 97.0 %, 57 → 99 %, same-birthday-as-you 253); Scientific American "Bring Science Home: The birthday paradox" (https://www.scientificamerican.com/article/bring-science-home-probability-birthday-paradox/); Harvey Mudd Math Fun Facts "Birthday Problem" (https://math.hmc.edu/funfacts/?p=206). Real birth dates are not perfectly uniform; non-uniformity only raises the match chance (Wikipedia, same article).

## Honesty notes on screen
"model: 365 equally likely days, 29 Feb ignored · marbles = one random example". Threads are drawn as taut 3 mm cords at slightly different heights; where hundreds cross in the centre a few sub-pixel contacts are possible (not visible).

## Files
scene.py (Cycles scene), motion.py (timeline from the voice word timings, marble physics, gauge, cameras, projection), composite.py (overlays, karaoke, SFX, mix, encode), voice.txt / voice.sh / voice/, calc.py, render_all.sh (resumable background render into $TC/fr), commit_parts.sh, preview/ (stills shown before the full render), qa/QA.md.
