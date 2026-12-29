# IG production register — Instagram Reels (top 30 from IG/IDEAS.md)

Owner order 26 Dec 2026: Instagram only, everyday things, amazing, with a puzzle, free tools. Ideas, scores and sources: `IG/IDEAS.md`. How to make them: `IG/GUIDE.md` (owner rules win over ChatGPT/Gemini advice; conflicts listed in GUIDE §11).

**Already queued / published on Instagram — do not take or remake** (POSTED.md latest entries): DS001 chain fountain (IG 27.12 09:00, Metricool 487368803) · DS007 interleaved books (27.12 13:00, 487368888) · HEATPUMP (27.12 17:00, 487094246) · DS002 zipper (28.12 09:00, 487368930) · DS004 noise-cancelling headphones (28.12 13:00, 487368964) · WING (published 26.12 20:45, 487093884). Also on IG earlier: DS018 freehub, DS025 washer, DS014 shutter, Venturi, square drill, uphill cone, Tusi, curved slot, TIR rod, slinky (full list IG/IDEAS.md §2).

Rules for the Instagram producer runs
- **One unit per run**: take the first row with status TODO (list order). Claim = set `CLAIMED <Helsinki time> <run/task id>`, commit and `git pull --rebase origin main` + push **before** work. A CLAIMED/IN_PROGRESS row older than 8 h with no new commit may be re-taken.
- Status flow: **TODO → CLAIMED → IN_PROGRESS → RENDERED → SCHEDULED (Metricool id) | BLOCKED (reason)**.
- Before claiming, re-check POSTED.md (Instagram AND YouTube) for a duplicate; if the topic is already done, mark the row `BLOCKED (duplicate of …)` and take the next.
- Work folder `studio/r3d/ig_<IG-ID>/` (scene, README with sources + numbers, `qa/QA.md`, 3 stills, `ig_caption.txt`); final file `videos/ig/<date>_<IG-ID>_<slug>.mp4`.
- Video: 30–45 s, 9:16 1080×1920, 60 fps every frame rendered, Blender Cycles, Edge TTS en-US-AndrewNeural, natural SFX, **no music**, AI label on, €0.
- QA from the real MP4: every category ≥ 95 % (accuracy ≥ 24/25, 3D ≥ 24/25, hook ≥ 19/20, motion 15/15, voice 10/10, export 5/5), 0 critical errors; otherwise fix and re-render.
- Publishing: Instagram Reel only, slots **09:00 / 13:00 / 18:00 Helsinki, max 3 a day**, the first free slot at least 1 h ahead, never on top of an existing post; `isAiGenerated: true`, cover = real hook still. Record the Metricool id here and a row in POSTED.md. **Nothing for YouTube.**
- If no TODO row is left, the run may take the next TODO idea from IG/IDEAS.md §1 (append it here first), or re-cut a YouTube-only finished file listed in IG/IDEAS.md §3 (existing file only; the never-published car differential `videos/2026-12-22_r3d_car_differential.mp4` is the first such candidate) — never remake a posted topic.

