"""TikTok (uz) "5 FAKT" template — owner feedback 18 Dec 2026 11:15: voice was ugly, too little info; want >=4-5 interesting facts,
cheerful, conversational tone. Voice: Microsoft Edge uz-UZ-MadinaNeural (owner picked sample 2), rate +9%, pitch +6Hz, chatty script.
Layout: hook (big glossy object + question) -> 5 numbered fact cards with progress dots -> source card. Upbeat own-synth music bed,
ducked under the voice, loudnorm -14 LUFS. Captions from Scribe words corrected to the script (FIX map per episode).
Usage: python3 t_uz_facts5.py <workdir> <episode>   (episode: card | deduct | taxnum). Workdir: voice.mp3 + w.json."""
import json, math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, ease
from uz_lib_objects import libcard, books, map4, things, ephone, sewing, PURPLE
from uz_museum_objects import museum, ticket, senate, podium, timeline, kidtown, clock
from uz_objects import (INK, RED, GOLD, WHITE, GREEN, ORANGE, BLUE, fT, fB, fO, fC, fS, ctext, badge, panel, shadowed,
                        payslip, stamp, taxcard, coins, idbadge, helmet, phonecard)

wd, EP = sys.argv[1], sys.argv[2]
LEAD = 0.1
FIX = {"Omavelada": "OmaVero’da", "OmaVeroda": "OmaVero’da", "kartasiz": "kartasisiz", "qoying": "qo‘ying", "Zora!": "Zo‘r-a?",
       "oqish": "o‘qish", "toliq": "to‘liq", "ozdan-ozi": "o‘zidan-o‘zi", "bolimi,": "bo‘limi,", "yarmi": "yarimi", "olish": "olishi",
       "chegarilmaydi.": "chegirilmaydi.", "Salom.": "Salom!", "Teknis": "työttömyyskassa", "aloqa": "Aloqa",
       "Finlandiyada": "Finlyandiyada", "toldirmaysiz.": "to‘ldirmaysiz.", "osanasida": "o‘z sanasida,", "qoling.": "qoling!", "Omaveroda": "OmaVero’da", "Omaveroga": "OmaVero’ga", "Titmis": "työttömyyskassa", "Tetmus": "työttömyyskassa", "chegariladi.": "chegiriladi.", "chegariladi": "chegiriladi", "chegarilmaydi": "chegirilmaydi",
       "cholgu": "cholg‘u", "materialiy": "materiali", "Zora.": "Zo‘r-a?", "ossanasida": "o‘z sanasida,", "kunga": "kimga", "16.05": "16:15", "Finlandiya": "Finlyandiya", "taksda": "taksida", "Zora,": "Zo‘r-a?", "qani,": "Qani,", "tosh": "Tosh", "bor.": "bor!", "emas.": "emas!"}
DROP = {"kassi"}
words = []
for w in json.load(open(f"{wd}/w.json"))["words"]:
    if w.get("type") != "word" or w["text"] in DROP: continue
    if w["text"].lower().startswith("kas") and not w["text"].lower().startswith("kasa") and words and words[-1]["text"] == "työttömyyskassa": continue
    w["text"] = FIX.get(w["text"], w["text"]).replace("'", "‘")
    w["start"] += LEAD; w["end"] += LEAD; words.append(w)
def norm(s): return s.lower().rstrip(".,;:?!").replace("‘", "'").replace("’", "'")
def at(tok, nth=1):
    k = 0
    for w in words:
        if norm(w["text"]) == tok:
            k += 1
            if k == nth: return w["start"]
    raise KeyError(tok)
ORD = ["birinchi", "ikkinchi", "uchinchi", "to'rtinchi", "beshinchi"]
NTH = {"twojobs": {"ikkinchi": 2}}.get(EP, {})   # 'ikkinchi ish' is said inside fact 1
TF = [at(o, NTH.get(o, 1)) for o in ORD]
DUR = words[-1]["end"] + 1.6

