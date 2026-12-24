# CAE-B50-DS004 — "How noise-cancelling headphones make sound disappear" (YouTube Short)

Batch CAE-B50 item 05 (batch/B50/REGISTER.md, brief batch/B50/MASTER_PACK.md §05). Producer task trig_01X4bY4jmmABRkTXEoQSF4Wh, 24 Dec 2026 18:47 run.
Real 3D, Blender Cycles 5.3.1, 540×960 internal, 6 spp + OpenImageDenoise, light tree off, **upscaled** (Lanczos) to 1080×1920, native 60 fps (every frame rendered), 2544 frames, 42.4 s.
Look (owner 23.12 + 24.12 review lessons): matte ivory shell #E8E6DF (rough 0.50), graphite protein-leather cushions #3A3D42 (0.62, sheen, bump), brushed aluminium yokes (0.45), mannequin test head #A7A39A (0.70), muted teal #4C9897 air beads, muted purple #857B9B for anti-noise (overlay). Soft key/fill/rim area lights, AgX Base Contrast, light grey studio. No orange/amber, no neon.

## Files
- `calc.py` → `calc_out.txt` — all numbers (wavelength, quiet zone, air displacement, exaggeration/slow-motion factors, delay residuals).
- `geomcheck.py` → `geomcheck_out.txt` — clearances: cushion 0.30 mm off the head, pad 8.9 mm over the head, beads, cone/coil/magnet travel, PCB 4.9 mm from the shell.
- `motion.py` — timeline, ANC on/off, wave formula for the beads, cone motion.
- `scene.py` — headphones (lathe-built cups: shell, cushion, baffle, cone, dust cap, surround, voice coil, top plate, magnet, back plate, pole piece, basket spokes; outer feed-forward mic, inner feedback mic, PCB + chip; yokes, pivot pins, sliders with size marks, headband + pad), superellipsoid mannequin head with ear-canal holes, 600 random air beads outside, 26 inside the cushion. Cutaway = 180° lathe sweep (front half removed), section faces in lighter matte.
- `labels.py` (anchors through the camera), `composite.py` (overlays, live oscilloscope, delay plots, karaoke, SFX, mix, encode), `voice.txt`, `voice.sh`, `voice_timings.txt`, `render_all.sh` (resumable).
- Order: `voice.sh`, `render_all.sh`, `labels.py`, `composite.py audio`, `composite.py video OUT`.

## Physics shown
- Outside mic measures the noise p₁ = A sin(2πft); electronics invert it; the speaker cone plays p₂ = −p₁; at the ear p₁ + p₂ ≈ 0 (superposition).
- Beads = air parcels moved by the travelling-wave formula ξ = a·sin(2π·f_vis·t + 2πx/λ) with the REAL wavelength λ = 1.715 m (only time is slowed ×400, displacement exaggerated ×7 784: real 0.385 µm for 0.2 Pa at 200 Hz). Bead shade ∝ pressure (cos of the phase). Inside the cushion the amplitude falls to the model residual 6.3 % when ANC is on.
- λ = c/f = 343/200 = 1.715 m; zone of quiet (≥ 10 dB) ≈ λ/10 (Elliott, Joseph & Nelson 1988, diffuse-field result) → 17 cm at 200 Hz, 1.7 cm at 2 kHz.
- Delay model (ours, labelled "model"): an inverted copy late by τ leaves |1 − e^(−iΔφ)| = 2 sin(πfτ), Δφ = 2πfτ. τ = 50 µs is an example value, not a product spec. 200 Hz: Δφ 3.6°, 6.3 % left (−24.0 dB); 2 kHz: Δφ 36°, 61.8 % left (−4.2 dB) → voice "about sixty percent". Above 1/(6τ) = 3.3 kHz this simple model cancels nothing.
- Audio: the engine hum heard in the video follows the same model (each harmonic scaled by its own 2 sin(πfτ) when ANC is on) → measured hum level −14 dBFS (off) → −34 dBFS (on).
- Stated qualitatively: steady low noise is easier than a sudden, higher shout; cushions block high frequencies passively (note on screen). No hearing/medical claim, no whole-room claim (the end question asks it).

## Sources (opened 24 Dec 2026)
- S. J. Elliott, P. Joseph, P. A. Nelson, "Active control in diffuse sound fields", Proc. IoA / ICA 1988 — https://www.ioa.org.uk/system/files/publications/SJ%20ELLIOTT%20P%20JOSEPH%20PA%20NELSON%20ACTIVE%20CONTROL%20IN%20DIFFUSE%20SOUND%20FIELDS.pdf ("the zone of quiet … has a diameter of about one tenth of a wavelength").
- UK HSE, "Active control of low-frequency, pure-tone noise" — https://www.hse.gov.uk/NOISE/casestudies/soundsolutions/puretone.htm ("effective noise reduction by this technique is possible only for low-frequency pure tones").
- Scientific American, "How do Active Noise Canceling Headphones Work?" — https://www.scientificamerican.com/article/how-do-active-noise-canceling-headphones-work/ (inverted wave, destructive interference, works for one listener at the ear).
- Brief's source (University of Illinois Q&A, https://van.physics.illinois.edu/ask/listing/30107) could not be opened from this server; not relied on.
