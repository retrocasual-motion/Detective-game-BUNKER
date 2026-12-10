"""Точечная правка кадра в Nano Banana 3 красной рамкой (автор 09.12).

1) mark  — рисует красные рамки на копии кадра (её грузим в NB с промптом
           «только внутри красной рамки: …; рамку убери; вне рамки ничего не менять»).
2) paste — берёт ответ NB и вклеивает в исходник ТОЛЬКО зону рамок (с запасом и мягким краем);
           всё остальное — пиксель в пиксель исходник. Печатает, насколько NB тронул кадр вне рамки.

python nb_region_edit.py mark  SRC OUT x0,y0,x1,y1 [x0,y0,x1,y1 ...]
python nb_region_edit.py paste SRC NB_RESULT OUT x0,y0,x1,y1 [...] [--grow 12] [--feather 8]
Координаты — в пикселях SRC. Ответ NB масштабируется к размеру SRC (NB может отдать на 1–2 px иной размер).
"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd


def boxes(args):
    return [tuple(int(v) for v in a.split(",")) for a in args]


def mark(src, out, bx):
    im = Image.open(src).convert("RGB")
    w = max(6, im.width // 300)
    d = ImageDraw.Draw(im)
    for b in bx:
        d.rectangle(b, outline=(255, 0, 0), width=w)
    im.save(out)


def paste(src, res, out, bx, grow=12, feather=8):
    b = Image.open(src).convert("RGB")
    r = Image.open(res).convert("RGB").resize(b.size, Image.LANCZOS)
    B = np.asarray(b).astype(float)
    R = np.asarray(r).astype(float)
    m = np.zeros(B.shape[:2], bool)
    for x0, y0, x1, y1 in bx:
        m[y0:y1, x0:x1] = True
    d = np.abs(R - B).mean(2)
    print(f"внутри рамки: {d[m].mean():.1f}  вне рамки: средн. {d[~m].mean():.1f}, 99% {np.percentile(d[~m], 99):.1f} (уровни 0–255)")
    mm = nd.gaussian_filter(nd.binary_dilation(m, iterations=grow).astype(float), feather)[..., None]
    Image.fromarray((B * (1 - mm) + R * mm).clip(0, 255).astype(np.uint8)).save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = {"--grow": 12, "--feather": 8}
    for k in list(opt):
        if k in a:
            i = a.index(k); opt[k] = int(a[i + 1]); del a[i:i + 2]
    if a[0] == "mark":
        mark(a[1], a[2], boxes(a[3:]))
    elif a[0] == "paste":
        paste(a[1], a[2], a[3], boxes(a[4:]), opt["--grow"], opt["--feather"])