# ---------------- episode content (facts checked on vero.fi 18 Dec 2026) ----------------
EPS = {
 "card": dict(
    hook=("Soliq kartangiz yo‘qmi?", "Maoshdan 60% ketadi!", RED), hero0="payslip", end_tok="qani",
    facts=[("OmaVero’da so‘raysiz", ["o‘zingiz, onlayn", "xodim ko‘rsa: 1–3 kun"], BLUE, "taxcard"),
           ("Oylik × 12,5 = yillik", ["2 000 € × 12,5 = 25 000 €", "0,5 = ta’til puli"], ORANGE, "coins"),
           ("Daromad chegarasi", ["oshsa → ortig‘iga qo‘shimcha %", "daromad oshdi → kartani yangilang"], RED, "taxcard"),
           ("Istagancha o‘zgartiring", ["yangi karta – istalgan payt", "OmaVero orqali"], GREEN, "taxcard"),
           ("Maoshdan ~2 hafta oldin", ["ko‘p ish beruvchi o‘zi oladi", "olmasa – o‘zingiz berasiz"], BLUE, "taxcard")],
    src=["vero.fi: Tax card – Wages", "Tax rate and income ceiling"]),
 "deduct": dict(
    hook=("Soliqni QONUNIY kamaytirish", "2026: 5 ta fakt", GREEN), hero0="coins", end_tok="qaysi",
    facts=[("Ishga borish xarajati", ["yiliga 7 000 € gacha", "birinchi 900 € – o‘zingizdan"], BLUE, "coins"),
           ("Eng arzon transport", ["odatda jamoat transporti narxi", "mashina – faqat maxsus shartlarda"], ORANGE, "coins"),
           ("Työttömyyskassa ✓", ["ishsizlik kassasi badali", "chegiriladi"], GREEN, "coins"),
           ("2026 dan ✗", ["kasaba uyushmasi badali – yo‘q", "uy-ofis standart chegirmasi – yo‘q"], RED, "stamp2026"),
           ("750 € avtomatik", ["asbob, kompyuter, kitob, o‘qish", "ko‘p bo‘lsa – to‘liq summani yozing"], GREEN, "coins")],
    src=["vero.fi: What will change in taxation in 2026", "Expenses for the production of income"]),
 "taxnum": dict(
    hook=("Qurilishda ishlaysizmi?", "Veronumero: 5 fakt", ORANGE), hero0="badge_helmet", end_tok="savol",
    facts=[("Kimga shart?", ["qurilish maydoni · montaj", "kemasozlik zavodi (telakka)"], ORANGE, "helmet"),
           ("Suratli ID kartada", ["raqam ko‘rinib tursin", "ish joyida taqib yuriladi"], BLUE, "badge"),
           ("Qayerdan topasiz?", ["soliq kartangizda", "yoki OmaVero’da"], GREEN, "taxcard"),
           ("Reyestrga o‘zi tushmaydi!", ["OmaVero → Aloqa → Soliq to‘lovchi", "ma’lumotlari → Soliq raqami"], RED, "badge"),
           ("Chet ellik ishchi", ["avval shaxsiy kod: shaxsan, yozilib", "pasport · shartnoma · ruxsat → 1–3 kun"], BLUE, "badge")],
    src=["vero.fi: Tax number (construction site, shipyard)", "Personal identity codes for workers · tel. 029 497 070"]),
 "return": dict(
    hook=("Soliq qaytimi kerakmi?", "Deklaratsiya: 5 fakt", BLUE), hero0="coins", end_tok="videoni",
    facts=[("Noldan to‘ldirmaysiz", ["mart oxirigacha OmaVero’da tayyor", "pochtada ham keladi"], BLUE, "taxcard"),
           ("Hammasi to‘g‘rimi?", ["unda hech narsa qilmaysiz", "ma’lumot: ish beruvchi, bank, karta"], GREEN, "taxcard"),
           ("Xato bo‘lsa – tuzating", ["2026: 1, 14, 21 yoki 28-aprel", "sanangiz deklaratsiyada yozilgan"], ORANGE, "stamp2026"),
           ("Muddat kuni", ["OmaVero: soat 23:59 gacha", "qog‘oz forma: 16:15 gacha"], RED, "taxcard"),
           ("Ortiqcha soliq qaytadi!", ["iyul–dekabr, o‘z sanangizda", "bank raqamini OmaVero’ga kiriting"], GREEN, "coins")],
    src=["vero.fi: Pre-completed tax return", "Tax refund amount and dates of payment"]),
 "twojobs": dict(
    hook=("Ikki joyda ishlaysizmi?", "Soliq tuzog‘i bor!", RED), hero0="twoslips", end_tok="qani", date="19.12.2026",
    facts=[("Bitta karta – ikkala ishga", ["ikkinchi ish uchun alohida karta yo‘q", "ikkala ish beruvchiga bir xil karta"], BLUE, "taxcard"),
           ("Chegara – har birida alohida", ["har ish beruvchi faqat o‘zi to‘lagan", "maoshni ko‘radi → jamini o‘zingiz kuzating"], ORANGE, "twoslips"),
           ("Misol: 20 000 + 8 000 €", ["jami 28 000 € > chegara 25 000 €", "3 000 € oshdi – hech kim sezmaydi!"], RED, "coins"),
           ("Hamma ishni qo‘shing", ["maosh + ta’til puli + imtiyozlar", "barcha ish beruvchilardan"], GREEN, "payslip_ok"),
           ("OmaVero → yangi karta", ["yangi daromad taxminini yozing", "faqat “yangi karta” bosish yetmaydi"], BLUE, "taxcard")],
    src=["vero.fi: Wages (several employers)", "Tax rate and income ceiling"]),
 "library": dict(   # facts checked 19 Dec 2026: hel.fi Libraries (same card in 4 cities, 38 libraries + 2 mobile, tools/instruments/sports
                    # gear, e-materials free), oodihelsinki.fi Oodi in plain English (first card free, ID, anyone living in Finland,
                    # machines free / materials paid), vantaa.fi Helmet rules (100 loans, 100 reservations), Helmet e-materials page (PressReader ~60 languages)
    hook=("Bepul 100 ta kitob?", "Bitta karta – 4 shahar!", BLUE), hero0="libcard_books", end_tok="qani", date="19.12.2026",
    srcname="hel.fi · oodihelsinki.fi",
    facts=[("1 karta – 4 shahar", ["Helsinki · Espoo · Vantaa · Kauniainen", "Helsinkida ~40 kutubxona"], BLUE, "map4"),
           ("Birinchi karta – 0 €", ["Finlyandiyada yashovchi har kim", "ID hujjat bilan kutubxonaga"], GREEN, "libcard"),
           ("100 ta narsa birdan", ["bir vaqtda 100 tagacha qarz", "yana 100 tagacha band qilish"], ORANGE, "books"),
           ("Faqat kitob emas!", ["o‘yin · cholg‘u · asbob · sport", "Oodi: tikuv mashinasi bepul"], RED, "things"),
           ("Uydan – bepul", ["e-kitob · audiokitob", "~60 tilda gazeta · fin tili kursi"], PURPLE, "ephone")],
    src=["hel.fi: Libraries · Helmet e-materials", "oodihelsinki.fi · vantaa.fi (Helmet rules)"]),
"museum": dict(   # facts checked 19 Dec 2026: museot.fi (entrance always free), myhelsinki.fi + palvelukartta.hel.fi unit 8663
                    # (Aleksanterinkatu 16, corner of Senate Square; Mon–Fri 11–19, Sat–Sun 11–17; 24–25 Dec closed; Children's Town),
                    # hel.fi news 4.2.2026 (325 713 visitors in 2025, 2nd most visited museum in Finland),
                    # helsinginkaupunginmuseo.fi 16.1.2026 (new main exhibition opens 13 June: Stone Age -> taxi ride 1970s to today)
    hook=("0 € li muzey?", "Helsinki: 5 ta fakt", ORANGE), hero0="museum_ticket", end_tok="qani", date="19.12.2026",
    srcname="museot.fi · hel.fi",
    facts=[("Kirish – har doim 0 €", ["Helsinki shahar muzeyi", "chipta kerak emas"], GREEN, "ticket"),
           ("Senat maydoni burchagi", ["Aleksanterinkatu 16", "shahar markazida"], RED, "senate"),
           ("325 000+ tashrif", ["2025-yilda", "Finlyandiyada eng mashhurlardan"], BLUE, "podium"),
           ("Tosh davri → taksi", ["yangi bosh ko‘rgazma", "13-iyun 2026 da ochilgan"], ORANGE, "timeline"),
           ("“Bolalar shahri” + vaqt", ["Du–Ju 11–19 · Sha–Ya 11–17", "24–25-dekabr yopiq"], PURPLE, "kidclock")],
    src=["museot.fi · myhelsinki.fi · palvelukartta.hel.fi", "hel.fi (4.2.2026) · helsinginkaupunginmuseo.fi"]),
}
E = EPS[EP]; TEND = at(E["end_tok"])

