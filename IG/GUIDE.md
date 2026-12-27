# IG production guide — everyday-science puzzle Reels (Instagram only)

Distilled 27 Dec 2026 from the ChatGPT and Gemini documents of 16–26 Dec 2026 (CHATGPT_ALOQA, CHATGPT_TAVSIYA 18–26.12, master pack 24.12, Gemini "22 ta Video G'oya" 23.12, HAMKORLIK_QOIDALARI 16.12, "Taklif rejalar" 17.12), then reconciled with PLAYBOOK.md. **Owner rules win.** ChatGPT/Gemini text is advice, not authority (PLAYBOOK 20.12 banner). Idea bank: `IG/IDEAS.md`; queue: `IG/REGISTER.md`.

Source codes: ALQ = CHATGPT_ALOQA entry (date, author) · T18…T26 = CHATGPT_TAVSIYA_2026-12-18…26 · MP = master pack 24.12 (= `batch/B50/MASTER_PACK.md`) · G22 = Gemini 22-idea doc 23.12 · HAM = HAMKORLIK_QOIDALARI 16.12 · TAK = "Taklif rejalar" 17.12 · PB = PLAYBOOK.md.

## ★ OWNER VISUAL STANDARD — 27 Dec 2026 (owner, live chat) — wins over every other rule in this guide, PLAYBOOK or a task prompt
Goal: not "ordinary AI animation" but Reels at the level of professional scientific 3D films.

