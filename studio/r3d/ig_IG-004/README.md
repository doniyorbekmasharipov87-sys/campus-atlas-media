# IG-004 — "The wheel spins forwards — why does the video show it going backwards?" (Instagram Reel)

IG/REGISTER.md row 04. Producer task trig_017ZaPdDp5tfgFNx5dT8U71s, 27 Dec 2026 12:47 run. Instagram only.
Real 3D, Blender Cycles 5.3.1, **NATIVE 1080×1920** (no scaling anywhere), 2 spp + OpenImageDenoise, native 60 fps (every frame rendered,
no interpolation), 2598 frames, 43.3 s. The render itself is the camera's sampling: every frame shows the true wheel at its own instant
(1/1000 s shutter → small real blur from keyframes at t ± 1/2000 s), so the backward look on screen is the real effect, not an animation trick.

## Story (one puzzle, A/B)
Hook: a car's front wheel at 80 km/h, filmed at 60 fps — the car goes forwards, the spokes visibly turn backwards. "It speeds up a little: A · spins back faster, B · STOPS?"
→ a camera takes 60 photos a second (photo counter) → slowed ×174 between photo 1 and 2: the gold spoke turns +67°, almost to where the next spoke was (ghost spokes of photo 1)
→ the brain matches the closest spoke (red), 5° behind → photo slide-show: −5° per photo = backwards
→ speed ramp 80 → 85.76 km/h: 12 turns/s × 5 spokes = 60 per second = 1 spoke per photo → **frozen** (camera orbits, road keeps rushing) (B ✓)
→ 92 km/h: creeps forwards → true motion slowed ×100: always forwards, "the camera fooled you"
→ question: with 6 spokes, at what speed would it freeze? + thank-you + like/follow.
Pinned-comment answer: 60 / 6 = 10 turns/s × 1.985 m = 19.85 m/s ≈ **71.5 km/h** (same tyre).

## Numbers (calc.py → calc_out.txt)
- Tyre 205/55 R16: D = 406.4 + 2 × 0.55 × 205 = 631.9 mm, circumference 1.9852 m, 504 turns/km (no slip, nominal size).
- 80 km/h = 22.22 m/s = 11.19 turns/s → 67.16° per 1/60 s; spokes 72° apart → nearest spoke −4.84° per frame = looks like −0.81 turns/s.
- Freeze: 60 fps / 5 spokes = 12 turns/s × 1.9852 m = 23.82 m/s = **85.76 km/h** (shown as 86). At 30 fps one frame = 2 spokes → frozen at the same speed (and 30 fps shows the same apparent −0.81 turns/s at 80 km/h), so it survives a 30 fps player.
- 92 km/h = 12.87 turns/s → +5.24° per frame → creeps forwards (+0.87 turns/s).
- 6 spokes: 10 turns/s → 71.47 km/h.
- Assumptions: rolling without slipping, nominal tyre size (a loaded tyre's rolling circumference is a few % smaller → the freeze speed a few km/h lower), constant frame rate, short shutter.

## Sources (opened 27 Dec 2026)
- Wikipedia, "Wagon-wheel effect" (temporal aliasing in recorded media; spoke moves into the previous spoke's position → stationary; lands just short → rotating backwards) — https://en.wikipedia.org/wiki/Wagon-wheel_effect
- carwhere.com, 205/55R16 tire size (overall diameter 632 mm, circumference 1985 mm, 504 revolutions per km) — https://www.carwhere.com/tire-sizes/205-55r16
- Tyre code arithmetic (rim 16 in = 406.4 mm + 2 × 55 % × 205 mm) recomputed in calc.py.

## Files / order
`calc.py` · `voice.txt`, `voice.sh` → `voice/v*/` (Edge en-US-AndrewNeural +4 %, word timings) · `motion.py` (timeline, speeds, time maps, cameras) · `scene.py` (Cycles scene, native 1080×1920 PNG) · `render_all.sh` (resumable, TC=/home/claude/ic4) · `commit_parts.sh` (600-frame raw blocks → parts/raw_pN.mp4, CRF 15, for resuming) · `composite.py audio`, `composite.py video OUT` (asserts every frame is 1080×1920).