def gradient(top, mid, bot):
    y = np.linspace(0, 1, H)[:, None]; top, mid, bot = map(np.array, (top, mid, bot))
    g = np.where(y < 0.5, top * (1 - 2 * y) + mid * 2 * y, mid * (2 - 2 * y) + bot * (2 * y - 1))
    im = Image.fromarray(g[:, None, :].repeat(W, 1).reshape(H, W, 3).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(8)
    for _ in range(70):
        x, y0, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(5, 18); d.ellipse([x - r, y0 - r, x + r, y0 + r], fill=(255, 255, 255, 45))
    return im.filter(ImageFilter.GaussianBlur(3))
BGI = {"card": gradient((40, 190, 170), (120, 220, 160), (255, 230, 150)), "deduct": gradient((60, 170, 230), (110, 215, 170), (255, 225, 140)),
       "taxnum": gradient((255, 170, 90), (255, 210, 120), (150, 225, 180)),
       "return": gradient((120, 140, 250), (150, 200, 240), (255, 220, 170)),
       "twojobs": gradient((255, 120, 120), (255, 190, 110), (140, 220, 200)),
       "library": gradient((110, 120, 250), (120, 210, 240), (255, 220, 140)),
       "museum": gradient((255, 140, 110), (255, 200, 120), (130, 210, 240))}[EP]
CONF = [(random.Random(i).uniform(0, W), random.Random(i + 3).uniform(-H, 0), random.Random(i + 5).choice([RED, GOLD, GREEN, BLUE, ORANGE])) for i in range(60)]
CACHE = {}
def spr(key, fn):
    if key not in CACHE: CACHE[key] = fn()
    return CACHE[key]

def hero(im, kind, t, y=740):
    bob = 10 * math.sin(t * 2.6); rot = 4 * math.sin(t * 1.9)
    if kind == "payslip":
        ps = spr("ps1", lambda: payslip(1.0))
        shadowed(im, ps, 500, y + 40 + bob, rot=rot); k = 1 + 0.08 * math.sin(t * 7); shadowed(im, stamp("60%", RED, int(130 * k)), 840, y - 200 + bob, rot=-12)
    elif kind == "payslip_ok":
        ps = spr("ps0", lambda: payslip(0)); shadowed(im, ps, 540, y + bob, rot=rot)
    elif kind == "twoslips":
        a = spr("ps0", lambda: payslip(0)); s2 = spr("ps0s", lambda: a.resize((int(a.width * 0.72), int(a.height * 0.72)), Image.LANCZOS))
        shadowed(im, s2, 290, y + 60 + bob, rot=6 + rot); shadowed(im, s2, 790, y - 10 - bob, rot=-6 - rot)
        if t < TF[0]: k = 1 + 0.1 * math.sin(t * 7); shadowed(im, stamp("2 = 1?", RED, int(120 * k)), 560, y - 210, rot=-8)
    elif kind == "taxcard": shadowed(im, spr("tc", taxcard), 540, y + bob, rot=rot - 3)
    elif kind == "coins":
        n = 5 + int(3 * (0.5 + 0.5 * math.sin(t * 1.5))); c = coins(n, t); c = c.resize((int(c.width * 1.25), int(c.height * 1.25)), Image.LANCZOS)
        shadowed(im, c, 540, y + bob)
        if EP == "deduct" and t < TF[0]: shadowed(im, spr("st", lambda: stamp("−€", GREEN, 140)), 840, y - 220 + bob, rot=-10)
    elif kind == "stamp2026":
        shadowed(im, spr("c5", lambda: coins(5, 0)), 540, y + 40 + bob); shadowed(im, spr("s26", lambda: stamp("2026", RED, 110)), 820, y - 95 + bob, rot=-12)
    elif kind == "helmet": shadowed(im, spr("hm", helmet), 540, y + bob, rot=10 + rot)
    elif kind == "badge": shadowed(im, spr("idb", lambda: idbadge(1.0)), 540, y + bob, rot=rot - 2)
    elif kind == "badge_helmet":
        shadowed(im, idbadge(0.5 + 0.5 * math.sin(t * 5)), 500, y + 60 + bob, rot=rot - 3); shadowed(im, spr("hm", helmet), 840, y - 170 + bob * 1.4, rot=14 + rot)
    elif kind == "libcard_books":
        shadowed(im, books(7, t), 330, y + 60 + bob); shadowed(im, spr("lc", libcard), 700, y - 120 - bob, rot=-8 + rot)
        if t < TF[0]: k = 1 + 0.1 * math.sin(t * 7); shadowed(im, stamp("0 €", GREEN, int(110 * k)), 820, y + 200, rot=-10)
    elif kind == "libcard": shadowed(im, spr("lc", libcard), 540, y + bob, rot=rot - 4)
    elif kind == "books": shadowed(im, (lambda _s: _s.resize((int(_s.width*0.8), int(_s.height*0.8)), Image.LANCZOS))(books(8, t)), 540, y + 50 + bob); shadowed(im, spr("s100", lambda: stamp("100", ORANGE, 110)), 850, y - 120, rot=-10)
    elif kind == "map4": shadowed(im, (lambda _s: _s.resize((int(_s.width*0.9), int(_s.height*0.9)), Image.LANCZOS))(map4(t, 1 + int(min(3, (t - TF[0]) / 0.9)))), 540, y + 40 + bob * 0.3)
    elif kind == "things":
        if t < at("oodi") - 0.1: shadowed(im, (lambda _s: _s.resize((int(_s.width*0.85), int(_s.height*0.85)), Image.LANCZOS))(things(t)), 540, y + 20 + bob * 0.5)
        else: shadowed(im, spr("sew", lambda: (lambda _s: _s.resize((int(_s.width*1.15), int(_s.height*1.15)), Image.LANCZOS))(sewing())), 540, y + 20 + bob, rot=rot)
    elif kind == "ephone": shadowed(im, (lambda _s: _s.resize((int(_s.width*0.85), int(_s.height*0.85)), Image.LANCZOS))(ephone(t)), 540, y + 40 + bob * 0.6)
    elif kind == "museum_ticket":
        shadowed(im, museum(t), 540, y - 20 + bob * 0.5)
        if t < TF[0]: k = 1 + 0.1 * math.sin(t * 7); shadowed(im, stamp("0 €", GREEN, int(120 * k)), 840, y - 230, rot=-12)
    elif kind == "museum": shadowed(im, (lambda _s: _s.resize((int(_s.width*0.8), int(_s.height*0.8)), Image.LANCZOS))(museum(t)), 540, y + bob * 0.5)
    elif kind == "ticket": shadowed(im, spr("tk", ticket), 540, y + bob, rot=rot - 5)
    elif kind == "senate": shadowed(im, (lambda _s: _s.resize((int(_s.width*0.9), int(_s.height*0.9)), Image.LANCZOS))(senate(t)), 540, y + 40 + bob * 0.3)
    elif kind == "podium": shadowed(im, (lambda _s: _s.resize((int(_s.width*0.9), int(_s.height*0.9)), Image.LANCZOS))(podium(t)), 540, y + 40 + bob * 0.3)
    elif kind == "timeline": shadowed(im, (lambda _s: _s.resize((int(_s.width*0.9), int(_s.height*0.9)), Image.LANCZOS))(timeline((t - TF[3]) / 2.5)), 540, y + 40)
    elif kind == "kidclock":
        if t < at("dushanbadan") - 0.1: shadowed(im, (lambda _s: _s.resize((int(_s.width*0.9), int(_s.height*0.9)), Image.LANCZOS))(kidtown(t)), 540, y + 40 + bob * 0.3)
        else: shadowed(im, (lambda _s: _s.resize((int(_s.width*0.8), int(_s.height*0.8)), Image.LANCZOS))(clock(t - TF[4])), 540, y + 30 + bob * 0.3)
    elif kind == "phone": shadowed(im, spr("ph", phonecard), 540, y + bob, rot=rot - 2)

def dots(d, cur, t):
    for i in range(5):
        x = 540 + (i - 2) * 110; y = 492; on = i <= cur
        r = 34 if i == cur else 27
        d.ellipse([x - r, y - r, x + r, y + r], fill=(E["facts"][i][2] if on else (255, 255, 255, 150)))
        ctext(d, y - 26 if i == cur else y - 21, str(i + 1), font("Bold", 46 if i == cur else 36), WHITE if on else (120, 130, 140), x=x)

def caption(d, t):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,;:?!": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ch in chunks:
        if ch[0]["start"] - 0.05 <= t <= ch[-1]["end"] + 0.3:
            txt = " ".join(w["text"] for w in ch); tw = d.textlength(txt, font=fC)
            f = fC if tw < 920 else font("Bold", int(56 * 920 / tw)); tw = d.textlength(txt, font=f)
            x = (W - tw) / 2; y = 1360
            d.rounded_rectangle([x - 28, y - 14, x + tw + 28, y + f.size + 22], radius=26, fill=INK)
            for w in ch:
                d.text((x, y), w["text"], font=f, fill=(255, 220, 60) if w["start"] <= t <= w["end"] + 0.1 else WHITE)
                x += d.textlength(w["text"] + " ", font=f)
            return

def frame(t):
    im = BGI.copy(); d = ImageDraw.Draw(im, "RGBA")
    cur = max([i for i, t0 in enumerate(TF) if t >= t0 - 0.15], default=-1)
    if t >= TEND - 0.1:
        ctext(d, 250, "Foydali bo‘ldimi?", fB, INK); badge(d, 330, "Saqlang va yuboring!", fT, GREEN)
        hero(im, "phone" if EP == "taxnum" else "libcard" if EP == "library" else "museum" if EP == "museum" else E["hero0"] if E["hero0"] not in ("payslip", "twoslips") else "taxcard", t, y=760)
        d = ImageDraw.Draw(im, "RGBA")
        for i, (x, y0, c) in enumerate(CONF):  # confetti (behind the source card)
            y = (y0 + (t - TEND) * 600) % (H + 200) - 100; d.rectangle([x, y, x + 14, y + 22], fill=c)
        panel(d, 1080, 1320); ctext(d, 1095, f"Manba: {E.get('srcname', 'vero.fi')} ({E.get('date', '18.12.2026')})", font("Bold", 44) if 'srcname' in E else fB, INK)
        for i, s in enumerate(E["src"]): ctext(d, 1165 + i * 44, s, font("Medium", 32), (60, 80, 80))
        ctext(d, 1275, "Ovoz sun’iy intellekt yordamida", font("Medium", 28), (110, 120, 120))
    elif cur < 0:
        ctext(d, 250, E["hook"][0], fB, INK); badge(d, 330, E["hook"][1], fT, E["hook"][2])
        hero(im, E["hero0"], t, y=780)
        d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle([140, 1120, W - 140, 1280], radius=30, fill=WHITE)
        ctext(d, 1140, "5 ta fakt", font("Bold", 56), E["hook"][2]); ctext(d, 1212, "oxirigacha ko‘ring!", fO, INK)
    else:
        title, lines, col, kind = E["facts"][cur]
        ctext(d, 250, f"{cur + 1}-fakt", fB, INK); badge(d, 330, title, fT, col)
        dots(d, cur, t)
        hero(im, kind, t, y=785)
        d = ImageDraw.Draw(im, "RGBA")
        u = ease(min(1, (t - TF[cur] + 0.15) / 0.45)); y0 = 1060 + 60 * (1 - u)
        d.rounded_rectangle([80, y0, W - 80, y0 + 250], radius=30, fill=(255, 255, 255, int(255 * u)))
        d.rounded_rectangle([80, y0, 100, y0 + 250], radius=10, fill=col)
        for i, s in enumerate(lines): ctext(d, y0 + 40 + i * 95, s, font("Bold", 46 if i == 0 else 40), INK if i == 0 else (60, 80, 90))
    d = ImageDraw.Draw(im, "RGBA"); caption(d, t)
    ctext(d, 1500, "@evropa_hayoti_2026", fS, (30, 80, 70))
    return im

def cheer_bed(dur, path, sr=44100, bpm=112):
    """Own synthesized upbeat bed: major I–V–vi–IV plucked arpeggios + soft shaker; no third-party music."""
    n = int(sr * dur); a = np.zeros(n); beat = 60 / bpm; step = beat / 2
    prog = [(261.63, 329.63, 392.0), (196.0, 246.94, 293.66), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63)]
    tt = np.arange(int(sr * 0.5)) / sr; env = np.exp(-tt * 9) * np.minimum(1, tt / 0.004)
    k = 0; t0 = 0.0
    while t0 < dur:
        ch = prog[int(t0 / (beat * 4)) % 4]; f = ch[k % 3] * (2 if k % 4 == 3 else 1)
        p = 0.22 * env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)); i = int(t0 * sr)
        a[i:i + len(p)] += p[:max(0, n - i)]
        if k % 2 == 1:
            sh = 0.05 * np.random.RandomState(k).randn(int(sr * 0.04)) * np.exp(-np.arange(int(sr * 0.04)) / sr * 80)
            a[i:i + len(sh)] += sh[:max(0, n - i)]
        if k % 8 == 0:
            bt = np.arange(int(sr * 0.25)) / sr; bass = 0.3 * np.sin(2 * np.pi * ch[0] / 2 * bt) * np.exp(-bt * 6)
            a[i:i + len(bass)] += bass[:max(0, n - i)]
        k += 1; t0 += step
    ts = np.arange(n) / sr; a *= np.minimum(1, ts / 1.0) * np.minimum(1, (dur - ts) / 1.5)
    a = np.clip(a / max(1e-9, np.abs(a).max()) * 0.8, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())
    return path

if __name__ == "__main__":
    out = f"{wd}/uz5_{EP}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", f"{wd}/v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    music = cheer_bed(DUR, f"{wd}/bed.wav"); L = int(LEAD * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/v.mp4", "-i", f"{wd}/voice.mp3", "-i", music, "-filter_complex",
                    f"[1:a]adelay={L}|{L},aresample=44100,asplit=2[v][sc];[2:a]volume=0.32[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
                    f"[v][md]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in [0.0, 0.6] + [x + 1.0 for x in TF] + [TEND + 1.0]:
        frame(s).convert("RGB").save(f"{wd}/st_{int(s*10):04d}.png")
    print(DUR, [round(x, 2) for x in TF], round(TEND, 2))