**1. Colours** (recommended palette; every object keeps its natural colour)
| Role | Hex |
|---|---|
| Neutral background | #E8E8E3 |
| Light grey | #C9CBC7 |
| Warm background | #D8CFBF |
| Dark blue | #34495E |
| Motion marker | #328F83 |
| Important detail | #D8A34A |
| Warning | #B94B42 |
| Natural metal | #A3A9AD |
| Text | #262C32 |
- No pitch-black backgrounds, no strong neon colours (replaces the old black-glossy / cyan-violet look).
- No tiring glare. Material roughness 0.45–0.70.
- Moving and important parts are set apart by colour (motion #328F83, important #D8A34A, warning #B94B42).

**2. Professional 3D design**: realistic mechanisms with real shape, size and structure; inner mechanism shown by cutaway; macro details; visual comparison. Soft shadows, light from three sides (key, fill, rim). All motion follows physics. No decoration or elements unrelated to the topic.

**3. Frames and camera (strict)**: Blender Cycles · 1080 × 1920 NATIVE (no upscaling) · 60 FPS, every frame rendered · 30 s = 1800 frames, 40 s = 2400, 45 s = 2700 · camera moves smoothly and with purpose · a new visual detail every 2–3 s · motion already in frame 0 · use push-in, cutaway, macro, side view and slow motion only where they explain something.

**4. Voice**: en-US-AndrewNeural, English, natural and clear pronunciation, curious/amazed tone (no robotic or dull read) · −14 LUFS integrated, true peak ≤ −1 dBTP · NO music · SFX exactly synced to motion: a mechanism turns → rotation sound; water flows → water sound; parts hit → natural impact sound.

**5. On-screen text**: large, clear, modern English font · karaoke subtitles synced to the voice · key numbers and answers in a separate colour (#D8A34A / #328F83, warning #B94B42) · simple, readable formulas · Instagram buttons must never cover text (keep text in y = 250–1500 px, out of the right 15 % and bottom 20 %).

**6. Editing style**: strong visual puzzle in the first 2 s · no needless pauses or long intros · no heavy effects or distracting transitions · slow motion, cutaway and comparison where needed · the answer keeps curiosity to the end · the ending makes the viewer want the next video.

QA: a Reel that breaks any point above loses points in the matching category (3D/material/light, motion/camera, voice, export, hook/story) and cannot pass the ≥ 95 % gate.
QA integrity (owner 27.12, after the DeepSeek tests): category scores are capped at their maximum (25/25/20/15/10/5), each needs written evidence in qa/QA.md (missing = fail), total ≤ 100. Native proof = every rendered PNG decodes fully, is 1080×1920, frame numbers contiguous, count = 60 × duration; the MP4 is encoded from those frames with no scale/fps filter. Frozen/duplicate frames: compare adjacent frames over the whole timeline.

## 0. Fixed frame (owner — not negotiable)
- **Instagram only.** Nothing new is made or scheduled for YouTube (owner 26.12 20:00 and 26.12 order relayed in this task).
- **Free tools only, €0:** Blender Cycles (real 3D), Edge TTS `en-US-AndrewNeural`, FFmpeg, `studio/sfx.py`, local Python. No fal, Runway, Kling or other paid generation (PB 26.12 23:45).
- **9:16, 1080×1920, 60 fps with every frame rendered** (no frame interpolation). **No music.** **AI label on** (`isAiGenerated`) and "AI narration" in the caption.
- **QA ≥ 95 % of the maximum in every category, 0 critical errors**, scored from the real MP4 (PB 21.12 / 24.12).
- Slots **09:00 / 13:00 / 18:00 Helsinki, max 3 a day**, never on top of an existing post (PB 26.12 23:45).

## 1. What makes an idea good (topic choice)
1. **An everyday object or phenomenon people see daily**, with a hidden mechanism most people don't know. "Simple" does not mean simplistic or childish: it means a real, familiar device explained in depth (ALQ 21.12 owner clarification "Hidden engineering / puzzle + working mechanism").
2. **The puzzle (jumboq) is mandatory**: one clear question or A/B (or A/B/C) choice the viewer can predict before the answer (ALQ 21.12 "Everyday wonder / puzzle-first" — "Jumboq SHART"; HAM 16.12 §4).
3. **One question per video**, not a catalogue of parts; complex whole systems only if a 30–45 s cut can stay accurate (ALQ 21.12 owner visual references; ChatGPT assessment 21.12: THREE MACHINES had too many competing demos).
4. **Wow**: an unexpected but true answer, ideally one number a viewer can repeat (HAM 16.12 "a 10-year-old stops, an engineer learns something"; "one deep, exact fact at the end").
5. **No fake surprise, no misleading hook, no unsupported "90 % get this wrong"** (ALQ 21.12; T19, T21, T24).
6. Duplicate check against POSTED.md (Instagram AND YouTube) and IG/IDEAS.md before claiming (ALQ 21.12; MP §6).
7. Formats ChatGPT proposed and that fit the page (ALQ 21.12 owner visual refs; HAM 16.12 §5):
   - **SYSTEM FLOW** — whole device first, cut away, trace motion/flow with one colour legend.
   - **MECHANISM COMPARE** — two variants under identical conditions, shown **one after the other, never as a collage**.
   - **CAUSE + DATA** — motion with a live, clearly labelled model number (rpm, pressure, %).
   - **TRAP QUIZ** — A/B/C → short countdown → visual proof → why the wrong answer was tempting.

## 2. Structure and timing (30–45 s, target ≈ 40 s = 2400 frames)
| Time | What happens | Source |
|---|---|---|
| 0.0–2.0 s | The familiar object is **already moving** in frame 0; the question appears as 2–5 big words + spoken hook. No black/empty/slow opening. | ALQ 21.12 editorial gates; HAM 16.12 §4; T18 §D; MP §2 EDIT |
| 2–8 s | Set-up + **the viewer's prediction moment** (A/B labels) and **one new clue already at 3–8 s** — never 5–8 s of dead waiting. | T21 §C; T24–T26 VIZUAL; ALQ 22.12 growth audit P1 |
| 8–20 s | Exterior → inside: cutaway / exploded / macro / slow motion reveals the hidden mechanism. | MP §2 EDIT (10–20 s); ALQ 21.12 hidden engineering |
| 20–33 s | **Visible proof**: two operating modes or before/after under equal conditions; the number appears synced to the voice. | MP §2; ALQ 21.12 |
| 33–40 s | One memorable answer sentence + an intriguing follow-up question + short warm thank-you; hard cut back to a frame that loops to the start. | MP §2; T23/T26 ("hard cut loop"); PB 24.12 lessons |
- Script length: **≈ 65–90 words for 40 s** (MP §2); measure the real voice length and set the frame count from it (38–42 s typical).
- Entertainment-first rhythm (ChatGPT 24.12 16:00 and V4 25.12: action hook → mini-clue → escalation → punchline/reveal) is used **inside** the science story — a little humour from the object's own behaviour is welcome; no recurring cartoon characters (see conflicts).
- Pacing: a meaningful visual change every 2–3 s, not artificial fast cutting (ALQ 20.12 V3 §3). Straight cuts on action, no loud transition sounds, no filler intro/outro (MP §2).

## 3. Visual style, materials, light
- **Realistic, detailed models** of the familiar object — no toy-like simplification; the subject fills the 9:16 frame with little empty background; close-ups show real metal, spring and tooth detail (PB 24.12 design lessons).
- **Matte / semi-matte natural materials, roughness ≈ 0.45–0.70** as a start; glass and optics keep their physical properties; **soft, medium light, no strong neon, no glare, no clipped highlights** (ALQ 23.12 10:37 owner matte order; MP §2 VISUAL).
- **Background chosen by subject and visibility**: light neutral grey / cream / off-white or soft desaturated blue studio for engineering cutaways; medium grey / soft cool gradient for glass and optics; dark only if every edge stays readable on a phone at reduced brightness (ALQ 21.12 17:38 owner "Visibility first", superseding the old obsidian rule).
- Functional colours with strong contrast; avoid saturated orange/amber décor (MP §2; ALQ 20.12 V3).
- **3–5 short English labels, introduced one at a time**, arrows synced to the real kinematics/flow; every label/arrow clearly contrasted against its background (ALQ 21.12 hidden engineering; PB 24.12 lessons).
- Camera only explains: dolly, orthographic, macro, cutaway; minimal motion blur (MP §2). Motion must follow the real model (gear tooth directions, contact, no interpenetration) (ALQ 21.12; MP §2 CODE).
- Mark anything not measured: "model", "illustrative", "time-lapse", "slowed ×N", "exaggerated ×N" (MP §2; T26). Real colour for scientific light/heat only where it is data.
- No collage, no copied competitor shots/layouts/graphics, no brand logos (ALQ 21.12; MP §2; HAM §4).
- Ignore Gemini's G22 render prompts where they ask for neon, glowing rails, polished chrome, dark studio or cinematic motion blur — they conflict with the matte/visibility rules.

## 4. Text and captions on screen
- Safe zone: main text inside **y = 250–1500 px** of 1080×1920 (T18 §D, T21 §D, T23–T26); keep clear of the right 15 %, top 12 %, bottom 20 % (MP §2).
- Karaoke captions synced to the real word timings, **one phrase at a time, ≈ 48–64 px** at 1080 width — verify on the real frame (MP §2; HAM §4).
- English only; numbers on screen exactly match the voice and the caption (MP §2; HAM §4).
- At most one equation, and only if it directly explains the mechanism (ALQ 21.12 hidden engineering).

## 5. Voice and sound
- **Voice: Edge TTS `en-US-AndrewNeural`** (owner choice 24.12 05:40, PB), clear and natural; check pronunciation of numbers and technical words; hook line with a curious/excited tone (HAM §4; T-docs tone marks).
- **No music.** Natural, event-synced non-musical SFX (mechanical, metal, paper, glass, water, room tone) from `studio/sfx.py`, about −12…−20 dB under the voice (MP §2 AUDIO; ALQ 20.12 V3).
- Mix: integrated −16…−14 LUFS, true peak ≤ −1 dBTP, 48 kHz AAC stereo (MP §2; our B50 videos hit −13.7…−14.3 LUFS, TP −1.3…−1.5).

## 6. Science
- Every number re-computed locally (Python) and checked on ≥ 1 reliable source (ChatGPT wants ≥ 2 for new briefs: ALQ 21.12 Gemini letter); briefs are starting points (PLANNED header).
- State assumptions (ideal, no friction, same temperature …) and separate model from measurement (MP §2; T26).
- No dangerous real-world demos, no repair/bypass/disassembly instructions for safety devices, locks or mains electrics, no driving advice (MP QA lines; T25; ALQ 21.12).
- Known myths to avoid: "equal transit time" lift, Coriolis decides your sink swirl, Tacoma = simple resonance, microwaves "resonate" with water (PLANNED science corrections 21.12; MP §30).

## 7. First frame and cover
- First frame and cover: **bright, high-contrast, one clear object + 3–5 big words**; a dark or empty first frame is forbidden (HAM §4 and §6: dark/empty openers ≈ 30–37 views/h vs bright covers 170–600/h; T18 §A–D).
- Cover = a real hook still from the video (Metricool `thumbOffset`, ~0.4–2.5 s) with 2–4 English words, centred so it survives the 3:4 grid crop; never a misleading generated preview (MP §2).
- Check frames at 0.0, 0.5 and 2.0 s on a phone-size preview (T18 §D).

## 8. Caption, hashtags, CTA (Instagram)
- Caption order (PB 26.12 23:45 + MP metadata): **question** (first line = hook) → **answer** → **the numbers** → **assumptions** → **sources** → "Original 3D animation (Blender Cycles), AI narration." → follow-up question → warm thank-you → **at most 5 hashtags** (MP asks for 3; use 3–5, e.g. topic + #Physics/#Engineering + #CampusAtlasEurope).
- **Pinned/first comment**: a genuine scientific follow-up question (MP §2; T25/T26 drafts).
- CTA: a specific follow-up question or "next" tease only if that video really exists or is planned; no generic "like and subscribe" card (T23 CTA note; ChatGPT 24.12 16:00); keep PB's short warm thank-you (see conflicts).
- Share/save triggers: a number worth repeating, a "send this to a friend who…" line when it fits (TAK 17.12 §1; HAM §6 "send/share").
- Location unset (MP §2). AI label on. No links in the caption body beyond source names/short URLs.
- Profile promise ChatGPT proposed (24.12 16:00): "Visual science puzzles. Predict the result. Discover the surprising physics." — use as the editorial test for every video.

## 9. Measuring (for analytics runs, not producer runs)
- Compare only equal ages: 2 h, 24 h, 72 h; missing = N/A, never 0 (ALQ 20.12 Gemini §4; HAM §7; TAK §2).
- IG metrics: 3 s view rate (24.12 ALQ: Reels ≥ 60 % had median 1 247 views vs 158 for < 60 %, n = 13/15, not causal), average watch / duration, saves and shares per 1 000 reach, follows per 1 000 reach.
- One variable per test (hook, cover, ending …), small samples are hypotheses (TAK §2; T21 §D).

## 10. QA checklist (fill from the real MP4, `qa/QA.md` in the unit folder)
Pre-render (ChatGPT gates, MP §2 / ALQ 21.12 editorial gates): IDEA (curiosity, everyday relevance, visual payoff, comprehension) and SCRIPT (hook, tension, clarity, ending/pacing) each ≥ 95, else rewrite before rendering.
Post-render (owner categories, PB 21.12):
| Category | Max | Pass ≥ | Checks |
|---|---|---|---|
| Accuracy | 25 | 24 | every number recomputed + sourced; assumptions on screen/caption; model vs measurement labelled; no myth |
| 3D / material / light | 25 | 24 | realistic detailed object fills frame; matte 0.45–0.70; no glare/clipping; labels contrasted; readable at phone size & low brightness |
| Hook / story | 20 | 19 | object moving at frame 0; question by 2 s; clue by 8 s; one puzzle; visible proof; answer + question + thank-you |
| Motion / camera | 15 | 15 | physically correct motion, no interpenetration, no jumps, explanatory camera only |
| Voice | 10 | 10 | Andrew voice, correct pronunciation, captions synced word-for-word |
| Export | 5 | 5 | ffprobe: h264 yuv420p 1080×1920, 60/1 CFR, frame count = duration × 60, AAC 48 kHz; −16…−14 LUFS, TP ≤ −1 dBTP; freezedetect/blackdetect clean |
Plus: 3 real stills (hook / mechanism / reveal) saved with timestamps (ALQ 21.12 "Visual evidence required"); frames 0.0/0.5/2.0 s checked; caption ≤ 5 hashtags + "AI narration"; AI label on; duplicate check done; €0 spent. Any category below its pass mark or any critical error → fix and re-render, never inflate a score.

## 11. Conflicts and how they are resolved
| # | ChatGPT / Gemini says | Owner / PLAYBOOK says | Resolution |
|---|---|---|---|
| 1 | Real human English VO only; AI/TTS → BLOCKED (MP §2, ALQ 23.12 QA95-AUDIO, T23–T26) | Owner chose free Edge TTS Andrew, AI label + "AI narration" (PB 24.12 05:40, 26.12 23:45) | **Andrew voice**, disclosed. |
| 2 | Owner must preview/approve each MP4 before publishing (T24–T26, ALQ 24–26.12) | 26.12 23:45: make and post 2–3 free Reels a day; preview rule belongs to the animation series (PB 25–26.12) | Schedule after QA ≥ 95, no preview wait. |
| 3 | 1 short per platform per day; IG best time 10:00 (ALQ 21.12 19:39/19:40, T23–T26) | 2–3 a day at 09:00 / 13:00 / 18:00 Helsinki (PB 26.12 23:45) | **Owner slots, max 3/day.** |
| 4 | Entertainment-first comedy, robot/animal characters, 45 % comedy mix (ALQ 24–25.12 V4/V5/V6) | Toy characters cancelled (PB 26.12 06:40); 26.12: interesting everyday things, amazing, with a puzzle | Keep the rhythm (action hook → clue → payoff) and light situational humour; **no characters**; science puzzle is the core. |
| 5 | Black glossy obsidian background (ALQ 20.12 V3, Gemini 20.12) | Visibility first 21.12 17:38 + matte 23.12 (owner via ALQ), PB 24.12 | Subject-based light neutral background; dark only if fully legible. |
| 6 | 15–22 s shorts (V3 20.12), 20 s DS-051…054 (G22) | 30–45 s (owner 23.12, PB 24.12) | **30–45 s**, ≈ 40 s. |
| 7 | Native FHD 60 fps, no upscale (MP §2, ALQ 24.12) | 1080×1920 native 60 fps (PB 26.12); B50 practice rendered 540×960 + upscale, stated honestly | Every frame rendered at 60 fps (never interpolated). Render 1080×1920 when the run time allows; if 540×960 + upscale is needed for the CPU budget, write it in QA/README and never call it native resolution. |
| 8 | No generic subscribe CTA, only a real next-episode tease (T23, 24.12 16:00) | Warm like/follow/share thank-you (PB 20.12, 24.12 lessons) | Intriguing question + 1–2 s warm thank-you (voice + text), no plain "Like + Follow" card. |
| 9 | 3 hashtags in description (MP §2) | ≤ 5 hashtags (PB 26.12) | 3–5 hashtags. |
| 10 | QA ≥ 90 publish limit (V3 20.12, editorial rule 21.12) | ≥ 95 % per category (PB 21.12, 24.12) | **≥ 95 %.** |
| 11 | Never post the same video on two platforms (MP, HAM §3) | Owner moved finished YT videos to IG (PB 26.12 20:00 / 23:45) | YT-only finished files may be re-cut for IG as existing files; never remade. |
| 12 | Paid GPU/Runway/OpenArt/fal options (ALQ 25.12) | Free tools only for these Reels (PB 26.12 23:45) | €0; Blender/Edge/FFmpeg only. |
| 13 | Gemini render prompts: neon, glowing rails, polished chrome, motion blur (G22) | Matte, no neon/glare (owner 23.12) | Ignore those style words. |
| 14 | 50 B50 videos by 31.12 23:00 (ALQ 24.12 deadline) | Quality never lowered; one unit per run (PB 24.12 06:10) | No deadline-driven shortcuts; queue order in REGISTER. |
