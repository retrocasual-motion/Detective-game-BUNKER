# Mika, reporter types v8: the best 12 in one face size. Run: python reporter_sheet.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/mika/types_v8/MV-"
# file: centre between the eyes and the distance between the pupils, as shares of a 480 x 640 thumbnail
L = [("5s", 163, 938 - 640, 108), ("7s", 258, 946 - 640, 130), ("2s", 198, 270, 112), ("6n", 239, 887 - 640, 78), ("1s", 240, 186, 176), ("3s", 228, 228, 105),
     ("12s", 270, 1552 - 1280, 120), ("8n", 285, 886 - 640, 84), ("6s", 270, 808 - 640, 112), ("2n", 208, 268, 76), ("4s", 248, 281, 120), ("10s", 185, 1556 - 1280, 120)]
W, H = 620, 800
f = ImageFont.truetype("arialbd.ttf", 44)
for part in (0, 1):
    s = Image.new("RGB", ((W + 8) * 3, (H + 62) * 2), "white")
    d = ImageDraw.Draw(s)
    for j, (n, x, y, e) in enumerate(L[part * 6:part * 6 + 6]):
        im = Image.open(S + n + ".png").convert("RGB")
        k = im.width / 480
        cw = min(e * k / .27, im.width, im.height * W / H)
        ch = cw * H / W
        l, t = min(max(x * k - cw / 2, 0), im.width - cw), min(max(y * k - ch * .42, 0), im.height - ch)
        px, py = j % 3 * (W + 8), j // 3 * (H + 62)
        s.paste(im.resize((W, H), Image.LANCZOS, (l, t, l + cw, t + ch)), (px, py))
        d.text((px + 10, py + H + 5), f"J{part * 6 + j + 1}", font=f, fill="black")
    s.save(f"{sys.argv[1]}/MIKA_reporter_{part + 1}.jpg", quality=91)
