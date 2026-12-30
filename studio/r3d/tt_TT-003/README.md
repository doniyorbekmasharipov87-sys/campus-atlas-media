# TT-003 — "Finlyandiyada ish qidirishda 3 ta filtr" (TikTok @evropa_hayoti_2026, Uzbek)
Producer run trig_01WTFQnEDep6hG1eo67e6TjQ 00:47, 31.12.2026. Rules: TT/GUIDE.md (owner 30.12 ~16:30–16:45). Brief: CHATGPT_ALOQA TT-20261228-01 (+ revision TT-DELTA-20261228-1432) — starting point only. ChatGPT's "human native voice only" request is not followed: the owner approved Edge uz-UZ-MadinaNeural +0 % on 30.12 ~16:45 (owner rules win). Evergreen.

## Fact ledger (rechecked 31.12.2026 ~01:00 Helsinki)
S1 = Job Market Finland (Työmarkkinatori), "How to browse vacancies", https://tyomarkkinatori.fi/en/instructions-and-support/personal-customers/instructions-for-the-my-job-path-section/independent-job-search/how-to-browse-vacancies
S2 = Job Market Finland, "How to use Job Alerts", https://tyomarkkinatori.fi/en/instructions-and-support/personal-customers/instructions-for-the-my-job-path-section/independent-job-search/how-to-use-job-alerts
S3 = Job Market Finland, "Job alerts" (about the service / data), https://tyomarkkinatori.fi/en/about-the-service/about-job-market-finland/job-alerts
S4 = InfoFinland, "Find a job in Finland", https://infofinland.fi/en/work-and-enterprise/find-a-job-in-finland
| Claim in video | Value / wording | Source |
|---|---|---|
| Official vacancy search on Työmarkkinatori (Job Market Finland) | "Vacancies" search: word search and filters, can be combined | S1, S4 |
| Filters exist for location, occupational group, working language | S1 lists: Occupational group, Location, Published, Application deadline, Type of employment contract, Working language, Working time, Language, Type of employment relationship, Working hours | S1 |
| Some ads leave fields empty → a filter can hide a relevant ad; search with and without filters | S1: some posters leave fields blank or put the details only in the description, so filters can hide relevant postings; it suggests searching with and without filters | S1 |
| Asterisk tip: "siivo*" finds siivooja and siivous | S1: "*" matches words sharing a base (example "customer*") | S1 |
| Job alert: no login needed | S3: "The use of the functionality does not require logging in." | S3 |
| Job alert by e-mail, daily or weekly (on-screen) | S2: pick a frequency (daily or weekly), enter e-mail, accept terms, Subscribe; sent when a matching new job is published | S2 |
| Job alert valid up to 3 months (on-screen + note) | S3: "A Job Alert is valid for a maximum of 3 months at a time" | S3 |
| Puzzle answer C (both: only matching ads stay AND good ads can be lost) | derived from S1 (filters narrow + blank-field caveat) | S1 |
| "misol: 22 e'lon → 11 → 5 → 2" | counts of the 22 illustrative cards in our own 3D scene (labelled "misol"), not real site numbers | — |
Not claimed: number of vacancies on the site, any employer, job guarantee, registration as a jobseeker. Phone UI = generic illustration ("umumiy illyustratsiya, haqiqiy sayt emas"), not the real site; cards carry no employer names.

## Visuals (real 3D, Blender Cycles 5.3.1, native 1080×1920, 60 fps, every frame rendered, 1 spp + OIDN, AgX Medium High Contrast)
Oak desk at a winter window of a Helsinki flat (blue hour, snowy blocks of flats with lit windows outside), warm desk lamp, mug, notebook. 22 paper job-ad cards (generic Finnish job titles with Uzbek gloss, Joy/Kasb/Til fields) rain onto a pile (frame 0 already moving), then fly through three oak filter gates (1 JOYLASHUV, 2 KASB, 3 TIL) with lamps that flash teal (pass) / red (reject); rejects drop behind each gate, matches land in an oak tray. One good card (Helsinki, cleaning, "Til: —") is rejected by gate 3 and rescued into the tray on "filtrsiz". Birch letter tiles spell SIIVO* then SIIVOOJA / SIIVOUS. Phone on a stand mirrors every step (chips, typing "siivo*", job-alert sheet); an envelope flies out for the alert.
Shots (cuts only at voice line starts): hook pile · crane reveal of gates (puzzle/answer) · phone macro (site) · gate 1 · gate 2 · gate 3 · tray top-down · macro on the blank card · rescue · letter tiles · phone + envelope · finale orbit.

## Voice
Edge TTS uz-UZ-MadinaNeural, rate +0 % (owner approved 30.12 ~16:45), voice.txt (16 lines, Latin Uzbek). Duration 59.67 s.

## Pipeline
`voice.sh` → `motion.py` → `render_all.sh` (resumable, TC=/home/claude/tt3) → `composite.py audio` + `composite.py video OUT` → QA (`qa/QA.md`).
