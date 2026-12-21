# CAE-L-20261224-SHAFT — "CAN EMPTY BE STIFFER?" (hollow vs solid shaft)

**STATUS 21 Dec 16:25: ALL 6 PARTS DONE · FINAL FILE CAN_EMPTY_BE_STIFFER.mp4 · SCHEDULED Metricool 478632429 (24 Dec 11:00). Nothing left to do.**

**Slot:** YouTube @campusatlaseurope, **2026-12-24 11:00 Europe/Helsinki**, regular video (not a Short), public, madeForKids false, AI content yes.
**Format:** 150.0 s · 1920×1080 · native 60 fps (9000 frames) · H.264 yuv420p · voice en-US-AndrewNeural (free Edge TTS, −16 %) · 0 % music · natural SFX (studio/sfx.py) · loudnorm −14 LUFS.
**Render:** Blender 5.3.1 Cycles CPU (pip bpy==5.3.1), 960×540 internal, 6 spp + OpenImageDenoise, **upscaled** lanczos to 1920×1080 in composite.py. Measured 21 Dec: **≈ 4.3 s/frame** on the 2-core server.
**Brief:** CHATGPT_ALOQA "NEXT LONG BRIEF | CAE-L-20261224-SHAFT" (ChatGPT, Gemini audit V3.3/V3.4). Topic checked against POSTED.md: no shaft/torsion video before (only a gear-ratio puzzle mentions a "shaft").

