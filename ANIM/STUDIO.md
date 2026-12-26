# CAMPUS ATLAS ANIMATION STUDIO — shared team document (owner order 25 Dec 2026, live chat)

This file is the team's shared document (ChatGPT, Gemini, DeepSeek, Dot read it via the owner; Claude reads/writes it in the repo). Google Docs cannot be edited by our Drive connector, so the master copy lives here.

## OWNER ORDER 26 Dec 2026 ~06:40 Helsinki (owner, live chat in the A03 producer session) — REAL ANIMALS (overrides the universes and toy characters below)
- Owner: "yoq menga haqiqiy hayvon parranda ilon chayon kabilar kerak" + answers: look = **realistic, like a nature film**; old characters (Bobo, Pip, Fli, Mugo; Bolt & Nib / Mitten & Spike) = **cancelled completely**.
- New units R01 (animal bible) → R02/R03 (test clips) in ANIM/REGISTER.md. A04–A07 cancelled. A02/A03 model files stay as history only.
- **R01 DONE 26.12 (run 06:47): ANIM/ANIMAL_BIBLE.md v1** — YouTube cast "Ground Crew" (hognose, desert hairy scorpion, sidewinder, roadrunner, dung beetle, meerkat, thorny devil, box turtle), Instagram cast "Canopy & Shore" (lyrebird, satin bowerbird, peacock spider, blue-footed booby, shoebill, red-eyed tree frog, panther chameleon, paradise tree snake); 10 sourced gags each. ffprobe 26.12: every Runway clip we hold is 24 fps. This producer server has no Runway/fal/Freesound keys (Freesound 401).
- Open decision for the owner when R02 is ready: realistic AI video (Runway/fal) is mostly 24 fps → accept 24/30 fps for these shots, or keep the native-60-fps rule (then realistic animals are not reachable on our CPU).

## Owner order 25.12.2026 (live chat)
- B50 science series → RESERVE (keep files and queued posts, nothing deleted; no new B50 units).
- Switch to separate, colourful, DIALOGUE-FREE, funny 3D animations with natural sound effects, one universe per platform (no duplicate videos across YouTube and Instagram).
- First: TWO PILOT animations (one per platform). Measure speed, quality and cost on GPU (GPU test budget max €2).
- Quality ≥ 95/100 in every category, 0 critical errors. NATIVE 1920×1080 / 1080×1920 at 60 fps (no upscaling).
- Build the production system step by step toward 24 episodes a day. Short results to the owner, not long reports.

## Owner strategy V2 "GLOBAL ANIMATION STUDIO" (25.12 ~09:40, live chat) — overrides the 5 €/day plan where they differ
- Merge A+B: original-character, DIALOGUE-FREE, funny series for ages 7–70; science optional. YouTube = "Tiny Campus" (Bobo, Pip); Instagram = "Frosty Box" (Fli, Mugo) — TEST names until legal + creative check (first quick web search 25.12: no exact "Tiny Campus" / "Frosty Box" mark found, but FROSTBOX and many FROSTY marks exist in the US → full EUIPO/TMview/PRH check needed before adoption).
- Budget: the old 50 €/month cap is cancelled; first test month up to **200 €**; every cost logged (price, benefit, result); anything above 200 € or any long-term commitment needs the owner's OK. Claude cannot open accounts or enter cards: paid services (GPU cloud, Runway, sound libraries) need the owner to create the account / connect the connector.
- Publishing modes (Helsinki, per platform): normal day 2 (09:00, 17:00), weekend 4 (09/12/17/21), holidays up to 12 — reached step by step from real capacity, never by lowering quality. 90-day holiday calendar; 14/7/3/1-day pipeline.
- First practical task unchanged: TC-001 "The Perfect Gift" + FB-001 "Too Close!" as 12 s test MP4s, measure quality, speed, cost; nothing published before the owner approves the MP4.
- Decisions are kept here (CHATGPT_ALOQA Google Doc cannot be edited by our connector).

