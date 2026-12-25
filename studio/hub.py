"""hub.py - one entry point for the studio's API services (Runway, fal.ai, Edge voice) and local checks (ffmpeg).
Drive, Metricool and Windsor are Claude connectors, not APIs: ANIM/PIPELINE.md says how they join this chain.

  python3 studio/hub.py status                                   what works right now, balance (free)
  python3 studio/hub.py models [endpoint] [model]                models, prices, allowed parameters (free)
  python3 studio/hub.py run ENDPOINT MODEL PARAMS.json OUT       DRY RUN: checks parameters, prints the price (free)
          ... --item ML02 --max 160 --go                         really generate; refuses above --max credits
  python3 studio/hub.py get TASK_ID OUT                          fetch / resume a task already paid for (free)
  python3 studio/hub.py qa FILE.mp4                              size, fps, length, codec, loudness (free)

In PARAMS any value "@path" is a local file; it is uploaded to Runway only with --go.
Every paid task is written to ANIM/jobs.jsonl before polling, and to the cost log in ANIM/STUDIO.md when finished.
Keys come from RUNWAYML_API_SECRET and FAL_KEY and are never printed. After a price change refresh hub_models.json (Runway MCP list_models)."""
import argparse, datetime, json, math, os, re, subprocess as sp, sys, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
API = "https://api.dev.runwayml.com/v1"
CA = "/root/.ccr/ca-bundle.crt"; VERIFY = CA if os.path.exists(CA) else True
JOBS = os.path.join(ROOT, "ANIM", "jobs.jsonl"); STUDIO = os.path.join(ROOT, "ANIM", "STUDIO.md")


def table():
    return json.load(open(os.path.join(HERE, "hub_models.json")))["endpoints"]


# ---------- Runway ----------
def rw(method, path, **kw):
    key = os.environ.get("RUNWAYML_API_SECRET", "").strip()
    if not key: sys.exit("RUNWAYML_API_SECRET is missing in this environment")
    r = requests.request(method, API + path, verify=VERIFY, timeout=60,
                         headers={"Authorization": "Bearer " + key, "X-Runway-Version": "2024-11-06"}, **kw)
    if not r.ok: raise RuntimeError(f"Runway {r.status_code} {path}: {r.text[:600]}")
    return r.json() if r.content else {}


def balance():
    return rw("GET", "/organization")["creditBalance"]


def upload(path):
    u = rw("POST", "/uploads", json={"filename": os.path.basename(path), "type": "ephemeral"})
    with open(path, "rb") as f:
        r = requests.post(u["uploadUrl"], data=u["fields"], files={"file": f}, verify=VERIFY, timeout=600)
    r.raise_for_status()
    return u["runwayUri"]


def local_files(o):
    if isinstance(o, str): return [o[1:]] if o.startswith("@") else []
    vals = o.values() if isinstance(o, dict) else o if isinstance(o, list) else []
    return [p for v in vals for p in local_files(v)]


def with_uploads(o, seen):
    if isinstance(o, str) and o.startswith("@"):
        if o not in seen: seen[o] = upload(o[1:])
        return seen[o]
    if isinstance(o, dict): return {k: with_uploads(v, seen) for k, v in o.items()}
    if isinstance(o, list): return [with_uploads(v, seen) for v in o]
    return o


def check(cons, p):
    """Problems found against the published limits; empty list = fine."""
    bad = [f"unknown parameter '{k}' (allowed: {', '.join(cons)})" for k in p if k not in cons]
    for k, c in cons.items():
        if k not in p:
            if c.get("required"): bad.append(f"'{k}' is required")
            continue
        v = p[k]
        if "allowedValues" in c and v not in c["allowedValues"]: bad.append(f"{k}={v} not in {c['allowedValues']}")
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            if v < c.get("minimum", v) or v > c.get("maximum", v): bad.append(f"{k}={v} outside {c.get('minimum')}..{c.get('maximum')}")
        if isinstance(v, str) and len(v) > c.get("maxLength", len(v)): bad.append(f"{k} is longer than {c['maxLength']}")
        if isinstance(v, list) and len(v) > c.get("maxItems", len(v)): bad.append(f"{k} has more than {c['maxItems']} items")
    return bad + [f"file not found: {f}" for f in local_files(p) if not os.path.isfile(f)]


