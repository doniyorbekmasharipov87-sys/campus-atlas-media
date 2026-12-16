import json, sys, subprocess
sys.path.insert(0, "/home/claude/campus-atlas-media/studio")
from t_uz_cards import make
tm = json.load(open("timing.json")); st = tm["starts"]; end = tm["end"]
LEAD = 0.5  # voice starts at 0.5 s
heads = [
 ("Finlyandiyada qonunda eng kam ish haqi YO‘Q", "Lekin bu “xohlagancha kam to‘lash mumkin” degani emas."),
 ("Eng kam maosh TES’da yoziladi", "TES (työehtosopimus) – soha bo‘yicha jamoaviy shartnoma: ish haqi, qo‘shimcha ish uchun to‘lov, ta’til."),
 ("“Yleissitova” – hamma uchun majburiy", "Kasaba uyushmasida bo‘lmagan firma ham undan kam to‘lay olmaydi."),
 ("160 ga yaqin shunday TES bor", "Qurilish, tozalash, restoran, transport…"),
 ("Hammasi ochiq", "finlex.fi"),
 ("Imzo qo‘yishdan oldin", "Soatbay haqingizni o‘z sohangiz TES’idagi eng kam stavka bilan solishtiring."),
 ("Qaysi sohada ishlaysiz?", "Izohda yozing – keyingi videoda o‘sha sohani ko‘rib chiqamiz."),
]
slides = []
for i,(h,b) in enumerate(heads):
    a = 0.0 if i == 0 else LEAD + st[i] - 0.15
    nb = LEAD + st[i+1] - 0.15 if i+1 < len(st) else LEAD + end + 1.2
    slides.append((h, b, nb - a))
dur = make("cards.mp4", "forest", ".", slides, kicker="FINLYANDIYADA ISH • 1-QISM", t0=0.0, tail=0.3)
print("video", dur)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","cards.mp4","-i","voice.mp3","-filter_complex",
  f"[0:a]volume=0.22[m];[1:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)}[v];[m][v]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","final.mp4"], check=True)
