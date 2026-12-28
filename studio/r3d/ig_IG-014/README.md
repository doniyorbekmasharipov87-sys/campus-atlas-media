# IG-014 — "A stopped clock or a slow clock — which is right more often?" (Instagram Reel)

IG/REGISTER.md row 14. Producer task trig_01AKMoadGkds88Xv7QHzeknf, 29 Dec 2026 00:13 run. Instagram only, €0.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, native 60 fps (every frame rendered, no interpolation).

## Story (one puzzle, A/B — TRAP QUIZ)
Hook (frame 0 already moving: clock B's second hand stepping, camera pushing in): "A stopped clock, or a slow clock: which one is right more often?"
→ A has stopped (10:10:37) / B runs but loses 10 min a day
→ time-lapse on A: teal TRUE-TIME hands sweep past the frozen hands → RIGHT at 10:10 and again at 22:10: twice a day
→ time-lapse on B (the same moment, 12:00, every day): day counter, gold lag arc: 10 min after day 1, 5 h after a month (day 30)
→ cutaway of B's motion work (dial and second hand removed, fast-forward): minute hand 12 turns, hour hand 1 turn, 36/12 × 40/10 = 12 : 1 → the dial repeats every 12 h
→ B is right again only when it is 12 h = 720 min behind: 720 ÷ 10 = 72 days (chime)
→ answer: the stopped clock wins: 730× a year vs ≈ 5× a year
→ Lewis Carroll's puzzle (1898) + follow-up: how often is a clock that runs backwards right? (pinned comment answer: 4 times a day — it shows c − t, right whenever 2t ≡ c (mod 12 h), every 6 h) + thank-you.

## Numbers (calc.py → calc_out.txt)
- 12-hour dial: the hour hand turns once in 12 h, the minute hand 12 times (motion work 12 : 1) → a reading repeats every 720 min.
- Stopped clock: right 2× a day → 2 × 365 = **730× a year**.
- Clock losing 10 min a day: right again when the lag is 720 min → 720 / 10 = **72 days** → 365 / 72 = 5.07 → **about 5× a year**. Lag after 1 day 10 min, after 30 days 5 h (shown), largest lag 6 h after 36 days.
- Carroll's original (1898): a clock losing 1 min a day is right once in 720 days ≈ "once in two years".
- Motion work (3D model): cannon pinion 12 T (module 0.8 mm), minute wheel 36 T + minute pinion 10 T (module 0.768 mm), hour wheel 40 T; centre distance 19.2 mm. Tooth counts are illustrative (labelled); the 12 : 1 ratio is the real requirement.
- Assumptions on screen/caption: 12-hour analogue dial; "right" = the hands show exactly the true time; B loses exactly 10 min every 24 h; time-lapses labelled; cutaway labelled.

## Sources (opened 29 Dec 2026)
- Lewis Carroll, "The Two Clocks" (1898), Lit2Go edition, University of South Florida: "the other loses a minute a day … it is only right once in two years", the stopped clock "is right … twice a day" — https://etc.usf.edu/lit2go/112/poems-puzzles-and-stories-of-lewis-carroll/4953/the-two-clocks/
- Wikipedia, "Wheel train" — motion work: "the small 12-to-1 reduction gear train that turns the timepiece's hour hand from the minute hand"; cannon pinion, minute wheel, hour wheel — https://en.wikipedia.org/wiki/Wheel_train
- Horopedia, "Motion work" — hour wheel turns 12 times slower than the cannon pinion, one revolution in 12 hours — https://horopedia.org/?p=35907
- Idea brief: IG/IDEAS.md row 14 (ALQ 17.12 ChatGPT YT reserve).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +8 %, word timings) · `motion.py` (timeline from the real voice lengths, clock readings, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic14) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4 for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
Resume on another server: `ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png` for each committed part, then `render_all.sh`.
