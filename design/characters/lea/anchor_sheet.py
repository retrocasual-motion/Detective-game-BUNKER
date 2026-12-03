# Lea, anchor candidates in one head size (by the pupils), portraits above, skin close-ups below.  Run: python anchor_sheet.py out.jpg
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/LE-anchor-"
K = 3584 / 500
P = {"P": (207, 284, 255), "T": (209, 301, 267), "PT1": (210, 297, 269), "PT2": (204, 296, 261)}
f = ImageFont.truetype("arial.ttf", 44)
W, H1, H2 = 692, 923, 760
s = Image.new("RGB", ((W + 8) * 4, H1 + H2 + 72), "white")
d = ImageDraw.Draw(s)
for i, (n, (l, r, y)) in enumerate(P.items()):
    im = Image.open(S + n + ".png").convert("RGB")
    l, r, y = l * K, r * K, y * K
    for share, up, H, top in ((.2, .37, H1, 0), (.38, .4, H2, H1 + 8)):
        cw = min((r - l) / share, im.width)
        ch = cw * H / W
        x = min(max((l + r) / 2 - cw / 2, 0), im.width - cw)
        t = min(max(y - ch * up, 0), im.height - ch)
        s.paste(im.resize((W, H), Image.LANCZOS, (x, t, x + cw, t + ch)), (i * (W + 8), top))
    d.text((i * (W + 8) + 10, H1 + H2 + 16), "LE-" + n, font=f, fill="black")
s.save(sys.argv[1], quality=92)
