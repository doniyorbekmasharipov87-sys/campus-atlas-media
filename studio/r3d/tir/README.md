# Total internal reflection — "Light only goes straight. How does it turn?" (Instagram Reel, 21 Dec 2026 17:00, V3.8 slot)

Made by the 21 Dec evening one-off run as the separate Instagram original required by owner order V3.8 (the gyroscope Short went to YouTube 17:00).
Real 3D Blender Cycles 5.3.1, 540x960, 6 spp + OpenImageDenoise, 8 transmission bounces, upscaled to 1080x1920, 60 fps, 33.4 s.
Black glossy floor, glass rods (n = 1.50) in titanium clamps with chrome bolts, violet anodised posts, cyan laser beam;
cyan (left) / violet (right) rim lights + key + a backlight that is visible only through the glass. Owner palette, no orange.

- `tir_trace.py` — exact meridional-plane ray trace (Snell + unpolarised Fresnel) through a rod: straight leg → half-circle bend → straight leg.
  Rod A, bend radius 5 cm, half-thickness 0.8 cm, laser 26° to the axis: 11 wall hits, all total internal reflection, smallest angle 44.8° > 41.8°;
  exits the far face and lights a card. Rod B, bend radius 2 cm: first bend hit at 25.7° < 41.8° → Fresnel T ≈ 95 % escapes, 4.4 % continues.
- `scene.py` — the beam is the traced path (emissive tubes revealed by a light front drawn billions of times slower), sparks at each hit,
  normal line + angle arc at one reflection (62.2°) and at the leak (25.7°), magnified optical-fibre model (jacket, coating, cladding, core) in
  an exploded/cutaway view. Cameras: wide hero → tracking the light front → macro of one reflection → orbit → tight bend → fibre cutaway → pull-back.
- `composite.py` — labels, A/B-style question at frame 0, live reflection counter, formulas one at a time synced to the narration, karaoke captions,
  model line, end card (Like + Follow); SFX from the trace times (soft glass pings at reflections, ping + whoosh at the leak, laser click,
  whooshes on camera moves), NO music, loudnorm −14 LUFS.

## Narration (Edge en-US-AndrewNeural +4 %)
Light travels in straight lines. So how does it follow this bend? Watch: it hits the wall, and bounces back. Every single time. To escape the glass,
light must hit the wall almost head-on. Hit it at more than forty-two degrees, and it's trapped. That's total internal reflection. But bend the rod
too tightly, and the light hits too steeply. It leaks out. That's how fibre-optic cables carry the internet under oceans. After a hundred kilometres,
over one percent of the light is still there.  CTA: Thank you for watching! If you enjoyed it, a like and a follow truly helps us. Thank you!

## Numbers and sources
- θc = arcsin(1/1.50) = 41.81° (glass); water n = 1.33 → 48.8°.
- Fibre: Corning SMF-28 Ultra max attenuation ≤ 0.18 dB/km at 1550 nm (product information sheet PI-1424) → 100 km = 18 dB → 10^−1.8 = 1.6 % remains.
- Real fibres guide light at a core–cladding boundary with slightly lower cladding index (said on screen); core ~8 µm, cladding 125 µm, coating ~250 µm.

## Filter (surprise · first frame · curiosity · 3D · science · originality · motion · SFX · rewatch · clarity)
Before production: 8·8·9·8·9·7·8·6·8·9 = 80.
Finished video: 8·8·9·8·9·7·8·6·8·9 = 80 → publish. QA: ffprobe 1080x1920, 60 fps, 2004 frames, 33.4 s, −14.0 LUFS; 20.0 s is a hard cut (rods → fibre).
