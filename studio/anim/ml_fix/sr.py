"""Real-ESRGAN realesr-animevideov3 (SRVGGNetCompact x4) on the reframed crop, CPU.
python3 sr.py IN.mp4 CROP_EXPR_FILE OUT.mp4 [maxframes]
Pipes: ffmpeg (band crop + moving 456x810 crop) -> model x4 (1824x3240) -> INTER_AREA 1080x1920 -> ffmpeg x264 + original audio copied."""
import sys, subprocess, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F, cv2


class SRVGGNetCompact(nn.Module):
    def __init__(s, nin=3, nout=3, nf=64, nc=16, up=4):
        super().__init__(); s.up = up; s.body = nn.ModuleList([nn.Conv2d(nin, nf, 3, 1, 1), nn.PReLU(num_parameters=nf)])
        for _ in range(nc): s.body += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(num_parameters=nf)]
        s.body.append(nn.Conv2d(nf, nout * up * up, 3, 1, 1)); s.ups = nn.PixelShuffle(up)
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return s.ups(o) + F.interpolate(x, scale_factor=s.up, mode="nearest")


inp, exprf, out = sys.argv[1:4]; maxf = int(sys.argv[4]) if len(sys.argv) > 4 else 0
torch.set_num_threads(2)
net = SRVGGNetCompact(); sd = torch.load(sys.argv[0].rsplit("/", 1)[0] + "/animev3.pth", map_location="cpu")
net.load_state_dict(sd.get("params", sd)); net.eval()
X = open(exprf).read().strip(); W, H = 456, 810
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", inp, "-vf", f"crop=1080:810:0:500,crop={W}:{H}:'{X}':0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "60", "-i", "-", "-i", inp,
                        "-map", "0:v", "-map", "1:a", "-vf", "eq=contrast=1.07:saturation=1.25:gamma=0.97,cas=0.55", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                        "-shortest", out], stdin=subprocess.PIPE)
n, t0 = 0, time.time()
with torch.inference_mode():
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        x = torch.from_numpy(a).permute(2, 0, 1).float().div(255).unsqueeze(0)
        y = net(x).clamp(0, 1).squeeze(0).permute(1, 2, 0).mul(255).round().byte().numpy()
        y = cv2.resize(y, (1080, 1920), interpolation=cv2.INTER_AREA)
        enc.stdin.write(y.tobytes()); n += 1
        if n % 60 == 0: print(n, round((time.time() - t0) / n, 2), "s/frame", flush=True)
        if maxf and n >= maxf: break
enc.stdin.close(); enc.wait(); dec.kill(); print("done", n, round(time.time() - t0, 1), "s", flush=True)
