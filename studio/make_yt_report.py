# -*- coding: utf-8 -*-
"""YouTube o'sish hisoboti (PDF) — Campus Atlas Europe, 18 Dec 2026."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle, PageBreak, KeepTogether, NextPageTemplate)

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("D", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DI", F + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFontFamily("D", normal="D", bold="DB", italic="DI", boldItalic="DB")

NAVY = colors.HexColor("#14284B"); TEAL = colors.HexColor("#0F8B8D"); SOFT = colors.HexColor("#EAF4F4")
GREY = colors.HexColor("#5B6573"); LINE = colors.HexColor("#C9D3DC"); AMBER = colors.HexColor("#F2A541")
QBG = colors.HexColor("#F3F6FA"); ABG = colors.HexColor("#FFFFFF")

S = {
    "h1": ParagraphStyle("h1", fontName="DB", fontSize=17, leading=22, textColor=NAVY, spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="DB", fontSize=12.5, leading=17, textColor=TEAL, spaceBefore=10, spaceAfter=4),
    "p": ParagraphStyle("p", fontName="D", fontSize=10.5, leading=15, textColor=colors.black, spaceAfter=5),
    "small": ParagraphStyle("small", fontName="D", fontSize=9, leading=12.5, textColor=GREY),
    "li": ParagraphStyle("li", fontName="D", fontSize=10.5, leading=15, leftIndent=14, bulletIndent=3, spaceAfter=2.5),
    "cell": ParagraphStyle("cell", fontName="D", fontSize=9.5, leading=13),
    "cellb": ParagraphStyle("cellb", fontName="DB", fontSize=9.5, leading=13, textColor=colors.white),
    "q": ParagraphStyle("q", fontName="DB", fontSize=10.5, leading=15, textColor=NAVY),
    "a": ParagraphStyle("a", fontName="D", fontSize=10.5, leading=15),
}

def P(t, s="p"): return Paragraph(t, S[s])
def bullets(items): return [Paragraph(i, S["li"], bulletText="•") for i in items]

def table(rows, widths, head=True):
    data = [[Paragraph(str(c), S["cellb"] if (head and r == 0) else S["cell"]) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if head:
        st += [("BACKGROUND", (0, 0), (-1, 0), NAVY)]
        st += [("BACKGROUND", (0, r), (-1, r), SOFT) for r in range(2, len(rows), 2)]
    t.setStyle(TableStyle(st)); return t

def qa(head, q, a_items):
    """A question box followed by the answer (list of paragraphs/bullets)."""
    qt = Table([[Paragraph("SAVOL", ParagraphStyle("t", fontName="DB", fontSize=8, textColor=TEAL)),
                 Paragraph(q, S["q"])]], colWidths=[16 * mm, 154 * mm])
    qt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), QBG), ("LINEBEFORE", (0, 0), (0, 0), 3, TEAL),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 6),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    lab = Paragraph("YOUTUBE STUDIO AI JAVOBI", ParagraphStyle("t2", fontName="DB", fontSize=8, textColor=AMBER, spaceBefore=4, spaceAfter=2))
    return [KeepTogether(([P(head, "h2")] if head else []) + [qt, lab] + a_items[:1])] + a_items[1:] + [Spacer(1, 8)]

# ---------------------------------------------------------------- page decor
def cover(c, d):
    w, h = A4
    c.setFillColor(NAVY); c.rect(0, 0, w, h, fill=1, stroke=0)
    c.setFillColor(TEAL); c.rect(0, h * 0.42, w, 6, fill=1, stroke=0)
    c.setFillColor(AMBER); c.circle(w - 40 * mm, h - 45 * mm, 22 * mm, fill=1, stroke=0)
    c.setFillColor(NAVY); c.circle(w - 40 * mm, h - 45 * mm, 15 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("DB", 13); c.drawString(22 * mm, h - 40 * mm, "CAMPUS ATLAS EUROPE")
    c.setFont("DB", 30); c.drawString(22 * mm, h * 0.62, "YouTube o‘sish rejasi")
    c.setFont("D", 14)
    c.drawString(22 * mm, h * 0.62 - 12 * mm, "YouTube Studio AI bilan barcha savol-javoblar,")
    c.drawString(22 * mm, h * 0.62 - 19 * mm, "yakuniy xulosalar va kelgusi reja")
    c.setFont("D", 11); c.setFillColor(colors.HexColor("#BFD9DA"))
    c.drawString(22 * mm, h * 0.42 - 14 * mm, "Sana: 18-dekabr 2026  ·  Kanal: Campus Atlas Europe (YouTube Shorts)")
    c.drawString(22 * mm, h * 0.42 - 21 * mm, "Tayyorlagan: Claude, Doniyorbek uchun")
    c.drawString(22 * mm, 25 * mm, "Ma’lumotlar manbai: YouTube Studio AI javoblari (siz yuborgan skrinshotlar va matnlar),")
    c.drawString(22 * mm, 19 * mm, "YouTube yordam sahifalari, kanal repozitoriysidagi ANALYTICS.md va PLAYBOOK.md.")

def page(c, d):
    w, h = A4
    c.setStrokeColor(LINE); c.line(20 * mm, h - 14 * mm, w - 20 * mm, h - 14 * mm)
    c.setFont("D", 8.5); c.setFillColor(GREY)
    c.drawString(20 * mm, h - 11.5 * mm, "Campus Atlas Europe · YouTube o‘sish rejasi")
    c.drawRightString(w - 20 * mm, 10 * mm, f"{d.page - 1}-bet")

doc = BaseDocTemplate(sys.argv[1], pagesize=A4, title="YouTube o‘sish rejasi — Campus Atlas Europe",
                      author="Claude", leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm, bottomMargin=18 * mm)
fr = Frame(20 * mm, 18 * mm, 170 * mm, A4[1] - 38 * mm, id="f")
doc.addPageTemplates([PageTemplate("cover", [fr], onPage=cover), PageTemplate("body", [fr], onPage=page)])

st = [NextPageTemplate("body"), PageBreak()]

# ---------------------------------------------------------------- 0. Contents
st += [P("Mundarija", "h1")]
st += bullets([
    "1. Qisqa xulosa (1 daqiqada o‘qiladi)",
    "2. Kanalning hozirgi holati — raqamlarda",
    "3. YouTube Studio AI bilan savol-javoblar (6 raund, to‘liq)",
    "4. Mening yakuniy xulosalarim",
    "5. Har bir Shorts videosi uchun formula",
    "6. Seriyalar va mavzular navbati",
    "7. Joylash jadvali, sarlavha va tavsif qoidalari",
    "8. Obunachi rejasi va o‘lchov ko‘rsatkichlari (KPI)",
    "9. Kanalni himoyalash: monetizatsiya xavfsizligi",
    "10. Keyingi 7 kunlik video reja (19–25-dekabr)",
    "11. Faqat siz qila oladigan ishlar",
    "12. Manbalar",
])
st += [Spacer(1, 8), P("Eslatma: YouTube Studio AI'ga berilgan savollar siz bilan birga tuzildi va siz ularni "
       "Studio'da berdingiz. Savollarning so‘zma-so‘z asl matni saqlanmagan, shuning uchun quyida har bir raundda "
       "nima so‘ralgani mazmunan, YouTube javoblari esa siz yuborgan skrinshot va matnlardagi raqamlar bilan "
       "to‘liq keltirilgan.", "small")]

# ---------------------------------------------------------------- 1. Summary
st += [P("1. Qisqa xulosa", "h1")]
st += bullets([
    "<b>Ko‘rishlar bor, obuna yo‘q.</b> 28 kunda 6 290 ko‘rish, lekin atigi 4–5 obunachi: 1 570 ko‘rishga 1 obuna (0,064%). "
    "Asosiy muammo — tomoshabinni obunachiga aylantirish.",
    "<b>Tomoshabin 5–8-soniyada ketadi.</b> Savol qo‘yilgandan keyin hech narsa o‘zgarmasa, odamlar keyingi videoga o‘tib ketadi.",
    "<b>Aniq narsalar yutadi.</b> Tishli g‘ildirak, chiroq, to‘sin, A4 qog‘oz kabi real jismlar bilan «A yoki B?» savoli "
    "eng yaxshi ushlab turadi; abstrakt mavzular (Möbius tasmasi, bitlar) eng yomon.",
    "<b>Yangi formula:</b> 15–22 soniya, birinchi kadrdan harakat, 5–8-soniyada ishora, javob oxirgi soniyada, "
    "keyin video boshiga qaytadi (loop) va «Follow for #N+1» kartochkasi.",
    "<b>Raqamlangan seriyalar:</b> «Gear Puzzles #1, #2…», «Strong Shapes #N», «Percent Traps #N» — tomoshabinga qaytishga sabab beradi.",
    "<b>Xavfsizlik:</b> har bir epizod yangi masala, yangi sahna va o‘z tushuntirishiga ega bo‘ladi — YouTube'ning "
    "«takroriy/noasl kontent» qoidasidan himoya. Begona video va musiqa ishlatilmaydi.",
    "<b>Haqiqiy maqsad:</b> 2 hafta ichida obunaga aylanishni 0,064% dan kamida 0,2% gacha ko‘tarish. "
    "Haftasiga 1 000+ obunachi uchun haftasiga 200–500 ming ko‘rish kerak — bu bitta-ikkita «portlagan» video bilan bo‘ladi, kafolat yo‘q.",
])

# ---------------------------------------------------------------- 2. Status
st += [P("2. Kanalning hozirgi holati (18-dekabr 2026)", "h1")]
st += [table([
    ["Ko‘rsatkich", "Qiymat", "Izoh"],
    ["Ko‘rishlar (28 kun)", "6 290", "7 kunda 11,1 ming (har kuni o‘smoqda)"],
    ["Ko‘rishlar manbai", "93,4% Shorts lentasi", "YouTube qidiruvi atigi 2,42%"],
    ["Yangi / qaytgan tomoshabin", "99,4% / 0,6%", "Qaytib keladigan tomoshabin deyarli yo‘q"],
    ["Obunachilar", "5", "Obunaga aylanish 0,064% (1 570 ko‘rishga 1)"],
    ["«Tomosha qilishda qoldi» (o‘rtacha)", "45,01%", "Eng yaxshisi: tishli g‘ildiraklar 54,7%"],
    ["O‘rtacha ko‘rilgan foiz (eng yaxshi)", "71,86%", "«−20% keyin +20%: yana 100$mi?»"],
    ["Eng yaxshi uzunlik (hozirgacha)", "24–36 s", "YouTube 15–22 s ga o‘tishni tavsiya qildi"],
    ["Mamlakatlar (ko‘rish)", "Germaniya 349 · Buyuk Britaniya 171 · Finlyandiya 117 · AQSh 112", ""],
    ["Auditoriya", "Erkaklar 35–44: 34,8% · 25–34: 22,5% · 13–17: 20,4%", ""],
    ["Xavfsizlik", "Ogohlantirish (strike) yo‘q · 2 bosqichli himoya yoqilgan", "YPP chegarasiga hali yetilmagan"],
], [48, 62, 60])]

# ---------------------------------------------------------------- 3. Q&A
st += [PageBreak(), P("3. YouTube Studio AI bilan savol-javoblar", "h1")]

st += qa("1-raund · 21:25 · Kanal statistikasi va sarlavha", "So‘nggi 28 kunda kanal qanday ishladi, qaysi videolar eng yaxshi va «skater» videosi uchun qanday sarlavha yaxshiroq?", [
    P("Kanal 28 kunda 6 290 ko‘rish oldi; 93,4% Shorts lentasidan, qidiruvdan 2,42%. Yangi tomoshabinlar 99,4%, qaytganlar 0,6%."),
    *bullets([
        "«Tomosha qilishda qoldi»: kanal o‘rtachasi 45,01%; «Bu archa uchun 38 m yoki 19 m chiroq?» — 52,92%.",
        "O‘rtacha ko‘rilgan foiz: «−20% keyin +20%: yana 100$mi?» 71,86% · «Aylanada ×2 YURAK chizadimi?» 69,77%.",
        "Eng yaxshi ishlagan uzunlik: 24–36 soniya.",
        "Skater uchun taklif qilingan sarlavha: «Can a skater spin 2× faster without a push? #Shorts» "
        "(savol + qidiruv so‘zlari).",
    ])])

st += qa("2-raund · 21:30 · Tomoshabin qayerda ketadi?", "Har bir videoda tomoshabinlar aynan qaysi soniyada ko‘proq ketadi? Qaysi videolar ushlab turadi, qaysi qidiruv so‘zlari ishlayapti va qachon joylash kerak?", [
    P("<b>Ketish soniyasi</b> (eng ko‘p tomoshabin chiqib ketgan joy):"),
    table([["Video", "Ketish nuqtasi"],
           ["To‘sin (beam)", "8 s va 21 s (har birida −7,6 foiz punkt)"],
           ["Tishli g‘ildiraklar", "7 s (6–8 s oralig‘ida ~⅓ ketadi)"],
           ["Rojdestvo poygasi", "5 s"], ["Chiroqlar", "8 s"], ["Yurak (×2)", "5 s"],
           ["−20% / +20%", "faqat 35 s da — qolgan joyda tekis (namunaviy video)"]], [80, 90]),
    Spacer(1, 4),
    P("<b>«Qoldi / o‘tkazib yubordi»</b> (eng yaxshidan eng yomonga): tishli g‘ildiraklar 54,7% · chiroqlar 52,9% · to‘sin 52,0% · "
      "A4 50,0% · Rojdestvo poygasi 48,9% · «99% aniq» 47,9% · parashyut 47,2% · xaos 46,2% · foiz 44,4% · 15 mayatnik 42,2% · "
      "son topish 41,9% · qo‘shimcha bit 38,1% · yurak 37,1% · Möbius 34,5% (eng yomon)."),
    *bullets([
        "Obuna olib kelgan videolar: tishli g‘ildiraklar, Rojdestvo poygasi, yurak — har biri 1 tadan.",
        "Qidiruv so‘zlari: «mobius strip» 6, «shorts» 4, «size of paper» 2, «tesseract» 2 — hajmi juda kichik.",
        "YouTube sarlavhada aniq narsa nomlarini tavsiya qildi: pendulum, gear ratio, moment of inertia, A4 paper, "
        "probability, Möbius strip + physics/math/puzzle/paradox.",
        "Joylash vaqti: ma’lumot hali kam; ko‘rishlar kun bo‘yi tarqalgan → doimiy kunlik vaqtlarni saqlash.",
    ])])

st += qa("3-raund · 21:38 · Algoritm sirlari (3 ta savol)", "1) Shorts lentasi videoni kimga ko‘rsatishni qaysi signal bo‘yicha hal qiladi? "
         "2) Birinchi 24 soatda qaysi videolarimiz ko‘proq tarqaldi va nega? "
         "3) Bizning auditoriya uchun qaysi mavzular eng ko‘p ko‘rish olib keladi?", [
    P("<b>Birinchi 24 soatdagi Shorts-lenta ko‘rishlari:</b> tishli g‘ildiraklar 1 044 · −20%/+20% 1 036 · chiroqlar 858 · "
      "15 mayatnik 832 · Rojdestvo poygasi 690 · qo‘shimcha bit 209 · A4 63 · yurak 2 · xaos 1."),
    *bullets([
        "Lentadagi tarqalish birinchi navbatda «tomosha qilishda qoldi» ko‘rsatkichiga bog‘liq (yetakchilar 52% dan yuqori), "
        "keyin o‘rtacha ko‘rilgan foizga (eng yaxshisi 71,9%). Qayta ko‘rishlar yordam beradi, lekin erta o‘tkazib yuborishni qoplamaydi.",
        "Hali birorta video 100% dan oshmagan → 15–20 s, oxiri boshiga ulanadigan (loop) va javob oxirgi soniyada bo‘lsa, bunga yetish mumkin.",
        "Aniq maslahatlar: 5–8-soniyada mohiyatga tezroq o‘tish; birinchi 2 soniyada vizual savol; 20–28 s uzunlik; "
        "javob eng oxirida; sarlavhada kalit so‘zlar (physics, math, geometry, pendulum, gear).",
        "Mavzular ro‘yxati: Monty Hall · ikki mayatnikning sinxronlashuvi · tomon 2 baravar → yuza/hajm · "
        "Yer atrofidagi arqon (IG'da qilingan) · braxistoxrona (qilingan) · tug‘ilgan kun paradoksi · 3–4 tishli g‘ildirak zanjiri · "
        "+50%/−50% · uchburchak/arka mustahkamligi · aylanish naqshlari (yorug‘ variantda qayta).",
    ])])

st += qa("4-raund · 22:02 · Bizning reja YouTube nazarida", "Mana bizning reja (qanday videolar, qancha uzunlikda, qachon joylaymiz). Uni qanday o‘zgartirish kerak? "
         "Auditoriyamiz kim? Bizga o‘xshash tez o‘sayotgan kanallar nima qilyapti? Kuniga nechta video? Birinchi 100 obunachini qanday olamiz?", [
    *bullets([
        "<b>Uzunlik 15–22 s</b> (20–28 emas): qisqaroq = ko‘proq oxirigacha ko‘rish va qayta ko‘rish.",
        "<b>5–8-soniyada</b> oraliq natija yoki ishora ko‘rsatish (shunchaki kadr almashishi emas).",
        "<b>Loop</b> faqat oxirgi soniyadagi javob aniq va pauzasiz bo‘lsa ishlaydi.",
        "Eng yaxshi mavzular: 3–4 tishli g‘ildirak zanjiri va uchburchak/arka mustahkamligi (real jismlar bilan A/B fizika: "
        "g‘ildiraklar 54,7%, to‘sin 52,0%); +50%/−50% (foiz jumboqlari 71,9% ko‘rilgan).",
        "Auditoriya: Germaniya 349, Buyuk Britaniya 171, Finlyandiya 117, AQSh 112 ko‘rish; erkaklar 35–44 — 34,8%, 25–34 — 22,5%, 13–17 — 20,4%. "
        "11:30 / 17:30 / 20:00 (Helsinki) vaqtlari yaxshi; 20:00 AQSh kunduzini ham ushlaydi.",
        "Chastota: yangi kanal uchun kuniga 2–3 Shorts; birinchi 3 soniya va ushlab turish yuqori bo‘lsa, ko‘p joylash zarar qilmaydi.",
        "Birinchi 100 obunachi: seriyalar («Gear puzzles part 1/2/3»), savol bilan qadalgan izoh («A yoki B?»), "
        "oxirgi soniyada qisqa vizual obuna chaqirig‘i.",
    ]),
    P("<b>Tez o‘sayotgan o‘xshash kanallar (30 kun):</b>"),
    table([["Kanal", "Video", "Ko‘rish", "Uzunlik"],
           ["Glythify", "Every Block Saves the Crane. Is Three the Safest?", "911 ming (100× outlier)", "16 s"],
           ["Solved By Math", "Can You Pause on EXACTLY 1,000,000 Clacks?", "122 ming", "18 s"],
           ["Chaos to Order", "50 vs 50 metronomes: flip 37… all 100 still sync 4x faster", "2,16 mln", "10 s"],
           ["Trivial", "Only 1% can connect these without crossing", "503 ming", "18 s"]], [32, 82, 36, 20]),
    Spacer(1, 4),
    P("Ularning usuli: 10–18 s, birinchi soniya ulushidan harakat, intro yo‘q, sarlavhada aniq son yoki chaqiriq, javob eng oxirida."),
])

st += qa("5-raund · 22:10 · Haftasiga 1 000+ obunachiga yo‘l", "Hozirgi raqamlarimizni hisobga olib, haftasiga kamida 1 000 obunachi olish uchun aynan nimani o‘zgartirishimiz kerak? "
         "Bizning nishda 10–100 baravar «portlagan» videolarning umumiy qoidalari qanday?", [
    *bullets([
        "Hozir: 4 obunachi / 6 290 ko‘rish = 0,064% (~1 570 ko‘rishga 1 obuna). Shu sur’atda 1 000 obuna/hafta uchun "
        "~1,57 mln ko‘rish/hafta kerak; 0,2–0,5% da (seriya + obuna chaqirig‘i bilan real) — 200–500 ming ko‘rish/hafta.",
        "<b>Outlier qoidalari:</b> 1) birinchi soniyadan harakat, statik kadr yo‘q; 2) aniq son yoki tanlovli savol "
        "(«Is three the safest?», «Only 1% can…»); 3) 10–18 s; 4) javob eng oxirgi soniyada, keyin tushuntirish yo‘q → qayta ko‘rish; "
        "5) qisqa chaqiriqli sarlavha.",
        "<b>Biz uchun eng virusli 5 g‘oya:</b> qaysi tayanch inshootni saqlab qoladi (2–3 variant); 50–100 mayatnik/metronom "
        "xaosdan tartibga 15 s da; 4 tishli g‘ildirak zanjiri — qaysi tezroq/qaysi tomonga; π ni «sanaydigan» to‘qnashuvchi bloklar "
        "(1 kg va 10 000 kg, «taq» tovushlari); tekis varaq, uchburchak va arka — yuk soni bilan mustahkamlik sinovi.",
        "<b>Asosiy to‘siq:</b> seriya yo‘q, qaytib kelishga sabab yo‘q (99,4% yangi tomoshabin) → raqamlangan seriya + oxirida "
        "0,5–1 s vizual «Follow for #2».",
        "<b>Haftalik KPI:</b> 2 hafta ichida obunaga aylanish ≥0,2% (500 ko‘rishga 1); haftasiga kamida 1 ta video kanal medianasidan 10× yuqori.",
    ])])

st += qa("6-raund · 22:25 · Kanalni kelajakda himoyalash", "Biz videolarni AI yordamida yaratamiz. Kanal kelajakda — masalan, 1 mln obunachiga yetganda — yopilib qolmasligi yoki "
         "monetizatsiyadan chiqarilmasligi uchun hozirdan nimalarga amal qilishimiz kerak?", [
    *bullets([
        "Kanal holati: 5 obunachi, Hamjamiyat qoidalari bo‘yicha ogohlantirish yo‘q, 2 bosqichli himoya yoqilgan.",
        "<b>«Noasl/takroriy kontent»</b> qoidasi (YPP, 16-iyul 2026 da kuchaytirilgan): bitta asos shablondan chiqqan, ketma-ket "
        "bir-biriga almashtirsa bo‘ladigan va kam qiymat qo‘shadigan videolar monetizatsiyadan chiqariladi — AI bo‘ladimi, yo‘qmi, farqi yo‘q.",
        "<b>AI belgisi</b> faqat odamni chalg‘itishi mumkin bo‘lgan REAL ko‘rinishdagi kontent uchun majburiy (real odamlar/voqealar, "
        "real ko‘rinishdagi kadrlar). Belgi qo‘yish qamrov yoki monetizatsiyani kamaytirmaydi.",
        "Mumkin emas: boshqalarning videolarini qayta yuklash yoki kompilyatsiya, huquqsiz musiqa/kadr, real odamlarning AI qiyofasi, "
        "sotib olingan ko‘rish/obuna/layk, aldamchi sarlavhalar.",
        "YPP'ga kirgach, kamida 6 oyda bir marta video joylash shart (biz har kuni joylaymiz).",
    ])])

# ---------------------------------------------------------------- 4. Conclusions
st += [PageBreak(), P("4. Mening yakuniy xulosalarim", "h1")]
st += [P("Barcha 6 raund javoblarini va kanalning o‘z raqamlarini birlashtirib, quyidagi xulosaga keldim:")]
st += bullets([
    "<b>YouTube bizni allaqachon tarqatyapti.</b> 93% ko‘rish Shorts lentasidan — algoritm videolarni sinab ko‘ryapti. "
    "Muammo tarqatishda emas, balki 1) birinchi soniyalarda ushlab turishda va 2) tomoshabinni obunachiga aylantirishda.",
    "<b>Eng katta «teshik» — 5–8-soniya.</b> Savol qo‘yilgach, ekranda yangi narsa bo‘lmasa odam ketadi. "
    "Shu oraliqda eshik ochilishi, yaqinlashtirish, oraliq natija kabi ko‘rinadigan o‘zgarish shart.",
    "<b>Real narsa + tanlov = g‘alaba.</b> Eng yaxshi 3 video (g‘ildiraklar, chiroqlar, to‘sin) — hammasi real jism va «A yoki B?». "
    "Abstrakt matematik mavzular eng yomon natija berdi.",
    "<b>Qisqaroq — yaxshiroq.</b> Tez o‘sayotgan kanallar 10–18 s ishlatadi. Biz 15–22 s ga o‘tamiz; javob oxirgi soniyada, "
    "darhol boshiga qaytadi — bu qayta ko‘rishni oshiradi.",
    "<b>Obuna uchun sabab kerak.</b> Hozir odam bitta qiziq video ko‘radi va ketadi. Raqamlangan seriya va «Follow for #N+1» "
    "tomoshabinga keyingi qismni kutish sababini beradi.",
    "<b>Seriya ≠ nusxa.</b> Seriya uslubi bir xil bo‘lishi mumkin, lekin har bir epizodda yangi masala, yangi sahna va yangi "
    "tushuntirish bo‘lishi shart — aks holda kanal katta bo‘lganda monetizatsiyadan chiqarilish xavfi bor.",
    "<b>Raqamlar hali kichik.</b> Har bir video 1 000 tadan kam ko‘rishga ega — bu yo‘nalish ko‘rsatadi, lekin qat’iy isbot emas. "
    "Shuning uchun har hafta natijani o‘lchab, rejani tuzatib boramiz.",
    "<b>Halol baho:</b> haftasiga 1 000+ obunachi bir necha haftada emas, bitta-ikkita video 100–500 ming ko‘rish olganda keladi. "
    "Bizning vazifa — har bir videoni shunday «portlash» imkoniyatiga ega qilish va obunaga aylanishni 3–8 baravar oshirish.",
])

# ---------------------------------------------------------------- 5. Formula
st += [P("5. Har bir Shorts videosi uchun formula", "h1")]
st += [table([
    ["Vaqt", "Ekranda nima bo‘ladi", "Nega"],
    ["0–2 s", "Vizual savol: katta real jismlar, aniq tanlov (A / B / C), harakat birinchi kadrdan. Intro yo‘q.", "Lentada odam 1–2 soniyada qaror qiladi"],
    ["2–4 s", "To‘liq masala va variantlar ekranda; seriya raqami chap yuqorida.", "Mohiyatga tez o‘tish"],
    ["5–8 s", "Ko‘rinadigan o‘zgarish: oraliq natija, ishora, eshik ochiladi, yaqinlashtirish.", "Eng ko‘p tomoshabin shu yerda ketardi"],
    ["8–14 s", "Taymer / o‘ylash vaqti, tomoshabin o‘z javobini tanlaydi.", "Izoh va qatnashishni oshiradi"],
    ["Oxirgi 1–2 s", "Aniq javob, pauzasiz; keyin 0,7 s «Follow for #N+1 ▶» kartochkasi.", "Qayta ko‘rish + obuna sababi"],
    ["Oxiri → boshi", "Oxirgi kadr birinchi kadrga ulanadi (loop).", "100% dan ortiq ko‘rish"],
], [24, 92, 54])]
st += [Spacer(1, 6), P("Umumiy uzunlik: 15–22 s (ideal 16–18 s). Tushuntirish videoda emas, tavsifning birinchi qatorida.", "small")]

# ---------------------------------------------------------------- 6. Series
st += [P("6. Seriyalar va mavzular navbati", "h1")]
st += [table([
    ["Seriya", "Mazmuni", "Birinchi mavzular"],
    ["Physics Puzzle #N", "Asosiy seriya: real jism bilan fizika jumbog‘i", "π ni sanaydigan bloklar · tomon ×2 → yuza ×4, hajm ×8"],
    ["Gear Puzzles #N", "Tishli g‘ildirak zanjirlari", "4 g‘ildirak: oxirgisi qaysi tomonga? · qaysi biri eng tez? · 3 g‘ildirak uchburchakda (qotib qoladi)"],
    ["Strong Shapes #N", "Shakl va mustahkamlik", "Qaysi tayanch javonni saqlaydi? · tekis varaq vs uchburchak vs arka (yuk soni bilan)"],
    ["Percent Traps #N", "Foiz tuzoqlari", "+50% keyin −50% · ikki marta +10% yoki bir marta +20%?"],
    ["Chaos → Order #N", "Sinxronlashuv, tartib", "30 metronom xaosdan sinxronga · ikki mayatnik (Gyuygens)"],
    ["Probability #N", "Ehtimollik paradokslari", "Monty Hall (19-dek, rejalashtirilgan) · tug‘ilgan kun paradoksi (23 kishi → 50,7%)"],
], [34, 52, 84])]

# ---------------------------------------------------------------- 7. Schedule
st += [P("7. Joylash jadvali, sarlavha va tavsif qoidalari", "h1")]
st += bullets([
    "<b>Kuniga 2–3 YouTube Shorts</b>, Helsinki vaqti bilan <b>11:30, 17:30, 20:00</b> atrofida. 23:00 dan 07:00 gacha yangi post yo‘q.",
    "<b>Sarlavha:</b> qisqa savol yoki chaqiriq + aniq son/tanlov + kalit so‘z + #physics/#math #Shorts. "
    "Masalan: «Which gear turns fastest? Gear Puzzles #1 #physics #Shorts».",
    "<b>Faqat tekshirilgan da’vo:</b> «Only 1% get this» kabi o‘ylab topilgan raqamlar ishlatilmaydi "
    "(Monty Hall sarlavhasi shu sababli «Most people get this wrong» ga o‘zgartirildi — bu tadqiqotlarda tasdiqlangan).",
    "<b>Tavsifning birinchi qatori:</b> kalit so‘zlar takrori + qisqa tushuntirish (javobning «nega»si).",
    "<b>Instagram</b> uchun boshqa (takrorlanmaydigan) videolar, <b>TikTok</b> — o‘zbekcha, Madina ovozida, 5 ta fakt bilan.",
])

# ---------------------------------------------------------------- 8. KPI
st += [P("8. Obunachi rejasi va o‘lchov ko‘rsatkichlari (KPI)", "h1")]
st += [table([
    ["Ko‘rsatkich", "Hozir", "2 haftalik maqsad", "1 oylik maqsad"],
    ["Obunaga aylanish (obuna / ko‘rish)", "0,064%", "≥ 0,2% (500 ko‘rishga 1)", "0,3–0,5%"],
    ["«Tomosha qilishda qoldi»", "45%", "≥ 52%", "≥ 55%"],
    ["O‘rtacha ko‘rilgan foiz", "~70% (eng yaxshisi)", "≥ 85%", "≥ 100% (loop)"],
    ["Kanal medianasidan 10× yuqori video", "—", "haftasiga ≥ 1", "haftasiga ≥ 2"],
    ["Qaytgan tomoshabinlar", "0,6%", "≥ 2%", "≥ 5%"],
], [58, 34, 40, 38])]
st += [Spacer(1, 6), P("2 haftalik maqsadlar YouTube Studio AI tavsiyasidan; 1 oylik maqsadlar — mening taxminim, "
       "natijaga qarab o‘zgartiriladi. Har bir video uchun «1 000 ko‘rishga obuna» ANALYTICS.md da yozib boriladi.", "small")]

# ---------------------------------------------------------------- 9. Safety
st += [P("9. Kanalni himoyalash: monetizatsiya xavfsizligi", "h1")]
st += [table([
    ["Qoida", "Biz nima qilamiz"],
    ["Har bir video yangi va qiymatli bo‘lsin", "Har bir epizod: yangi masala + yangi vizual sahna (jismlar, joylashuv, ranglar, harakat) + o‘z tushuntirishi. "
     "Raqamlarni almashtirib, eski ssenariyni qayta ishlatmaymiz."],
    ["Takroriylik tekshiruvi", "Joylashdan oldin oxirgi 5 ta Shorts bilan solishtiramiz: tomoshabin ularni farqlay olmasa — qayta ishlaymiz."],
    ["AI belgisi", "Kod bilan chizilgan animatsiyalar uchun shart emas. AI ovoz yoki real ko‘rinishdagi kadr bo‘lsa — belgini yoqamiz. "
     "Belgi qamrovni kamaytirmaydi."],
    ["Mualliflik huquqi", "Faqat o‘zimiz yaratgan grafika, ovoz va musiqa. Begona video, musiqa, matn ishlatilmaydi."],
    ["Real odam qiyofasi", "Hech kimning (shu jumladan sizning) AI yuzi yoki klon ovozi ishlatilmaydi — siz qayta so‘ramaguningizcha."],
    ["Soxta faollik yo‘q", "Ko‘rish, obuna, layk sotib olinmaydi; «obunaga obuna» almashinuvi yo‘q."],
    ["Halol sarlavhalar", "Faqat tekshirilgan faktlar; aldamchi sarlavha va muqova yo‘q."],
    ["Akkaunt xavfsizligi", "2 bosqichli himoya yoqilgan holda qoladi; parol hech kimga berilmaydi."],
], [50, 120])]

# ---------------------------------------------------------------- 10. 7-day plan
st += [PageBreak(), P("10. Keyingi 7 kunlik video reja (19–25-dekabr)", "h1")]
st += [P("Mavzular reja sifatida berilgan: har kuni ertalabki ishda faktlar tekshiriladi, natijaga qarab o‘rin almashishi mumkin. "
         "25-dekabrgacha fal byudjeti kam (~6–7 $), shuning uchun YouTube videolarida bepul Edge ovozi ishlatiladi.")]
st += [table([
    ["Sana", "~11:30", "~17:30", "~20:00"],
    ["19-dek (shan)", "Probability #1: Monty Hall (tayyor)", "Gear Puzzles #1: 4 g‘ildirak — oxirgisi qaysi tomonga?", "Percent Traps #1: +50% keyin −50%"],
    ["20-dek (yak)", "Strong Shapes #1: qaysi tayanch javonni saqlaydi?", "Chaos → Order #1: 30 metronom", "Physics Puzzle #1: tomon ×2 → yuza/hajm"],
    ["21-dek (dush)", "Gear Puzzles #2: qaysi g‘ildirak eng tez?", "Probability #2: tug‘ilgan kun paradoksi", "Strong Shapes #2: tekis varaq vs uchburchak vs arka"],
    ["22-dek (sesh)", "Percent Traps #2: 2×(+10%) yoki +20%?", "Physics Puzzle #2: π ni sanaydigan bloklar", "Chaos → Order #2: ikki mayatnik sinxronlashuvi"],
    ["23-dek (chor)", "Gear Puzzles #3: 3 g‘ildirak uchburchakda", "Strong Shapes #3: arka vs to‘g‘ri to‘sin", "Percent Traps #3 (yangi masala)"],
    ["24-dek (pay)", "Probability #3 (yangi masala)", "Physics Puzzle #3 (bayramona sahna)", "—"],
    ["25-dek (jum)", "Haftalik tahlil: qaysi seriya yutdi → keyingi hafta shu seriyaga ko‘proq", "Eng yaxshi seriyaning keyingi qismi", "—"],
], [24, 49, 49, 48])]
st += [Spacer(1, 6), P("Har bir videodan oldin: formula (5-bo‘lim) + takroriylik tekshiruvi (9-bo‘lim) + sarlavhadagi faktni tekshirish.", "small")]

# ---------------------------------------------------------------- 11. Owner
st += [P("11. Faqat siz qila oladigan ishlar", "h1")]
st += bullets([
    "Har bir yangi Shorts ostiga savol bilan izoh yozib, uni qadab qo‘ying: «Which did you pick: A or B?». "
    "Biz buni Metricool orqali qila olmaymiz.",
    "Skater videosining sarlavhasini Studio'da almashtiring: «Can a skater spin 2× faster without a push? #Shorts».",
    "Birinchi soatlarda kelgan izohlarga javob bering.",
    "Haftada bir marta (masalan, yakshanba kechqurun) Studio'dan skrinshot yuboring: har bir video bo‘yicha "
    "«tomosha qilishda qoldi», o‘rtacha ko‘rilgan foiz va obunachilar soni. Metricool YouTube'ning video bo‘yicha raqamlarini bermaydi.",
    "2 bosqichli himoyani o‘chirmang; kanal parolini hech kimga bermang.",
])

# ---------------------------------------------------------------- 12. Sources
st += [P("12. Manbalar", "h1")]
st += bullets([
    "YouTube Studio AI javoblari (18-dekabr 2026, 6 raund) va kanal raqamlari (ANALYTICS.md).",
    "YouTube monetizatsiya qoidalari: support.google.com/youtube/answer/1311392",
    "YPP: support.google.com/youtube/answer/72851 · AI belgisi: support.google.com/youtube/answer/14328491",
    "«Noasl kontent» qoidasining kuchaytirilishi (16-iyul 2026): TechCrunch, Tubefilter.",
])

doc.build(st)
