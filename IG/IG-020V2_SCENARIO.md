# IG-020 V2 — Xavfsizlik kamari: to'liq ssenariy va ishlab chiqarish rejasi

Egasi 29.12.2026 ~23:00 tasdiqlagan 2 ta kadr asosida (Drive: `CAE_Seatbelt_Realistic_3D_Concept.png` = K1, `CAE_Seatbelt_V2_Frame02_Payoff.png` = K2). Odamli kadrlar Runway'da, mexanizm Blender'da. Tayyor bo'lib, egasi tasdiqlagach IG-020 o'rniga (04.01 15:00) qo'yiladi.

## 1. G'oya
- **Savol:** kamarni sekin tortsang chiqadi, keskin tortsang qulflanadi. U buni qanday biladi?
- **Variantlar:** A tezlik · B tezlanish · C ishqalanish.
- **Javob: B.** G'altakda og'ir kichik disk bor, u yengil prujinada turadi. Sekin tortganda disk g'altak bilan birga aylanadi. Keskin tortganda inersiya tufayli disk orqada qoladi, shu farq tishchani (pawl) tishli halqaga kiritadi va kamar qulflanadi. Doimiy 12 sm/s tezlikda tezlanish nolga teng, shuning uchun kamar sirpanib chiqaveradi. Qattiq tormozda esa po'lat sharcha oldinga dumalab, xuddi shu qulfni ishga tushiradi.
- **Raqamlar (manba):** UN Regulation No. 16 §6.2.5.3 (EU 2018/629): 0.8 g dan past tezlanishda qulflanmasligi shart, 3 g da qulflanishi shart, kamar 50 mm dan ko'p chiqmasdan; mashina sensori 0.45 g tormozda qulflaydi. AQSh FMVSS 209 S4.3(j): 0.7 g da 25 mm ichida qulflanadi.

## 2. Kadrlar (≈ 44 s, 9:16, 1080×1920)
| # | Vaqt | Manba | Nima ko'rinadi (kamera uzluksiz) | Ovoz (en-US-AndrewNeural) | Ekrandagi matn |
|---|---|---|---|---|---|
| 1 | 0.0–10.0 s | **Runway, K1** | Mashina ichi, B-ustun, quyosh botayotgan qarag'ayzor, deraza. Qo'l kamarni sekin tortadi: kamar silliq chiqadi, shaffof qopqoq ostida g'altak aylanadi (0–4 s). Keyin qo'l keskin tortadi va kamar birdan to'xtaydi, sal titraydi (≈4.5 s). Kamera shaffof qopqoqqa sekin yaqinlashadi (push-in), oxirida mexanizm kadrni to'ldiradi. | "Pull a seat belt slowly, and it glides out. Yank it, and it locks. How does it know? A: speed. B: acceleration. C: friction." | 0 s: "SLOW → GLIDES · YANK → LOCKS · HOW?"; 6 s dan: A/B/C |
| 2 | 10.0–14.0 s | **Blender (60 fps)** | K1 burchagi bilan bir xil yaqin plan, qopqoq ichiga kiriladi: g'altak, tishli halqa, og'ir disk, prujina. | "Inside: a heavy little disc rides on the spool, held by a light spring." | HEAVY DISC · LIGHT SPRING |
| 3 | 14.0–17.0 s | Blender | Sekin tortish, real tezlikda: disk birga aylanadi, kechikish 0°, tishcha ichkarida. | "Pull gently, and the disc just turns along." | belt 0.01 g · lag 0° |
| 4 | 17.0–23.5 s | Blender, sekinlashtirilgan | Keskin tortish: disk orqada qoladi (11°), tishcha chiqib tishga kiradi, CLICK. | "Yank, and the disc lags behind. That lag flips a pawl into the teeth. Click! Locked." | SLOW MOTION · CLICK · LOCKED |
| 5 | 23.5–29.0 s | Blender | Qoida kartasi + real tezlikdagi namoyish: 12 sm/s, 0.00 g, sirpanadi; 3.5 g da 3 mm dan keyin qulflanadi. | "The rule: below zero point eight g it must not lock. At three g, it must." | UN R16: < 0.8 g NOT · 3 g MUST · ≤ 50 mm |
| 6 | 29.0–33.5 s | Blender | Mashina sensori: sharcha 24° konusda dumalaydi, richag diskni to'xtatadi, qulflanadi. | "Hard braking works too: a steel ball rolls forward and trips it." | HARD BRAKING ≥ 0.45 g |
| 7 | 33.5–41.5 s | **Runway, K2** | Haydovchi kamarni taqib, qarag'ayzor yo'lida xotirjam ketmoqda (quyosh botishi). Yumshoq tormoz: tana sal oldinga intiladi, kamar ushlab qoladi, u tabassum qiladi. Kamera sekin yon tomonga suriladi. | "Answer B: it feels acceleration, not speed. So, can a fast but smooth pull slip through?" | B · ACCELERATION ✓ · "FAST but SMOOTH — lock or glide?" |
| 8 | 41.5–44.0 s | Runway K2 davomi | Shu kadr davom etadi, yakuniy panel. | "Thanks for watching! Like and follow for more everyday puzzles." | Thank you ❤ · Like & follow |

