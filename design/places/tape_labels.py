"""Подписи от руки на полосках пластыря (щит ключей медкабинета) — наложение, не генерация.
python tape_labels.py SRC OUT   (полоски ищет сам в области щита; тексты — файл игрока 39, фото 5)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

LABELS = ["1 — медкабинет", "2 — шкаф мед.", "3 — кабинет рук.\n(авар.)",
          "4 — склад мед.", "5 — душевая", "6 — запасной"]
FONT = "C:/Windows/Fonts/Inkfree.ttf"
INK = np.array([38, 46, 104], float)          # синяя шариковая ручка
BOX = (95, 440, 310, 620)                       # область щита в кадре 39-1 (2000×1333)

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB"); a = np.asarray(im).astype(float)
K = im.size[0] / 2000                           # кадр любого размера (2000 или после апскейла 4272)
x0, y0, x1, y1 = (int(v * K) for v in BOX)
r = a[y0:y1, x0:x1]; L = r.mean(2); sat = r.max(2) - r.min(2)
m = nd.binary_opening((L > np.median(L) + 18) & (sat < 30), iterations=max(1, int(K)))
lab, n = nd.label(m)
tapes = []
for i, s in enumerate(nd.find_objects(lab)):
    mk = lab[s] == i + 1
    if mk.sum() < 120 * K * K: continue
    cols = [c for c in range(mk.shape[1]) if mk[:, c].any()]
    tops = [np.argmax(mk[:, c]) for c in cols]
    slope = np.polyfit(cols, tops, 1)[0]
    tapes.append((s[1].start + x0, s[0].start + y0, s[1].stop + x0, s[0].stop + y0, slope, mk, s))
assert len(tapes) == 6, len(tapes)
tapes.sort(key=lambda t: (t[1] > 540 * K, t[0]))     # верхний ряд 1-2-3, нижний 4-5-6

ink = np.zeros(a.shape[:2])
for (tx0, ty0, tx1, ty1, slope, mk, s), text in zip(tapes, LABELS):
    w, h = tx1 - tx0, ty1 - ty0; S = max(2, int(6 / K))
    cw, ch = w * S, h * S
    lines = text.split("\n"); fs = 200
    while True:
        f = ImageFont.truetype(FONT, fs)
        bb = [f.getbbox(l) for l in lines]
        tw = max(b[2] - b[0] for b in bb); th = sum(b[3] - b[1] for b in bb) * 1.15
        if tw <= cw * 0.86 and th <= ch * 0.62: break
        fs -= 4
    c = Image.new("L", (cw, ch), 0); d = ImageDraw.Draw(c)
    y = (ch - th) / 2
    for l, b in zip(lines, bb):
        d.text(((cw - (b[2] - b[0])) / 2 - b[0], y - b[1]), l, font=f, fill=255)
        y += (b[3] - b[1]) * 1.15
    c = c.rotate(-np.degrees(np.arctan(slope)), resample=Image.BICUBIC)
    c = c.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.45 * K))
    t = np.asarray(c).astype(float) / 255 * 0.8
    t *= nd.binary_erosion(mk, iterations=max(1, int(K)))       # только по пластырю
    ink[ty0:ty1, tx0:tx1] = np.maximum(ink[ty0:ty1, tx0:tx1], t)

res = a * (1 - ink[..., None]) + (INK * (a.mean(2, keepdims=True) / 200)) * ink[..., None]
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
print("ok", out)
