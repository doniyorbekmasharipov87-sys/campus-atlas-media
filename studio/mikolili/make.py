"""Miko & Lili episode pipeline — cheap first, quality only after approval.

  python3 studio/mikolili/make.py keyframes ep01 [--variants 2] [--shots 1,2]   # images (~2-8 cr each)
  python3 studio/mikolili/make.py sheet ep01                                     # contact sheet for the owner
  python3 studio/mikolili/make.py pick ep01 3 2       # shot 3 -> variant 2 becomes the approved keyframe
  python3 studio/mikolili/make.py video ep01 --tier test|final [--shots 1,2]    # test = gen4_turbo 720p, final = kling3.0_pro 1080p
  python3 studio/mikolili/make.py sfx ep01 [--shots ...]                        # motion SFX per shot (1 cr/s)
  python3 studio/mikolili/make.py music ep01                                     # optional music bed (sound_effect model)
  python3 studio/mikolili/make.py assemble ep01 --tier test|final               # ffmpeg: clips + SFX + music + end card, -14 LUFS
  python3 studio/mikolili/make.py cost                                            # today's estimated spend

Rules: nothing is generated twice if the file exists (delete it to redo); daily cap MIKO_DAILY_CAP (default 300 credits);
owner approves keyframes before any video, and the test cut before any final render. Nothing here publishes.
"""
import argparse, json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import runway as rw

ROOT = rw.ROOT
TIERS = {"test": {"model": "gen4_turbo", "ratio": "720:1280"},
         "final": {"model": "kling3.0_pro", "ratio": "1080:1920"}}


def ep_dir(ep):
    return ROOT / "ANIM/miko_lili" / ep


def load(ep):
    return json.loads((ep_dir(ep) / "episode.json").read_text())


def shots(e, sel):
    want = {int(x) for x in sel.split(",")} if sel else None
    return [s for s in e["shots"] if want is None or s["n"] in want]


def prompt_for(e, s):
    return f"{s['key'].replace('{lili}', e['lili'])} {e['style']}."


def cmd_keyframes(a):
    e = load(a.ep); d = ep_dir(a.ep) / "keyframes"
    for s in shots(e, a.shots):
        refs = [(e["refs"][r], r) for r in s["refs"]]
        for v in range(1, a.variants + 1):
            out = d / f"shot{s['n']}_v{v}.png"
            if out.exists():
                continue
            rw.text_to_image(prompt_for(e, s), refs, out, model=a.model, ratio="720:1280",
                             seed=1000 * s["n"] + v, note=f"{a.ep} key s{s['n']} v{v}")
            print("ok", out.relative_to(ROOT))


