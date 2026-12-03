# Mika, types round 9 (the author's references): the best 12 in one face size, dark frames evened for viewing. Run: python refs_sheet.py out_folder
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/mika/types_v9/"
# file: centre between the eyes, pupil distance on a thumbnail of the given width
L = [("MX-1", 198, 126, 85, 476), ("MX-3", 167, 174, 76, 476), ("MX-5", 190, 148, 75, 476), ("MX-6", 295, 236, 75, 476), ("MW-1s", 209, 148, 66, 410), ("MW-3s", 165, 167, 68, 410),
     ("MX-7", 290, 160, 76, 476), ("MX-11", 201, 184, 88, 476), ("MX-8", 241, 156, 68, 476), ("MX-12", 311, 202, 74, 476), ("MW-5s", 158, 200, 62, 410), ("MW-8s", 268, 143, 78, 410)]
W, H = 640, 840
f = ImageFont.truetype("arialbd.ttf", 46)
for part in (0, 1):
    s = Image.new("RGB", ((W + 8) * 3, (H + 62) * 2), "white")
    d = ImageDraw.Draw(s)
    for j, (n, x, y, e, tw) in enumerate(L[part * 6:part * 6 + 6]):
        im = Image.open(S + n + ".png").convert("RGB")
        k = im.width / tw
        cw = min(e * k / .22, im.width, im.height * W / H)
        ch = cw * H / W
        l, t = min(max(x * k - cw / 2, 0), im.width - cw), min(max(y * k - ch * .42, 0), im.height - ch)
        a = np.asarray(im.resize((W, H), Image.LANCZOS, (l, t, l + cw, t + ch))).astype(np.float32) / 255
        face = np.median(a[int(H * .38):int(H * .55), int(W * .38):int(W * .62)].mean(-1))
        a = a ** (np.log(max(face, .58)) / np.log(face)) if face < .58 else a
        px, py = j % 3 * (W + 8), j // 3 * (H + 62)
        s.paste(Image.fromarray((a * 255).astype(np.uint8)), (px, py))
        d.text((px + 10, py + H + 5), f"R{part * 6 + j + 1}", font=f, fill="black")
    s.save(f"{sys.argv[1]}/MIKA_refs_{part + 1}.jpg", quality=92)
