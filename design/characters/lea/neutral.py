# Lea, portraits: every edit drifts to lilac - bring the backdrop back to the neutral grey (channel gains).
# Run: python neutral.py LE-M1 LE-M2 ...  -> LE-M1c.png ...
import sys
import numpy as np
from PIL import Image

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
for n in sys.argv[1:]:
    a = np.asarray(Image.open(S + n + ".png").convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    bg = np.median(np.concatenate([a[:h // 8, :w // 5].reshape(-1, 3), a[:h // 8, -w // 5:].reshape(-1, 3)]), 0)
    y = bg.mean()
    g = np.array([y * .995, y * 1.0, y * 1.005]) / bg
    lin = np.power(a / 255, 2.2) * np.power(g, 2.2)
    Image.fromarray((np.clip(np.power(lin, 1 / 2.2), 0, 1) * 255).astype(np.uint8)).save(S + n + "c.png")
    print(n, bg.round(), g.round(3))