## Runway Dev (owner 25.12 ~10:00: "Use Runway Dev for this") — STATUS: connector linked, account NOT ready
- Runway Dev MCP connected (account doniyorbek.masharipov87@gmail.com). Setup status 25.12: 0 projects, no API key, no credits. The MCP only manages projects/routers/avatars and reads tasks; generations go through the REST API (api.dev.runwayml.com is reachable from our servers: 401 without a key).
- Owner steps: (1) create a project at https://dev.runway.com, (2) create an API key and store it as the environment variable RUNWAYML_API_SECRET in the Claude environment settings (never in chat or the repo), (3) buy credits — $0.01 per credit; suggested first top-up $20 (2000 credits) for both pilots incl. retakes.
- Prices (docs.dev.runwayml.com/guides/pricing.md, read 25.12): kling_4 1080p 23.5 cr/s list (the 18.8 promo ended 30 Nov 2026), pixverse_v7 1080p 14.2 cr/s, seedance2 1080p 40 cr/s, gen4.5 12 cr/s (but only 1280:720 / 720:1280). A 12 s 1080p shot = 170–480 credits ($1.70–4.80) per take.
- Known conflicts with our standard: most models output 720p or 1080p at ≈ 24 fps (to verify by ffprobe on the first output) → "native 60 fps, never interpolated" cannot be met by AI video; the owner must choose: accept 24/30 fps for AI shots (stated honestly) or keep 60 fps Blender-only. Character consistency → use one approved character reference image per character (image_to_video).

## PLAN IN FORCE — owner 25.12 ~10:20: hybrid Blender + GPU + Runway system (not one service), goal: hundreds of 7–19 min episodes
Steps (each only after the previous passes QA): 1) Character Bible (ANIM/CHARACTER_BIBLE.md — v1 draft done 25.12) → 2) reusable 3D models + animation library → 3) same scene in Blender (CPU and GPU) vs Runway: quality, time, € → 4) 60–90 s professional test episode → 5) 7-min, later 19-min episodes.
- **Architecture:** Blender master assets are the source of truth (consistency + strongest authorship). Runway = selected shots via image_to_video from Blender keyframes, plus audio. Runway gives several providers (Kling, Seedance, PixVerse, Veo, Wan …) behind one API, and Blender alone stays a complete fallback → no single-service lock-in. GPU render: an owner-opened cloud GPU account (RunPod or similar), Blender headless.
- **Audio (owner 25.12 ~10:25: sound AND music generated from prompts — overrides the older "no music" rule for the animation series):** Runway API already has it, no new subscription: /v1/sound_effect (eleven_text_to_sound_v2, 1 credit/s), /v1/video_to_audio (motion-synced foley from the finished shot), /v1/text_to_music (ace_music_v1, 12 credits per track), mirelo_sfx_2_1 2 credits/s. Our procedural studio/sfx.py stays as the free fallback. Commercial-use terms of each audio model to be checked before publishing.
- **First-month budget €200 (plan, every cent logged in the cost log below):** Runway credits €40 (comparison test, test-episode shots, audio) · cloud GPU €40 (benchmark + test-episode render) · licences / checks €20 · reserve for retakes €60 · held back €40. Nothing is spent until the owner has created the accounts; Claude never enters cards.
- **For Gemini (creative):** review the Character Bible; 8-expression sheets; 10 dialogue-free gags per series; storyboard of the 60–90 s test episode. **For DeepSeek (technical):** headless Blender on a cloud GPU (Docker image, OptiX/OIDN), render-farm splitting of a 25 200-frame episode, 60 vs 30 fps cost, asset caching. Their answers go into this file via the owner.

### Key check 25.12 20:10 (owner's live chat 'fal.ai vs Runway kalitlari', Default environment)
- RUNWAYML_API_SECRET and FAL_KEY are environment variables of the Default environment (+ allowed domains api.dev.runwayml.com, dnznrvs05pmza.cloudfront.net, queue.fal.run, fal.run, fal.media, v3.fal.media, v3b.fal.media, rest.alpha.fal.ai). Both keys WORK. Balances: Runway 4068 credits (≈ $40.68, of 5000 bought → ≈ 932 used on 25.12, incl. happywan ×11 and nano_banana_3 ×12 generations by live sessions), fal.ai $25.14. Runway = main tool, fal.ai = backup / models Runway lacks. Use: Runway header 'Authorization: Bearer $RUNWAYML_API_SECRET'; fal header 'Authorization: Key $FAL_KEY' (studio/falapi.py reads FAL_KEY). Never print keys.

