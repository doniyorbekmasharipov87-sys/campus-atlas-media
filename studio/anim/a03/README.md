# A03 — FLI model (Frosty Box), Character Bible v1 (26.12.2026, producer run 00:47)
Library: `studio/anim/lib/fb_chars.py` (`make_fli`, `fli_expr`, `set_body`, `set_thumb`, `set_fli_eyes`, `set_thread`; reuses
`bn_chars` helpers `mat`, `hexcol`, `lid_cap`, `set_lid`, `set_low`). World unit mm, front = −y, plain-transform controls, no armature.

Model (70 mm): mitten body = elliptic-ring loft + subdivision; **procedural stockinette knit** (real V-stitch height field around
the body axis → Bump, fine fibre noise, sheen 0.25, roughness 0.8), cranberry #B23A48; **ribbed cuff** with real rib geometry
(36 ribs) + cream #EFE6D8 stripe = his feet/base; **cream knitted snowflake on the back** (stitch-quantised intarsia mask, 6 arms
with cross-bars); **thumb = his arm** (own loft + knit, control raise / fwd / yaw); **wooden button eyes** #4A3A30 (wave-ring
grain, thin varnish coat for a catch-light, 4 sewing holes) with **stitched knitted upper lids** (cream running stitches) and
lower lids (smile-eyes); **loose yarn thread** from the cuff edge lying on the floor (`set_thread(length 0..1, lift, t, wiggle)`,
12 → 92 mm, follows the body lean).
Body: volume-keeping squash; lean / side lean pivot on the cuff EDGE (body lifted, cuff never sinks into the floor).
Expressions `FLI_EXPR`: the Bible's six (cold, hopeful, overjoyed, hurt, stubborn, cosy) + surprised + loving (hug-me) = 8;
episodes can blend per frame.

Design decisions from test renders (26.12, scratch, 540 px): X thread cross on the buttons removed (X-eyes read as "dead"),
'||' stitches also removed (read as a pause sign) → plain 4-hole buttons; eyes enlarged (r 5.9 mm) and recessed 0.9 mm into
the wool (3/4 and side profile stuck out); a forward "hug-self" thumb pose looked like a nose and a rigid thumb cannot wrap the
body → cold = thumb clamped to the side + hunched squash + heavy tilted lids (shiver comes with motion in A05);
sheen lowered + exposure −0.4 so the wool reads cranberry, not salmon.

Stills: `sheet.py` (frosty-blue paper cyc #D5E2E8, cool window key, warm fill, rim; 85 mm f/8), 1080×1080, Cycles CPU 48 spp
adaptive + OIDN high, AgX Medium High Contrast. Output ANIM/ref/a03/ (4 turnaround + 8 expressions + 2 contact sheets via
`contact.py`).

Known issues for review (owner/Gemini): button + lid rim still break the silhouette slightly in pure side view; snowflake wraps a
little round the sides (visible in side view, like real intarsia); 'cold' reads partly as 'tired' in a still (needs the shiver);
rendered cranberry is a touch lighter than #B23A48 in key-lit areas (light, not material); no real fibre hair (sheen only) —
optional hair fuzz to test on GPU.
