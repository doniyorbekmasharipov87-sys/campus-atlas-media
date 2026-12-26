# ML fix — Miko & Lili Shorts "Toshbaqa" + "Qish": full-screen 9:16 WITHOUT cutting the picture (owner, live chat 26.12.2026 ~06:50)

Owner's wishes (in his words, chat 26.12): fill the whole Shorts screen, remove the ugly blurred bars above and below,
fill the free space with the cartoon's OWN background, do not touch music/voice; background must be sharp, colours not dull,
HD; the picture must NOT be cut at the sides. Owner chose **AI background extension (outpainting)**.

Why not done yet: the session that got the order (scheduled producer environment) has no RUNWAYML_API_SECRET / FAL_KEY
(api.dev.runwayml.com → 401, keys only in the Default environment). Delivered meanwhile (not wanted as final):
crop-to-fill reframes (sides cut) — the owner uploaded the Toshbaqa one to YouTube: https://youtube.com/shorts/crPZJdhe2ww

Inputs here:
- `*_original_upload.mp4` — owner's files (1080×1920 60 fps; real picture = 4:3 band 1080×810 at y=500, blurred copy above/below).
- `*_band_1080x810.mp4` — the band only, colour-lifted (eq contrast 1.07, saturation 1.25, gamma 0.97, CAS 0.4), original audio.
- `sr.py` — Real-ESRGAN realesr-animevideov3 x4 on CPU (≈ 3.3 s/frame on 2 cores) for the crop path; `*_crop.expr` = reframe paths.

TODO for a session WITH the keys (Default environment):
1. Split each band video at its shot cuts (Toshbaqa: 1.9 2.867 4.133 5.633 6.417 9 13 15.367 16.917 19.217 21.6 24.933 27.517 s;
   Qish: 3.567 5.95 9.283 12.117 13.733 15.567 17.283 21.15 s, fast transition 18.7–19.2).
2. Each shot → video outpaint/reframe to 9:16 keeping the ORIGINAL 4:3 pixels unchanged in the middle (check the current model
   list: Runway video-to-video / expand, or fal Luma Ray-2 reframe; read the docs first, log task ids + credits in ANIM/STUDIO.md).
3. Composite: original band pasted back pixel-exact at the centre, AI extension only above/below, soft 24 px feather; scale to
   1080×1920 (AI output is usually 720p/24 fps → upscale the extension only; band stays native 60 fps).
4. Colour lift as above, x264 CRF 15, yuv420p, 60 fps CFR, audio stream-copied (md5 of audio must equal the original).
5. Check stills of every shot at phone size; send both MP4s to the owner. Nothing is scheduled without his OK.
