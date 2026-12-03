# Mika, rounds 4-5: six faces in about one size and their skin close up. Run: python probe_sheet2.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/mika/"
K = 3584 / 500                                                   # middle between the pupils and the distance, read on 500 px thumbnails
P = {"AA": (5, 248, 228, 86), "AD": (5, 337, 942 - 667, 90), "AC": (5, 211, 268, 90), "AB": (5, 272, 189, 92), "AE": (5, 302, 913 - 667, 88),
     "R": (4, 230, 272, 88)}
f = ImageFont.truetype("arial.ttf", 44)
for name, share, up, W, H in (("MIKA2_portraits", .215, .44, 692, 923), ("MIKA2_skin", .4, .42, 960, 1000)):
    s = Image.new("RGB", ((W + 8) * 3, (H + 64) * 2), "white")
    d = ImageDraw.Draw(s)
    for i, (n, (r, x, y, e)) in enumerate(P.items()):
        im = Image.open(S + f"probes_v{r}/MIKA-{n}.png").convert("RGB")
        cw = min(e * K / share, im.width)
        ch = cw * H / W
        l, t = min(max(x * K - cw / 2, 0), im.width - cw), max(y * K - ch * up, 0)
        s.paste(im.resize((W, H), Image.LANCZOS, (l, t, l + cw, t + ch)), (i % 3 * (W + 8), i // 3 * (H + 64)))
        d.text((i % 3 * (W + 8) + 10, i // 3 * (H + 64) + H + 6), "MIKA-" + n, font=f, fill="black")
    s.save(f"{sys.argv[1]}/{name}.jpg", quality=92)
