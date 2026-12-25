# A02 — BOBO + PIP model upgrade to Character Bible v1 (25.12.2026, producer run 12:47)
Library: `studio/anim/lib/bn_chars.py` (make_bobo / make_pip; old names make_bolt / make_nib kept, p01/bench.py still runs).
Changes vs v0: BOBO teal #3E8C99 painted tin (metallic 0.3, rough 0.45) with procedural paint chips on convex edges
(Pointiness × noise), cream chest plate on its own CHEST control (rattle) with 3 slots + 4 rivets, real helix coil springs
+ guide rods between body and feet (`fit_springs` keeps them spanning foot→torso), antenna on its own control (droop/stretch),
pink bulb with soft glow (`set_bulb`, max emission 2.5). PIP fur #9C9792 velvety sheen, cream belly #EFE7DA, pink #E7A9AE
with subsurface, glossy black eyes, NEW lower lids (smile-eyes, `set_low`), low-sheen ear backs, tail with a '?' "thinking"
curl (`set_tail(q=1)`, 9 control points). **Lid bug fixed:** v0 `set_lid` rolled the lid DOWN (a crescent under the eye
when "open"); now it rolls up and back (open angle 2.75 rad).
Expression presets: `BOBO_EXPR` / `bobo_expr()` (proud, excited, surprised, worried, embarrassed, sad, sleepy, determined)
and `PIP_EXPR` / `pip_expr()` (deadpan, curious, alarmed, delighted, worried, proud, unimpressed, thinking) — episodes can
blend between them per frame.
Stills: `sheet.py` (seamless paper cyc, key/fill/rim, 85 mm, f/8), 1080×1080, Cycles CPU 48 spp adaptive + OIDN high,
AgX. Output ANIM/ref/a02/ (4 turnaround + 8 expressions per character + 4 contact sheets via `contact.py`).
Real render time: 33 stills, 2 931 s total, ≈ 89 s/still (66–128 s), 2-core CPU.
Self-check (from the stills, not a published-video QA): no visible interpenetration in any still (head–collar gap kept on
head tilts after reducing sleepy/worried tilt), lids read correctly, '?' tail visible at 3/4.
Known issues for review (owner/Gemini): back-view ears have low contrast against the cream paper backdrop (lighting of the
sheet, not the model) → use a darker backdrop for sheet v2; Pip 'delighted' reads more 'smug' than overjoyed (smile-eyes
too closed) — tune in A05 with motion; Bobo's arms are single rigid segments (no elbow bend) → add an elbow control in A05
if gags need it.