Uzluksizlik: 1→2 o'tish K1 burchagidagi push-in bilan (match-cut, bir xil burchak va yorug'lik); 6→7 o'tish yumshoq, kamar bo'ylab (kamar chizig'i bir joyda qoladi). Slayd-shou yo'q, har bir kadrda harakat bor.

## 3. Runway topshiriqlari (image_to_video)
Model: **Kling 3.0 Pro** (`kling3.0_pro`), 1080:1920, audio yo'q, 12 kredit/s. Har kadr uchun 3 tagacha urinish, eng yaxshisi tanlanadi.

**R1 (K1 dan, 10 s):**
> Photorealistic car interior, vertical shot. A human hand slowly pulls the black seat belt out of the B-pillar; the belt slides smoothly and the webbing spool behind the clear plastic cover rotates. At about 4.5 seconds the hand gives one sharp tug and the belt stops dead with a tiny recoil; the spool stops. The camera slowly pushes in toward the clear cover until the mechanism fills the frame. Golden-hour sunlight through the window, pine forest outside, natural shadows, realistic hands with five fingers, no text, no logos, no extra people.

**R2 (K2 dan, 8 s):**
> Photorealistic: the same man in a knit sweater sits in the driver's seat wearing the seat belt, calm, looking ahead; the car drives slowly along a forest road at sunset. A gentle brake: his body moves slightly forward and the seat belt holds him firmly; he relaxes back and smiles. Slow lateral camera move, natural light, consistent face and clothes, no text, no logos, safe calm driving.

**Xarajat (1 kredit = $0.01):** R1 120 kr + R2 96 kr = 216 kr bir urinish ($2.16); 3 urinishgacha ≤ 648 kr (≤ $6.48). Hisobda 1 016 kr.
**Cheklov:** Runway kliplari 24 fps. Bu ~18 s 60 fps fayl ichida 24 fps bo'ladi, sun'iy kadr qo'shilmaydi. Mexanizm qismlari Blender'da 60 fps, native 1080×1920.

## 4. Blender qismi
Mexanizm kadrlari IG-020 modelidan olinadi: g'altak, 20 tishli halqa, tishcha, og'ir disk va prujina, sharcha sensori. Barcha harakat fizik jihatdan tekshirilgan. Yangi kerak bo'ladigan kadrlar:
- K1 burchagiga mos kirish plani (2-kadr boshi): qopqoq ostidagi mexanizm, K1 dagi rang va yorug'likka moslab.
- Qolganlari IG-020 da tayyor yoki shu sozlamalar bilan qayta render qilinadi (≈ 1 200 kadr, ~1.5 soat CPU).

## 5. Ovoz va montaj
- **Ovoz:** Edge TTS en-US-AndrewNeural, +8 %.
- **SFX:** kamar sirpanishi, qulf "klak"i, tishcha "click"i, sharcha dumalashi, mashina ichidagi past shovqin. Musiqa yo'q.
- **Ovoz balandligi:** −14 LUFS, true peak ≤ −1 dBTP.
- **Subtitrlar:** karaoke uslubida, y 250–1500 px oralig'ida, o'ng 15 % bo'sh qoladi.
- **AI belgisi:** isAiGenerated = true. Caption'da: "AI-generated 3D animation & AI video (Runway) & AI narration".

## 6. Tekshiruv va tasdiqlash tartibi
1. R1 va R2 dan har biri 3 tagacha urinish qilinadi. Eng yaxshi kliplardan 2–3 ta kadr olinib, egasiga ko'rsatiladi. **Egasi tasdiqlamaguncha montaj boshlanmaydi.**
2. Montajdan keyin to'liq MP4 sifat tekshiruvidan o'tadi (har kategoriya ≥ 95 %, jami ≥ 97/100, 24 fps qism QA.md da ochiq yoziladi) va egasiga ko'rsatiladi.
3. Egasi tasdiqlagach: IG-020 navbatdan olinadi (Reel 492879361 va Story 492879388), V2 o'sha slotga qo'yiladi (04.01 15:00 + Story 15:02). Bir mavzu ikki marta joylanmaydi.

## 7. Texnik
- Runway kaliti faqat muhit o'zgaruvchisi `RUNWAYML_API_SECRET` sifatida saqlanadi, repo yoki hujjatga yozilmaydi.
- Ish papkasi `studio/r3d/ig_IG-020V2/`, yakuniy fayl `videos/ig/2027-01-04_IG-020V2_seat_belt.mp4`.
