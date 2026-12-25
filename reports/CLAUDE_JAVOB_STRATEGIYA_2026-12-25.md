# Claude javobi — 25.12.2026 strategik topshiriq (12 savol)

Asos: shu serverdagi haqiqiy o‘lchovlar (B50 seriyasi, 24–25 dekabr). Sinovdan o‘tmagan narsa "sinalmagan" deb belgilangan.

## Haqiqiy o‘lchovlar (dalil)
| Video | Kadr | Render (2 yadroli CPU, GPU yo‘q, 540×960, 6 spp) | s/kadr |
|---|---|---|---|
| DS014 kamera zatvori (25.12) | 2688 | 3 soat 57 daqiqa (01:13→05:10) | 4,34 |
| DS004 quloqchin (24.12) | 2544 | 3 soat 43 daqiqa | 5,27 |
| DS025 kir yuvish mashinasi (24.12) | 2592 | 9 soat 01 daqiqa | 10,49 |
- 45 soniyalik Short = 2700 kadr → shu serverda 3,3–7,9 soat faqat render; yana sahna qurish + tekshiruv 1,5–3 soat.
- Native 1080×1920 = 4 barobar ko‘p piksel → taxminan 4 barobar uzoqroq (13–30 soat bitta Short uchun). Shuning uchun hozir 540×960 render qilib, halol "upscaled" deb yozamiz.
- Hozirgi real hajm: 4 ta producer topshirig‘i (har biri o‘z serverida) → kuniga ~4 ta video, har biri QA 97/100.

## 1. Strategiyadagi kamchiliklar
1. **Kuniga 24 seriya + native 1080p/4K sifat** bir-biriga zid: hozirgi resurs bilan 24 tasi uchun ~80–190 soat CPU render kerak, sutkada esa 4 server × 24 soat = 96 soat.
2. **Kunlik 3 % o‘sish** — murakkab foiz: 30 kunda ×2,4, bir yilda ×48 000. Qisqa kampaniya uchun maqsad bo‘lishi mumkin, doimiy KPI sifatida real emas.
3. **YouTube kvotasi**: YouTube Data API standart kvotasi kuniga 10 000 birlik, bitta yuklash ~1 600 birlik → kuniga ~6 ta yuklash (bizda kvota xatolari allaqachon bo‘lgan, PLAYBOOK). Bir sahifaga 12 ta seriya avtomatik chiqara olmaymiz.
4. **Har 2 soatda post** — algoritm va obunachilar uchun spamga o‘xshaydi; bitta seriyaning ko‘rilishi kamayadi. Kuniga 2–4 ta kuchli post odatda yaxshiroq ishlaydi (buni o‘z analitikamiz bilan sinash kerak).
5. **Ikkita alohida olam** ishni ikki barobar ko‘paytiradi (qahramonlar, rig, sahnalar). Boshida bitta olam + platformaga mos montaj samaraliroq.
6. **15 ta kunlik nazorat vaqti** — har biri alohida AI ishga tushishi = katta tarif sarfi (21.12 "tejash rejimi" bunga qarshi edi). Hammasini 3–4 ta yig‘ma nazoratga birlashtirish kerak.
7. **Google Docs**: bizdagi Drive ulagichi hujjat matnini tahrirlay olmaydi (PLAYBOOK). Umumiy hujjat uchun GitHub repo (bu fayl kabi) yoki egasi qo‘lda joylaydigan hujjat kerak.
8. **"Tabiiy mimika" + 95/100** — bu eng qiyin talab; quyida (4-savol) halol baho.

