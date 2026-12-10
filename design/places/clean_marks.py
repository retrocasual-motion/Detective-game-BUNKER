"""Убрать псевдопечать с граней коробок — после апскейла. Каждая грань (прямоугольник с отступом от рёбер и швов)
заполняется её же гладким тоном: по строкам и столбцам берётся светлый процентиль (печать тёмная — не попадает),
плюс зерно. Рёбра и швы между коробками не трогаются.
python clean_marks.py SRC OUT   (грани — FACES, координаты кадра 24-08 в 4000 × 3000)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd

FACES = [  # x0, y0, x1, y1 — лицевые торцы и боковины трёх коробок тонера (24-08, вариант 3)
    (611, 1221, 717, 1295), (612, 1305, 719, 1384), (616, 1388, 722, 1473),
    (583, 1224, 599, 1296), (584, 1309, 600, 1385), (586, 1394, 603, 1474),
]
src, out = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert("RGB")).astype(float)
rng = np.random.default_rng(24)
for x0, y0, x1, y1 in FACES:
    r = a[y0:y1, x0:x1]
    rowt = np.percentile(r, 70, axis=1)                      # (h,3) тон строки без печати
    colt = np.percentile(r, 70, axis=0)                      # (w,3)
    rowt = nd.gaussian_filter1d(rowt, 4, axis=0); colt = nd.gaussian_filter1d(colt, 6, axis=0)
    base = rowt[:, None, :] * (colt / colt.mean(0, keepdims=True))[None, :, :]
    base += rng.normal(0, 2.0, base.shape[:2])[..., None]
    h, w = y1 - y0, x1 - x0                                  # мягкий край — переход к исходнику
    yy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]; xx = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    wm = np.clip(np.minimum(yy, xx) / 3.0, 0, 1)[..., None]
    a[y0:y1, x0:x1] = r * (1 - wm) + base * wm
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out)
print("ok", out)
