# ML01 — Miko & Lili Adventures, episode 1 (ocean) — 28 s, 9:16

Status: v2 done (ML01_v2_1080x1920.mp4), waiting for the owner's review. Nothing published.

## Inspiration (owner's screenshots, 25 Dec 2026)
Source: two Instagram profile screenshots. The videos themselves were NOT watched (Instagram is not reachable from this environment), so notes on motion, sound and length are not included. View counts are as shown; upload dates are unknown, and three Yuuva reels are pinned.
| Reel cover | Views | What the cover shows |
|---|---|---|
| yuuvaworld | 89.6 M | child and a huge green creature nose to nose, tongue out; tight close-up |
| yuuvaworld | 19.8 M | child holds a baby turtle against a block of ice; one simple caring act |
| yuuvaworld | 2 M | poster with dragons, castle, many characters, title |
| emmaslittleworld3d | 829 K | father and child, two ice lollies; one small everyday moment |
| emmaslittleworld3d | 19.1 K / 13.8 K | standing poses, no clear action |

Our reading (hypothesis, to test with our own numbers): the strongest covers have one child + one creature + one readable emotion, close to camera, big size contrast, and an action understood without words. We take these principles only; characters, stories and shots stay our own.

## Changes to the script
- Hook in the first second: K1 starts on the sneeze itself, not before it.
- Closer framing: push in to faces in K2, K3 and K5.
- One action per shot; dialogue cut to 2–3 very short lines so it works without sound or language.
- Ending loops to the start: after K5 the whale's nose twitches again.
- K1 fish changed from clownfish to our own yellow-turquoise fish: the image model blocked the clownfish version as third-party content.
- K3: the crab holds Miko's air-tank strap instead of his clothes.

## Shots
| Shot | Time | Action | Keyframe |
|---|---|---|---|
| K1 | 0–3 s | whale sneezes, fish spins in the bubble | keyframes/K1.png |
| K2 | 3–8 s | turtle in the net, octopus has knotted itself | keyframes/K2.png |
| K3 | 8–15 s | tug-of-war Miko and crab | keyframes/K3.png |
| K4 | 15–23 s | starfish for the crab, turtle is free | keyframes/K4.png |
| K5 | 23–28 s | heart bubble, octopus winks, whale's nose twitches | keyframes/K5.png |

## Cost
Keyframes: nano_banana_3 2K, reference ANIM/ref/miko_lili/ocean_cast.png, 5 x 6 = 30 credits (one blocked attempt was not charged; balance 4755 -> 4725).
Video estimate, happywan image_to_video: 28 s x 10 = 280 credits at 720p, x 20 = 560 at 1080p, before retakes.

## Draft result (25 Dec 2026)
28.0 s, 24 fps, H.264/AAC, -14.3 LUFS, peak -1.3 dBFS. Clips are 720x1280 and upscaled to 1080x1920 in the edit (edit.sh). No retakes; total for the episode 320 credits.
- Dialogue-free: sound effects from the video model plus an instrumental track. Audio was checked by level only, not by listening.
- Not done: the loop ending with the whale's nose.
- Small flaw: in K2 the octopus's knotted tentacles turn into green net rope half-way.

## v2 (25 Dec 2026) — owner feedback on the draft: 75/100, joins visible, not natural enough, needs a voice, free tools only
Owner decisions: everything in English, spoken lines only, NO on-screen text.
- Joins: hard cuts replaced by rising-bubble wipes; colour of each shot eased from the previous one; the end flows back into the first frame (loop).
- Voice: free Edge TTS. Lili and Miko = en-US-AnaNeural (Miko pitched lower), narrator = en-US-AndrewMultilingualNeural. Lines: "Uh oh! The whale sneezed!" / "Miko, look! The turtle is stuck!" / "Hey! Let go, Mister Crab!" / "Here! This is for you!" / "One, two, three, and free!" / "Yay! Best friends!"
- Sound: effects and music dip under the voice; bubble sounds on the joins.
- 25.5 s, 24 fps, 0 credits. Script: edit2.py. Clip analysis found no frozen or dropped frames; the visible breaks were the cuts.
- Limits: lips are not synced to the lines; clips are still 720p sources; sound was measured, not listened to.