## 2. Qanday mukammallashtirish
- Bosqichma-bosqich: 1-hafta — 1 ta pilot qahramon va 1 ta pilot seriya; analitikaga qarab kengaytirish.
- Dialogsiz vizual komediya (Pixar "short" uslubi): 7–70 yoshga, har qanday tilga tushunarli; AI-ovoz muammosi yo‘qoladi.
- Qahramonlar, rig va sahnalar kutubxonasi bir marta quriladi, keyingi seriyalar faqat yangi harakat + kamera.
- Rejimlar: NORMAL 2+2 / WEEKEND 2+2 / HOLIDAY 3+3 / VIRAL +1 tezkor; 24/kun emas.
- O‘lchov: 3 % o‘rniga haftalik maqsad (masalan +15–25 %), har seriya bo‘yicha 3 soniyalik ushlab qolish va tugatish foizi.

## 3. Men bajara oladigan vazifalar (isbotlangan)
- Blender Cycles real 3D: mexanizmlar, materiallar, yorug‘lik, kinematika, kamera, kesim/portlatilgan ko‘rinish (B50, QA 97/100).
- Fizik hisoblar, manbalarni tekshirish, hisob daftari, geometrik to‘qnashuv tekshiruvi.
- Edge TTS ovoz (bepul), so‘z vaqtiga mos karaoke titrlar, harakatga sinxron SFX, −14 LUFS miks, MP4 eksport.
- QA (ffprobe, loudness, kadrlar), Metricool orqali rejalashtirish, GitHub reestri.

## 4. Bajara olmaydigan yoki isbotlanmagan vazifalar
- **Tabiiy yuz mimikasi va xarakter animatsiyasi 95/100 darajada — isbotlanmagan.** Kod orqali stilizatsiyalangan qahramon (oddiy shakllar, ko‘z, qosh, og‘iz shakllari, qadam sikli) qila olaman; Pixar darajasidagi aktyorlik animatsiyasini (mocap yoki animator qo‘lisiz) va'da qilmayman. Avval 10–15 soniyalik sinov kerak.
- Native 1080×1920 60 fps — hozirgi CPU serverda real vaqtga sig‘maydi.
- Kuniga 24 seriya — yo‘q.
- Inson ovozi, haqiqiy aktyorlik; YouTube kvotasidan ortiq yuklash; Google Docs matnini tahrirlash; trend TOP-10 ni platforma ichidan to‘g‘ridan-to‘g‘ri o‘qish (ochiq API yo‘q, faqat veb-qidiruv va o‘z analitikamiz).

## 5. Kerakli vositalar
- Bepul: Blender 5.3 (bpy), Edge TTS, FFmpeg, GitHub, Metricool (bor).
- Pullik (taklif, ruxsatsiz ishlatilmaydi): GPU ijarasi — masalan RunPod RTX 4090 Secure Cloud **$0,89/soat** (runpod.io, 25.12 ko‘rildi). Tezlanish bizda **sinalmagan**; Cycles uchun odatda CPU dan o‘nlab barobar tez. Yangi hisob va API kalit kerak → egasining alohida ruxsati.
- Ixtiyoriy: yaxshiroq AI-ovoz (ElevenLabs va h.k.) — dialogsiz formatda kerak emas.

## 6. Kuniga nechta professional seriya real
- Hozir, €0, shu serverlar: **3–4 ta** (30–45 s, 540×960 render → upscaled), har biri ≥95 %.
- Qahramon kutubxonasi tayyor bo‘lgach va sahnalar yengilroq bo‘lsa: **5–6 ta** (taxmin, sinalmagan).
- GPU ijarasi bilan: native 1080p da 8–12 ta (taxmin, sinov kerak); cheklov — YouTube kvotasi (~6/kun) va ijodiy sifat.

## 7. 24 ta seriya uchun vaqt va mablag‘
- CPU (hozirgi): 24 × (3,3–7,9 soat render + ~2 soat qurish) ≈ 127–238 server-soat → 4 serverda 1,3–2,5 sutka. €0, lekin bir kunda emas.
- GPU (taxmin, sinalmagan): agar native 1080×1920 da ~1 s/kadr bo‘lsa, 1 Short ≈ 45 daqiqa ≈ $0,7; 24 ta ≈ $16–20 (+ ishga tushirish, saqlash). €50/oy limitga faqat kamdan-kam "bayram paketi" sifatida sig‘adi. Avval 1 soatlik sinov (~$1) bilan haqiqiy tezlikni o‘lchash kerak.

