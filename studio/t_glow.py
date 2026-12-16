"""Bright neon 'wow' scenes rendered with OpenCV glow: harmonograph flower and times-table cardioid.
Usage: make(scene, voice_wav, words_json, out, title_lines, wd)"""
import json, math, subprocess, colorsys, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from studio import font, W, H, FPS, synth, ease

BG = (10, 6, 22)  # RGB deep violet

def hue(h, s=0.85, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return (int(b * 255), int(g * 255), int(r * 255))  # BGR for cv2

def glow(img):
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    blur = cv2.GaussianBlur(small, (0, 0), 6)
    big = cv2.resize(blur, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.add(img, cv2.addWeighted(big, 1.6, big, 0, 0))

def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or w["text"][-1] in ".,?!:":
            out.append((cur[0]["start"], cur[-1]["end"], " ".join(x["text"] for x in cur))); cur = []
    if cur: out.append((cur[0]["start"], cur[-1]["end"], " ".join(x["text"] for x in cur)))
    return out

def overlay_text(bgr, t, title, caps, lead, accent):
    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    fT, fC = font("Bold", 92), font("Bold", 64)
    y = 230
    for i, ln in enumerate(title):
        tw = d.textlength(ln, font=fT)
        d.text(((W - tw) / 2 + 4, y + 4), ln, font=fT, fill=(0, 0, 0))
        d.text(((W - tw) / 2, y), ln, font=fT, fill=accent if i == len(title) - 1 else (255, 255, 255))
        y += 108
    tv = t - lead
    for s, e, txt in caps:
        if s - 0.05 <= tv <= e + 0.35:
            tw = d.textlength(txt, font=fC)
            if tw > 960:
                fC2 = font("Bold", int(64 * 960 / tw)); tw = d.textlength(txt, font=fC2)
            else:
                fC2 = fC
            x0 = (W - tw) / 2
            d.rounded_rectangle([x0 - 30, 1330, x0 + tw + 30, 1330 + fC2.size + 40], radius=28, fill=(0, 0, 0))
            d.text((x0, 1350), txt, font=fC2, fill=(255, 255, 255))
            break
    d.text((W / 2 - d.textlength("@campusatlaseurope", font=font("Medium", 34)) / 2, 1460), "@campusatlaseurope", font=font("Medium", 34), fill=(190, 180, 230))
    return np.array(im)  # RGB

# ---------------- scenes ----------------
def harmo_curve(ratio, phase, n=2600, turns=10.0, damp=0.06):
    t = np.linspace(0, turns * 2 * math.pi, n)
    a = np.exp(-damp * t / (2 * math.pi))
    x = np.sin(3 * t + phase) * a
    y = np.sin(2 * ratio * t) * a
    return np.stack([540 + 420 * x, 910 + 400 * y], -1)

def draw_poly(img, pts, upto, h0, thick=3):
    k = max(2, int(upto))
    step = 30
    for i in range(0, k - 1, step):
        seg = pts[i:min(i + step + 1, k)].astype(np.int32)
        if len(seg) > 1:
            cv2.polylines(img, [seg], False, hue(h0 + i / len(pts)), thick, cv2.LINE_AA)

def scene_harmo(t, ev):
    img = np.zeros((H, W, 3), np.uint8); img[:] = BG[::-1]
    if t < ev["build"]:
        pts = harmo_curve(1.0, math.pi / 2); draw_poly(img, pts, len(pts), 0.0)     # hook: full flower
    elif t < ev["nudge"]:
        u = (t - ev["build"]) / (ev["nudge"] - ev["build"])
        pts = harmo_curve(1.0, math.pi / 2); upto = len(pts) * ease(u)
        draw_poly(img, pts, upto, 0.0)
        p = pts[max(0, int(upto) - 1)].astype(int); cv2.circle(img, tuple(p), 16, (255, 255, 255), -1, cv2.LINE_AA)
    else:
        sh = (t - ev["nudge"]) * 0.35
        for j in range(3):
            pts = harmo_curve(1.0, math.pi / 2 + sh + j * 0.5)
            draw_poly(img, pts, len(pts), 0.33 * j + sh * 0.2, 2)
    return glow(img)

def scene_cardio(t, ev):
    img = np.zeros((H, W, 3), np.uint8); img[:] = BG[::-1]
    N, R, cx, cy = 200, 405, 540, 915
    ang = lambda i: math.pi + 2 * math.pi * i / N
    P = [(int(cx + R * math.cos(ang(i))), int(cy + R * math.sin(ang(i)))) for i in range(N)]
    def lines(m, count, thick=2):
        for i in range(int(count)):
            j = (m * i) % N
            q = (cx + R * math.cos(ang(j)), cy + R * math.sin(ang(j)))
            cv2.line(img, P[i], (int(q[0]), int(q[1])), hue(i / N), thick, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), R, (120, 90, 140), 2, cv2.LINE_AA)
    if t < ev["dots"]:
        lines(2, N)
    elif t < ev["connect"]:
        pass
    elif t < ev["triple"]:
        u = (t - ev["connect"]) / (ev["cardioid"] - ev["connect"])
        lines(2, N * min(1.0, ease(u) ** 1.6 + 0.02))
    else:
        u = ease((t - ev["triple"]) / 2.0)
        lines(2 + u, N)
    for p in P[::2]:
        cv2.circle(img, p, 4, (255, 255, 255), -1, cv2.LINE_AA)
    return glow(img)

def make(scene, voice, words_json, out, title, ev, accent, wd, lead=0.4):
    words = [w for w in json.load(open(words_json))["words"] if w.get("type") == "word"]
    caps = chunks(words)
    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice]))
    DUR = lead + vdur + 1.2
    fn = scene_harmo if scene == "harmo" else scene_cardio
    ev = {k: v + lead for k, v in ev.items()}
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{wd}/{scene}_v.mp4"], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        t = k / FPS
        p.stdin.write(overlay_text(fn(t, ev), t, title(t), caps, lead, accent).tobytes())
    p.stdin.close(); p.wait()
    pad = synth(DUR, [], base=110, pad_level=0.03, path=f"{wd}/{scene}_pad.wav")
    L = int(lead * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/{scene}_v.mp4", "-i", voice, "-i", pad, "-filter_complex",
                    f"[1:a]adelay={L}|{L}[v];[2:a]volume=0.35[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for s in (0.0, 0.8, ev[list(ev)[1]] + 1, DUR - 1.5):
        cv2.imwrite(out.replace(".mp4", f"_s{int(s*10)}.png"), cv2.cvtColor(overlay_text(fn(s, ev), s, title(s), caps, lead, accent), cv2.COLOR_RGB2BGR))
    return DUR
