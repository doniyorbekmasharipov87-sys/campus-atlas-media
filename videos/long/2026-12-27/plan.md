# CAE-L-20261227-RESONANCE — "CAN ONE PERSON SHAKE A 40-TONNE BRIDGE?" (resonance and damping)

**Slot:** YouTube @campusatlaseurope, **2026-12-27 11:00 Europe/Helsinki**, regular video, public, madeForKids false, AI content yes.
**Format:** 144.0 s · 1920×1080 · native 60 fps (8640 frames) · voice en-US-AndrewNeural (free Edge TTS, −14 %) · 0 % music · natural SFX · −14 LUFS.
**Brief:** CHATGPT_ALOQA, Gemini 21 Dec 07:48 "CAE-L-20261227-RESONANCE". Changed by Claude: Gemini's title "Why Small Pushes Can Break Steel Bridges" is not used — our numbers show uncomfortable shaking, not failure, and the famous Tacoma case is flutter, not simple resonance. Generic k = 100 N/m example replaced by a footbridge with sourced load and damping values. Topic checked against POSTED.md: no resonance/bridge-vibration video before (18 Dec Paper Bridge = stiffness, 16 Dec pendulum wave = periods). NOTE for Shorts tasks: Gemini also lists "Resonance" for YT 28.12 09:00 → pick another topic there.
**Status:** SCENE READY, parts not started (21 Dec 13:10). Start when no 24.12 part is free.

## Model and verified numbers (python, 21 Dec 07:53; closed form + 60 s time integration agree)
Simply supported steel footbridge, L = 30 m, total mass 40 t (uniform) → first mode φ = sin(πx/L), modal mass m = 40/2 = 20 t. One person steps on the spot at midspan; force = first harmonic of the step, F(t) = F₀ sin(2πft).
| Quantity | Value |
|---|---|
| f₀ | 2.00 Hz (chosen; inside the critical vertical range 1.25–2.3 Hz of the HiVoSS guideline) |
| k = m(2πf₀)² | 3.158 MN/m (EI = 1.75·10⁹ N·m² for this span and mass — plausible for twin steel girders) |
| F₀ | 280 N (HiVoSS Table 4-7, vertical, one pedestrian) |
| static sag F₀/k | 0.0887 mm |
| ζ | 0.5 % (HiVoSS steel: average 0.40 %, minimum 0.20 % → rounded, conservative) ; with damper 5 % |
| D(r) = 1/√((1−r²)² + (2ζr)²) | f = 1 Hz: 1.333 → 0.118 mm · f = 3 Hz: 0.800 → 0.071 mm · f = 2 Hz: 1/(2ζ) = **100** → **8.87 mm** |
| peak acceleration at resonance | ω²A = 1.40 m/s² (HiVoSS CL3 "minimum comfort" 1.0–2.5; damped: 0.14 m/s², CL1) |
| build-up | A(t) = A∞(1 − e^(−ζω₀t)), τ = 1/(ζω₀) = 15.9 s ≈ 32 steps; 63.2 % at τ; 6.34 mm at 20 s, 8.15 at 40 s |
| with damper ζ = 5 % | D = 10 → 0.887 mm, τ = 1.6 s |
| energy | at resonance F is in phase with velocity: W per cycle = πF₀A; loss per cycle = 2πζkA² → equal at A = F₀/(2ζk) ✓ |
Honesty labels: "Deflection exaggerated ×N" always on when shown enlarged (suggest ×120: 8.87 mm → 1.06 m on a 30 m deck; one common N for all three bridges — off-resonance motion then really looks tiny); "slow motion" / "time compressed" labels on the build-up; "one-mode model: damping values assumed, not measured"; no "FEA/experiment" wording.
Facts to cite: Millennium Bridge (London, reopened 2002): 37 viscous dampers (plus tuned mass dampers), lateral sway caused by walking = synchronised lateral excitation, not our vertical case → say "sideways sway" only. Tacoma Narrows 1940: torsional flutter (self-excited), not simple resonance.
Sources: HiVoSS Footbridge Guidelines EN03 https://www.stahlbau.stb.rwth-aachen.de/projekte/2007/HIVOSS/docs/Footbridge_Guidelines_EN03.pdf · OpenStax University Physics Vol. 1 §15.6 Forced Oscillations · Univ. Manchester structural concepts (Millennium Bridge, 37 viscous dampers) https://epsassets.manchester.ac.uk/structural-concepts/Dynamics/damping/damping_pra3.php · APS News Nov 2016 (Tacoma Narrows, flutter) https://www.aps.org/apsnews/2016/11/collapse-of-tacoma-narrows-bridge

