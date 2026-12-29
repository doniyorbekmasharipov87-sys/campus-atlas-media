# QA — IG-018 "The kettle clicks off by itself — how does it know?" (from the real MP4)

File: videos/ig/2027-01-03_IG-018/IG-018_kettle_steam_switch.mp4 · SHA-256 f00ea06f9403ae87dee11bcb42495f6687809c114be4678e4cadea5e2e92dcf6

## Export evidence (qa/ffprobe_loudness.txt, qa/native_frames_check.txt)
- ffprobe: h264 High, yuv420p, 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), nb_read_frames 2609 = 43.483 s × 60; AAC LC 48 kHz stereo.
- Loudness (ebur128): I = −14.0 LUFS, LRA 2.1 LU, true peak −1.5 dBTP.
- freezedetect (n 0.001, 0.5 s) 0 events; blackdetect (0.2 s) 0 events.
- Native proof: 2609 raw Cycles PNGs f_0000–f_2608 contiguous, every file decodes, every file 1080×1920; md5 of adjacent frames: 0 identical; adjacent mean-abs diff min 0.022 (slow push-in, never zero). The MP4 is encoded from these PNGs + overlays with no scale or fps filter (composite.py video).

## Stills (qa/still_*.jpg, qa/contact_sheet_phone.jpg at 270×480 phone size)
0.0 s kettle steaming, camera pushing in, "IT CLICKS OFF BY ITSELF · never touches the water · HOW?" · 0.5 s / 2.0 s CLICK on the lever at "boils", "How does it KNOW?" · 9 s A/B/C · 16 s macro half-section: snap disc, steel / brass layers, tube end · 21.5 s strips +40 °C growth tags · 27.7 s demo disc snaps "CLICK!" · 33.9 s contacts OPEN, POWER OFF · 38.6 s answer C, lid opens, steam · 43.3 s follow-up + thank-you card.

## Scores (capped at each maximum, each with evidence)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | 24 | α brass 19e-6, steel 12e-6 (OpenStax UP2 T1.2); 100 mm, +40 K → 76 / 48 µm (calc_out.txt); bend ≈ 4 mm real (Timoshenko) shown ×3, growth ×200, both labelled; mechanism per Ingenia 2019, Explain that Stuff, US4645910; lid-open follow-up per Philips support; "model, simplified", "slow motion" labels. −1: live µm/°C counters still rise while the voice already says "seventy-six" (they reach 76/48 at the end of the line); simplified switch geometry. |
| 3D / material / light | 25 | 24 | Real Cycles 3D kettle (brushed stainless roughness 0.46 ± 0.07, plastics 0.52–0.62, palette #34495E/#A3A9AD/#C9CBC7/#D8CFBF/#E8E8E3, teal tube #328F83, brass #D8A34A), true half-section cutaway with cut faces, water with refraction + bubbles, layered snap disc; soft 3-point disc lights, no clipping on phone sheet. −1: spout is a simple pressed lip; bubbles read darker than real. |
| Hook / story | 20 | 19 | Frame 0 already moving (steam + push-in); question words on screen at 0 s, CLICK at 1.7 s, "How does it KNOW?" by 4 s; A/B/C at 5–9 s; clue (hidden tube) 10 s; proof (strips, disc snap, steam → snap → contacts open); answer + follow-up + thank-you. −1: A/B/C shot is a calm exterior with only a slow arc. |
| Motion / camera | 15 | 15 | Disc dome, rod and leaf move as one chain; leaf rotates about its anchor; strip arc from the curvature formula; lid hinge rotation; no visible interpenetration (heater ring moved clear of the tube and re-rendered from frame 589 after the trial found an overlap); straight cuts on voice lines only; no jumps (ramps with smooth ends). |
| Voice | 10 | 10 | Edge TTS en-US-AndrewNeural +8 %, 9 lines (voice_log in voice/v*/w.json); karaoke captions built from the word timings, y 1340–1416 (safe zone, x ≤ 900). |
| Export | 5 | 5 | see Export evidence. |
| **Total** | 100 | **97** | 0 critical errors. |

Caption: question, answer, numbers, assumptions, sources, "AI-generated 3D animation & AI narration", follow-up, thank-you, 5 hashtags (ig_caption.txt). AI label on. Duplicate check: POSTED.md has no kettle/bimetal post. Cost €0.

Render: Blender Cycles 5.3.1 CPU (2 cores, no GPU), 2 spp + OIDN, NATIVE 1080×1920. Full pass Tue Dec 29 12:43:45 EET 2026 → Tue Dec 29 18:12:07 EET 2026; frames 0–588 kept from the first pass, 589–2608 re-rendered after the heater fix (≈ 3 h 41 min); 2609 final frames + 365 discarded cutaway frames + 90-frame trial ≈ 3064 frames rendered, ≈ 5.6–9 s/frame (exterior/bench ≈ 5 s, cutaway macro ≈ 8–9 s). Composite + encode 2 min 14 s.
