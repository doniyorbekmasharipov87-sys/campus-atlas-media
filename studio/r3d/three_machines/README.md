# THREE MACHINES. THE PHYSICS BEHIND THEM. — owner's QUALITY REFERENCE (20 Dec 2026)
Every new Short, Reel and Sunday video must match this quality.
- `scenes.py` — Blender Cycles scenes (press with cutaway + Hertz disc, exact involute 20:60 gears with bearings + exploded view, steel ball vs glass with 3D cracks). Each part is driven per frame by `update(t)`; camera system: macro, 360° orbit, cutaway, side, exploded, slow motion. Usage: `python3 scenes.py <press|gears|impact> <f0> <f1> <outdir> [spp]`, or `... still <t1,t2> <outdir>`.
  This copy renders 16:9 (RES 960x540, sensor_fit VERTICAL, shift_x 0.09). For 9:16 Shorts set RES = (540, 960), sensor_fit AUTO / sensor_height 36, shift_x 0.
- `composite.py` — upscale to 1920x1080, overlay (view labels, titles, formulas one at a time in a side panel via matplotlib mathtext, karaoke captions, "Magnified view"/"Illustrative model" notes, end card with a warm like/subscribe request), audio mix (voice + CTA voice + natural SFX from studio/sfx.py, no music, loudnorm −14 LUFS), per-segment encode and final concat. For 9:16 use the earlier 1080x1920 layout (formulas bottom panel, captions y≈1470).
- `render_all.sh` — background chunked render with resume (skips existing frames).
- Measured cost: 960x540 (or 540x960), 6 spp + OIDN ≈ 7–12 s/frame on the 2-core server → 60 fps ≈ 1 h per 7–8 s of video.
- `Campus_Atlas_Advanced_Engineering_SCRIPT_CALCS_METADATA.md` — narration, every calculation, sources, YT/IG metadata.
