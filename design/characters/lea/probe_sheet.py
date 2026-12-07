# Lea, face probes on one sheet: every head in the same size (cropped by the pupils). Run: python probe_sheet.py out.jpg
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/lea/probes_v1/"
# pupils in file pixels; E is turned a little, so its pupils stand closer
P = {"A": (803, 1107, 796), "B": (758, 1062, 822), "C": (740, 1072, 794), "D": (745, 1052, 862), "E": (929, 1266, 731),
     "F": (707, 1005, 763)}
f = ImageFont.truetype("arial.ttf", 44)
s = Image.new("RGB", (2100, 2000), "white")
d = ImageDraw.Draw(s)
for i, (n, (l, r, y)) in enumerate(P.items()):
    im = Image.open(S + f"LEA-{n}.png").convert("RGB")
    cw = min((r - l) / (.188 if n == "E" else .2), im.width)
    ch = cw * 4 / 3
    x = min(max((l + r) / 2 - cw / 2, 0), im.width - cw)
    t = min(max(y - ch * .34, 0), im.height - ch)
    s.paste(im.resize((692, 923), Image.LANCZOS, (x, t, x + cw, t + ch)), (i % 3 * 700, i // 3 * 1000))
    d.text((i % 3 * 700 + 10, i // 3 * 1000 + 935), "LEA-" + n, font=f, fill="black")
s.save(sys.argv[1], quality=92)
