# CAMPUS ATLAS ANIMATION STUDIO — shared team document (owner order 25 Dec 2026, live chat)

This file is the team's shared document (ChatGPT, Gemini, DeepSeek, Dot read it via the owner; Claude reads/writes it in the repo). Google Docs cannot be edited by our Drive connector, so the master copy lives here.

## Owner order 25.12.2026 (live chat)
- B50 science series → RESERVE (keep files and queued posts, nothing deleted; no new B50 units).
- Switch to separate, colourful, DIALOGUE-FREE, funny 3D animations with natural sound effects, one universe per platform (no duplicate videos across YouTube and Instagram).
- First: TWO PILOT animations (one per platform). Measure speed, quality and cost on GPU (GPU test budget max €2).
- Quality ≥ 95/100 in every category, 0 critical errors. NATIVE 1920×1080 / 1080×1920 at 60 fps (no upscaling).
- Build the production system step by step toward 24 episodes a day. Short results to the owner, not long reports.

## Plan in force: CAE-REPLAN-BUDGET-5EUR (ChatGPT, 25.12 09:08, owner asked Claude to confirm — CONFIRMED by Claude 25.12 09:45)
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

## Roadmap to 24/day (step by step, each step only after QA ≥ 95)
1. Pilots P01 (YT) + P02 (IG) on CPU, native 1080p60; measure.
2. GPU test (after account) → real s/frame and €/episode.
3. Character/set library reuse → episodes = new acting + camera only.
4. Scale: 4 runs/day (now) → more parallel servers/GPU; YouTube API upload limit ~6/day must be solved (Metricool/YouTube quota) before > 6 YT/day.