**21 Dec 18:23, one camera change (18:13 run):** the picture was completely frozen 23.68–26.0 s (sag held, camera at rest). From t = 24.0 s to the cut at 27.75 s the camera now orbits slowly (eased from zero speed, so it joins part 1 without a jump). Nothing else changed; frames before 24.0 and after 27.75 s are identical. Use the current `resonance.py` for anchors. The same freeze at 17.0–20.3 s (part 1) is being fixed by the 07:40 run (drift 15.2–22.7 s, pose at 22.7–24.0 s unchanged).

**SCENE READY (21 Dec 13:10, 12:13 long run). No more design work: do not change geometry, camera, timing or settings.**
Run a part: `pip download bpy==5.3.1 --no-deps` + install → `cd scenes` → `python3 resonance.py anchors /home/claude/work/anchors27.json` (1–4 min) → `mkdir -p /home/claude/work/fr27` → `./render_part.sh F0 F1` (background, resumable) → `python3 composite.py part N` → check 8 stills → commit. If a run cannot finish a part: `composite.py part N f0 f1` writes parts/partN_f0_f1.mp4 for a sub-range; note the remainder in the table.
- `scenes/resonance.py` master scene: native 1920×1080, 6 spp + OIDN, light tree OFF (REFERENCES.md run 4), helpers imported from ../2026-12-24/scenes/shaft.py (keep that file).
- `scenes/composite.py`: labels, formulas, live readouts, captions, end card, `audio` (tested: 144.0 s mix27.wav) and `final`.
- Changed against the storyboard below: person = titanium mannequin stepping on the spot; one exaggeration ×100 (×5000 only for the slow push, labelled); response curve is a 3D line; Millennium shot = TOP VIEW schematic sideways sway with 37 damper symbols (labelled "not real positions"); flutter = schematic, labelled "not calculated".
- Checked by integration (dt = 1/960 s): steady 0.118 mm (1 Hz), 0.071 mm (3 Hz); growth 5.6 mm at 15.9 s, 6.34 at 20 s, 8.15 at 40 s; damped 0.888 mm; gain/step πF₀A = 7.80 J = loss 2πζkA² at 8.87 mm. Force and velocity arrows come from the same solution (same sign).
- 21 Dec 16:30: the 12:13 run's server needs ≈ 27 s/frame for this scene (4 frames, 1440–1443; the team run measured 9.87 on a normal one), so it does NOT take a part. Servers differ ≈ 2.5×: time 4 frames before you claim; above ≈ 15 s/frame claim only a sub-range.
- Stills + overlays checked at 40 % size at 1–137 s (35 times). NOT checked: full-size frame time, motion playback; do a 20-frame timing first.

## Files
`narration.json` (10 sections, 259 words) · `voice/make_voice.py`, `voice/sec_*.mp3`, `voice/sections.json`, `voice/w.json` (same format as 24.12: starts, words[sec,text,start,end], total 144) · `voice/voice.mp3` (assembled 144 s).

## Storyboard (global time; key words from w.json)
| Time | Shot (label) | Content |
|---|---|---|
| 0–11.8 | MACRO → 3/4 ORBIT | chrome foot-pad actuator taps the deck in rhythm (person = simple titanium mannequin legs or pad, no cartoon), deck already swinging; title "CAN ONE PERSON SHAKE A 40-TONNE BRIDGE?" |
| 11.8–27.3 | SIDE VIEW · CUTAWAY | deck morphs to mass block on a chrome coil spring beside it (m, k); slow push → 0.0887 mm readout; F₀ = 280 N arrow |
| 27.3–39.3 | FRONT / 360° | free ring-down after one tap; glass ruler; f₀ = (1/2π)√(k/m) = 2.00 Hz; cycle counter |
| 39.3–55.3 | TOP → SIDE, three bridges | 1 Hz, 3 Hz, 2 Hz lanes light up in turn, same exaggeration; live true-value readouts; physical response curve (glass ribbon D(f)) rises behind |
| 55.3–66.8 | MACRO · SLOW MOTION ×1/8 | force arrow and velocity arrow at midspan always point the same way; energy bar +πF₀A per step |
| 66.8–88.3 | 3/4 ORBIT · TIME ×k | envelope A(t) as emerald ribbon, 63 % mark at 15.9 s, gain vs loss bars meet at 8.87 mm |
| 88.3–105.3 | CUTAWAY + EXPLODED VIEW | viscous damper: piston, orifices, oil streaks, reassembly under the deck; D 100 → 10; motion drops to 0.887 mm |
| 105.3–120.3 | TOP / END VIEW | twisting deck model in a wind stream (streamlines), label "FLUTTER — self-excited"; schematic, torsion exaggerated |
| 120.3–131 | 360° ORBIT | bridge quiet again; title "RIGHT RHYTHM. LITTLE DAMPING." |
| 131–144 | END CARD | like / subscribe / support + sources |

