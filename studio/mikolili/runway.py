"""Small Runway API client for Miko & Lili episodes.

Key: env RUNWAYML_API_SECRET (Default cloud environment). Never printed or written to disk.
Every task is logged to ANIM/miko_lili/costlog.jsonl (time, endpoint, model, seconds, estimated credits, task id).
A daily cap (env MIKO_DAILY_CAP, default 300 credits) stops new tasks once today's estimated spend reaches it.
"""
import base64, datetime as dt, io, json, os, pathlib, time
import requests

API = "https://api.dev.runwayml.com"
VERSION = "2024-11-06"
ROOT = pathlib.Path(__file__).resolve().parents[2]
COSTLOG = ROOT / "ANIM/miko_lili/costlog.jsonl"
CA = os.path.expanduser("~/.ccr/ca-bundle.crt")
VERIFY = CA if os.path.exists(CA) else True

# Estimated credits (Runway price list read 25 Dec 2026, see ANIM/STUDIO.md). Real spend = balance difference.
PRICE_PER_IMAGE = {"gen4_image_turbo": 2, "gen4_image": 8, "nano_banana_3": 8}
PRICE_PER_SECOND = {"gen4_turbo": 5, "gen4.5": 12, "kling3.0_standard": 12, "kling3.0_pro": 24,
                    "kling_4": 23.5, "pixverse_v7": 14.2, "veo3.1_fast": 15, "veo3.1": 40,
                    "seedance2": 40, "eleven_text_to_sound_v2": 1}


def _hdr():
    key = os.environ.get("RUNWAYML_API_SECRET", "").strip()
    if not key:
        raise SystemExit("RUNWAYML_API_SECRET missing: add it to the Default cloud environment")
    return {"Authorization": f"Bearer {key}", "X-Runway-Version": VERSION, "Content-Type": "application/json"}


def spent_today():
    if not COSTLOG.exists():
        return 0.0
    today = dt.date.today().isoformat()
    return sum(json.loads(l).get("credits_est", 0) for l in COSTLOG.read_text().splitlines()
               if l.strip() and json.loads(l).get("time", "").startswith(today))


def _guard(est):
    cap = float(os.environ.get("MIKO_DAILY_CAP", "300"))
    if spent_today() + est > cap:
        raise SystemExit(f"Daily cap reached: {spent_today():.0f} + {est:.0f} > {cap:.0f} credits (MIKO_DAILY_CAP)")


def _log(endpoint, model, est, task_id, note=""):
    COSTLOG.parent.mkdir(parents=True, exist_ok=True)
    with COSTLOG.open("a") as f:
        f.write(json.dumps({"time": dt.datetime.now().isoformat(timespec="seconds"), "endpoint": endpoint,
                            "model": model, "credits_est": est, "task": task_id, "note": note}) + "\n")


def data_uri(path, max_side=1280):
    """Image file -> small JPEG data URI (keeps the request small)."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail((max_side, max_side))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def balance():
    r = requests.get(f"{API}/v1/organization", headers=_hdr(), verify=VERIFY, timeout=30)
    r.raise_for_status()
    return r.json().get("creditBalance")


def _create(endpoint, body, est, note=""):
    _guard(est)
    r = requests.post(f"{API}/v1/{endpoint}", headers=_hdr(), json=body, verify=VERIFY, timeout=60)
    if r.status_code >= 400:
        raise SystemExit(f"{endpoint} {r.status_code}: {r.text[:400]}")
    tid = r.json()["id"]
    _log(endpoint, body.get("model"), est, tid, note)
    return tid


def wait(task_id, timeout=1800):
    t0 = time.time()
    while time.time() - t0 < timeout:
        r = requests.get(f"{API}/v1/tasks/{task_id}", headers=_hdr(), verify=VERIFY, timeout=30)
        r.raise_for_status(); j = r.json()
        if j["status"] == "SUCCEEDED":
            return j["output"]
        if j["status"] in ("FAILED", "CANCELLED"):
            raise SystemExit(f"task {task_id} {j['status']}: {j.get('failure')} {j.get('failureCode')}")
        time.sleep(5)
    raise SystemExit(f"task {task_id} timed out")


def download(url, path):
    path = pathlib.Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, verify=VERIFY, timeout=300) as r:
        r.raise_for_status()
        with path.open("wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return path


def text_to_image(prompt, refs, out, model="gen4_image", ratio="720:1280", seed=None, note=""):
    """refs: list of (uri, tag); uri may be https URL or data URI. Tag must be referenced as @tag in prompt."""
    body = {"model": model, "promptText": prompt[:1000], "ratio": ratio,
            "referenceImages": [{"uri": u, "tag": t} for u, t in refs][:3]}
    if seed is not None:
        body["seed"] = seed
    tid = _create("text_to_image", body, PRICE_PER_IMAGE.get(model, 8), note)
    return download(wait(tid)[0], out)


def image_to_video(image_uri, prompt, out, model="gen4_turbo", ratio="720:1280", duration=5, seed=None, note=""):
    body = {"model": model, "promptText": prompt[:1000], "duration": duration,
            "promptImage": [{"uri": image_uri, "position": "first"}]}
    if ratio:
        body["ratio"] = ratio
    if seed is not None:
        body["seed"] = seed
    tid = _create("image_to_video", body, PRICE_PER_SECOND.get(model, 24) * duration, note)
    return download(wait(tid)[0], out)


def sound_effect(prompt, out, duration=5, note=""):
    body = {"model": "eleven_text_to_sound_v2", "promptText": prompt[:3000], "duration": duration, "loop": False}
    tid = _create("sound_effect", body, PRICE_PER_SECOND["eleven_text_to_sound_v2"] * duration, note)
    return download(wait(tid)[0], out)