def resolution(ratio, image):
    m = re.fullmatch(r"auto_(\w+)", ratio)
    if m: return m[1].lower()
    w, h = map(int, ratio.split(":")); px = w * h
    names = [(1.3e6, "1k"), (5.5e6, "2k"), (2.2e7, "4k"), (1e12, "8k")] if image else \
            [(5e5, "480p"), (1.2e6, "720p"), (2.3e6, "1080p"), (4e6, "1440p"), (1e12, "4k")]
    return next(n for top, n in names if px <= top)


def seconds(path):
    return float(sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                        capture_output=True, text=True, check=True).stdout)


def estimate(price, p):
    """Credits, or None when the price cannot be worked out safely (then run --go is refused)."""
    unit, rate, charges = price["unit"], price.get("credits"), []
    if unit not in ("credits_per_second", "credits_per_output_second", "credits_per_image"): return None
    if set(price) - {"unit", "credits", "rates", "minimumCredits", "maximumCredits", "defaultCredits", "perVariant", "charges"} or price.get("charges"): return None
    image = unit == "credits_per_image"
    if price.get("rates"):
        if "ratio" not in p: return None
        res = resolution(p["ratio"], image)
        hit = [r for r in price["rates"] if str(r.get("resolution", "")).lower() == res]
        if len(hit) != 1 or set(hit[0]) - {"resolution", "credits", "charges"}: return None
        rate, charges = hit[0]["credits"], hit[0].get("charges", [])
    if rate is None: return None
    if image: total = rate * p.get("outputCount", 1)
    elif "duration" in p: total = rate * p["duration"] * (p.get("numVariants", 1) if price.get("perVariant") else 1)
    else: return None
    vids = [f for f in local_files(p) if f.lower().endswith((".mp4", ".mov", ".webm"))]
    for c in charges:
        if c["unit"] == "input_video_second":
            s = sum(seconds(f) for f in vids)
            total += c["credits"] * (max(0, s - p.get("duration", 0)) if c.get("onlyBeyondOutputDuration") else s)
        elif c.get("label") == "HDR":
            if p.get("hdr"): total += c["credits"] * p["duration"]
        else: return None
    if any(re.search("video", k, re.I) for k in p) and not vids: return None      # remote video of unknown length
    return math.ceil(max(total, price.get("minimumCredits", 0)) - 1e-6)


def fetch(tid, out):
    while True:
        t = rw("GET", f"/tasks/{tid}")
        if t["status"] in ("SUCCEEDED", "FAILED", "CANCELLED"): break
        print(" ", t["status"], t.get("progress", ""), flush=True); time.sleep(8)
    if t["status"] != "SUCCEEDED": raise RuntimeError(f"task {tid} {t['status']}: {t.get('failure')} {t.get('failureCode')}")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); base, ext = os.path.splitext(out); done = []
    for i, url in enumerate(t["output"]):
        f = out if i == 0 else f"{base}_{i + 1}{ext}"
        r = requests.get(url, verify=VERIFY, timeout=600); r.raise_for_status()
        with open(f, "wb") as h: h.write(r.content)
        done.append(f); print("  saved", f, len(r.content), "bytes")
    return done


def log_job(**row):
    with open(JOBS, "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")


def log_cost(item, model, credits, result):
    """Add one row at the end of the cost log table in ANIM/STUDIO.md."""
    lines = open(STUDIO, encoding="utf-8").read().split("\n")
    i = next(n for n, l in enumerate(lines) if l.startswith("### Cost log")) + 1
    while not lines[i].startswith("|"): i += 1
    while i < len(lines) and lines[i].startswith("|"): i += 1
    cell = lambda s: str(s).replace("|", "/").replace("\n", " ")
    lines.insert(i, f"| {datetime.date.today():%d.%m} | {cell(item)} ({model}) | Runway | {credits} credits (${credits / 100:.2f}) | {cell(result)} |")
    with open(STUDIO, "w", encoding="utf-8") as f: f.write("\n".join(lines))


