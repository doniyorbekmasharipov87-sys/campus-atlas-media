# Animation register (owner order 25 Dec 2026)

Rules: a run takes ONE unit (first TODO in list order, or a CLAIMED/IN_PROGRESS unit older than 8 h with no new commit). Claim = status + Helsinki time + run, commit + push BEFORE work. Build in studio/anim/<id>/. Standard + QA: ANIM/STUDIO.md. Publish only if every QA category ≥ 95 % (0 critical); else BLOCKED with the reason. **Pilots and the first episodes are NOT scheduled until the owner has seen the MP4 and approved it (plan CAE-REPLAN-BUDGET-5EUR).** WAITING_SCRIPT rows are not taken; a run with no TODO row ends.

| # | ID | Platform | Series | Title / logline | Status | Run / time | Output / Metricool id |
|---|---|---|---|---|---|---|---|
| 01 | P01 | YouTube Shorts (to confirm) | Tiny Campus (Bobo / Pip) | PILOT TC-001 "The Perfect Gift" — 12 s / 720 frames native 1080×1920 60 fps (plan CAE-REPLAN-BUDGET-5EUR). Script + character sheet are in the owner's chat with Gemini, NOT in the repo yet. | SUPERSEDED | owner plan 25.12 ~10:20 → replaced by A07 (60–90 s test episode) | |
| 02 | P02 | Instagram Reels (to confirm) | Frosty Box (Fli / Mugo) | PILOT FB-001 "Too Close" — 12 s / 720 frames native 1080×1920 60 fps. Script not in the repo yet. | SUPERSEDED | owner plan 25.12 ~10:20 → Frosty Box test episode after A07 | |
| 03 | A01 | — | both | CHARACTER BIBLE v1 (ANIM/CHARACTER_BIBLE.md) — Bobo, Pip, Fli, Mugo | DONE (draft, review by owner/Gemini) | owner live chat 25 Dec 10:30 | ANIM/CHARACTER_BIBLE.md |
| 04 | A02 | — | Tiny Campus | 3D: upgrade studio/anim/lib/bn_chars.py Bolt→BOBO, Nib→PIP to the Bible (paint chips, spring base, bulb glow, tail "?", fur sheen) + turnaround (front, 3/4, side, back) + 8 expressions each, 1080×1080 stills, ANIM/ref/ | TODO | | |
| 05 | A03 | — | Frosty Box | 3D: FLI model (studio/anim/lib/fb_chars.py: knit bump + fuzz, button eyes with lids, thumb arm, cuff base, unravelling thread curve) + turnaround + 8 expressions | TODO | | |
| 06 | A04 | — | Frosty Box | 3D: MUGO model (terracotta pot, bark trunk with eyes/lids, needle-tuft brows, instanced needle clusters, cone) + turnaround + 8 expressions; windowsill set v1 (studio/anim/lib/fb_set.py) | TODO | | |
| 07 | A05 | — | both | ANIMATION LIBRARY v1 (studio/anim/lib/actions.py): idle/breath, walk or hop per character, look-at, blink, surprise, sad sag, happy bounce, fall + recover, key wind-down (Bobo), shiver (Fli), needle drop (Mugo); 10 s test reel per series, native 1080×1920 | TODO | | |
| 08 | A06 | — | Tiny Campus | COMPARISON TEST: one 10 s scene ("Bobo's key runs down") — Blender CPU (done here), Blender GPU, Runway image_to_video from the Blender keyframe (2 models); table: QA score, wall time, € | WAITING_ACCOUNTS (Runway project + key + credits; GPU account) — Blender CPU part may be done | | |
| 09 | A07 | YouTube (owner approval before publishing) | Tiny Campus | TEST EPISODE 60–90 s "The Perfect Gift" (storyboard from Gemini or Claude), method chosen from A06 | WAITING (A02, A05, A06) | | |
