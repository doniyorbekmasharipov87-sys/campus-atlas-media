"""Minimal fal.ai queue client. Key is read from the FAL_KEY environment variable (cloud environment setting), else ~/.secrets/fal_key (never printed or committed).
Usage:
  python3 falapi.py tts  "<text>" out.mp3            # ElevenLabs Eleven v3
  python3 falapi.py stt  audio.mp3 out.json [lang]    # ElevenLabs Scribe, word timestamps
"""
import json, os, sys, time, base64, requests

_kf = os.path.expanduser("~/.secrets/fal_key")
KEY = (os.environ.get("FAL_KEY") or (open(_kf).read() if os.path.exists(_kf) else "")).strip()
if not KEY:
    sys.exit("fal.ai key missing: set FAL_KEY in the Default cloud environment (Environment variables)")
HDR = {"Authorization": f"Key {KEY}", "Content-Type": "application/json"}
VERIFY = "/root/.ccr/ca-bundle.crt" if os.path.exists("/root/.ccr/ca-bundle.crt") else True

def run(model, payload, timeout=600):
    r = requests.post(f"https://queue.fal.run/{model}", headers=HDR, json=payload, verify=VERIFY, timeout=60)
    r.raise_for_status(); j = r.json()
    status_url, resp_url = j["status_url"], j["response_url"]
    t0 = time.time()
    while time.time() - t0 < timeout:
        s = requests.get(status_url, headers=HDR, verify=VERIFY, timeout=60).json()
        if s.get("status") == "COMPLETED": break
        time.sleep(2)
    return requests.get(resp_url, headers=HDR, verify=VERIFY, timeout=60).json()

def download(url, out):
    r = requests.get(url, verify=VERIFY, timeout=120); r.raise_for_status()
    open(out, "wb").write(r.content); return out

def tts(text, out, voice=None, stability=None):
    p = {"text": text}
    if voice: p["voice"] = voice
    if stability is not None: p["stability"] = stability
    res = run("fal-ai/elevenlabs/tts/eleven-v3", p)
    return download(res["audio"]["url"], out)

def stt(audio, out, lang=None):
    data = base64.b64encode(open(audio, "rb").read()).decode()
    p = {"audio_url": f"data:audio/mpeg;base64,{data}", "diarize": False, "tag_audio_events": False}
    if lang: p["language_code"] = lang
    res = run("fal-ai/elevenlabs/speech-to-text", p)
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1); return res

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "tts": tts(sys.argv[2], sys.argv[3]); print("ok", sys.argv[3])
    elif cmd == "stt":
        r = stt(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None); print(r.get("text", r)[:2000])
