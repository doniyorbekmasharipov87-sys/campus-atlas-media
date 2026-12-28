# IG-008 — "Right key, wrong key: what's different inside the lock?" (Instagram Reel)

IG/REGISTER.md row 08. Producer task trig_01WTFQnEDep6hG1eo67e6TjQ, 28 Dec 2026 00:47 run. Instagram only.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 3 spp + OpenImageDenoise, native 60 fps (every frame rendered, no interpolation), 2598 frames, 43.3 s. Motion blur from per-frame keyframes (180° shutter).

## Story (one puzzle, A/B)
Hook: two keys that differ by ⅓ mm on one cut (cut 3 marked) — "Will the WRONG key open the lock? A · YES, it's so close / B · NO, not even a little" → training cutaway of a 5-pin tumbler cylinder (front half milled away): the wrong key slides in, the pins jump, the plug tries to turn and stops after ~1° of play → side view: spring + driver pin + key pin; the shear line appears; every gap must sit on it → macro on pin 3: its key pin sits 0.31 mm over the line and jams the plug → the right key: all 5 gaps on the line, click, the plug and cam turn 90° → 10 depths × 5 pins = 100,000 possible keys (theoretical) → closing question: how does ONE master key open every door? + thank-you + like/follow.
Answer B. Pinned-comment answer: master-keyed locks add a thin "master wafer" (spacer pin) to some stacks, so each stack has two heights that work: the change key lines up one gap, the master key the other (Wikipedia, Pin tumbler lock; Allegion manual: build-up pins / two shear lines).

## Model (motion.py, scene.py)
Plug Ø 12.7 mm (shear line at r = 6.35 mm), pins Ø 2.92 mm, 5 chambers 3.81 mm apart, first cut 5.5 mm from the shoulder. Key blade 8.7 mm, cuts with 100° included angle and 0.8 mm flat; depth d sits at 8.095 − 0.3175·d mm above the blade bottom. Each key pin's rounded tip (r 1.6 mm) rides the real blade profile (exact maximum over the tip footprint, 801 samples), the driver pin sits on the key pin, the spring fills the rest of the chamber. Key-pin lengths are cut so the RIGHT key (3-6-2-7-4) puts every gap exactly on the shear line; the WRONG key (3-6-1-7-4, cut 3 one step shallower) lifts key pin 3 by 0.314 mm (the tip touches the cut flanks; a full step is 0.3175 mm). With the right key the plug turns 90° (key pins turn with the plug, drivers stay in the housing on the plug surface). Wrong key: ±1.2° of play only (illustrative).

## Numbers (calc.py → calc_out.txt)
- depth step 0.0125 in = 0.3175 mm; cut spacing 0.150 in = 3.810 mm; depth 0 = 8.095 mm, depth 9 = 5.237 mm.
- one step = 0.32 mm ≈ 3 sheets of 0.1 mm printer paper.
- 5 pins × 10 depths: 10⁵ = 100,000 theoretical cut patterns (makers' cutting rules remove some).
- Assumptions: generic 5-pin cylinder modelled on one maker's published bitting spec; geometry otherwise illustrative.

## Sources (opened 28 Dec 2026)
- Allegion / Schlage, Small Format Cores Service Manual 108230 (ten depths 0–9, .0125″ steps, cuts .150″ apart, build-up pins and two shear lines) — https://us.allegion.com/content/dam/allegion-us-2/web-files/schlage/technical-documents/Schlage_Small_Format_Cores_Service_Manual_108230.pdf
- Wikipedia, Pin tumbler lock (driver pins, springs, shear point; right key aligns, wrong key stays misaligned; "typically five or six" holes; master wafers) — https://en.wikipedia.org/wiki/Pin_tumbler_lock
- No bypass/picking information is shown (GUIDE §6).

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, kinematics, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic8) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4) · `composite.py audio`, `composite.py video OUT` (overlays use the same camera functions; asserts 1080×1920 per frame).
