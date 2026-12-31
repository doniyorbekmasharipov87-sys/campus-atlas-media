# TT-004 — "Ohjaamo: yoshlar uchun bepul maslahat" (TikTok @evropa_hayoti_2026, Uzbek)
Producer run trig_01AKMoadGkds88Xv7QHzeknf 06:13, 31.12.2026. Rules: TT/GUIDE.md (owner 30.12 ~16:30–16:45). Brief: CHATGPT_ALOQA TT-20261228-02 (starting point only; every fact rechecked). ChatGPT's "human native voice only" request is not followed: the owner approved Edge uz-UZ-MadinaNeural +0 % on 30.12 ~16:45 (owner rules win). Evergreen; slot target TikTok 01.01 16:00 (Ohjaamo itself is closed on 1.1 — said in the on-screen note and caption).

## Fact ledger (rechecked 31.12.2026 ~06:20 Helsinki)
S1 = City of Helsinki, "Ohjaamo Helsinki" service page, https://hel.fi/en/decision-making/ohjaamo-helsinki
S2 = City of Helsinki youth services, "Ohjaamo Helsinki", https://nuorten.hel.fi/en/ohjaamo-helsinki
S3 = City of Helsinki news, "Ohjaamo is the place to go when you don't know where to start", https://www.hel.fi/en/news/ohjaamo-is-the-place-to-go-when-you-dont-know-where-to-start
S7 = Wikipedia, "Itis shopping centre" ("located next to … the Itäkeskus metro station"), https://en.wikipedia.org/wiki/Itis_shopping_centre
S4 = Vantaa, "One-Stop Guidance Center Ohjaamo", https://www.vantaa.fi/en/services/unit/one-stop-guidance-center-ohjaamo · S5 = Tampere, "Ohjaamo Tampere – The One-Stop Guidance Center", https://tampere.fi/en/organisaatio/ohjaamo · S6 = Turku, "Ohjaamo Turku", https://www.turku.fi/en/ohjaamo-turku
| Claim in video | Value / wording | Source |
|---|---|---|
| For young people aged 15–29 | S1 "Free advice for young people aged 15-29"; S2 "advice and guidance service for young people aged 15-29"; S3 "under 30" | S1, S2, S3 |
| Free, no appointment, just walk in | S1 "Free advice …, no appointment needed"; S2 "free service … by the City of Helsinki", "You can come to Ohjaamo without an appointment" | S1, S2 |
| Puzzle answer C ("nothing needed": no appointment, no money) | derived from the two rows above | S1, S2 |
| Specialists: job seeking, study counselling, social worker, finance & debt advice | S2 day list: job seeking expert, study counsellor, social worker, financial and debt advisor (also vocational psychologist, entrepreneurship coach…); S3 social workers, employment specialists, debt advice | S2, S3 |
| Residence permit / immigration advice | S2 "Kurvi instructor, on residence permits and immigration (Mon, Thu)"; S1 "Finnish Refugee Council's advising service for immigrants" | S1, S2 |
| Languages Finnish, Swedish, English | S1 "Service language: Finnish, Swedish, English" | S1 |
| Address: Itis shopping centre, Itäkatu 1–7, 2nd floor, next to Itäkeskus metro | S2 "located in Itis Shopping Centre (Itäkatu 1-7, 2nd floor)", new location opened 16.12.2026; S1 visiting address Itäkatu 1-7, Itis; S7 next to the Itäkeskus metro station | S1, S2, S7 |
| Open Mon–Fri 12–16 | S1/S2 Mon–Fri 12.00–16.00 ("valid for the time being") | S1, S2 |
| On-screen note: 31.12 12–15, closed 1.1 and 6.1 | S2 holiday hours | S2 |
| Ohjaamo also in Vantaa, Tampere, Turku | municipal pages | S4, S5, S6 |
| "not a guarantee of a job or money" | our caution (brief), no claim | — |
Not claimed: phone/e-mail/Discord details, exact daily specialist schedule, results or numbers of clients. All props are generic (no logos, no real people); the map is an illustration (labelled), not a real street map.

## Visuals (real 3D, Blender Cycles 5.3.1, native 1080×1920, 60 fps, every frame rendered, 1 spp + OIDN, AgX Medium High Contrast)
A long birch table in a bright guidance lounge, winter daylight window (snowy square, blocks of flats, spruces), slat wall, sofa, plant. Stations along the table: paper forms (CV, ARIZA, HUJJATLAR … "namuna") swirling down onto a pile (frame 0 moving) · three oak plinths A (desk calendar "YOZILISH"), B (coin stack), C (empty, teal inlay lights on the answer) · a model doorway with an "OHJAAMO" sign that rises and swings open · age ruler 0–35 with the 15–29 band, number blocks and a walking pawn · a "0 € BEPUL" coin that spins and lands · four desk name plates with pictograms (ISH, O'QISH, IJTIMOIY, QARZ) · a passport that opens and a "YASHASH RUXSATI" sample card · speech bubbles FI / SV / EN · a map tile with the orange metro line, a little train, the Itäkeskus station and the Itis block (2nd floor lights up) and a dropping pin · city signs Vantaa / Tampere / Turku · a desk clock sweeping 12→16 with day tiles DU–JU lighting up · two pawns hopping onto the first of four steps · finale crane over the whole table.
Shots (cuts only at voice line starts): hook · puzzle · answer/doorway · ruler · coin + door · plates · passport · bubbles · map · clock · city signs · steps · finale.

## Voice
Edge TTS uz-UZ-MadinaNeural, rate +0 % (owner approved 30.12 ~16:45), voice.txt (16 lines, Latin Uzbek, numbers written as words). Duration 58.77 s.

## Pipeline
`voice.sh` → `motion.py` → `render_all.sh` (resumable, TC=/home/claude/tt4) → `composite.py audio` + `composite.py video OUT` → QA (`qa/QA.md`).