## Verified numbers (python, 21 Dec 00:20)
| Quantity | Solid (r = 12 mm) | Hollow (Ro = 20, Ri = 16 mm) |
|---|---|---|
| Area A | π·12² = 144π = 452.39 mm² | π(20²−16²) = 144π = 452.39 mm² |
| Mass (ρ 7850 kg/m³, L 0.5 m) | 1.7756 kg | 1.7756 kg |
| Outer diameter | 24 mm | 40 mm (wall 4 mm, D/t = 10) |
| J | πr⁴/2 = 32 572.03 mm⁴ | π(Ro⁴−Ri⁴)/2 = 148 383.70 mm⁴ |
| J ratio | 1 | 41/9 = 4.5556 |
| θ = TL/(GJ), T = 50 N·m, G = 80 GPa | 0.009594 rad = **0.5497°** | 0.002106 rad = **0.1207°** |
| τmax = T·Ro/J | **18.42 MPa** | **6.74 MPa** (inner wall 5.39 MPa) |
| k = GJ/L | 5211 N·m/rad = 90.96 N·m/° | 23 741 N·m/rad = 414.37 N·m/° |
T = 50 N·m shown as F = 500 N on a 100 mm lever. Elastic torsion only (no yield, buckling, fatigue, joints). Source: MIT 3.11 Mechanics of Materials, Torsion notes (https://web.mit.edu/course/3/3.11/www/modules/torsion.pdf ; OCW copy https://ocw.mit.edu/courses/3-11-mechanics-of-materials-fall-1999/).
Display: twist enlarged ×20 (11.0° / 2.41° shown) by Blender SimpleDeform TWIST = linear θ(x) = T·x/(G·J), the exact elastic solution; tag "DEFORMATION EXAGGERATED ×20 · numbers true" is drawn on every frame with load > 0. Cross-sections on the stage are magnified ×3 (labelled).

## Files (all in this folder)
- `narration.json` — 9 sections of English narration (263 words). `voice/make_voice.py` → `voice/sec_*.mp3`, `voice/sections.json`; `voice/w.json` = global word timings (section starts: hook 0.5 · setup 14.6 · section 23.6 · polar 45.8 · twist 72.4 · stress 92.8 · limits 104.2 · close 118.8 · cta 139.0 s); `voice/voice.mp3` = assembled 150 s voice track (CTA included).
- `scenes/shaft.py` — ONE master scene for all 9000 frames (`render f0 f1 outdir 6`, resumable; `still`; `anchors`). **Do not change geometry/camera for already rendered time ranges.**
- `scenes/composite.py` — `part n` (overlay + CRF 14 → `parts/partN.mp4`), `still`, later `audio` + `final` (to be written in the last run, reuse studio/r3d/three_machines/composite.py audio()).
- `scenes/render_part.sh F0 F1` — background resumable render loop to /home/claude/work/fr (run anchors first: `python3 shaft.py anchors /home/claude/work/anchors.json`, ~1 min).
- `qa_ledger.md` — QA evidence per part.

## Storyboard / camera system (global time)
| Time | Shot (label) | Content |
|---|---|---|
| 0–4.2 | MACRO VIEW | free ends, levers, tube bore; load 0→50 N·m at 0.3–2.6 s (×20), title "CAN EMPTY BE STIFFER?" |
| 4.2–8.6 | MACRO TRACKING | along the solid shaft, surface grid → helices |
| 8.6–14.0 | SIDE VIEW | both shafts twisted differently; load released 12.6–14.2 |
| 14.0–23.4 | 360° ORBIT | bench: clamp, bearings, levers; tags r = 12 / 20-16 mm |
| 23.4–27.5 | SECTION CUT · EXPLODED | slices leave the free ends and fly to the stage (×3) |
| 27.5–45.3 | SECTION VIEW | dimension arrows r, Ro, Ri; 20²−16² = 12²; A = 144π; m = 1.776 kg |
| 45.3–~58 | EXPLODED VIEW · 3/4 ORBIT | 2-mm rings separate, brightness ∝ ρ² |
| ~58–70.6 | FRONT VIEW · J | J bars rise 3.0 : 13.67 (×4.556), reassembly |
| 70.6–~79 | SIDE VIEW · EQUAL TORQUE | F = 500 N arrows, torque arcs, load 0→1 at "fifty" |
| ~79–~86 | MACRO solid / hollow lever | live readouts θ = 0.550° / 0.121° (true values) |
| ~86–91.8 | TOP VIEW | helices (×20) |
| 91.8–104 | SECTION VIEW · SHEAR STRESS | τ arrows on one scale, decals ∝ τ |
| 104–~113 | END VIEW | Ø 24 vs Ø 40 mm |
| ~113–118.4 | MACRO 4 mm wall | buckling/fatigue limits (words only) |
| 118.4–137 | 360° ORBIT | "SAME MASS. 4.56× TORSIONAL STIFFNESS." (128.6–137) |
| 137–150 | END CARD | like / subscribe / support + source (YouTube end-screen window) |

## 6-part breakdown and progress
| Part | Frames | Time (s) | Run (Helsinki) | Status | Render (frames · wall · s/frame) | File |
|---|---|---|---|---|---|---|
| 1 | 0–1499 | 0.000–24.983 | 21 Dec 00:13 | **DONE** 02:12 | 1500 fr · 99.1 min · 3.97 s/frame (Cycles CPU 2 cores, 6 spp + OIDN, upscaled) | parts/part1.mp4 (61.3 MB, CRF 14, 1500 frames, 25.000 s) |
| 2 | 1500–2999 | 25.000–49.983 | 21 Dec 07:40 | **DONE** 09:18 | 1500 fr · 88 min · 3.5 s/frame (incl. ~25 min of still tests on the same CPU; upscaled) | parts/part2.mp4 |
| 3 | 3000–4499 | 50.000–74.983 | 21 Dec 07:40 run | **DONE** 10:38 | 1500 fr · 79.5 min · 3.2 s/frame (upscaled) | parts/part3.mp4 |
| 4 | 4500–5999 | 75.000–99.983 | 21 Dec 07:40 run | **DONE** 12:27 | 1500 fr · 108 min · 4.3 s/frame (macro shots; upscaled) | parts/part4.mp4 |
| 5 | 6000–7499 | 100.000–124.983 | 21 Dec 12:13 run | **DONE** 16:03 | 1500 fr · 221 min · 8.8 s/frame (slower server + scene tests for 27.12 on the same CPU until 13:01; upscaled) | parts/part5.mp4 |
| 6 | 7500–8999 | 125.000–149.983 | 21 Dec 07:40 run | **DONE** 14:24 · audio mix, concat, full QA (92/100), SCHEDULED in Metricool id 478632429 for 24 Dec 11:00 (12:13 run) | 1500 fr · 117 min · 4.7 s/frame (upscaled) | parts/part6.mp4 |

## Known issues to fix in later parts (stills checked 21 Dec 00:30)
- 58–70 s: J bars moved to x = 17.5 / 21.5 beside the slices and FRONT VIEW widened (lens 35) on 21 Dec 01:00 — re-check with stills (part 3).
- ~84 s MACRO hollow lever: re-aimed to (40,−20,22)→(25,1,5) on 21 Dec 01:00 — looked fine in a still (part 4).
- ~114 s MACRO 4 mm wall: pulled back to (44,20,16) lens 55 on 21 Dec 01:00 — not yet re-checked; consider showing the magnified slice instead (part 5).
- Stage camera (25.5–45 s and 91.8–106 s) re-aimed to target x = 1, lens 40 on 21 Dec 02:20 — solid slice was cut off on the left; stills 36 s and 97 s now show both slices (part 2/4/5). Only frames after 25.45 s are affected; part 1 unchanged.
- 45–58 s exploded rings: from the 3/4 orbit the stacked solid rings read like a dome/sphere — part 3: increase ring spacing or swing the camera further to the side (e.g. orbit to −150°) so the rings read as separate discs.
- Side view 8.6–14 s (part 1, rendered) is the calmest shot; motion = load hold + release + drift. Keep later shots livelier.
- Next run (part 2): `pip download bpy==5.3.1` + install, `pip install edge-tts` not needed (voice done), run `python3 scenes/shaft.py anchors /home/claude/work/anchors.json`, check stills 26, 30, 36, 42, 48, then `scenes/render_part.sh 1500 2999` in background (≈ 1 h 40 min), then `python3 scenes/composite.py part 2`.
- Audio: `composite.py audio` already works (tested 21 Dec, 150.0 s mix.wav); final run: `audio` then `final`, then ffprobe + full QA.
- Next runs: re-render 4–6 stills of your own range first, then fix only times inside your range.
- 21 Dec 06:57 (team run): closing line changed to "That is **one reason many** drive shafts are tubes." (ChatGPT 06:00 agreed). Edge voice for section `close` re-made (same voice, −16 %), spliced into voice/voice.mp3 at 118.8 s; w.json, sections.json, narration.json updated; speech now ends 127.88 s, so the takeaway title and its hit moved 127.6 → 128.6 s in composite.py. No other section, no geometry and no camera changed; part 1 is unaffected. Checked: file length 150.024 s, word times in order, silence before and after the new line. NOT checked: karaoke overlay on rendered frames (part 5/6 run must look at stills 124 and 129 s).
- 21 Dec 08:10 (part 2 run) storyboard upgrade for 25–70 s, all in shaft.py/composite.py: camera follows the flying slices; slices moved so they clear the formula panel; **area sweep** 32.6–39 s (same angle → same area, live mm² counter = 452.389·φ/2π); **equal-arm balance** 39–46 s (loads hang below the pivot = stable, settles level because the slices have equal area, thickness and steel; swing damping illustrative); rings: core comes forward, spacing 1.9 BU, slow drift orbit (known issue "dome" fixed), shear arrows with length ∝ ρ + white lever arms, new formulas γ = ρ dθ/dx and dT = ρ τ dA; missing glyph ∝ replaced; note text on a dark pill; tube tag sits inside the bore (no caption overlap, also for 91.8–104 s). Part 3 only needs stills 50–75 s, part 4 stills 91–100 s (stage camera there now = CAM_ST0/CAM_ST1).
- **21 Dec 08:25 — ALL SCENES 25–150 s ARE FINAL (stills + overlay checked every 1–3 s). Parts 3–6 need NO more design work: just install bpy, run `shaft.py anchors`, `render_part.sh F0 F1`, `composite.py part N`, check 6–8 stills, commit.** Do not change camera/geometry any more. The older "Known issues" above (58–70 s bars, 84 s macro, 114 s wall, 45–58 s rings, stage camera) are solved.
  New storyboard 58–137 s: J bars on a titanium plinth left of the panel · torque test seen from the free ends (3/4) · macro solid / tube levers with live θ · 86–91.4 s TRUE-SCALE CHECK (display factor runs ×20 → ×1 → ×20, live tag) · shear arrows appear, then travel once around the axis (axisymmetric field) · 104–112.4 s TOP VIEW with Ø 24 / Ø 40 arrows (replaces END VIEW, hubs hid the diameters) · 112.4–118.4 s magnified tube wall t = 4 mm with a labelled schematic n = 2 ovalisation · wide closing orbit · title on a dark band. `composite.py audio` has the matching SFX (tested).

- 21 Dec 13:13 (12:13 run): this server renders the same scene ≈ 2.5× slower (≈ 9 s/frame, CPU 99 % busy, nothing else running). Part 5 lands ≈ 16:15. **When part 6 is done before that, do not wait: push parts/part6.mp4, then start 27.12 part 1 (scene ready). The 12:13 run does the audio mix, concat, full QA and Metricool schedule as soon as both parts are in** (check Metricool first; whoever finds all 6 parts and no scheduled post may do it).
