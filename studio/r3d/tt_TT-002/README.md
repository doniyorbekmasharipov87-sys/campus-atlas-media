# TT-002 — "HSL chiptasi yo'lda tugasa nima bo'ladi?" (TikTok @evropa_hayoti_2026, Uzbek)
Producer run trig_01AKMoadGkds88Xv7QHzeknf 00:13, 31.12.2026. Rules: TT/GUIDE.md (owner 30.12 ~16:30–16:45). Brief: CHATGPT_ALOQA TT-DAILY-20261230 §E R06 (starting point only; it asked not to promise validity lengths — we state the official HSL minutes, which do not change on 1.1.2027, and no prices because fares change on 1.1.2027).
Evergreen: valid after 1.1.2027 (only prices change then; validity rules unchanged).

## Fact ledger (rechecked 31.12.2026 ~00:30 Helsinki)
S1 = HSL, "Ticket validity and interchanging", https://www.hsl.fi/en/travelling/ticket-validity-and-interchanging
S2 = HSL, "Easily combine multiple tickets for the same journey", https://www.hsl.fi/en/tickets-and-fares/combining-tickets-for-one-journey
S3 = HSL news "How to use the HSL card when changing vehicles" (2019), https://www.hsl.fi/en/hsl/news/uutinen/2019/10/how-to-use-the-hsl-card-when-changing-vehicles
S4 = HSL board press release 27.10.2026 (STT Info) "HSL panostaa tulevina vuosina kasvuun – lippujen hintoihin maltillisia muutoksia ensi vuodelle" + Verkkouutiset 27.10.2026: 2027 changes are prices only (AB single 3.30 → 3.35 €), no validity change.
| Claim in video | Value | Source |
|---|---|---|
| AB single ticket validity | 80 min ("AB, BC and DE tickets are valid for 80 minutes") | S1 |
| ABC | 90 min ("ABC, CD and CDE tickets for 90 minutes") | S1 |
| ABCD | 110 min ("ABCD and ABCDE tickets for 110 minutes"); BCD/BCDE 100 min (on-screen note) | S1 |
| Ticket may run out during the ride | "You can board a vehicle and complete your journey even if the ticket expires during the journey." | S1 |
| Valid when boarding the LAST vehicle / entering the payment area is enough | "It is sufficient that your ticket is valid when you board the last vehicle you use or enter the payment area." | S2 |
| Transfers within validity | "All tickets allow you to transfer between modes of transport within their validity." / "You can transfer to another vehicle … as long as your ticket is valid." | S1, S3 |
| Boarding after expiry needs a new ticket (82nd minute) | follows from S2/S3 (validity required at boarding) | S2, S3 |
| Puzzle: board at minute 75, ticket ends at 80 on board → B "all fine" | derived from S1 + S2 | S1, S2 |
Not claimed: prices (change 1.1.2027), paper-ticket extra time, inspection fee amount, app names. The phone UI is a generic illustrated ticket, not the HSL app.

## Visuals (real 3D, Blender Cycles 5.3.1, native 1080×1920, 60 fps, every frame rendered, 1 spp + OIDN)
Generic snowy city street at blue hour: island tram stop (granite tiles, warning lines, glass shelter, wooden bench, LED), a phone on a small stand with a generic mobile ticket whose countdown is drawn into the screen texture every frame (AB, remaining time, 80-min bar; red "MUDDATI TUGADI" after expiry), two grooved tram tracks in cobbles, overhead wire with span wires and lamps, generic 3-car low-floor tram (doors, pantograph), oncoming tram, generic city bus, generic metro entrance pavilion with stairs, validators and a yellow payment-area line, facades with lit windows, snow banks, light snowfall. No logos, no people, no real app.
Shots (cuts only at voice line starts): hook phone + tram approaching · screen macro (puzzle) · platform, tram stopped, doors · tram leaving, ticket runs out on board (badge 00:00) · junction from above, bus → tram transfer · metro entrance push-in · phone again: 82nd minute, expired, next tram arriving · crane up (zones) · finale orbit at the stop.

## Voice
Edge TTS uz-UZ-MadinaNeural, rate +0 % (owner approved 30.12 ~16:45), voice.txt (15 lines, Latin Uzbek, numbers as words; zones read "A va B", "A dan C gacha", "A dan D gacha").

## Pipeline
`voice.sh` → `motion.py` → `render_all.sh` (resumable, TC=/home/claude/tt2) → `composite.py audio` + `composite.py video OUT` → QA (`qa/QA.md`).
