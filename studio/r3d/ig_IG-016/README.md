# IG-016 — "Two equal cookies — why does one look bigger?" (Ebbinghaus illusion, Instagram Reel)

IG/REGISTER.md row 16 (brief MP §19 / B50 DS016, IG/IDEAS.md row 16). Producer task trig_01AKMoadGkds88Xv7QHzeknf, 29 Dec 2026 06:13 run. Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, native 60 fps (every frame rendered, no interpolation). 2424 frames = 40.40 s.

## Story (TRAP QUIZ A/B/C)
Frame 0 already moving: two identical golden butter cookies on a linen cloth, the top one ringed by 5 big chocolate cookies sliding into place, the bottom one by 8 mini chocolate cookies → "Which middle cookie is BIGGER? A top · B bottom · C same" → "to most people the bottom one looks bigger" (gold ring) → the neighbours slide away (minis first, then the big ones) → alone they look the same (teal rings) → the bottom cookie is lifted onto the top one: exact cover → side view (orthographic) with a steel ruler: both edges at 0 and 6 cm, "C · EXACT MATCH, 60 mm = 60 mm" → neighbours come back; push-in "next to GIANTS → small", pan "next to MINIS → big" → "Ebbinghaus illusion" (Hermann Ebbinghaus, 1850–1909) → everyday version: the same 60 mm cookie on a 28 cm and a 19 cm plate looks smaller on the bigger plate → follow-up "why does the moon look huge near the horizon?" + thank-you.

## Numbers (calc.py → calc_out.txt)
- Centre cookies: one mesh, used twice (and on both plates): diameter 60 mm, area π·30² = 2827 mm². The ortho top-down camera shows every object at the same scale wherever it is in the frame (no perspective trick); the side proof camera is orthographic too, at azimuth 0, so the ruler (in front) and the cookies share one scale.
- Big neighbours Ø 100 mm, ring radius 92 mm (12 mm gap to the centre cookie); minis Ø 26 mm, ring radius 49 mm (6 mm gap); no overlaps (calc_out.txt); clip_check.py: 0 visible interpenetrations over all 2424 frames (qa_clip.txt).
- Plates Ø 28 cm and 19 cm (typical dinner / side plate sizes, model).
- No percentage of illusion strength is claimed (it varies between people; Wikipedia: susceptibility differs, linked e.g. to V1 size; children less susceptible).

## Sources (opened 29 Dec 2026)
- Wikipedia, "Ebbinghaus illusion" — relative size perception; the circle surrounded by small circles looks larger, by large circles smaller; Hermann Ebbinghaus (1850–1909); Titchener popularised it (1901); individual differences — https://en.wikipedia.org/wiki/Ebbinghaus_illusion
- Wikipedia, "Delboeuf illusion" — a disc inside a distant ring (e.g. food on a big plate) looks smaller; eating-behaviour effects are only suggested and disputed, so the video claims perception only — https://en.wikipedia.org/wiki/Delboeuf_illusion
- Illusions Index, "Ebbinghaus illusion" (brief source MP §19) — https://www.illusionsindex.org/i/ebbinghaus-illusion
- Follow-up (moon illusion) is a question only; no claim made.

## Files / order
`voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +8 %, word timings) · `motion.py` (timeline from the real voice lengths, poses, cameras, projection) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `clip_check.py` · `render_all.sh` (resumable, TC=/home/claude/ic16) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
