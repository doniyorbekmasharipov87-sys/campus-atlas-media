"""Place the sections on the timeline -> voice.mp3 + w.json (global word times)."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f"{D}/sections.json"))
GAP = {"hook": 2.5, "heater": 2.8, "air": 3.0, "evap": 3.0, "compress": 3.2, "condense": 3.2, "valve": 3.0, "limit": 3.0, "close": 3.0, "cta": 0}
TX = dict(json.load(open(f"{D}/../narration.json"))); nz = lambda x: "".join(c for c in x.lower() if c.isalnum())
for s in S:                                             # punctuation back from the narration (a spoken unit can hold several tokens)
    tk, i = TX[s["name"]].split(), 0
    for w in s["words"]:
        j, acc = i, ""
        while j < len(tk) and nz(acc) != nz(w["text"]): acc += tk[j] + " "; j += 1
        if nz(acc) == nz(w["text"]): w["text"], i = acc.strip(), j
        else: print("unmatched", s["name"], w["text"])
t, st, words = 0.5, {}, []
for s in S:
    st[s["name"]] = round(t, 2); words += [dict(sec=s["name"], text=w["text"], start=round(t + w["start"], 3), end=round(t + w["end"], 3)) for w in s["words"]]; t += s["dur"] + GAP[s["name"]]
TOTAL = float(int(t + 5.5)); json.dump(dict(starts=st, total=TOTAL, words=words), open(f"{D}/w.json", "w"))
inp, f = [], ""
for i, s in enumerate(S): inp += ["-i", f"{D}/sec_{s['name']}.mp3"]; f += f"[{i}:a]aresample=48000,adelay={int(st[s['name']] * 1000)}:all=1[a{i}];"
f += "".join(f"[a{i}]" for i in range(len(S))) + f"amix=inputs={len(S)}:normalize=0:duration=longest,apad,atrim=0:{TOTAL}"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", f, "-b:a", "192k", f"{D}/voice.mp3"], check=True); print(st, TOTAL)
