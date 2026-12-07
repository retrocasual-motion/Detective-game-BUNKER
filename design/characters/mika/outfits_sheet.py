# Mika, outfits MO-A...D (one file each) and the seated room shots with three hairstyles. Run: python outfits_sheet.py out_folder
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = "E:/Projects/bunker-media/references/characters/mika/outfits_v1/"
f = ImageFont.truetype("arialbd.ttf", 44)
def tag(i, t, x=0, y=0):
    d = ImageDraw.Draw(i); d.rectangle((x, y, x + d.textlength(t, font=f) + 36, y + 64), fill="black"); d.text((x + 18, y + 8), t, font=f, fill="white")
for k in "ABCD":
    im = Image.open(f"{D}MO-{k}.png").convert("RGB").resize((2752, 1536), Image.LANCZOS)
    for n, h in enumerate((1, 2, 4)):
        tag(im, f"MO-{k}, причёска {h}", n * 917)
    im.save(f"{sys.argv[1]}/{'ABCD'.index(k) + 1}_outfit_{k}.jpg", quality=92)
L = [(n, h) for n, h in (("RT-1", 1), ("RT-2", 2), ("RS-4", 4)) if os.path.exists(D + n + ".png")]
W, H = 900, 1060
s = Image.new("RGB", (len(L) * (W + 8), H))
for i, (n, h) in enumerate(L):  # the middle of the frame
    im = Image.open(D + n + ".png").convert("RGB"); k = im.height / H
    cw = W * k; x = im.width * .485 - cw / 2
    s.paste(im.resize((W, H), Image.LANCZOS, (x, 0, x + cw, im.height)), (i * (W + 8), 0)); tag(s, f"причёска {h}", i * (W + 8))
s.save(f"{sys.argv[1]}/5_room.jpg", quality=93)