| # | IG-ID | Title | Status | Run / time | Output / Metricool id |
|---|---|---|---|---|---|
| 01 | IG-001 | Cold plate, fast melt? Two plates at the same 20 °C — which melts the ice first? | SCHEDULED 27.12 11:00 (owner 27.12 10:20: newest ready video → 11:00 today; Reel 487876197, Story 11:02 487876207; was 28.12 13:30 487700460/487700404) | trig_01AKMoadGkds88Xv7QHzeknf 00:13 run, 27.12 00:15–04:25 | videos/ig/2026-12-28_IG-001/IG-001_cold_plate_fast_melt.mp4 · QA 97/100 |
| 02 | IG-002 | Fold a sheet 20 times: 10 cm or 100 m tall? | SCHEDULED 29.12 08:30 (Reel 487891411, Story 08:32 487891430) | trig_01AKMoadGkds88Xv7QHzeknf 06:13 run, 27.12 06:14–10:50 | videos/ig/2026-12-29_IG-002/IG-002_fold_paper_20_times.mp4 · QA 97/100 |
| 03 | IG-003 | Which point of a rolling bike wheel is standing still? | SCHEDULED 29.12 11:30 (Reel 488409293, Story 11:32 488409318) | trig_01AKMoadGkds88Xv7QHzeknf 12:13 run, 27.12 12:15–18:20 | videos/ig/2026-12-29_IG-003/IG-003_rolling_wheel_still_point.mp4 · QA 97/100 · native 1080×1920 |
| 04 | IG-004 | The wheel spins forwards — why does the video show it going backwards? | SCHEDULED 03.01 14:00 (Reel 489025308, Story 14:02 489025397; slot = first empty slot of the owner's 27.12 schedule 09/11/14/17, relayed in CHATGPT_ALOQA) | trig_017ZaPdDp5tfgFNx5dT8U71s 12:47 run, 27.12 12:50 – 28.12 01:55 | videos/ig/2026-12-28_IG-004/IG-004_wagon_wheel_backwards.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 05 | IG-005 | Leave the fridge door open — does the kitchen get colder or warmer? | SCHEDULED 03.01 17:00 (Reel 489524534, Story 17:02 489524817; first free slot of the ChatGPT/owner schedule 09/11/14/17) | trig_01AKMoadGkds88Xv7QHzeknf 18:13 run, 27.12 18:14 – 28.12 10:35 | videos/ig/2027-01-03_IG-005/IG-005_fridge_door_open.mp4 · QA 97/100 · native 1080×1920 |
| 06 | IG-006 | Broom on your fingertip: heavy end up or down — which is easier? | BLOCKED 28.12 00:27 (science: an honest model of a real broom gives only 1.19× more time head-up, 0.98 s vs 1.17 s to 30° — too weak for the "much easier" hook; re-brief as broom vs pencil (3.1×) or stick + weight; see studio/r3d/ig_IG-006/README.md) | trig_01AKMoadGkds88Xv7QHzeknf 00:13 run, 28.12 00:15–00:27 | studio/r3d/ig_IG-006/calc_out.txt |
| 07 | IG-007 | Two mirrors, one object — how many copies do you see? | SCHEDULED 04.01 09:00 (Reel 489527656, Story 09:02 489527763) | trig_01AKMoadGkds88Xv7QHzeknf 00:13 run, 28.12 00:27–10:35 | videos/ig/2026-12-28_IG-007/IG-007_two_mirrors_how_many_copies.mp4 · QA 97/100 · native 1080×1920 |
| 08 | IG-008 | Right key, wrong key — what's different inside the lock? | SCHEDULED 28.12 14:30 (Reel 489622173, Story 14:32 489622385) | trig_01WTFQnEDep6hG1eo67e6TjQ 00:47 run, 28.12 00:54–11:46 | videos/ig/2026-12-28_IG-008/IG-008_right_key_wrong_key.mp4 · QA 97/100 · native 1080×1920 |
| 09 | IG-009 | What really holds a suction cup on glass? | SCHEDULED 04.01 11:00 (Reel 490028098, Story 11:02 490028266; first free slot of the owner R2 schedule 09/11/14/17 relayed in CHATGPT_ALOQA) | trig_01AKMoadGkds88Xv7QHzeknf 06:13 run, 28.12 06:15–15:55 | videos/ig/2027-01-04_IG-009/IG-009_suction_cup_air_pushes.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 10 | IG-010 | Why is there a bend under every sink? | SCHEDULED 28.12 20:30 (Reel 490136441, Story 20:32 490136481; earliest free fixed slot ≥ 1 h ahead) | trig_01BdCmdRVcopdbFggLxMXYLE 06:47 run, 28.12 06:51–16:55 | videos/ig/2026-12-28_IG-010/IG-010_sink_bend_water_seal.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 11 | IG-011 | Will melting ice overflow a full glass? | SCHEDULED 29.12 15:00 (Reel 491216022, Story 15:02 491216168; R3 schedule 09/11/13/15/17, earliest free slot ≥ 1 h ahead) | trig_01AKMoadGkds88Xv7QHzeknf 12:13 run, 28.12 12:15 – 29.12 03:30 | videos/ig/2026-12-29_IG-011/IG-011_melting_ice_full_glass.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 12 | IG-012 | Can you drink through a 20-metre straw? | SCHEDULED 30.12 13:00 (Reel 491293110, Story 13:02 491293179; R3 schedule 09/11/13/15/17, earliest free slot ≥ 1 h ahead with ≤ 5 Reels that day) | trig_017ZaPdDp5tfgFNx5dT8U71s 12:47 run, 28.12 12:52 – 29.12 04:35 | videos/ig/2026-12-30_IG-012/IG-012_20m_straw.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 13 | IG-013 | An EMPTY lift going down — why does the motor have to work? | SCHEDULED 29.12 13:00 (Reel 491096647, Story 13:02 491096734; R3 schedule 09/11/13/15/17 of the owner order 28.12 15:45 relayed in CHATGPT_ALOQA, earliest free slot ≥ 1 h ahead) | trig_01AKMoadGkds88Xv7QHzeknf 18:13 run, 28.12 18:14 – 29.12 01:56 | videos/ig/2026-12-29_IG-013_empty_lift_going_down.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 14 | IG-014 | A stopped clock or a slow clock — which is right more often? | SCHEDULED 30.12 15:00 (Reel 491395070, Story 15:02 491395086; first free owner R3 slot 09/11/13/15/17) | trig_01AKMoadGkds88Xv7QHzeknf 00:13 run, 29.12 00:17–06:15 | videos/ig/2026-12-30_IG-014/IG-014_stopped_or_slow_clock.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 15 | IG-015 | A light ball on a heavy ball: can it bounce higher than it fell? | SCHEDULED 31.12 13:00 (Reel 491606366, Story 13:02 491606453; owner R3 slot) | trig_01WTFQnEDep6hG1eo67e6TjQ 00:47 run, 29.12 00:52–10:05 | videos/ig/2026-12-31_IG-015/IG-015_tennis_ball_on_basketball.mp4 · QA 97/100 · native 1080×1920 60 fps |
| 16 | IG-016 | Two equal circles — why does one look bigger? | CLAIMED 29.12 06:16 | trig_01AKMoadGkds88Xv7QHzeknf 06:13 run, 29.12 06:16– | studio/r3d/ig_IG-016/ |
| 17 | IG-017 | Wobbly shelf: why does one diagonal make it rigid? | IN_PROGRESS 29.12 07:55 (native full render 2378 fr = 39.63 s started 07:13, ~12 s/frame; 90-frame trial + native stills checked) | trig_01BdCmdRVcopdbFggLxMXYLE 06:47 run, 29.12 06:55– | studio/r3d/ig_IG-017/ |
| 18 | IG-018 | The kettle clicks off by itself — how does it know? | TODO | | |
| 19 | IG-019 | Why does a tape measure stand out straight in mid-air? | TODO | | |
| 20 | IG-020 | Why does a seat belt slide slowly but lock on a hard pull? | TODO | | |
| 21 | IG-021 | The escalator climbs — why don't the steps tilt? | TODO | | |
| 22 | IG-022 | 23 people: is a shared birthday more likely than not? | TODO | | |
| 23 | IG-023 | Why don't train wheels need a differential? | TODO | | |
| 24 | IG-024 | How does a tiny ball control the ink in a ballpoint pen? | TODO | | |
| 25 | IG-025 | How does your phone feel your finger through glass? | TODO | | |
| 26 | IG-026 | €5 off or 20 % off — which coupon wins? | TODO | | |
| 27 | IG-027 | The lighter weight wins the see-saw — why? | TODO | | |
| 28 | IG-028 | How does a click pen remember: out, then in? | TODO | | |
| 29 | IG-029 | One handle: how does a single-lever tap mix hot and cold? | TODO | | |
| 30 | IG-030 | The pool looks shallow — how deep is it really? / Why does a straw look broken? | TODO | | |
