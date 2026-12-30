# QA — IG-025 "How does your phone feel your finger through glass?"

File: `videos/ig/2027-01-05_IG-025_phone_feels_finger.mp4`, SHA-256 3103c391366ff235652b2206f046599f6b9064f375dd98a1435b0f741fcaef31 (53.6 MB). Checked from the real MP4 on 30 Dec 2026 ~20:10 Helsinki.

## Export evidence (ffprobe / ffmpeg on the MP4)
- Video: h264 High, yuv420p, 1080×1920, r_frame_rate 60/1, avg_frame_rate 60/1 (CFR), **2577 frames counted** (`-count_frames`), duration 42.950 s = 2577 / 60.
- Audio: AAC LC, 48 kHz, stereo. Loudness (ebur128): **−14.0 LUFS integrated, true peak −1.4 dBFS** (≤ −1 dBTP).
- freezedetect (n = 0.001, d = 0.5 s) and blackdetect (d = 0.3 s): **no events**.
- Native proof (`qa/native_proof.txt`, qa_frames.py on the raw Cycles PNGs): 2577 PNG frames f_0000 … f_2576, contiguous, **all decode, all 1080×1920**, none extra; encoded straight from these PNGs (rawvideo pipe, no scale/fps filter). Adjacent-frame difference over the whole timeline: mean 1.29, **min 0.132** (frame 263, slow camera truck), 0 identical adjacent frames. A first pass had near-frozen stretches where eased camera keys stopped (min 0.001 at 30.47 s, 0.002 at 4.4 s, 0.006 at the end) → anti-hold camera trucks added and 627 frames re-rendered (commit d479a9c).

## Stills (from the MP4)
qa/still_0.jpg (frame 0: phone on the oak desk, fingertip already descending, "No button. No hole. How does it FEEL you?"), qa/still_21.5.jpg (macro section: 64 model field lines between TX/RX diamonds, RX meter), qa/still_42.9.jpg (end: thank-you card, rain-tap question). Full-length contact sheet every 1.5 s checked (29 tiles): every 1.5 s a different visual state, no empty/black frame, captions inside y 250–1500 and left of the right 15 %.

## Scores (each capped at its maximum, evidence above / in README)
| Category | Max | Score | Evidence |
|---|---|---|---|
| Accuracy | 25 | **24** | Mechanism as in the Microchip mutual-capacitance design guide (rows X / columns Y, diamond pattern, pitch 4/6/10 mm → model 5 mm, gap 0.5 mm) and MIT touch-sensor notes (finger → apparent decrease of X–Y capacitance). Scan rate stated as "over a hundred times a second", on screen "≈ 120 … typical (60–240 Hz)" (Beebom). Glove/sausage: TED-Ed + PopSci 2010. Model labels on screen: "exploded view · electrodes tinted to show", "model · field lines illustrative", "electrode thickness exaggerated", "x-ray view · scan shown slowed down". −1: the size of the drop (100 % → 75 % of model lines) is illustrative only (labelled), no measured pF value. |
| 3D / material / light | 25 | **24** | Generic phone (rounded aluminium frame matte 0.48, side buttons, black bezel, cover glass with faint Fresnel reflection, emissive home screen), oak desk, skin fingertip with nail and colour variation, knit glove, sausage, water drops; diamond electrode grid 13 × 28 crossings; macro stack cut piece (glass, electrodes, bridge + insulator, OLED, back plate). Soft key/fill/rim light, rim excluded from glass reflections (no glare). −1: fingertip is a smooth model (no fine skin pores at macro distance). |
| Hook / story | 20 | **19** | Frame 0: object moving (finger descending, camera pushing in) + question on screen; tap at 0.53 s; A/B/C by 8.9 s; clue (glove, no response) at 10–12 s; exploded view → macro → finger steals field lines → scan finds the dip → answer C, glove ✗ vs sausage ✓ → follow-up question (rain drops tapping, with drops landing) → warm thank-you + like/follow. −1: answer is partly guessable from option C wording. |
| Motion / camera | 15 | **15** | All motion from motion.py: taps stop exactly at contact with the glass (lowest vertex pose), no interpenetration; glass lifts and sets down; drops fall with g and flatten; camera moves continuously (min adjacent diff 0.132, no holds); cuts only between explained views. |
| Voice | 10 | **10** | Edge TTS en-US-AndrewNeural +8 %, 10 lines; karaoke captions from the WordBoundary timings (word-for-word, current word gold); numbers spoken = shown. |
| Export | 5 | **5** | see Export evidence. |
| **Total** | 100 | **97** | 0 critical errors. |

Duplicate check: no touchscreen/capacitive topic in POSTED.md (IG or YT). Caption ≤ 5 hashtags, "AI-generated 3D animation & AI narration"; AI label on (isAiGenerated). Cost €0.