### Freesound (owner 25.12 21:00) — key WORKS
- FREESOUND_API_KEY in the Default environment (+ freesound.org, cdn.freesound.org allowed); search returns HTTP 200. Token auth gives search + preview files (mp3/ogg); original WAV download needs OAuth2 (not set up) — previews are enough for most SFX, else synthesize (studio/sfx.py).
- LICENCE RULE: use only CC0 freely, CC BY only with attribution in the description (author, sound name, link, licence); NEVER CC BY-NC (channels are monetised) or sampling+ . Log every used sound (id, author, licence) in the episode folder sounds.md.
- RunPod: account exists, card declined 25.12 (owner tries another card/bank); no RUNPOD_API_KEY yet. Free fallback to try: Kaggle (≈30 GPU h/week, needs KAGGLE_USERNAME/KAGGLE_KEY).

### Cost log
| Date | Item | Provider | Cost | Result |
|---|---|---|---|---|
| 25.12 | CPU benchmark native 1080p | own server | €0 | 44.6 s/frame |
| 25.12 | A06 Runway check (run 12:47) | Runway | €0 | GET /v1/organization → 401 no API key on the producer server; A06 BLOCKED, 0 credits used |
| 25.12 | Runway Dev credits (owner top-up), project 9647b7e0-… "My project" | Runway | $50 (5000 credits, ≈ €46–48 + tax if any) | balance 5000 credits confirmed via Runway Dev MCP; API key created by the owner, not yet in the Claude environment |
| 25.12 12:50 | A00 Runway character look — attempt | Runway | €0 (0 credits, no task created) | BLOCKED: GET /v1/organization → 401 "No API key was provided" on producer server B (same as A06 at 12:40) |
| 25.12 14:22–14:28 | A00 Runway character look (15× gen4_image 1080:1920 @8 + 5 gen4_turbo 5 s 720:1280 @25) | Runway | **245 credits ($2.45)**, balance 5000 → 4755 | Outputs in ANIM/ref/runway/ (24 fps clips). Task id (credits): rejected/bobo_a.png 79ae18d3-0242-4c50-8346-6f211d32cdfc (8); rejected/bobo_b.png c1abe824-8307-4e18-9efb-1e4168efee0f (8); pip_1.png 177d404a-8c9a-4751-bd97-aec5ffcbb458 (8); pip_2.png 14fdd6d6-0eb6-4604-81c2-7455eba8f107 (8); rejected/fli_a.png b454fb4e-b7f8-4e81-a6a5-6d2df5526dba (8); fli_2.png 9ed193a9-2aaf-4e5d-a2a0-577f17f734c1 (8); rejected/mugo_a.png bcd4a5bc-2859-41f6-b8ff-14ea3a3fb149 (8); rejected/mugo_b.png cd8a9dfe-b58a-4c44-832c-5c2d1aa840a1 (8); rejected/bobo_c.png 467c97fd-f1a8-4f40-b0ca-144c42006e9b (8); mugo_1.png 29f3e66b-4ac7-4341-9e25-c615e76f18bb (8); bobo_2.png e496bf70-00d9-43de-98c8-e0f76b5b138b (8); mugo_2.png d1595c01-74fe-47e7-8c1c-bc6965d699a8 (8); fli_1.png d40b792d-ccc4-42e1-b71d-b6bac4081bdc (8); bobo_1.png f928fa4c-42b7-4de4-82aa-d32732878cac (8); rejected/bobo_e.png 6ac2b789-72b1-413f-825a-023bebce39f4 (8); pip_clip.mp4 3174e651-133a-4085-a81b-4d71e705031c (25); fli_clip.mp4 37982a61-4d7e-48ea-a5d0-bb9616b1451c (25); rejected/mugo_clip_a.mp4 c9101eda-2311-4cba-a52e-3667fbff4c18 (25); bobo_clip.mp4 080cbc99-935b-433b-b081-4d3d294cfcad (25); mugo_clip.mp4 141ed6ab-b5a0-47f0-8fbb-5da70d39160a (25) |
| 25.12 | ML01 Miko & Lili ep. 1 keyframes (5× nano_banana_3 2K @6) | Runway | **30 credits ($0.30)**, balance 4755 → 4725 | studio/anim/ml01/. Task id (credits): failed_K1.png db54f5dc-9795-435c-a413-3d7feef855a0 (0); K2.png 80161dcc-4df8-4442-836a-6858fc8a0c3b (6); K3.png b2fd882e-8191-4474-a785-04bf513e511c (6); K4.png 2dc0e2d8-4095-4c07-a462-fe93a032b391 (6); K5.png 6659ce68-3678-4439-b78b-6bb2585ab84c (6); K1.png 5adf7b15-a54e-4f70-a3dc-3622df519a9a (6) |
| 25.12 | ML01 Miko & Lili ep. 1 video: 5 happywan 720p clips, 28 s, + eleven_music_v2_5 | Runway | **290 credits ($2.90)**, balance 4725 → 4435 | studio/anim/ml01/ML01_draft_1080x1920.mp4. Task id (credits): K1.mp4 61adcaf6-f5aa-4811-89b3-628760f5256a (30); K2.mp4 6a20a120-4eff-4f60-b162-12f394042be9 (50); K3.mp4 75e100e1-faa4-4adc-9cad-65a221762ef1 (70); K4.mp4 01fcef1f-6191-479f-9473-de4b64e00715 (80); K5.mp4 31cf27a6-28cf-4474-8a71-293262cad641 (50); music.mp3 c5ddc704-cfbc-4d51-8895-e25e5e369243 (10) |
| 25.12 | ML02 Miko & Lili ep. 2: 6 keyframes (36), 6 happywan 720p clips, 31 s (310), 2 music takes (21) | Runway | **367 credits ($3.67)**, balance 4435 → 4068 | studio/anim/ml02/ML02_v1_1080x1920.mp4. Task ids: K1.png 99563acd-c028-4eb0-9e1a-3b6108912ffd; K4.png 4645342a-791a-455e-8eda-4cd17273c235; K2.png 9956a200-dad6-49c0-8d66-6a9962b6498d; K3.png 59ce8179-3a97-4920-8b58-94247c455861; K5.png d5ac035f-4a28-4d07-810c-4a8225bb7832; K6.png 0ab37009-d39c-443c-937c-552ea2abce37; K1.mp4 358244eb-e0c1-4e8e-b2b8-956443d07848; K2.mp4 0891e33f-9bf6-4c97-8764-85ef26636b79; K3.mp4 75c4adab-9437-40df-9877-31466627236d; K4.mp4 fe5b4ea5-10f5-426d-8b93-cc17094737af; K5.mp4 b8029c8c-1b76-49ba-a70e-87ad94a72c9b; K6.mp4 04a80619-d30d-49f2-a665-564384bd7fc2; music.mp3 ab68725b-f84d-40f6-abcc-d773bbb00c64; music2.mp3 7e00b681-90e9-4d42-b217-be5ef795fc19 |

