# Mika, the best probes in one head size (by the pupils) and a close-up sheet of the skin. Run: python probe_sheet.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/mika/"
P = {"M": (3, 160/400, 252/400, 217/400), "N": (3, 157/400, 241/400, 210/400), "O": (3, 157/400, 244/400, 190/400),
     "P": (3, 169/400, 237/400, 202/400), "G": (2, 208/500, 297/500, 232/500), "K": (2, 201/500, 312/500, 245/500)}
f = ImageFont.truetype("arial.ttf", 44)
for name, share, up, W, H in (("MIKA_portraits", .22, .42, 692, 923), ("MIKA_skin", .42, .4, 960, 1000)):
    s = Image.new("RGB", ((W + 8) * 3, (H + 64) * 2), "white")
    d = ImageDraw.Draw(s)
    for i, (n, (r_, l, r, y)) in enumerate(P.items()):
        im = Image.open(S + f"probes_v{r_}/MIKA-{n}.png").convert("RGB")
        l, r, y = (v * im.width for v in (l, r, y))
        cw = min((r - l) / share, im.width)
        ch = cw * H / W
        x = min(max((l + r) / 2 - cw / 2, 0), im.width - cw)
        t = min(max(y - ch * up, 0), im.height - ch)
        s.paste(im.resize((W, H), Image.LANCZOS, (x, t, x + cw, t + ch)), (i % 3 * (W + 8), i // 3 * (H + 64)))
        d.text((i % 3 * (W + 8) + 10, i // 3 * (H + 64) + H + 6), "MIKA-" + n, font=f, fill="black")
    s.save(f"{sys.argv[1]}/{name}.jpg", quality=92)
