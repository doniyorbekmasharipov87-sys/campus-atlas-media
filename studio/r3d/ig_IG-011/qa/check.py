"""QA evidence for IG-011 from the raw native frames and the final MP4. python3 qa/check.py MP4"""
import sys, os, glob, hashlib, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from motion import NF, DUR
D = os.environ.get("TC", "/home/claude/ic11"); mp4 = sys.argv[1]
fs = sorted(glob.glob(f"{D}/fr/f_*.png")); nums = [int(os.path.basename(f)[2:6]) for f in fs]
print("raw PNG frames:", len(fs), "expected", NF, "contiguous:", nums == list(range(NF)))
bad, sizes, md5s, diffs, prev = [], set(), {}, [], None
for f in fs:
    try:
        im = Image.open(f); im.load(); sizes.add(im.size)
    except Exception as e: bad.append(f); continue
    a = np.asarray(im.convert("L").resize((270, 480)), np.float32)
    h = hashlib.md5(open(f, "rb").read()).hexdigest(); md5s.setdefault(h, []).append(f)
    if prev is not None: diffs.append(float(np.abs(a - prev).mean()))
    prev = a
dups = [v for v in md5s.values() if len(v) > 1]
print("decode errors:", len(bad), "sizes:", sizes, "identical (md5) groups:", len(dups))
d = np.array(diffs); print("adjacent-frame mean abs diff (270x480 luma): min %.3f, p1 %.3f, median %.3f, max %.3f; frames with diff < 0.02: %d" % (d.min(), np.percentile(d, 1), np.median(d), d.max(), int((d < 0.02).sum())))
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-count_frames", "-of", "json", mp4], capture_output=True, text=True).stdout)
for s in pr["streams"]:
    if s["codec_type"] == "video": print("video:", s["codec_name"], s.get("profile"), s["pix_fmt"], f'{s["width"]}x{s["height"]}', "r", s["r_frame_rate"], "avg", s["avg_frame_rate"], "frames", s["nb_read_frames"])
    else: print("audio:", s["codec_name"], s["sample_rate"], "Hz", s["channels"], "ch")
print("duration:", pr["format"]["duration"], "s (timeline", DUR, ")")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
s = r[r.rindex("Summary:"):]; print("loudness:", " ".join(l.strip() for l in s.splitlines() if l.strip().startswith(("I:", "Peak:"))))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-vf", "freezedetect=n=0.001:d=0.5,blackdetect=d=0.2", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
print("freeze events:", r.count("freeze_start"), "black events:", r.count("black_start"))
