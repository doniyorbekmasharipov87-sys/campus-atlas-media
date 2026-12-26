"""16:9 long video -> 9:16 Instagram Reel (1080x1920, 60 fps) without cropping and without blurred bars.

Layout: obsidian background, title block on top, the FULL 16:9 picture across the width (1080x608, centred),
large karaoke captions below from the real word timings (voice/w.json), small footer.
Usage: python3 studio/ig_adapt.py <video_dir> "<TITLE LINE 1>" "<title line 2>" "<accent line>" <out.mp4>
"""
import json, re, subprocess, sys, os

D, T1, T2, T3, OUT = sys.argv[1:6]
SRC = [f for f in os.listdir(D) if f.endswith(".mp4")][0]
W = json.load(open(f"{D}/voice/w.json"))["words"]


def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


# phrases: break on punctuation, section change, pause > 0.35 s, or 5 words
phr, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    nxt = W[i + 1] if i + 1 < len(W) else None
    if (re.search(r"[.,!?;:—]$", w["text"]) or len(cur) >= 5 or nxt is None or nxt["sec"] != w["sec"]
            or nxt["start"] - w["end"] > 0.35):
        phr.append(cur); cur = []

CY, WH = "&H00FFE500&", "&H00FFFFFF&"   # ASS colours are BGR: #00E5FF -> 00FFE5 reversed
head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T1,Inter,84,{WH},{WH},&H00000000&,&H00000000&,-1,0,0,0,100,100,1,0,1,0,0,8,60,60,250,1
Style: T2,Inter,50,&H00D8D8D8&,{WH},&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,8,60,60,0,1
Style: T3,Inter,40,&H00A0F500&,{WH},&H00000000&,&H00000000&,-1,0,0,0,100,100,2,0,1,0,0,8,60,60,0,1
Style: CAP,Inter,64,{WH},{WH},&H00000000&,&H00000000&,-1,0,0,0,100,100,0,0,1,0,0,8,70,70,0,1
Style: FT,Inter,30,&H00909090&,{WH},&H00000000&,&H00000000&,0,0,0,0,100,100,1,0,1,0,0,2,60,60,90,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
END = json.load(open(f"{D}/voice/w.json")).get("total") or float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{D}/{SRC}"],capture_output=True,text=True).stdout)
ev = [
    f"Dialogue: 0,{ts(0)},{ts(END)},T1,,0,0,0,,{T1}",
    f"Dialogue: 0,{ts(0)},{ts(END)},T2,,0,0,0,,{{\\pos(540,470)\\an8}}{T2}",
    f"Dialogue: 0,{ts(0)},{ts(END)},T3,,0,0,0,,{{\\pos(540,560)\\an8}}{T3}",
    f"Dialogue: 0,{ts(0)},{ts(END)},FT,,0,0,0,,@campusatlaseurope · AI narration · full calculation in the caption",
]
for p in phr:
    a, b = p[0]["start"], p[-1]["end"] + 0.25
    for j, w in enumerate(p):
        s = w["start"]; e = p[j + 1]["start"] if j + 1 < len(p) else b
        txt = " ".join((f"{{\\c{CY}}}{x['text']}{{\\c{WH}}}" if k == j else x["text"]) for k, x in enumerate(p))
        ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},CAP,,0,0,0,,{{\\pos(540,1420)\\an8}}{txt}")
ass = f"{os.path.dirname(OUT)}/ig_captions.ass"
open(ass, "w").write(head + "\n".join(ev) + "\n")

vf = ("color=c=0x05070A:s=1080x1920:r=60[bg];"
      "[bg]drawbox=x=0:y=640:w=1080:h=2:color=0x00E5FF@0.85:t=fill,"
      "drawbox=x=0:y=1264:w=1080:h=2:color=0x9D4EDD@0.85:t=fill[bg2];"
      "[0:v]scale=1080:608:flags=lanczos,setsar=1[v];"
      f"[bg2][v]overlay=0:650:shortest=1,ass={ass}:fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p[out]")
PRE = ["-t", os.environ["PREVIEW"]] if os.environ.get("PREVIEW") else []
subprocess.run(["ffmpeg", "-y", "-v", "error", *PRE, "-i", f"{D}/{SRC}", "-filter_complex", vf, "-map", "[out]", "-map", "0:a",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-r", "60",
                "-c:a", "copy", "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
