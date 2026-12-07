# Mika, 12 types for the author to choose from (types_v6). Run: python types_sheet.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/mika/types_v6/MT-"
L = ["11s", "1s", "6s", "3s", "2s", "13s", "5s", "9s", "15z", "14s", "6z", "1z"]          # MK1 ... MK12
W, H = 620, 827
f = ImageFont.truetype("arialbd.ttf", 44)
for part in (0, 1):
    s = Image.new("RGB", ((W + 8) * 3, (H + 62) * 2), "white")
    d = ImageDraw.Draw(s)
    for j, n in enumerate(L[part * 6:part * 6 + 6]):
        x, y = j % 3 * (W + 8), j // 3 * (H + 62)
        s.paste(Image.open(S + n + ".png").convert("RGB").resize((W, H), Image.LANCZOS), (x, y))
        d.text((x + 10, y + H + 5), f"MK{part * 6 + j + 1}", font=f, fill="black")
    s.save(f"{sys.argv[1]}/MIKA_types_{part + 1}.jpg", quality=91)