## 8. Qahramon va hikoya takliflari (original, dialogsiz)
- **YouTube — "Bolt & Nib"**: eski ustaxonada yashovchi kichik soat-mexanizmli robot Bolt (tez hayajonlanadi, hamma narsani "tuzataman" deb buzadi) va aqlli dala sichqoni Nib (sokin, ayyor). Har seriya: bitta oddiy buyum (zip, qaychi, soyabon) atrofida kulgili mexanik falokat va kutilmagan yakun. Bizning kuchli tomonimiz — real mexanizm animatsiyasi — shu yerda kulgi uchun ishlaydi.
- **Instagram — "Mitten & Spike"**: yo‘qolgan to‘qilgan qo‘lqop-jonzot Mitten (yumshoq, sovuqqa chidamaydi) va tuvakdagi kaktus Spike (jiddiy, hech kimni quchoqlay olmaydi) kichik shahar kvartirasida. Qishki mavzular: qor, sovg‘a, archa, yangi yil. Har seriya 30 s, oxirida keyingi seriyaga "ilmoq".
- Ikkala olam bir-birini takrorlamaydi; xalqaro, so‘zsiz, 7–70 yoshga mos.

## 9. Ishlab chiqarishni tezlashtirish
- Qahramon/sahna/rig kutubxonasi (bir marta quriladi).
- Kadrlar resumable, parallel 4 server (bor); 30 soniyalik formatni ko‘proq ishlatish.
- Sahna murakkabligini optimallashtirish (DS014: 4,3 s/kadr; DS025: 10,5 s/kadr — farq sahnada).
- GPU ijarasi — egasi ruxsat bersa, avval sinov.

## 10. Bugun bera oladigan haqiqiy natija
- Bajarildi: DS014 "kamera zatvori" Reel — tayyor MP4, QA 97/100, Instagram 26.12 17:00 ga rejalashtirildi (Metricool 485104042), xarajat €0.
- Bugun qila olaman: "Bolt & Nib" uchun 10–15 soniyalik **pilot sinov** (qahramon modeli + oddiy mimika + 1 gag), render vaqtini o‘lchab, natijani halol baholash. Hali qilinmagan.

## 11. Avtomatik ish va AIlar bilan hamkorlik
- Yagona markaz: GitHub repo (PLAYBOOK.md bannerlar, batch reestri, POSTED.md). Men o‘qiyman/yozaman; boshqa AIlar repoga kira olmasa, egasi CHATGPT_ALOQA orqali uzatadi.
- Rejalashtirilgan topshiriqlar (hozir 4 ta producer) — har biri bitta birlik, claim → render → QA → Metricool → reestr.
- ChatGPT/Gemini ssenariy va g‘oyalarni reestrga qator sifatida beradi; men ishlab chiqaraman; QA ballari faqat haqiqiy MP4 dan.

## 12. Pullik va bepulning eng yaxshi kombinatsiyasi
- Asos: bepul (Blender CPU, Edge TTS, FFmpeg, GitHub, mavjud Metricool).
- Faqat zarur joyda: GPU ijarasi soatbay (obunasiz), oyiga ≤ €20–30, faqat bayram paketlari va native 1080p kerak bo‘lganda; avval $1 lik sinov.
- Musiqa, pullik ovoz — dialogsiz formatda kerak emas.

## Egasidan kerakli qaror
1. Yo‘nalishni o‘zgartiramizmi: ilmiy B50 seriyasini davom ettirish yoki 4 ta producer topshirig‘ini pilot animatsion seriyaga o‘tkazish?
2. GPU sinovi (~$1, yangi RunPod hisobi) uchun ruxsat — ha/yo‘q.

Manbalar: o‘z render loglarimiz (POSTED.md, studio/r3d/b50_*/), RunPod RTX 4090 narxi https://www.runpod.io/gpu-models/rtx-4090 .
