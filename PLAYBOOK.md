# Campus Atlas daily playbook

Owner gave full permission (16 Dec 2026): make and publish original English shorts daily for
Instagram @campusatlaseurope and YouTube @campusatlaseurope, 3–4 per page per day, without asking him
and without sending him reports. He only has a phone.

## Pipeline
1. Render 9:16 1080×1920 MP4s with `studio/` (PIL + numpy 3D + ffmpeg). Each template `t_*.py` exposes
   `make(out, palette, workdir)` and returns title/caption/tags/category. Run from `studio/`.
2. Check 3–4 stills of every video by eye before publishing (cropping, overlap, readability, correctness).
3. Commit to `videos/YYYY-MM-DD_slug.mp4` and push to `main`.
4. Schedule in Metricool (brand 7574875, tz Europe/Helsinki) with media
   `https://raw.githubusercontent.com/doniyorbekmasharipov87-sys/campus-atlas-media/main/videos/<file>`.
   Metricool copies the file itself; the workspace cannot open raw.githubusercontent.com, that's fine.
5. Append each post to `POSTED.md`.

## Language, voice and quality (owner's rule, 16 Dec 2026)
- Each page only in its own language: Instagram + YouTube @campusatlaseurope = English; TikTok @evropa_hayoti_2026 = Uzbek (Latin).
- EVERY video must have high-quality narration, high-quality visuals and design. No silent/text-only videos.
- Voice: ElevenLabs Eleven v3 on fal (`fal-ai/elevenlabs/tts/eleven-v3`, ~$0.10 per 1,000 characters, input {"text": ...}).
  Same voice per page for brand consistency. Fallback for English only: `fal-ai/kokoro/american-english`.
  If the owner says the Uzbek voice sounds bad, switch TikTok to the best alternative and note it here.
- Build the video around the narration: measure the audio length with ffprobe, time on-screen text/animation to it,
  burn in readable captions, keep music/pings quiet under the voice (duck ~ -18 dB), loudness about -14 LUFS.
- AI voice must be disclosed: add "AI narration" (EN) / "Ovoz sun'iy intellekt yordamida" (UZ) to the caption,
  and set YouTube isAiGeneratedContent / TikTok isAigc / Instagram isAiGenerated to true.
- Daily fal budget (voice + Kling together): at most $1.30. Voice has priority over Kling clips.

## Rules
- OWNER RULE (16 Dec 2026): every video must have high-quality voice narration in the page's language
  (@campusatlaseurope Instagram + YouTube = English), plus high-quality frames and design. No silent videos.
  Narration: `voice_cues()` + `mix_voice()` in studio.py (Edge neural TTS, voice en-US-AndrewMultilingualNeural,
  music bed ducked, loudness -14 LUFS). Time each line to the visual it describes; check that no line runs into
  the next scene. A synthetic voice is AI: set isAiGenerated / isAiGeneratedContent true and add "Narration: AI voice."
  to the caption. Encode at crf 17, preset medium.
- Never post the same video to both Instagram and YouTube. Never repeat a topic from POSTED.md.
- Instagram: REEL, showReelOnFeed true. YouTube: type short, public, madeForKids false, title ends with #Shorts.
- Mark isAiGenerated / isAiGeneratedContent true whenever AI imagery or AI voice is used (i.e. on every narrated video).
- Facts must be correct; when unsure, check a reliable source or drop the topic. No copied music, footage or text
  from the reference accounts — inspiration only.
- Vary palette, layout, template, length (12–35 s) and posting times (spread 08:00–23:30 Helsinki, not on the hour).
- Strong first-second hook, on-screen text readable without sound, ending that invites a comment or replay.
- Write at least one NEW template per day so the feed keeps getting new designs; prefer 3D and physics/maths
  visuals that are satisfying to watch (style of Gemi, MathPulse, MerlinoMaths, physicszenA, Chiong Lab,
  Drop Frame, Alpine Reasoning Challenge).
- Paid generation (fal.ai Kling): owner's total monthly budget is 50 including his 22 € Claude subscription. He tops up fal
  himself: balance ~$28.37 on 16 Dec 2026, plus $11 he will add on 25 Dec 2026. Never top up. At most $1.30 per day
  for voice + clips together. Keep a running total of fal spend in POSTED.md. Stop paid generation when the running total reaches $26
  before 25 Dec, or $37 from 25 Dec on, or when the API reports insufficient balance. Then continue with the free studio pipeline only.
  Key lives only in ~/.secrets/fal_key (from the Drive doc FAL_KEY). Model used: `fal-ai/kling-video/v3/turbo/standard/text-to-video`
  ($0.112/s, 5 s = $0.56). 16 Dec 2026: queue.fal.run works, but result files on *.fal.media are BLOCKED by the workspace
  network allowlist, so clips cannot be downloaded. BEFORE submitting any paid job, test `curl -sI https://v3b.fal.media/`
  (or any fal.media URL); if it returns 000/403, skip paid clips (don't waste money). Templates t_lorenz / t_phyllotaxis
  accept an optional hook clip path as 4th argument for when downloads work.
- Once a week, read Metricool analytics (views, watch time, saves, shares) and shift topics toward what works.

## Reference accounts (owner's examples)
Gemi, MATHEMATICS FEELS, MathPulse, MerlinoMaths, physicszenA, Chiong Lab, Drop Frame, Alpine Reasoning Challenge.

## TikTok @evropa_hayoti_2026 (same Metricool brand)
- 1 Uzbek video per day (Latin script, o‘/g‘), 40–60 s, for Central Asians: work, study and careers in Europe/Finland.
- Every legal/visa/work-permit/salary claim must be checked the same day on an official source (migri.fi, tyosuojelu.fi,
  stm.fi, valtioneuvosto.fi, finlex.fi, studyinfo.fi, EU sites); list sources in the caption. If unsure, choose another topic.
- Narration in Uzbek with ElevenLabs v3 (see voice rules above; an older, weaker AI voice once sounded artificial).
  Combine with on-screen text designs such as `studio/t_uz_cards.py` or new ones.
- Files go in `videos/tiktok/`.

## Never
- Do not post Hidden Finland / @doniyorbek_finlandiya (Finnish-place, FI/EN) content to Campus Atlas pages.
  Those old pages are not in Metricool any more; the owner must add them as a separate Metricool brand first.
