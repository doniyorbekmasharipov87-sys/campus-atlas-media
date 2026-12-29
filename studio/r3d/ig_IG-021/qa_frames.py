"""native proof: every PNG decodes fully, is 1080x1920, frame numbers 0..NF-1 contiguous; adjacent-frame difference over the whole timeline"""
import sys, os, numpy as np
from PIL import Image
D = sys.argv[1]; NF = int(sys.argv[2]); bad, diffs, prev = [], [], None
for i in range(NF):
    p = f"{D}/f_{i:04d}.png"
    try:
        im = Image.open(p); im.load(); assert im.size == (1080, 1920), im.size
    except Exception as e: bad.append((i, str(e))); prev = None; continue
    a = np.asarray(im.convert("L").resize((270, 480)), dtype=np.float32)
    if prev is not None: diffs.append((i, float(np.abs(a - prev).mean())))
    prev = a
extra = sorted(f for f in os.listdir(D) if f.startswith("f_") and int(f[2:6]) >= NF)
d = np.array([x for _, x in diffs]); low = [(i, round(x, 3)) for i, x in diffs if x < 0.15]
print(f"frames {NF}, bad {len(bad)} {bad[:3]}, extra {len(extra)}, all 1080x1920 PNG")
print(f"adjacent diff mean {d.mean():.2f}, min {d.min():.3f} at {diffs[int(d.argmin())][0]}, frames < 0.15: {len(low)} {low[:10]}")