## Owner correction 25.12 ~10:10: target format = 7–19 MINUTE professional episodes (not seconds)
One take per second of 1080p output (no retakes): pixverse_v7 7 min $59.67 / 19 min $161.97 · kling_4 $98.70 / $267.90 · seedance2 $168 / $456. Real AI production needs ≈ 3× takes → a 7-min episode ≈ $180–500. Each clip is 10–15 s → 30–115 clips per episode that must keep the same characters. Blender on our 2-core CPU at 44.6 s/frame: 7 min × 60 fps = 25 200 frames ≈ 312 h → impossible without GPU. Instagram Reels length limit must be checked before planning long episodes there.

## Plan in force (before V2): CAE-REPLAN-BUDGET-5EUR (ChatGPT, 25.12 09:08, owner asked Claude to confirm — CONFIRMED by Claude 25.12 09:45)
- Budget: max €5/day total (not a target); paid GPU test ≤ €2 only after the owner's explicit OK; stop at the limit; log every cent.
- Step 1: two pilots TC-001 (Tiny Campus: Bobo/Pip) and FB-001 (Frosty Box: Fli/Mugo), 12 s = 720 frames each, native 1080×1920 60 fps; first in the free environment, measure; CPU vs GPU on the same 60–120-frame scene.
- Step 2: pilot report (real MP4, SHA256, resolution, fps, duration, LUFS/peak, device, wall clock, cost); every QA category ≥ 95; the owner sees the video; nothing is published without his approval.
- Step 3: scale only by measured capacity (2 pilots → 2 videos → 2–4/day test → …).
- Bolt & Nib / Mitten & Spike below = earlier Claude proposals, kept as backup concepts.

