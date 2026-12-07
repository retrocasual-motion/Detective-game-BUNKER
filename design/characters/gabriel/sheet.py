# Contact sheet. Usage: python sheet.py out.jpg cols tileW tileH name ...  (files sheet_v1/GB_<name>.png)
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
D = "E:/Projects/bunker-media/references/characters/gabriel/sheet_v1/"; o, c, w, h = sys.argv[1], *map(int, sys.argv[2:5]); L = sys.argv[5:]
f = ImageFont.truetype("arialbd.ttf", 24); W = Image.new("RGB", (c * (w + 8) - 8, ((len(L) + c - 1) // c) * (h + 8) - 8), "white")
for k, n in enumerate(L):
    i = ImageOps.fit(Image.open(D + f"GB_{n}.png").convert("RGB"), (w, h), Image.LANCZOS); ImageDraw.Draw(i).text((8, 6), n, "white", f, stroke_width=2, stroke_fill="black"); W.paste(i, (k % c * (w + 8), k // c * (h + 8)))
W.save(o, quality=92)
