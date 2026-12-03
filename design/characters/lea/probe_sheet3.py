# Lea, probes v3: the best faces in one head size (by the pupils) and a close-up sheet of the skin.
# Run: python probe_sheet3.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/lea/probes_v3/"
K = 3584 / 500                                                            # pupils were read on 500 px thumbnails
P = {"M": (200, 314, 233), "N": (181, 286, 252), "O": (182, 280, 233), "S": (159, 263, 225), "Q": (190, 308, 247),
     "P": (209, 285, 256)}
f = ImageFont.truetype("arial.ttf", 44)
for name, share, up, W, H in (("LEA_v3_portraits", .22, .36, 692, 923), ("LEA_v3_skin", .42, .4, 960, 1000)):
    s = Image.new("RGB", ((W + 8) * 3, (H + 64) * 2), "white")
    d = ImageDraw.Draw(s)
    for i, (n, (l, r, y)) in enumerate(P.items()):
        im = Image.open(S + f"LEA-{n}.png").convert("RGB")
        l, r, y = l * K, r * K, y * K
        cw = min((r - l) / share, im.width)
        ch = cw * H / W
        x = min(max((l + r) / 2 - cw / 2, 0), im.width - cw)
        t = min(max(y - ch * up, 0), im.height - ch)
        s.paste(im.resize((W, H), Image.LANCZOS, (x, t, x + cw, t + ch)), (i % 3 * (W + 8), i // 3 * (H + 64)))
        d.text((i % 3 * (W + 8) + 10, i // 3 * (H + 64) + H + 6), "LEA-" + n, font=f, fill="black")
    s.save(f"{sys.argv[1]}/{name}.jpg", quality=92)
