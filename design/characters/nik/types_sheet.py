# Contact sheet of Nik's face types. Run from the repo root: python design/characters/nik/types_sheet.py out.jpg folder cols label...
import sys
from PIL import Image, ImageDraw, ImageFont
D = "E:/Projects/bunker-media/references/characters/nik/"
out, folder, cols, *ls = sys.argv[1:]; cols = int(cols); W, H = 620, 827
f = ImageFont.truetype("arialbd.ttf", 34); s = Image.new("RGB", (cols * (W + 8) - 8, -(-len(ls) // cols) * (H + 8) - 8), "white")
for k, l in enumerate(ls):
    i = Image.open(f"{D}{folder}/{l}.png").convert("RGB").resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(i)
    d.text((16, 12), l, fill="white", font=f, stroke_width=3, stroke_fill=(40, 40, 46)); s.paste(i, (k % cols * (W + 8), k // cols * (H + 8)))
s.save(out, quality=91)
