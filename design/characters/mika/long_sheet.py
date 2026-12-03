# Mika, types round 10: long hair (L1-L6) and the bob (B1-B6) in one face size. Run: python long_sheet.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/mika/types_v10/MY-"
# file: centre between the eyes, pupil distance on a 428 px wide thumbnail
L = {"L": [("1s", 178, 139, 78), ("5s", 164, 192, 75), ("2s", 210, 179, 95), ("4s", 143, 171, 78), ("1z", 212, 194, 81), ("3z", 210, 218, 89)],
     "B": [("7s", 230, 205, 89), ("8s", 149, 137, 66), ("10s", 161, 145, 81), ("12s", 285, 201, 109), ("13s", 303, 144, 72), ("14s", 146, 210, 82)]}
W, H = 640, 840
f = ImageFont.truetype("arialbd.ttf", 46)
for g, v in L.items():
    s = Image.new("RGB", ((W + 8) * 3, (H + 62) * 2), "white")
    d = ImageDraw.Draw(s)
    for j, (n, x, y, e) in enumerate(v):
        im = Image.open(S + n + ".png").convert("RGB")
        k = im.width / 428
        cw = min(e * k / .2, im.width, im.height * W / H)
        ch = cw * H / W
        l, t = min(max(x * k - cw / 2, 0), im.width - cw), min(max(y * k - ch * .36, 0), im.height - ch)
        px, py = j % 3 * (W + 8), j // 3 * (H + 62)
        s.paste(im.resize((W, H), Image.LANCZOS, (l, t, l + cw, t + ch)), (px, py))
        d.text((px + 10, py + H + 5), f"{g}{j + 1}", font=f, fill="black")
    s.save(f"{sys.argv[1]}/MIKA_{g}.jpg", quality=92)
