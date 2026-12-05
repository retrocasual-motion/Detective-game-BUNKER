# Mika L6 / B1 x hairstyles: one sheet per face, one head size. Run: python l6b1_sheet.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/mika/sheet_v2/"
# file: centre between the eyes, pupil distance on a 584 px wide thumbnail (turned heads - as if frontal)
L = {"L6": [(287, 298, 116), (295, 260, 101), (364, 233, 96), (290, 296, 117)], "B1": [(315, 283, 117), (295, 244, 103), (380, 228, 98), (306, 251, 105)]}
T = ["1 своя причёска", "2 новая причёска", "3 новая, в повороте"]
W, H = 900, 1180
f = ImageFont.truetype("arialbd.ttf", 46)
for g, v in L.items():
    s = Image.new("RGB", ((W + 8) * 2, (H + 62) * 2), "white")
    d = ImageDraw.Draw(s)
    for j, (x, y, e) in enumerate(v):
        im = Image.open(f"{S}{g}-{j + 1}.png").convert("RGB")
        k = im.width / 584
        cw = min(e * k / .2, im.width)
        ch = min(cw * H / W, im.height)
        cw = ch * W / H
        l, t = min(max(x * k - cw / 2, 0), im.width - cw), min(max(y * k - ch * .37, 0), im.height - ch)
        px, py = j % 2 * (W + 8), j // 2 * (H + 62)
        s.paste(im.resize((W, H), Image.LANCZOS, (l, t, l + cw, t + ch)), (px, py))
        d.text((px + 10, py + H + 5), g + "-" + (T + ["4 " + ("каре, как у B1" if g == "L6" else "длинные, как у L6")])[j], font=f, fill="black")
    s.save(f"{sys.argv[1]}/MIKA_{g}.jpg", quality=93)