def run(a):
    T = table()
    if a.model not in T.get(a.endpoint, {}): sys.exit(f"no model '{a.model}' at '{a.endpoint}'; see: hub.py models")
    m = T[a.endpoint][a.model]; p = json.load(open(a.params))
    bad = check(m["inputConstraints"], p)
    if bad: sys.exit("NOT SENT:\n- " + "\n- ".join(bad))
    cost = estimate(m["price"], p)
    print(f"{a.endpoint} / {a.model}: " + (f"about {cost} credits (${cost / 100:.2f})" if cost is not None else "price could not be worked out"))
    if not a.go: print("DRY RUN - nothing sent, nothing spent."); return
    if cost is None: sys.exit("NOT SENT: unknown price. Set ratio and duration, or use local video files.")
    if not a.item or a.max is None: sys.exit("NOT SENT: --go needs --item and --max")
    if cost > a.max: sys.exit(f"NOT SENT: {cost} credits is above --max {a.max}")
    before = balance()
    if cost > before: sys.exit(f"NOT SENT: balance is {before} credits")
    tid = rw("POST", "/" + a.endpoint, json={"model": a.model, **with_uploads(p, {})})["id"]
    log_job(time=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), item=a.item, endpoint=a.endpoint,
            model=a.model, task=tid, estimate=cost, out=a.out, params=p)
    print("task", tid)
    try: files = fetch(tid, a.out)
    except Exception as e:
        log_cost(a.item, a.model, cost, f"NOT CONFIRMED, estimate only: {e}; task {tid}"); raise
    log_cost(a.item, a.model, cost, f"{', '.join(files)}; task {tid}; estimate, balance {before} -> {balance()}")


# ---------- status and QA ----------
def fal_check():
    key = os.environ.get("FAL_KEY", "").strip()
    if not key: return False, "FAL_KEY is missing"
    r = requests.get("https://rest.alpha.fal.ai/billing/user_balance", headers={"Authorization": "Key " + key}, verify=VERIFY, timeout=30)
    if r.ok: return True, f"balance {r.text[:40]}"
    return False, f"{r.status_code} {r.text[:120]}"


def edge_check():
    import edge_tts  # noqa: F401
    return True, "edge-tts installed (voice itself not tested)"


def ffmpeg_check():
    v = sp.run(["ffmpeg", "-version"], capture_output=True, text=True, check=True).stdout.split("\n")[0]
    return True, v[:40]


def status(_):
    for name, fn in (("Runway", lambda: (True, f"{balance()} credits")), ("fal.ai", fal_check), ("Edge voice", edge_check), ("ffmpeg", ffmpeg_check)):
        try: ok, msg = fn()
        except (Exception, SystemExit) as e: ok, msg = False, f"{type(e).__name__}: {e}"
        print(f"{'OK  ' if ok else 'FAIL'} {name:11s} {msg}")
    print("Drive, Metricool, Windsor: Claude connectors, check them from the chat (ANIM/PIPELINE.md)")


def models(a):
    T = table()
    if not a.endpoint:
        for e, ms in T.items(): print(f"{e}: {', '.join(ms)}")
    elif a.model: print(json.dumps(T[a.endpoint][a.model], indent=1))
    else:
        for n, m in T[a.endpoint].items():
            pr = m["price"]; rs = ", ".join(f"{r.get('resolution', r)}={r.get('credits')}" for r in pr.get("rates", []))
            print(f"{n:28s} {pr['unit']} {rs or pr.get('credits')}")


def qa(a):
    j = json.loads(sp.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.file], capture_output=True, text=True, check=True).stdout)
    print(f"length {float(j['format']['duration']):.3f} s, {int(j['format']['size']) / 1e6:.1f} MB")
    for s in j["streams"]:
        if s["codec_type"] == "video": print(f"video  {s['width']}x{s['height']} {s['r_frame_rate']} fps {s['codec_name']} {s.get('pix_fmt')}")
        elif s["codec_type"] == "audio": print(f"audio  {s['codec_name']} {s['sample_rate']} Hz, {s['channels']} ch")
    if any(s["codec_type"] == "audio" for s in j["streams"]):
        e = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.file, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
        e = e[e.rindex("Summary:"):]
        print("loud  ", re.search(r"I:\s+(\S+ LUFS)", e)[1], "(target -14), peak", re.search(r"Peak:\s+(\S+ dBFS)", e)[1], "(max -1)")


if __name__ == "__main__":
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest="cmd", required=True)
    S.add_parser("status").set_defaults(f=status)
    s = S.add_parser("models"); s.add_argument("endpoint", nargs="?"); s.add_argument("model", nargs="?"); s.set_defaults(f=models)
    s = S.add_parser("run"); [s.add_argument(x) for x in ("endpoint", "model", "params", "out")]
    s.add_argument("--item"); s.add_argument("--max", type=int); s.add_argument("--go", action="store_true"); s.set_defaults(f=run)
    s = S.add_parser("get"); s.add_argument("task"); s.add_argument("out"); s.set_defaults(f=lambda a: fetch(a.task, a.out))
    s = S.add_parser("qa"); s.add_argument("file"); s.set_defaults(f=qa)
    a = P.parse_args(); a.f(a)
