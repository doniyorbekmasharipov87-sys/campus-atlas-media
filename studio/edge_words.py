"""Free Edge neural TTS + word timings (WordBoundary) written in Scribe-like w.json, so tq.py templates work without paid STT.
Usage: python3 edge_words.py <text_file> <out_dir> [voice] [rate]"""
import asyncio, json, os, sys, certifi
if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts
txt, out = open(sys.argv[1]).read().strip(), sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "en-US-AndrewMultilingualNeural"; rate = sys.argv[4] if len(sys.argv) > 4 else "+0%"
async def go():
    c = edge_tts.Communicate(txt, voice, rate=rate, boundary="WordBoundary"); words = []
    with open(f"{out}/voice.mp3", "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7; words.append({"type": "word", "text": ch["text"], "start": s, "end": s + ch["duration"] / 1e7})
    # re-attach punctuation from the source text so captions chunk on sentences
    toks = txt.split(); i = 0
    for w in words:
        while i < len(toks) and w["text"].lower() not in toks[i].lower(): i += 1
        if i < len(toks): w["text"] = toks[i] if toks[i].strip('.,!?:;"').lower() == w["text"].lower() else w["text"]; i += 1
    json.dump({"words": words}, open(f"{out}/w.json", "w"), indent=1)
asyncio.run(go())
print(len(words) if False else "ok")
