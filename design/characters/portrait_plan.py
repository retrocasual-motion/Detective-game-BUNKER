# One framing for all anchor portraits: crop by the pupils so that every head has its true relative size
# (pupil distance 64 mm for men, 62 mm for women; eyes at 33 % of the height). 3:4.
# Run: python portrait_plan.py out.jpg [names...]   -> a row of portraits in the same framing
import sys
from PIL import Image, ImageDraw, ImageFont

C = "E:/Projects/bunker-media/references/characters/"
# name: file, left pupil, right pupil (pixels of the file), mm
A = {"Адам": ("adam/sheet_v1/AD_anchor_v3.png", (1434, 1625), (2156, 1631), 64),
     "Эмма": ("emma/sheet_v1/EM_anchor_v1.png", (1511, 1422), (2019, 1428), 62),
     "Дэн": ("dan/sheet_v1/DN_anchor_v1c.png", (1523, 1374), (2061, 1374), 64),
     "KT-anchor-1": ("kate/sheet_v1/KT-anchor-1.png", (1441, 1555), (2146, 1553), 62),
     "KT-anchor-2": ("kate/sheet_v1/KT-anchor-2.png", (1548, 1706), (2140, 1701), 62),
     "Лея": ("lea/sheet_v1/LE_anchor_v1.png", (1452, 1838), (2158, 1832), 62)}


def plan(name, w=800):
    f, l, r, mm = A[name]
    im = Image.open(C + f).convert("RGB")
    cw = (r[0] - l[0]) / (0.21 * mm / 64)
    ch = cw * 4 / 3
    cx, cy = (l[0] + r[0]) / 2, (l[1] + r[1]) / 2
    x = min(max(cx - cw / 2, 0), im.width - cw)
    y = max(cy - ch * .33, 0)
    return im.resize((w, round(w * 4 / 3)), Image.LANCZOS, (x, y, x + cw, min(y + ch, im.height)))


if __name__ == "__main__":
    names = sys.argv[2:] or list(A)
    s = Image.new("RGB", (810 * len(names) - 10, 1067 + 70), "white")
    d, font = ImageDraw.Draw(s), ImageFont.truetype("arial.ttf", 44)
    for i, n in enumerate(names):
        s.paste(plan(n), (i * 810, 0))
        d.text((i * 810 + 16, 1078), n, font=font, fill="black")
    s.save(sys.argv[1], quality=92)
