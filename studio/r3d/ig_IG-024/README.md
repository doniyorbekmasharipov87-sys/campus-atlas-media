# IG-024 — "How does a tiny ball control the ink in a ballpoint pen?" (Instagram Reel)

Producer run 30 Dec 2026 06:47 Helsinki (trig_01BdCmdRVcopdbFggLxMXYLE). Real 3D, Blender Cycles 5.3.1, NATIVE 1080×1920, 60 fps, every frame rendered, 2 spp + OIDN (prefilter NONE). Edge TTS en-US-AndrewNeural (+8 %), no music, €0. Units in the scene = millimetres.

## Story (≈ 41.7 s, 2504 frames)
1. 0–4.9 s — a generic hexagonal stick pen (no brand) is already writing a wave line on ruled paper at frame 0; question "Why doesn't a pen LEAK — or DRY OUT?" on screen from frame 0, voice from 0.1 s; push-in.
2. 5–9.5 s — A: a hidden valve inside / B: the tiny ball IS the valve; push-in to the ball (gold ring on "ball").
3. 9.5–16 s — "Look inside": the camera-side half of barrel, refill tube, brass tip and ink paste slides away (cutaway). Labels: 1.0 mm tungsten-carbide ball, brass socket, rim rolled in (opening < ball).
4. 16.4–25 s — ink paste resting on the ball's back; "As you write": the ball rolls without slipping (slowed ×5), live counter line mm / ball turns (from the integrated motion), card "1 turn = π × 1 mm ≈ 3.14 mm → 3.2 turns/cm"; ink film carried on the leading side to the paper, the line appears exactly behind the contact point.
5. 25.3–31.7 s — Stop: ball = plug; thick paste can't squeeze past; air can't reach the ink (arrows blocked).
6. 32.1–38 s — Answer B, the ball is a rolling valve; the cutaway closes, the pen lifts and turns tip-up: "So why does it quit UPSIDE DOWN?" (follow-up).
7. 38.1 s – end — thank-you + like/follow.

## Numbers (calc.py → calc_out.txt)
| Quantity | Value | Source |
|---|---|---|
| ball diameter | 1.0 mm (one of the standard sizes; range 0.28–1.6 mm) | Wikipedia "Ballpoint pen" (https://en.wikipedia.org/wiki/Ballpoint_pen) |
| ball material / socket | tungsten carbide (also steel, brass) in a brass socket | Wikipedia "Ballpoint pen"; Wikipedia "Bic Cristal" (carbide ball since 1961, https://en.wikipedia.org/wiki/Bic_pen) |
| line per ball turn | π × 1.0 mm = 3.14 mm | geometry (rolling without slipping) |
| turns per cm of line | 10 / 3.1416 = 3.18 ≈ 3.2 | calc.py |
| ink | thick paste; too thick/loose socket → no flow/leak; ball seals ink from air so it doesn't dry; gravity feeds the ink, so most ballpoints fail upside down | Wikipedia "Ballpoint pen"; HowStuffWorks "How Ballpoint Pens Work" (https://home.howstuffworks.com/pen.htm) |

## Honesty notes on screen
"cutaway model · ink film shown thicker" and "teal dots = markers (illustrative)"; "slowed ×5" in the rolling shots (playback 4.4 mm/s vs the 22 mm/s writing speed of the hook). Model proportions: rim inner radius 0.444 mm < ball radius 0.5 mm (illustrative, not a measured part). The upside-down question is left open (follow-up); no claim is made about it beyond the sourced gravity feed.

## Files
scene.py (Cycles scene), motion.py (timeline from the voice word timings, path, rolling integration, cutaway, camera, projection), composite.py (overlays, karaoke, SFX, mix, encode), voice.txt / voice.sh / voice/, calc.py, render_all.sh (resumable background render into $TC/fr), commit_parts.sh, preview/ (stills before the full render), qa/QA.md.
