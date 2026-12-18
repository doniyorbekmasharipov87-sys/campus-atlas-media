"""Expressive Madina (Edge uz-UZ-MadinaNeural): each sentence is synthesized with its own pitch/rate by punctuation
(! = excited, ? = curious lift, plain = bright), then joined with short natural pauses. Free; still AI voice."""
import asyncio, re, subprocess, os, certifi
if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts

def style(s):
    if s.endswith("!"): return "+7%", "+16Hz", "+10%"
    if s.endswith("?"): return "+4%", "+20Hz", "+5%"
    return "+2%", "+9Hz", "+0%"

def lively(text, out, voice="uz-UZ-MadinaNeural", gap=0.18):
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text.strip()) if x.strip()]
    wd = out + "_parts"; os.makedirs(wd, exist_ok=True); parts = []
    async def go(i, s):
        r, p, v = style(s); f = f"{wd}/{i:03d}.mp3"
        await edge_tts.Communicate(s, voice, rate=r, pitch=p, volume=v).save(f); return f
    async def all_():
        return await asyncio.gather(*[go(i, s) for i, s in enumerate(sents)])
    parts = asyncio.run(all_())
    lst = f"{wd}/list.txt"; sil = f"{wd}/sil.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r=24000:cl=mono", "-t", str(gap), sil], check=True)
    with open(lst, "w") as fh:
        for f in parts:
            w = f[:-4] + ".wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-ar", "24000", "-ac", "1", "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse", w], check=True)
            fh.write(f"file '{w}'\nfile '{sil}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "44100", "-b:a", "160k", out], check=True)
    return out

if __name__ == "__main__":
    import sys; lively(open(sys.argv[1]).read(), sys.argv[2])
