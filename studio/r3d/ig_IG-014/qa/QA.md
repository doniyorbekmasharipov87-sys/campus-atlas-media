# IG-014 QA — "A stopped clock or a slow clock — which is right more often?" (scored from the real MP4, 29 Dec 2026 06:15 Helsinki)

File: `videos/ig/2026-12-30_IG-014/IG-014_stopped_or_slow_clock.mp4` · SHA-256 1e023063ac183c64af18d5502087a8c634670e4d91f0344525bcc3ddaa60ccef · 20.9 MB

## Native proof (qa/native_frames_check.txt — from the rendered PNG frames themselves)
- 2693 Cycles PNG frames f_0000…f_2692, every one decodes fully and is **1080×1920**, frame numbers contiguous, 0 extra, 0 broken; 2693 = 60 × 44.883 s.
- 0 identical adjacent frames (md5 over the whole timeline). Mean adjacent difference 0.84 (grey levels at 270×480); the lowest values are the slow push-ins of the two-clock shots, where the second hand and camera still move every frame.
- MP4 encoded straight from those frames (rawvideo pipe, overlays composited at 1080×1920, `-r 60`, no `scale`, no fps filter, no interpolation).

## Export (qa/ffprobe_loudness.txt)
h264 High yuv420p 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), nb_frames 2693, duration 44.883 s; AAC LC 48 kHz stereo; integrated −14.2 LUFS, true peak −1.5 dBTP, LRA 2.3 LU; freezedetect (−60 dB, 1 s): 0 events; blackdetect: 0. (First encode had one freeze event 36.63–37.83 s in the ending → camera arc added, frames 2107–2692 re-rendered, re-encoded, now 0.)

## Stills checked at phone size (qa/contact_sheet_phone.jpg; still_*.jpg)
0.0 s / 0.5 s / 2.0 s hook (both clocks, B's second hand stepping, question + A/B tags visible from frame 0) · 9.3 s first match (teal true-time hands on A's frozen hands, gold ring, RIGHT!) · 20.5 s cutaway of B's motion work (12:1, turn counter) · 27.5 s day 72, B right again (gold ring) · 33.5 s score 730× vs ≈5× · 44.8 s ending (follow-up question, thank-you, heart).

## Scores (each capped at its maximum, evidence attached)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | 24 | calc.py/calc_out.txt: 2×365 = 730; 720/10 = 72 days; 365/72 = 5.07 ≈ 5; lag 10 min after 1 day, 5 h after 30 days (on screen); 12:1 motion work (Wikipedia "Wheel train", Horopedia); Carroll 1898 (Lit2Go). Assumptions on screen + caption (12-hour dial, exact 10 min/24 h, "right" = exact reading); time-lapses/cutaway/illustrative tooth counts labelled. −1: idealised "exact" match instants (a real stopped clock reads right for an instant only) explained in caption, not on screen. |
| 3D / material / light | 25 | 24 | Two detailed round wall clocks (bezelled lathe cases, printed minute/hour ticks, numerals, tapered hands with hub caps, counter-weighted second hand), involute motion-work gears with crossed-out wheels, movement box + plate + screws; roughness 0.45–0.70, owner palette (wall #D8CFBF, cases #34495E / #A3A9AD, teal #328F83, gold #D8A34A, red #B94B42, ink #262C32); soft 3-point light, no clipping. −1: plain wall setting (no room context). |
| Hook / story | 20 | 19 | Frame 0: camera already pushing in and B's second hand stepping; "STOPPED or SLOW? Which is right more often?" + A/B tags from frame 0; clue at 8–12 s (A right twice); cutaway mechanism 17.9–24.2 s; visible proof day 72; answer + follow-up (backwards clock) + thank-you. −1: score shot (30–35 s) is a slower beat. |
| Motion / camera | 15 | 15 | Hands from one clock-reading function; gears driven from B's minute angle with exact ratios (cannon −θ, minute wheel +θ/3, hour wheel −θ/12) and mesh phases set from tooth counts (no interpenetration in stills 20.5 s / s3–s4 checks); quartz tick with overshoot; time-lapse speeds ≤ 36°/frame for the teal minute hand; straight cuts on voice-line starts only; no frozen stretch (freezedetect 0). |
| Voice | 10 | 10 | Edge en-US-AndrewNeural +8 %, 9 lines, word-timed karaoke captions (punctuation of line 7 re-attached, timings unchanged); numbers spoken = numbers on screen (10 min, 5 hours, 720, 72, 730, about five). |
| Export | 5 | 5 | see Export section. |
| **Total** | **100** | **97** | 0 critical errors |

Caption: ≤ 5 hashtags (#Clock #Puzzle #Math #EverydayScience #CampusAtlasEurope), "AI-generated 3D animation & AI narration", sources, assumptions, thank-you. AI label on (isAiGenerated true). Duplicate check: POSTED.md has no stopped/slow clock topic (only a YT trap-quiz idea "which clock hands meet first", never made). Cost €0.
