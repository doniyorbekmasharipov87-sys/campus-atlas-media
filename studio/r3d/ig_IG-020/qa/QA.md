# IG-020 QA — "Why does a seat belt slide slowly but lock on a hard pull?"

Scored 29.12.2026 ~22:50 Helsinki from the real MP4 `videos/ig/2027-01-04_IG-020_seat_belt_locks.mp4` (sha256 a70f8ee95facb2e2d2e8e49f2afdf883340657e613889d2838da0229ab5f2eb0, 29 675 210 bytes). Every category capped at its maximum; total ≤ 100.

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg_frame_rate 60/1 (CFR), decoded frames (count_frames) 2663, duration 44.383 s = 2663/60.
- Audio: AAC LC, 48 kHz, stereo, 44.383 s. ebur128: I = −14.2 LUFS, LRA 2.0 LU, true peak −1.4 dBFS (≤ −1 dBTP).
- freezedetect (n = 0.0005, d = 0.4 s) and blackdetect (d = 0.2 s, pix_th 0.08): 0 events.
- **Native proof** (qa_frames.py on the rendered Cycles PNGs $TC/fr): 2663 frames f_0000…f_2662, contiguous, 0 broken, all decode fully at 1080×1920, 0 extra; count = 60 × 44.383 s. The MP4 is encoded from exactly these PNGs (composite.py: rawvideo 1080×1920 → libx264, no scale / fps filter). Adjacent-frame difference over the whole timeline: mean 0.68, min 0.008, **0 identical adjacent pairs** (< 0.005). Low-motion stretch: 2.93–5.57 s (belt held locked after the hook, camera drift only, diff ≈ 0.047) — a deliberate hold on the "LOCKED" moment with the spoken question, not a frozen frame.
- Raw native frames kept as parts/raw_p0…p4.mp4 (600-frame blocks). Render: 18:52 → 22:33 Helsinki (+ a 6 min stop), 2663 frames, 1 spp + OIDN, ≈ 4.5–5.5 s/frame on 2 CPU cores, €0.

## Stills (phone size: qa/stills_phone.jpg)
- qa/still_0.0s.jpg — frame 0: belt already gliding out, puzzle card "SLOW pull → GLIDES / YANK → LOCKS / HOW DOES IT KNOW?".
- qa/still_1.0s.jpg — cover frame (videoCoverMilliseconds 1000).
- qa/still_22.0s.jpg — mechanism, slow motion: disc lag 6°, pawl starting to swing.
- qa/still_44.3s.jpg — end: follow-up "FAST but SMOOTH pull — lock or glide?" + thank-you + like/follow.
- Full-length check: contact sheet every 1.5 s of the MP4 (30 frames) viewed: hook → A/B/C → cutaway (spool, teeth) → heavy disc + spring → gentle pull (lag 0°, pawl stays in) → slow-motion yank (lag 11°, pawl flips, CLICK · LOCKED) → UN R16 rule card with real-speed glide (12 cm/s, 0.00 g) and 3.5 g yank (LOCKED after 3 mm) → vehicle sensor (ball rolls, lever trips, LOCKED) → answer B → follow-up → thank-you. Text in y 250–1500, nothing in the right 15 %; captions y 1320–1406.

## Scores
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | 24 | Rules verified on the primary texts: UN R16 §6.2.5.3.1.2 (no lock < 0.8 g), §6.2.5.3.2 (lock ≥ 3.0 g), §6.2.5.3.3 (≤ 50 mm), §6.2.5.3.1.1 (0.45 g) — EU 2018/629; FMVSS 209 S4.3(j) cross-check (Cornell LII). Model numbers computed (calc.py → calc_out.txt): lock after 6.0 mm / 13 ms (6 g), 2.9 mm (3.5 g); ball cone 24° ↔ g·tan 24° = 0.45 g. Constant 12 cm/s shown as 0.00 g (correct). Slow motion and "simplified, generic design" labelled. −1: the mechanism is simplified (real retractors use a lock cup / steering disc and a main pawl); model trigger 1.2 g illustrative. |
| 3D / material / light | 25 | 24 | Detailed generic retractor: steel frame with holes and bevels, woven webbing with selvedge stripes and twill texture, layered roll, top guide, latch plate with steel tongue, gold ring with 20 ratchet teeth, teal pawl on the hub, steel inertia disc with 24 teeth, arm + coil spring, ball in cone cup, red lever with finger; cover with inset and cap; matte/semi-matte roughness 0.45–0.70, owner palette, soft 3-point light, no clipping. −1: sensor bracket and cover are plain blocks. |
| Hook / story | 20 | 19 | Frame 0 already moving (belt gliding) + full puzzle on screen at 0.0 s; spoken question by 4.8 s; A/B/C at 5.4–9.7 s; first clue (cutaway) at 10.0 s; visible proof (lag 0° vs 11°, pawl, rule demo, ball sensor); answer B + follow-up + thank-you. −1: 2.6 s low-motion hold after the hook lock. |
| Motion / camera | 15 | 15 | Spool angle from payout/roll radius; locks only at a ring tooth face (geometric), pawl never inside the teeth (motion.pawl_clear, 0 frames fail), lever finger enters a disc-tooth gap (0 collision frames); disc never turns backwards during a lag; ball rolls on a 24° cone; 0 identical adjacent frames; camera cuts only between explanatory set-ups. |
| Voice | 10 | 10 | Edge TTS en-US-AndrewNeural +8 %, 10 lines, word timings drive karaoke chunks; numbers spoken = shown (zero point eight g, three g); no music. |
| Export | 5 | 5 | see export evidence above. |
| **Total** | 100 | **97** | every category ≥ 95 % of its maximum; 0 critical errors |

Critical-error check: no wrong number, no misleading claim, no brand/logo, no copied footage, no frozen/black frames, no upscaling, no bypass/disassembly advice, AI label on in Metricool, caption ≤ 5 hashtags with "AI-generated 3D animation & AI narration". Cost €0.
Preview stills shown to the owner in the live chat 29.12 ~22:20 (preview/), per owner order 29.12 ~22:30.
