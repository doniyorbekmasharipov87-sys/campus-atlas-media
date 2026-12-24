"""Builds the 'photo' of the fan from the 41 Cycles views (scene.py photo): mechanical focal-plane shutter at 1/1000 s, curtain travel 4 ms.
Upright photo row y (0 = top) is exposed from (1 - y/H)*4 ms to that + 1 ms (the lens flips the image, the curtains run down the sensor,
so the photo's bottom row is exposed first). Each row = mean of the views inside its 1 ms window (blur). Also writes photo_global.png:
all rows in the first 1 ms window (what a perfectly global exposure would show), used only for the side-by-side note."""
import sys, numpy as np
from PIL import Image
D = sys.argv[1]; V = np.stack([np.asarray(Image.open(f"{D}/ph/p_{j:03d}.png").convert("RGB"), np.float64) for j in range(41)])
n, H, W, _ = V.shape; tj = np.linspace(0, 5.0, n)
out = np.zeros((H, W, 3)); 
for y in range(H):
    t0 = (1 - (y + 0.5) / H) * 4.0; sel = (tj >= t0 - 1e-9) & (tj <= t0 + 1.0 + 1e-9); out[y] = V[sel, y].mean(0)
Image.fromarray((255 * (out.clip(0, 255) / 255) ** 1.35).astype(np.uint8)).save(f"{D}/photo.png")   # camera-JPEG style tone curve (gamma 1.35) so the LCD reads
g = V[(tj <= 1.0 + 1e-9)].mean(0); Image.fromarray(g.clip(0, 255).astype(np.uint8)).save(f"{D}/photo_global.png"); print("photo ok", H, W)
