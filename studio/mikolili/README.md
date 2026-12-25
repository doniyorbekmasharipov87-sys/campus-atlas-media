# Miko & Lili — cheap + quality video system

One episode = `ANIM/miko_lili/<ep>/episode.json` (style, character refs, shots with keyframe prompt, motion prompt, SFX prompt). Characters always come from the same reference images (`ANIM/miko_lili/ref/lili_face.png`, `lili_body.png`, owner refs), so Lili looks the same in every shot.

## Steps (each needs the owner's OK before the next paid step)
| Step | Command | Model | Est. credits (≈ $0.01 each) |
|---|---|---|---|
| 1 Keyframes, 2 variants per shot | `make.py keyframes ep01` | gen4_image 720:1280 | 6 shots × 2 × ~8 ≈ 100 |
| 2 Contact sheet → owner chooses | `make.py sheet ep01`, then `make.py pick ep01 <shot> <variant>` | — | 0 |
| 3 Test video (cheap) | `make.py video ep01 --tier test` | gen4_turbo 720p, 5 s | 6 × 25 ≈ 150 |
| 4 Sound | `make.py sfx ep01`, `make.py music ep01` | eleven_text_to_sound_v2 | ≈ 60 |
| 5 Test cut → owner watches | `make.py assemble ep01 --tier test` | ffmpeg (free) | 0 |
| 6 Final video (only approved) | `make.py video ep01 --tier final` + `assemble --tier final` | kling3.0_pro 1080p | 6 × 5 s × ~24 ≈ 720 |

Cheap path (test quality, 720p upscaled): ≈ 300 credits ≈ $3 per 30 s episode. Quality path: ≈ 1000 credits ≈ $10. Re-runs only for shots that fail; existing files are never regenerated.

## Guards
- Daily cap: `MIKO_DAILY_CAP` (default 300 credits); every task logged in `ANIM/miko_lili/costlog.jsonl` (`make.py cost`). Estimates; the real balance is in the Runway dashboard.
- Keys: `RUNWAYML_API_SECRET` from the Default cloud environment, never printed.
- Sounds: generated SFX, or Freesound CC0 / CC BY with credit only (never NC).
- Kids' channel: friendly animals, nothing scary; YouTube "made for kids" set correctly; AI content disclosed.
- Nothing is published by these scripts; the owner approves the final MP4 first.

Prices are estimates from the Runway price list read on 25 Dec 2026 (ANIM/STUDIO.md) and can change.
