# TT-001 — "Helsinkida Yangi yil kechasi uyga qanday qaytasiz?" (TikTok @evropa_hayoti_2026, Uzbek)
Producer run trig_01AKMoadGkds88Xv7QHzeknf 18:13, 30.12.2026. Rules: TT/GUIDE.md (owner 30.12 ~16:30–16:45). Brief: CHATGPT_ALOQA TT-DAILY-20261230 §D R05 (starting point only).
Time-sensitive: publish 31.12.2026 09:00 or 16:00 only (before the event), never after.

## Fact ledger (every number rechecked 30.12.2026 ~18:20 Helsinki on the official source)
Source S1 = HSL, "Public transport over Christmas and New Year 2026", https://www.hsl.fi/en/hsl/news/service-updates/2026/11/public-transport-over-christmas-and-new-year-2026
Cross-check S2 = Espoon Sanomat 26.12.2026 "Viimeinen metro lähtee uudenvuodenyönä Rautatientorilta Kivenlahteen kello 1.36" (same times).
| Claim in video | Value | Source |
|---|---|---|
| 31.12 runs a Friday service with additional night services | Friday service + extra night services | S1 |
| Metro runs about two hours later than usual | "about two hours later than usual in the evening" | S1, S2 |
| Last metro Rautatientori (Central Railway Station) → Kivenlahti | 01.36 | S1, S2 |
| → Mellunmäki | 01.38 | S1, S2 |
| → Vuosaari | 01.46 | S1, S2 |
| Metro interval | every 15 min on both lines (7.5 min combined Kivenlahti–Itäkeskus, on-screen note only) | S1, S2 |
| Extra I and P trains (airport ring line) run about two hours longer | yes | S1 |
| Last extra P train from Helsinki | 03.48 (extra P from Helsinki 02.18, 02.48, 03.18, 03.48) | S1 |
| 1 January: Sunday service; night services as usual on the night of 1 Jan | yes | S1 |
| Puzzle answer | C "after 1 a.m." (01.36–01.46 last departures from Rautatientori) | derived from S1 |

Not claimed: ticket rules, tram/night-bus times (S1 gives none for 31.12), crowd numbers. Advice "check the timetable on hsl.fi before leaving" is advice, not a fact.

## Visuals (real 3D, Blender Cycles 5.3.1, native 1080×1920, 60 fps, every frame rendered)
Generic elevated island metro platform on a snowy night (no real station reproduced, labelled "3D illyustratsiya: umumiy metro bekati"), granite tiles, edge band + warning line, canopy with steel columns, LED strips, benches, railing, hanging info screen "VIIMEISET METROT 31.12. · Rautatientori →" with the three times, station clock, two tracks with sleepers, rails and covered third rail on a concrete viaduct, a generic 4-car metro (brakes 1.0 m/s², stops, doors open/close, leaves at 0.9 m/s²), a generic commuter train, snowy city (lit windows, streets, lamps, spruces), procedural fireworks (drag + gravity, 2.6 s life), light snowfall. No logos, no people.
Shots (cuts only at voice line starts): hook fireworks from the platform end · puzzle looking down the track as the train approaches · side view of the train stopping · push-in to the info screen · clock macro, 15-min time-lapse, train leaving · crane up, commuter train, city · wide outside · finale salvo.

## Voice
Edge TTS uz-UZ-MadinaNeural, rate +0 % (owner approved 30.12 ~16:45), voice.txt (16 lines, Latin Uzbek, numbers written as words). AI narration labelled on screen ("AI ovoz") and in the caption.

## Pipeline
`voice.sh` → `motion.py` (timeline from real word timings) → `render_all.sh` (resumable, TC=/home/claude/tt1, PNG frames) → `composite.py audio` + `composite.py video OUT` → QA (`qa/QA.md`).
