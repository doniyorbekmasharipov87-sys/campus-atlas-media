# CAE-B50 production register — ⏸ RESERVE since owner order 25 Dec 2026 ~08:45 (no new units; TODO rows stay for later)

# (owner order 24 Dec 2026 ~06:10: 4 videos a day, 24/7, may run into January, quality never lowered)

Source: batch/B50/MASTER_PACK.md (copy of ChatGPT master doc 1LnklzGyTA4KfNuaMp-cGxVvpg2MlPnBBMzE3Aso2Ebk, read 24 Dec 06:10). The pack is a brief: verify every number and source yourself; fix anything wrong.

Rules for the producer runs (also in the task prompt):
- A run takes ONE unit: the first row with status TODO (in list order), or the next free part of a long video that is already IN_PROGRESS (parts first). Claim = set CLAIMED + Helsinki time + run time, commit and push BEFORE work. A CLAIMED/IN_PROGRESS unit older than 8 h with no new commit may be re-taken.
- Short = 40 s (30–45 s), one run. Long = 150 s, split into parts of ≤ 2400 frames (one part per run); the run that builds the scene does part 1, the last part's run does audio, QA and scheduling.
- Voice: free Edge TTS en-US-AndrewNeural — the owner chose AI voice in the live chat on 24 Dec 05:40, which overrides the pack's 'human VO only' line. AI label on.
- Render: shorts 540×960 internal → 1080×1920, longs 960×540 → 1920×1080, 6 spp + OIDN, native 60 fps (every frame rendered; upscaling stated honestly, never called native resolution).
- Status flow: TODO → CLAIMED → IN_PROGRESS → RENDERED → SCHEDULED (Metricool id) | BLOCKED (reason).
- Publishing: Instagram and YouTube Shorts each at most 2 a day (09:00, 17:00 Helsinki), next free slot from now, never on top of an existing post; longs YouTube 11:00, at least 3 days apart. Existing queued posts are frozen.

