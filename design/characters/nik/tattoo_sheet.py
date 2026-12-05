# Usage: python tattoo_sheet.py out.jpg NT3 NT5 ...  (2 columns)
import sys
from PIL import Image, ImageDraw, ImageFont
D = "E:/Projects/bunker-media/references/characters/nik/tattoo_v1/"; f = ImageFont.truetype("arialbd.ttf", 40); L = sys.argv[2:]
W = Image.new("RGB", (1386 * 2, 778 * ((len(L) + 1) // 2)), "white")
for k, l in enumerate(L):
    i = Image.open(D + l + ".png").convert("RGB").resize((1376, 768)); ImageDraw.Draw(i).text((14, 10), l, "white", f, stroke_width=3, stroke_fill="black"); W.paste(i, (k % 2 * 1386, k // 2 * 778))
W.save(sys.argv[1], quality=92)
