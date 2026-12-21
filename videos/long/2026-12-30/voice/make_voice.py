"""Edge TTS (free) en-US-AndrewNeural per section -> voice/sec_<name>.mp3 + words; durations printed."""
import asyncio, json, os, sys, certifi, subprocess
if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts
D = os.path.dirname(os.path.abspath(__file__)); RATE = sys.argv[1] if len(sys.argv) > 1 else "-6%"
secs = json.load(open(f"{D}/../narration.json"))
async def one(name, txt):
    c = edge_tts.Communicate(txt, "en-US-AndrewNeural", rate=RATE, boundary="WordBoundary"); words = []
    with open(f"{D}/sec_{name}.mp3", "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7; words.append({"text": ch["text"], "start": s, "end": s + ch["duration"] / 1e7})
    toks = txt.split(); i = 0
    for w in words:   # re-attach punctuation
        while i < len(toks) and w["text"].lower() not in toks[i].lower(): i += 1
        if i < len(toks): w["text"] = toks[i] if toks[i].strip('.,!?:;"').lower() == w["text"].lower() else w["text"]; i += 1
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{D}/sec_{name}.mp3"]))
    return {"name": name, "dur": dur, "words": words}
async def go():
    out = []
    for n, t in secs:
        cj = f"{D}/.{n}.json"
        if os.path.exists(cj) and json.load(open(cj)).get("txt") == t + RATE: out.append(json.load(open(cj))["o"]); continue   # resume after a dropped connection
        for k in range(15):
            try: o = await one(n, t); json.dump(dict(txt=t + RATE, o=o), open(cj, "w")); out.append(o); break
            except Exception as e: print("retry", n, type(e).__name__); await asyncio.sleep(4 + k)
        else: raise SystemExit("edge-tts failed for " + n)
    json.dump(out, open(f"{D}/sections.json", "w"), indent=1)
    for o in out: print(o["name"], round(o["dur"], 2), len(o["words"]))
    print("total", round(sum(o["dur"] for o in out), 1))
asyncio.run(go())
