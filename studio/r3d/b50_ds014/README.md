# CAE-B50-DS014 — "Why a fast camera shutter is a moving slit" (Instagram Reel)

Batch CAE-B50 item 06 (batch/B50/REGISTER.md, brief batch/B50/MASTER_PACK.md §06). Producer task trig_01WTFQnEDep6hG1eo67e6TjQ, 25 Dec 2026 00:47 run.
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, light tree off, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2688 frames, 44.8 s.
Look (owner 23.12 + 24.12 lessons): light blue-grey studio #E1E9EB, matte graphite body #3C4046 (rough 0.55, grain bump), rubber grip/knurled focus ring, brushed aluminium dials with knurled rims, matte slate curtain blades #3F464D / #555D65 (0.50), steel levers (0.45), lime #8EA96B exposure on the sensor rows, muted blue-grey fan #7F97A6. Glass front element with real refraction. Soft key/fill/rim area lights, AgX Base Contrast. No orange/amber, no neon.

## Files
- `calc.py` → `calc_out.txt` — every number (v = 6 m/s, slit 6 mm at 1/1000 s, 48 mm at 1/125 s → full frame, 5 ms sweep, 36° fan turn, linkage angles).
- `geomcheck.py` → `geomcheck_out.txt` — layer gaps, shaft/lever/blade clearances over the full lever sweep, blade overlap (no light leak), slit width 6.00 mm, exploded-view order (lens out of the mount before the halves move, sensor moves only when the halves are clear). FAILS: none.
- `motion.py` — timeline, firing events (1/125 s ×500, 1/1000 s ×1000 twice), re-cocking, row exposure model, explode, fan.
- `scene.py` — camera body (two halves = rounded shell cut by booleans that move with each half), lens (lathe, 60 knurl ridges, glass element), shutter unit (base plate + aperture lip + screws, 2 curtains × 5 blades, 20 levers on 4 shafts, 20 pins), sensor (ceramic package, PCB, 24 row bands), tripod, pedestal fan. `scene.py photo DIR` renders 41 fan views over 5 ms.
- `photo.py` — builds the "photo" on the LCD: every row = mean of the fan views inside its own 1 ms window, rows start (1 − y/H)·4 ms (bottom row first because the lens inverts the image), + gamma 1.35 tone curve.
- `labels.py`, `composite.py` (overlays, live row-timing chart, karaoke, SFX, mix, encode), `voice.txt`, `voice.sh`, `voice_timings.txt`, `render_all.sh` (resumable).
- Order: `voice.sh`, `scene.py photo`, `photo.py`, `render_all.sh`, `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Physics shown
- Focal-plane shutter: two curtains just in front of the sensor. First curtain uncovers, second covers. Every row gets the set exposure time; the curtains need the travel time to cross 24 mm.
- Model: travel 4 ms for 24 mm → v = 6 m/s (uniform, simplified; real curtains accelerate). Wikipedia: Nikon FM2 (1982) 3.6 ms at 6.7 m/s; Copal Square (1965) 7 ms — so "about four milliseconds" is a typical modern value, labelled "real shutters: about 3–4 ms per crossing".
- 1/125 s = 8 ms ≥ 4 ms → slit 48 mm > 24 mm: whole frame open for 8 − 4 = 4 ms (the flash-sync idea: fastest full-open speed = travel time, here 1/250 s, not claimed on screen).
- 1/1000 s: second curtain starts 1 ms later → slit w = v·t = 6 m/s × 1 ms = 6 mm; each row 1 ms of light; first row opens at 0, last closes at 4 + 1 = 5 ms.
- Fan 20 rev/s (1200 rpm, example): 360° × 20 /s × 0.005 s = 36° during the sweep (7.2° blur within one row) → bent blades in the simulated photo. Fan drawn slowed ×40 in the video (stated on screen).
- Mechanism: each curtain = 5 blades on a lever pair keyed to two shafts 4.6 mm apart (parallelogram) → blades translate and stay level, spread to cover / fold to stack. Every part's position comes from the edge-position formula (motion.py) through θ = asin(...).
- Not conflated: this is the mechanical focal-plane shutter, not an electronic rolling shutter (the end question leaves that open).

## Sources (opened 25 Dec 2026)
- Wikipedia, "Focal-plane shutter" — https://en.wikipedia.org/wiki/Focal-plane_shutter (slit forms when the second curtain closes before the first has fully opened; vertical travel 24 mm; Copal Square 7 ms; Nikon FM2 3.6 ms at 6.7 m/s; distortion of very fast-moving objects).
- Fujifilm X, "What is sync speed" — https://www.fujifilm-x.com/en-gb/learning-centre/what-is-sync-speed (first/second curtain, moving slit at fast speeds, sync speed = fastest full opening).
- Brief's Pentax service PDF (pentax-manuals.com) could not be opened from this server (permission timeout); not relied on.
