# IG-019 QA — "Why does a tape measure stand out straight in mid-air?"

Scored 29.12.2026 ~17:55 Helsinki from the real MP4 `videos/ig/2027-01-03_IG-019_tape_measure_stands_out.mp4` (sha256 d3874274149ab43b4d50e6d0729525a3843a0bc0e1c475b92a93b97b3380252c, 23 091 205 bytes). Every category capped at its maximum; total ≤ 100.

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg_frame_rate 60/1 (CFR), nb_frames 2630, decoded frames (count_frames) 2630, duration 43.833 s = 2630/60.
- Audio: AAC LC, 48 kHz, stereo, 43.833 s. ebur128: I = −14.2 LUFS, LRA 2.2 LU, true peak −1.5 dBFS (≤ −1 dBTP).
- freezedetect (n = 0.0005, d = 0.4 s) and blackdetect (d = 0.2 s, pix_th 0.08): 0 events.
- **Native proof** (qa_frames.py on the rendered Cycles PNGs $TC/fr): 2630 frames f_0000…f_2629, contiguous, 0 broken, all decode fully at 1080×1920, 0 extra; count = 60 × 43.833 s. The MP4 is encoded from exactly these PNGs (composite.py: rawvideo 1080×1920 → libx264, no scale / fps filter). Adjacent-frame difference over the whole timeline: mean 0.33, min 0.005 (frame 1212, camera easing after a cut), **0 identical adjacent pairs** — two real holds found in the first pass (frames 312–330 and 1704–1708, nothing moving) were fixed with a gentle camera move (motion.HOLD_FIX) and re-rendered natively (frames 298–356, 1696–1722).
- Raw native frames kept as parts/raw_p0…p4.mp4 (600-frame blocks).

## Stills (phone size checked: qa/stills_phone.jpg)
- qa/still_0.0s.jpg — frame 0: both cases, blades already sliding out, title "SAME STEEL. one STANDS, one FLOPS · WHY?".
- qa/still_21.9s.jpg — mechanism: curved section end-on, teal traced profile, 3 mm dimension.
- qa/still_43.7s.jpg — end: follow-up "PAPER GUTTER how far can it reach?" + thank-you + like/follow.
- qa/still_1.0s_cover.jpg — cover frame (videoCoverMilliseconds 1000).
- Full-length check: contact sheet every 1.5 s of the MP4 (29 frames) viewed: shots hook → A/B/C → cut sections → flat macro → curved macro + ≈450× → push too far → fold (side) → cutaway reel → answer → thank-you; no clipped text, captions in y 1330–1416, labels y ≥ 250, nothing important in the right 15 %.

## Scores
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | 24 | I flat 0.0070 mm⁴ and I curved 3.138 mm⁴ computed (calc.py → calc_out.txt), ratio 446× said "about 450", exact ×446 in the on-screen note; elastica shapes from E 200 GPa / 7850 kg/m³; mechanism sourced (US 10712142 B2; Seffen & Pellegrino 1999; Walker & Aglietti 2007); model values labelled ("MODEL", "this model", "model blade 25 × 0.15 mm, arc 3 mm"); fold labelled "MODEL · fold shown", no fold length claimed. −1: "you only fight steel 0.15 mm thick" is a plain-language simplification of t³ scaling; real blade arc depth varies by brand (model value from the brief). |
| 3D / material / light | 25 | 24 | Detailed generic cases (overmold band, side walls, insert, screws, gold lock with ridges, belt clip, mouth guard, foot), printed blade (mm/cm ticks, numbers, 10 cm blocks), steel edges, riveted end hook, coiled reel cutaway with hub; matte/semi-matte roughness 0.45–0.70, palette #E8E8E3 / #34495E / #D8A34A / #328F83 / #B94B42 / #A3A9AD; soft 3-point area light, no clipping/glare; true-size 0.15 mm sections. −1: cut-section stands are plain grey blocks and the void under the bench is plain. |
| Hook / story | 20 | 19 | Frame 0 already moving (blades sliding out, camera pulling back) + on-screen puzzle "SAME STEEL … WHY?" from 0.0 s, spoken "So why…" at 2.2 s; A/B/C at 5.6–10.7 s; first clue (cross-section) at 10.7 s; visible proof (thickness vs depth, ≈450×, fold, reel); answer C + follow-up question + thank-you/like/follow. −1: the spoken question ends at 4.8 s (on-screen question covers 0–2 s). |
| Motion / camera | 15 | 15 | Blade shapes from large-deflection elastica (quasi-static) and a damped gravity swing for the fold; spool turns with paid-out length / radius; checked no interpenetration (fold swing stays at x ≥ 57 mm vs bench edge 30 mm in the slab band; hook stops 4 mm outside the case); 0 identical adjacent frames; cuts only between explanatory set-ups; macro/cutaway/side views used only to explain. |
| Voice | 10 | 10 | Edge TTS en-US-AndrewNeural +8 %, 9 lines, word timings from WordBoundary drive karaoke chunks (highlighted word = spoken word); numbers spoken = shown (point one five mm, three mm, about four hundred and fifty); no music. |
| Export | 5 | 5 | see export evidence above. |
| **Total** | 100 | **97** | every category ≥ 95 % of its maximum; 0 critical errors |

Critical-error check: no wrong number, no misleading claim, no brand/logo, no copied footage, no frozen/black frames, no upscaling, AI label on in Metricool, caption ≤ 5 hashtags with "AI-generated 3D animation & AI narration". Cost €0.