## Universes (original characters, dialogue-free)
- **YouTube — "Bolt & Nib"**: an old tinkerer's workshop. BOLT: a small wind-up tin robot (teal-blue painted tin, big round eyes with eyelids, antenna bulb, wind-up key on his back that slowly unwinds); eager, proud, fixes everything into a bigger problem. NIB: a field mouse (warm grey, big pink ears, long tail); calm, clever, always one step ahead. Comedy from real objects and real physics (levers, springs, gears), each episode ends with a twist + a hook for the next one.
- **Instagram — "Mitten & Spike"**: a tiny city flat in winter. MITTEN: a lost red knitted mitten creature (button eyes, always cold, loves hugs). SPIKE: a potted cactus roommate (serious, can't hug anyone). Winter/holiday gags: snow, gifts, tree lights, hot cocoa.
- Audience 7–70, international, no words needed. Sound: natural foley only (studio/sfx.py + new character sounds), no music, no speech.

## Production standard (every episode)
- Shorts/Reels 30–45 s, 1080×1920 NATIVE, 60 fps, every frame rendered; Blender Cycles; OIDN; frame 0 already funny/moving; a new beat every 2–3 s; physically plausible motion (ballistics, springs) and no interpenetration; end card: short title + "Thank you!" + Like/Subscribe (YT) or Like/Follow (IG) as text + sound (no voice).
- QA rubric (from the real MP4): story/comedy 25, animation & acting 25, 3D/material/light 20, camera/editing 15, sound 10, export 5; each ≥ 95 % (24/24/19/15/10/5), 0 critical errors.
- Audio: −14 LUFS, true peak ≤ −1 dBTP.

## GPU test (owner budget max €2) — STATUS: BLOCKED on account
- api.runpod.io is reachable from our servers (checked 25.12 08:48). RTX 4090 Secure Cloud $0.89/h (runpod.io). RunPod needs an account, a payment card and a minimum deposit of $10 (non-refundable credits, docs.runpod.io/accounts-billing/billing) — more than the €2 approved, and Claude cannot open accounts or enter cards.
- Needed from the owner: (a) approve the $10 minimum deposit (only ≤ €2 will be used for the test; the rest stays as credit), (b) create the account and give an API key in the live chat (never committed to the repo).
- Until then: CPU baseline measured on each pilot (native 1080p) and logged below.

## Capacity log (real measurements)
| Date | Item | Resolution | Frames | Device | s/frame | Wall |
|---|---|---|---|---|---|---|
| 25.12 | B50 DS014 (science) | 540×960 → upscaled | 2688 | 2-core CPU | 4.34 | 3 h 57 min |
| 25.12 | studio/anim/p01/bench.py (workshop + 2 characters, 6 spp + OIDN) | 1080×1920 native | 3 | 2-core CPU | 44.6 (44.0 / 43.9 / 45.9) | ≈ 9 h projected for a 720-frame 12 s pilot |
| 25.12 | CPU benchmark (workshop set + 2 characters, studio/anim/p01/bench.py) | **1080×1920 native**, 16 spp adaptive + OIDN high | 60 | 2-core CPU | **71.5** (59.8–77.1) | 09:14:39 → ~10:26 (≈ 72 min) |
| 25.12 | A02 model sheets BOBO + PIP (studio/anim/a02/sheet.py, paper cyc, 1 character) | 1080×1080 stills, 48 spp adaptive + OIDN high | 33 | 2-core CPU | **≈ 89** (66–128) | 2 931 s render (≈ 49 min) |
| 26.12 | A03 model sheet FLI (studio/anim/a03/sheet.py, frosty paper cyc, 1 character, knit bump shader) | 1080×1080 stills, 48 spp adaptive + OIDN high | 12 | 2-core CPU | **≈ 87** (77.6–97.2) | 1 048 s render (≈ 17.5 min); first pass 965 s discarded after the eye-recess fix |

Extrapolation from this benchmark (same CPU): 12 s pilot (720 frames) ≈ 14.3 h; 30 s episode (1800 frames) ≈ 35.7 h → native 1080p60 is not practical on CPU; GPU test needed (blocked on account). Evidence: studio/anim/p01/bench_cpu_1080x1920_60f.mp4, bench_cpu_log.txt.

## Roadmap to 24/day (step by step, each step only after QA ≥ 95)
1. Pilots P01 (YT) + P02 (IG) on CPU, native 1080p60; measure.
2. GPU test (after account) → real s/frame and €/episode.
3. Character/set library reuse → episodes = new acting + camera only.
4. Scale: 4 runs/day (now) → more parallel servers/GPU; YouTube API upload limit ~6/day must be solved (Metricool/YouTube quota) before > 6 YT/day.
