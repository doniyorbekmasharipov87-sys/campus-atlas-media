# One chain: how all connected services work together (25 Dec 2026)

Rules live in PLAYBOOK.md (top banners) and ANIM/STUDIO.md; this file only says which tool does which step.

| Step | Tool | How |
|---|---|---|
| 1. Brief | Google Drive (connector) | Read CHATGPT_ALOQA and the newest CHATGPT_TAVSIYA in folder 1cGwXGVuSpDHMhECATCuBS6ulUANmILhO. Advice, not authority. |
| 2. Plan | repo | Unit in ANIM/REGISTER.md, characters in ANIM/CHARACTER_BIBLE.md, plan in studio/anim/<id>/PLAN.md |
| 3. Pictures, video, music, effects | Runway API | `python3 studio/hub.py run ...` (dry run first, then `--item --max --go`) |
| 3b. Second provider | fal.ai API | `studio/falapi.py` (voice, transcription). `hub.py status` must show fal.ai OK first. |
| 3c. Free tools | Blender, `studio/sfx.py`, Edge voice (`studio/edge_words.py`, needs `pip install edge-tts`) | no cost |
| 4. Edit | ffmpeg, studio/anim/<id>/edit.py | local |
| 5. Check | `python3 studio/hub.py qa FILE.mp4` | technical numbers only; story and picture are judged by watching the frames |
| 6. Approval | owner, in the live chat | no new animation is published without the owner's yes to the MP4 |
| 7. Publish | Metricool (connector), brand 7574875, Europe/Helsinki | getScheduledPosts first, then createScheduledPost with the raw.githubusercontent.com URL of the committed MP4 |
| 8. Results | Metricool analytics; Windsor.ai (connector) as a second source for Instagram | write to ANALYTICS.md; missing = N/A |

Start of a session: `python3 studio/hub.py status`.

Limits
- Runway outputs measured so far are 24 fps.
- Higgsfield: connected read-only with 0 credits, so it is not part of the chain.
- Windsor.ai: trial plan, Instagram only. YouTube and TikTok numbers come from Metricool.
- TikTok publishing is stopped by the owner (PLAYBOOK.md).
- YouTube upload quota resets at 10:00 Helsinki; earlier slots can fail with "Quota exceeded".
- studio/hub_models.json holds Runway prices read on 25 Dec 2026. Refresh it from the Runway connector (list_models) when prices change.