## 6-part breakdown and progress (1440 frames each)
| Part | Frames | Time (s) | Status | Render | File |
|---|---|---|---|---|---|
| 1a | 0–911 | 0–15.183 | **DONE** 18:41 (21 Dec, 07:40 run) | native 1080p · 1440 fr first pass 4.13 h · 10.3 s/frame | parts/part1_0_911.mp4 |
| 1b | 912–1439 | 15.2–23.983 | **DONE** 19:55 (07:40 run) | 450 frames re-rendered, 73 min, 9.3 s/frame (first pass froze 17.0–20.3 s; camera now drifts) | parts/part1_912_1439.mp4 |
| 2a | 1440–2159 | 24–35.983 | **DONE** 22 Dec 00:00 (21 Dec 18:13 run) | 720 fr native 1080p · 18:20→00:00 = 5 h 40 min wall · ≈ 27 s/frame (slow server, 2 cores; same scene ≈ 10 s on other servers) · joins checked at 1439/1440 and 2159/2160 (seamless) | parts/part2_1440_1679.mp4 + part2_1680_1919.mp4 + part2_1920_2159.mp4 (pieces, CRF 14; `final()` picks them up) |
| 2b | 2160–2879 | 36–47.983 | **DONE** 23:25 (21 Dec, 07:40 run) | 720 fr native 1080p · 2 h 09 min (10.7 s/frame) + 360 frames again after the camera fix, 71 min | parts/part2_2160_2879.mp4 |
| 3a | 2880–3479 | 48–57.983 | **DONE** 22 Dec 05:15 (00:13 run) | native 1080p · 600 fr · 00:32→05:14 wall (≈ 4 h 40 min incl. one server restart, resumed from saved frames) · ≈ 27 s/frame (slow 2-core server) · joins 2879/2880, 3119/3120, 3359/3360 seamless | parts/part3_2880_3119.mp4 + part3_3120_3359.mp4 + part3_3360_3479.mp4 |
| 3b | 3480–3599 | 58–59.983 | **DONE** 22 Dec 06:15 (00:13 run) | native 1080p · 120 fr · 05:21→06:12 · ≈ 28 s/frame · join 3479/3480 seamless | parts/part3_3480_3599.mp4 |
| 3c | 3600–4319 | 60–71.983 | **DONE** 22 Dec 11:57 (06:13 run) | native 1080p · 720 fr · 06:19→11:54 wall (5 h 35 min) · ≈ 27.9 s/frame (slow 2-core server, 22–29 s) · joins 3599/3600, 3839/3840, 4079/4080 seamless | parts/part3_3600_3839.mp4 + part3_3840_4079.mp4 + part3_4080_4319.mp4 |
| 4a | 4320–5039 | 72–83.983 | **DONE** 22 Dec 17:59 (12:13 run) | native 1080p · 720 fr · 12:20→17:59 wall (5 h 39 min) · ≈ 28.3 s/frame (slow 2-core server, 23–34 s) · joins 4319/4320, 4559/4560, 4799/4800 seamless; stills checked (A(t) readouts, 8.87 mm, 100×) | parts/part4_4320_4559.mp4 + part4_4560_4799.mp4 + part4_4800_5039.mp4 |
| 4b | 5040–5759 | 84–95.983 | TODO — PAUSED by owner STOP order 22 Dec 14:43 (all tasks off); next free part when the owner restarts (≈ 5.5 h on a 28 s/frame server) | | parts/part4_5040_*.mp4 pieces |
| 5 | 5760–7199 | 96–119.983 | TODO | | parts/part5.mp4 |
| 6 | 7200–8639 | 120–143.983 | TODO + audio mix, end card, concat, QA, schedule | | parts/part6.mp4 |

Render size: REFERENCES.md run 4 (21 Dec) recommends native 1920×1080 with `use_light_tree = False`, 6 spp + OIDN (10.45 s/frame on the SHAFT scene, flicker lower than 960×540 upscaled, restart pixel-identical). Time 20 frames of THIS scene before part 1; if > 12 s/frame use 1440×810. One setting for the whole film.
Reuse: studio/r3d/realkit.py, 24.12 shaft.py (arrow, curved_arrow, disc, box, cyl, materials, anchors) and composite.py (labels, formula panel, captions, tags, notes, audio).
Overlay lessons from 24.12: the font has no "∝" glyph; keep objects left of x = 1270 px while the formula panel is on; tags must stay above y = 950 px (captions); notes on a dark pill.

- `composite.py final` accepts sub-range files: `pieces(n)` uses part<n>.mp4 or, if absent, part<n>_<f0>_<f1>.mp4 files that tile the part. Do not commit a full part as well as its pieces (repo size).
- **21 Dec 22:12 camera change, 07:40 run (matters for part 3):** the three-bridge shot stood almost still 43.5–46.8 s. The camera now pushes in continuously from 42.0 to 51.5 s. Frames before 42.0 s and after 51.5 s are identical. Part 3 (from 48.0 s) must use the current `resonance.py`, and `anchors` must be run again.
