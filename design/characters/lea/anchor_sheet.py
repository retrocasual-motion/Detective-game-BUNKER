# Lea, anchor candidates in one head size (by the pupils), portraits above, skin close-ups below.  Run: python anchor_sheet.py out.jpg 1|2|3
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
K = 3584 / 500
SETS = {"1": {"LE-anchor-P": (207, 284, 255), "LE-anchor-T": (209, 301, 267), "LE-anchor-PT1": (210, 297, 269),
              "LE-anchor-PT2": (204, 296, 261)},
        "2": {"LE-P1": (207, 284, 255), "LE-P2": (208, 283, 255), "LE-T1": (208, 302, 268), "LE-T2": (208, 303, 268)},
        "3": {"LE-P5": (208, 283, 255), "LE-T1": (208, 302, 268), "LE-T2": (208, 303, 268)},
        "4": {"LE-M1c": (207, 301, 268), "LE-M2c": (208, 301, 268), "LE-M3c": (208, 302, 268), "LE-M4c": (208, 302, 268)},
        "5": {"LE-M7": (207, 301, 268), "LE-X1": (207, 301, 268), "LE-X2": (207, 301, 268)},
        "6": {"LE-Q1c": (200, 300, 256), "LE-Q4c": (191, 301, 245)}}
P = SETS[sys.argv[2]]
f = ImageFont.truetype("arial.ttf", 44)
W, H1, H2 = 692, 923, 760
s = Image.new("RGB", ((W + 8) * len(P), H1 + H2 + 72), "white")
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
    d.text((i * (W + 8) + 10, H1 + H2 + 16), n, font=f, fill="black")
s.save(sys.argv[1], quality=92)