def cmd_sheet(a):
    from PIL import Image, ImageDraw
    d = ep_dir(a.ep) / "keyframes"; files = sorted(d.glob("shot*_v*.png"))
    if not files:
        sys.exit("no keyframes yet")
    th = [Image.open(f).convert("RGB").resize((270, 480)) for f in files]
    cols = 4; rows = (len(th) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 280, rows * 510), "white"); dr = ImageDraw.Draw(sheet)
    for i, (f, im) in enumerate(zip(files, th)):
        x, y = (i % cols) * 280 + 5, (i // cols) * 510 + 5
        sheet.paste(im, (x, y)); dr.text((x, y + 484), f.stem, fill="black")
    out = d / "SHEET.jpg"; sheet.save(out, quality=88); print(out.relative_to(ROOT))


def cmd_pick(a):
    d = ep_dir(a.ep) / "keyframes"; src = d / f"shot{a.shot}_v{a.variant}.png"
    (d / f"shot{a.shot}_pick.png").write_bytes(src.read_bytes()); print("picked", src.name)


def cmd_video(a):
    e = load(a.ep); t = TIERS[a.tier]; d = ep_dir(a.ep)
    for s in shots(e, a.shots):
        key = d / "keyframes" / f"shot{s['n']}_pick.png"
        if not key.exists():
            sys.exit(f"shot {s['n']}: no approved keyframe (run: make.py pick {a.ep} {s['n']} <variant>)")
        out = d / a.tier / f"shot{s['n']}.mp4"
        if out.exists():
            continue
        rw.image_to_video(rw.data_uri(key), f"{s['move']} {e['style']}.", out, model=t["model"], ratio=t["ratio"],
                          duration=s["dur"], note=f"{a.ep} {a.tier} s{s['n']}")
        print("ok", out.relative_to(ROOT))


def cmd_sfx(a):
    e = load(a.ep); d = ep_dir(a.ep) / "audio"
    for s in shots(e, a.shots):
        out = d / f"sfx{s['n']}.mp3"
        if not out.exists():
            rw.sound_effect(s["sfx"] + ", natural, clean, no music, no speech", out, duration=s["dur"],
                            note=f"{a.ep} sfx s{s['n']}")
            print("ok", out.relative_to(ROOT))


def cmd_music(a):
    e = load(a.ep); out = ep_dir(a.ep) / "audio" / "music.mp3"
    if not out.exists():
        total = min(30, sum(s["dur"] for s in e["shots"]))
        rw.sound_effect(f"Background music for a children's cartoon: {e['music']}", out, duration=total,
                        note=f"{a.ep} music")
    print(out.relative_to(ROOT))


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def cmd_assemble(a):
    """Scale every clip to 1080x1920 (test clips are 720p upscaled — say so), keep the model's own fps,
    lay SFX per shot + music bed at -18 dB, add a 2 s end card, loudnorm -14 LUFS / -1 dBTP."""
    e = load(a.ep); d = ep_dir(a.ep); src = d / a.tier; tmp = d / "build" / a.tier
    tmp.mkdir(parents=True, exist_ok=True)
    clips = [src / f"shot{s['n']}.mp4" for s in e["shots"]]
    missing = [c.name for c in clips if not c.exists()]
    if missing:
        sys.exit(f"missing clips: {missing}")
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", str(clips[0])], capture_output=True, text=True).stdout.strip() or "24"
    norm = []
    for i, c in enumerate(clips, 1):
        o = tmp / f"n{i}.mp4"
        run(["ffmpeg", "-y", "-i", str(c), "-an", "-vf",
             f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps={fps},format=yuv420p",
             "-c:v", "libx264", "-crf", "16", "-preset", "medium", str(o)])
        norm.append(o)
    # end card from the last frame, blurred, with text
    last = tmp / "last.png"
    run(["ffmpeg", "-y", "-sseof", "-0.1", "-i", str(norm[-1]), "-frames:v", "1", str(last)])
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    im = Image.open(last).convert("RGB").filter(ImageFilter.GaussianBlur(18))
    dr = ImageDraw.Draw(im)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    f1 = ImageFont.truetype(font_path, 110); f2 = ImageFont.truetype(font_path, 70)
    t1, t2 = e["end_card"].split("  ", 1) if "  " in e["end_card"] else (e["end_card"], "")
    for txt, f, y in ((t1, f1, 760), (t2, f2, 920)):
        w = dr.textlength(txt, font=f); dr.text(((1080 - w) / 2, y), txt, font=f, fill="white",
                                                stroke_width=6, stroke_fill=(214, 51, 132))
    card = tmp / "card.png"; im.save(card)
    endc = tmp / "end.mp4"
    run(["ffmpeg", "-y", "-loop", "1", "-t", "2", "-i", str(card), "-vf", f"fps={fps},format=yuv420p",
         "-c:v", "libx264", "-crf", "16", str(endc)])
    lst = tmp / "list.txt"; lst.write_text("".join(f"file '{p.name}'\n" for p in norm + [endc]))
    video = tmp / "video.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(video)])
    total = sum(s["dur"] for s in e["shots"]) + 2
    # audio: SFX placed at shot starts, music bed under everything
    inputs, filt, t, idx = [], [], 0.0, 1          # input 0 is the video
    for s in e["shots"]:
        f = d / "audio" / f"sfx{s['n']}.mp3"
        if f.exists():
            inputs += ["-i", str(f)]
            ms = int(t * 1000)
            filt.append(f"[{idx}:a]atrim=0:{s['dur']},adelay={ms}|{ms}[a{len(filt)}]"); idx += 1
        t += s["dur"]
    music = d / "audio" / "music.mp3"
    if music.exists():
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        filt.append(f"[{idx}:a]atrim=0:{total},volume=-18dB,afade=t=out:st={total-1.5}:d=1.5[a{len(filt)}]"); idx += 1
    n = len(filt)
    out = d / f"{a.ep}_{a.tier}.mp4"
    if n == 0:
        run(["ffmpeg", "-y", "-i", str(video), "-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=48000:cl=stereo",
             "-shortest", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(out)])
    else:
        labels = "".join(f"[a{i}]" for i in range(n))
        fc = ";".join(filt) + f";{labels}amix=inputs={n}:normalize=0,apad=whole_dur={total}," \
             f"loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[aout]"
        run(["ffmpeg", "-y", "-i", str(video), *inputs, "-filter_complex", fc,
             "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(total), str(out)])
    print(out.relative_to(ROOT))


def cmd_cost(a):
    print(f"today ≈ {rw.spent_today():.0f} credits (cap {__import__('os').environ.get('MIKO_DAILY_CAP', '300')})")


if __name__ == "__main__":
    p = argparse.ArgumentParser(); sp = p.add_subparsers(dest="cmd", required=True)
    k = sp.add_parser("keyframes"); k.add_argument("ep"); k.add_argument("--variants", type=int, default=2)
    k.add_argument("--shots"); k.add_argument("--model", default="gen4_image")
    sp.add_parser("sheet").add_argument("ep")
    pk = sp.add_parser("pick"); pk.add_argument("ep"); pk.add_argument("shot", type=int); pk.add_argument("variant", type=int)
    v = sp.add_parser("video"); v.add_argument("ep"); v.add_argument("--tier", default="test", choices=TIERS); v.add_argument("--shots")
    s = sp.add_parser("sfx"); s.add_argument("ep"); s.add_argument("--shots")
    sp.add_parser("music").add_argument("ep")
    asm = sp.add_parser("assemble"); asm.add_argument("ep"); asm.add_argument("--tier", default="test", choices=TIERS)
    sp.add_parser("cost")
    a = p.parse_args()
    globals()[f"cmd_{a.cmd}"](a)
