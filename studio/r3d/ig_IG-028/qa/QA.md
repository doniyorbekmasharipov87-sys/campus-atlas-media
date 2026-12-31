# QA — IG-028 "How does a click pen remember: out, then in?" (from the real MP4)

File: videos/ig/2027-01-06_IG-028_click_pen_remembers.mp4 · SHA-256 252c2579ab7317941333e366a3702bd612da283fdbab23a76f9d9e061a005c3f · 31 Dec 2026 13:05 Helsinki.

## Technical evidence
- ffprobe: h264 High, yuv420p, 1080×1920, r_frame_rate = avg_frame_rate = 60/1 (CFR), nb_frames 2668, `-count_frames` 2668 = 44.467 s × 60; AAC LC 48 kHz stereo, 44.466 s.
- Loudness (ebur128, true peak): I = −14.1 LUFS, TP = −1.2 dBTP. No music (voice + procedural SFX only).
- freezedetect (n = 0.001, d = 0.5 s) and blackdetect (d = 0.3 s): 0 events over the whole file.
- Native proof (qa_frames.py on the raw Cycles output $TC/fr): 2668 PNGs f_0000…f_2667 contiguous, every file decodes fully, every one 1080×1920, 0 extra, 0 bad; encoded from these PNGs with no scale/fps filter (composite.py: rawvideo 1080×1920 → libx264). Adjacent-frame difference over the whole timeline: mean 0.86, min 0.035 (frame 1514), 0 identical frames; 628 slow-orbit frames < 0.15 (camera never holds, Hermite path + drift).
- Render: Blender Cycles 5.3.1, 2 spp + OIDN, 2-core cloud CPU; 31.12 07:13:12 → 12:53:59 Helsinki (5 h 41 min wall) incl. 66 frames (525–590) re-rendered after the v1 click beat was added; ≈ 2734 frames rendered + ≈ 30 test stills; mean ≈ 7.4 s/frame. Encode ≈ 2 min. €0.
- Stills checked at phone size: qa/still_0.0s.jpg (hook: nose macro + "SAME CLICK. OPPOSITE RESULT?" + TIP IN), still_0.5s, still_2.0s (tip out), still_22.4s (slow click, teeth twist, unrolled wall), still_43.5s (thank-you, wide clamp shot); full contact sheet every 2 s checked; trial 0–119 checked before the full render; mid-render checks of 380–790, 800–1030, 1080–1370, 1520–1800, 1920–2100, 2160–2300.

## Rubric (owner categories, capped at the maximum)
| Category | Score | Evidence |
|---|---|---|
| Accuracy | 24/25 | 90° per click and half a revolution per out-in cycle quoted from Parker patent US3205863A (filed 29.12.1953); 4 clicks = 360°/90° (calc.py); mechanism principle (cam, plunger, stop members, spring) = patent + Make: article; design labelled "generic model, not a specific brand", slowed clicks labelled; Jotter facts only in caption (Wikipedia). −1: the split of the 90° into +45° teeth / +45° slopes is our model's, real designs differ (stated in caption, not spoken). |
| 3D / material / light | 24/25 | Cycles, matte materials roughness 0.45–0.72 in the owner palette (#34495E barrel, #328F83 button, #D8A34A rotator, #A3A9AD steel, #D8CFBF walls/plate), warm oak desk, 3-point soft light + camera fill in the cutaway; cutaway with lighter inner wall and cut faces; spring, collar, brass tip, steel ball, clip, lab clamp, fingertip with nail; no clipping/glare. −1: the unrolled-wall relief is a schematic block model. |
| Hook / story | 19/20 | Frame 0 camera moving, question on screen from frame 0 and spoken from 0.1 s; tip pops out at 1.1 s (clue), A/B at 7.2 s with clicks on "back and forth"; cutaway 12.9 s; visible proof in two slowed clicks + four real-speed clicks with a 0→360° counter; answer, follow-up question, warm thank-you. −1: frame 0 shows the nose with the tip still in (the pop comes at 1.1 s). |
| Motion / camera | 15/15 | All heights solved from contact (motion.mech/plunger_z: fins vs ribs vs plunger teeth), no interpenetration seen in any checked frame; tip, refill, spring, rotator, button and finger move together; camera = C1 Hermite path with drift, no holds, no jumps; front half slides out straight then sideways, clear of the parts. |
| Voice | 10/10 | Edge TTS en-US-AndrewNeural +10 %, 7 lines, word timings from Edge (voice/v*/w.json); karaoke chunks from the same timings; numbers spoken = on screen ("quarter turn", 90°, "Four clicks, one full turn", 1953). |
| Export | 5/5 | see technical evidence above. |
| **Total** | **97/100** | every category ≥ 95 % of its maximum; 0 critical errors |

Safe zone: titles/pills inside y = 250–1500 and x ≤ 905 (pill clamp), captions at y = 1414/362/1440; nothing in the bottom 20 % except the plate's lower margin in the map shots.
Duplicate check: POSTED.md has no click-pen topic; IG-024 (ballpoint ball valve, 05.01 13:00) is a different mechanism → scheduled on another day (06.01) to keep the two pen videos apart.