| # | ID | Platform | Format | Prio | Title | Status | Run / time | Output / Metricool id |
|---|---|---|---|---|---|---|---|---|
| 01 | DS002 | YouTube Shorts | 38.5s · 2310 frames | A | Zipper: Why don't the teeth fall apart? | SCHEDULED | owner live chat session, claimed 06:21, render 06:36→10:23 (3 h 47 min, ≈ 5.9 s/frame incl. 4 restarts), QA 97/100 | videos/youtube/b50_ds002_zipper.mp4 · Metricool 483843638 · YT 24 Dec 17:00 |
| 02 | DS018 | Instagram Reels | 40s · 2400 frames | A | Bicycle freehub: Why can your pedals stop while the wheel turns? | SCHEDULED | producer task trig_01WTFQnEDep6hG1eo67e6TjQ, rendered 06:57–09:20; owner 24 Dec 09:45: publish v1 as is, NO rework — apply the review lessons to the next videos (PLAYBOOK banner) | Metricool post uuid 8082127104810502785 · IG Reel 24 Dec 17:00 · videos/2026-12-24_b50_ds018_freehub.mp4 |
| 03 | DS007 | YouTube Shorts | 40s · 2400 frames | A | Two books that refuse to separate | SCHEDULED | producer task trig_01BdCmdRVcopdbFggLxMXYLE (06:47 run), claimed 24 Dec 06:52, rendered 07:15–10:18, scheduled 24 Dec 10:33 Helsinki | videos/2026-12-24_r3d_b50_ds007_interleaved_books.mp4 · Metricool 483850977 · YouTube Short 25 Dec 17:00 · QA 97/100 |
| 04 | DS025 | Instagram Reels | 43.2s · 2592 frames | A | Why your washing machine doesn't shake itself apart | SCHEDULED | producer task trig_017ZaPdDp5tfgFNx5dT8U71s (12:47 run), claimed 24 Dec 12:50, render 13:24→22:25 (9 h 01 min incl. 495 re-rendered frames, 10.5 s/frame), QA 97/100, scheduled 22:30 | videos/2026-12-24_r3d_b50_ds025_washer_balance_ring.mp4 · Metricool 484765734 · IG Reel 25 Dec 17:00 |
| 05 | DS004 | YouTube Shorts | 42.4s · 2544 frames | A | How noise-cancelling headphones make sound disappear | SCHEDULED | producer task trig_01X4bY4jmmABRkTXEoQSF4Wh (18:47 run), claimed 24 Dec 18:51, rendered 19:14→22:58 (3 h 43 min, 5.27 s/frame), QA 97/100, scheduled 24 Dec 23:12 Helsinki | videos/2026-12-24_r3d_b50_ds004_noise_cancelling.mp4 · Metricool 484808946 · YouTube Short 26 Dec 17:00 |
| 06 | DS014 | Instagram Reels | 44.8s · 2688 frames | A | Why a fast camera shutter is a moving slit | SCHEDULED | producer task trig_01WTFQnEDep6hG1eo67e6TjQ (00:47 run), claimed 25 Dec 00:51, render 01:13→05:10 (3 h 57 min, 3247 frame renders incl. 816 re-rendered, 4.34 s/frame), QA 97/100, scheduled 25 Dec 05:14 Helsinki | videos/2026-12-25_r3d_b50_ds014_focal_plane_shutter.mp4 · Metricool 485104042 (uuid 1886383739592000828) · IG Reel 26 Dec 17:00 |
| 07 | DS001 | YouTube Shorts | 39s · 2340 frames | A | Why a falling chain rises above its cup | RENDERED (RESERVE) | producer task trig_01BdCmdRVcopdbFggLxMXYLE (06:47 run), claimed 25 Dec 06:51, render 07:13→12:46 (5 h 33 min incl. 524 re-rendered frames, 6.97 s/frame render), QA 97/100; NOT scheduled: owner order 25 Dec 08:45 puts B50 in reserve (first free YT slot would be 27 Dec 09:00) | videos/2026-12-25_r3d_b50_ds001_chain_fountain.mp4 · metadata studio/r3d/b50_ds001/metadata.md |
| 08 | DS043 | Instagram Reels | 40s · 2400 frames | A | A filter that turns light black | TODO | | |
| 09 | DS028 | YouTube Shorts | 40s · 2400 frames | A | How a phone senses your finger through glass | TODO | | |
| 10 | DS023 | Instagram Reels | 40s · 2400 frames | A | The metal strip that bends when heated | TODO | | |
| 11 | DS032 | YouTube Shorts | 40s · 2400 frames | A | Why a tiny coil can move a steel pin | TODO | | |
| 12 | DS009 | Instagram Reels | 40s · 2400 frames | A | A liquid that resists a sudden impact | TODO | | |
| 13 | DS003 | YouTube Long | 150s · 9000 frames (parts ≤2400 fr) | A | How escalator steps stay level | TODO | | |
| 14 | DS008 | YouTube Shorts | 40s · 2400 frames | B | How a microwave heats food without a flame | TODO | | |
| 15 | DS012 | Instagram Reels | 40s · 2400 frames | A | A metal that remembers its shape | TODO | | |
| 16 | DS026 | YouTube Shorts | 40s · 2400 frames | A | Why a speaker cone moves with electricity | TODO | | |
| 17 | DS037 | Instagram Reels | 40s · 2400 frames | A | A pipe that moves heat with no pump | TODO | | |
| 18 | DS019 | YouTube Shorts | 40s · 2400 frames | B | Why a pressure cooker has a steam valve | TODO | | |
| 19 | DS016 | Instagram Reels | 40s · 2400 frames | A | Two equal circles that look different | TODO | | |
| 20 | DS015 | YouTube Shorts | 40s · 2400 frames | A | Why a hot road can look wet | TODO | | |
| 21 | DS021 | Instagram Reels | 40s · 2400 frames | B | What makes a stapler reset itself? | TODO | | |
| 22 | DS013 | YouTube Shorts | 40s · 2400 frames | A | The tiny crystal that keeps time | TODO | | |
| 23 | DS005 | Instagram Reels | 40s · 2400 frames | B | Why ABS repeatedly releases the brake | TODO | | |
| 24 | DS006 | YouTube Shorts | 40s · 2400 frames | A | The spark made by a tiny crystal | TODO | | |
| 25 | DS010 | Instagram Reels | 40s · 2400 frames | B | How a smart ring sees your pulse | TODO | | |
| 26 | DS027 | YouTube Shorts | 40s · 2400 frames | A | How a hard drive head floats above a spinning disk | TODO | | |
| 27 | DS024 | YouTube Long | 150s · 9000 frames (parts ≤2400 fr) | A | Can a fridge warm the room while cooling food? | TODO | | |
| 28 | DS030 | YouTube Long | 150s · 9000 frames (parts ≤2400 fr) | B | The elevator safety mechanism independent of motor power | TODO | | |
| 29 | DS031 | YouTube Long | 150s · 9000 frames (parts ≤2400 fr) | A | Why wind turbine blades turn even while the rotor spins | TODO | | |
| 30 | DS011 | Instagram Reels | 40s · 2400 frames | A | Why water spins faster near a drain | TODO | | |
| 31 | DS020 | YouTube Shorts | 40s · 2400 frames | A | Why different LEDs make different colors | TODO | | |
| 32 | DS035 | Instagram Reels | 40s · 2400 frames | B | How a capacitor stores energy between plates | TODO | | |
| 33 | DS036 | YouTube Shorts | 40s · 2400 frames | B | How a transformer changes voltage without connecting wires | TODO | | |
| 34 | DS040 | Instagram Reels | 40s · 2400 frames | A | The ball that curves only on a rotating floor | TODO | | |
| 35 | DS042 | YouTube Shorts | 40s · 2400 frames | A | Why a prism separates white light | TODO | | |
| 36 | DS044 | Instagram Reels | 40s · 2400 frames | B | Two different metals that measure temperature | TODO | | |
| 37 | DS045 | YouTube Shorts | 40s · 2400 frames | B | A crystal that moves when voltage is applied | TODO | | |
| 38 | DS047 | Instagram Reels | 40s · 2400 frames | A | Why an almost-air material slows heat | TODO | | |
| 39 | DS048 | YouTube Shorts | 40s · 2400 frames | A | Why carbon fibre can be strong in one direction | TODO | | |
| 40 | DS017 | Instagram Reels | 40s · 2400 frames | B | The tiny pin that controls a heavy door | TODO | | |
| 41 | O01 | YouTube Shorts | 40s · 2400 frames | A | Why a tape measure stands out without bending | TODO | | |
| 42 | O02 | Instagram Reels | 40s · 2400 frames | A | How a click pen remembers its last position | TODO | | |
| 43 | O03 | YouTube Shorts | 40s · 2400 frames | A | Why a suction cup grips glass without glue | TODO | | |
| 44 | O04 | Instagram Reels | 40s · 2400 frames | A | How a toilet tank knows when to stop filling | TODO | | |
| 45 | O05 | YouTube Shorts | 40s · 2400 frames | A | Why a thermos can keep ice cold and tea warm | TODO | | |
| 46 | O06 | YouTube Long | 150s · 9000 frames (parts ≤2400 fr) | A | How train wheels steer around a curve on one rigid axle | TODO | | |
| 47 | O07 | Instagram Reels | 40s · 2400 frames | A | Why tempered glass resists small surface cracks | TODO | | |
| 48 | O08 | YouTube Long | 150s · 9000 frames (parts ≤2400 fr) | A | How three jaws center a drill bit automatically | TODO | | |
| 49 | O09 | YouTube Shorts | 40s · 2400 frames | A | Why an upside-down bottle glugs | TODO | | |
| 50 | O10 | Instagram Reels | 40s · 2400 frames | A | How one sliding ring opens an entire umbrella | TODO | | |
