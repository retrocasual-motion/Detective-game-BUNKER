"""Мягкий сдвиг оттенка оливы (без порогов — без пятен): python olive_hue_shift.py SRC OUT x0,y0,x1,y1 DEG
Вес плавно зависит от оттенка (30–55°), насыщенности (0,12–0,5) и яркости (< 0,42): лента, светлые трубы, бетон не трогаются."""
import sys, numpy as np
from PIL import Image
src, out, box, deg = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
x0, y0, x1, y1 = map(int, box.split(','))
im = Image.open(src).convert('RGB'); A = np.asarray(im).copy()
sub = Image.fromarray(A[y0:y1, x0:x1]); H = np.asarray(sub.convert('HSV')).astype(float)
R = A[y0:y1, x0:x1].astype(float) / 255; mx, mn = R.max(2), R.min(2); l = (mx + mn) / 2
s = np.where(mx - mn == 0, 0, (mx - mn) / (1 - np.abs(2 * l - 1) + 1e-6))
h = H[..., 0] * 360 / 255
r = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
w = r(h, 28, 33) * (1 - r(h, 47, 50)) * r(s, 0.10, 0.16) * (1 - r(s, 0.48, 0.56)) * (1 - r(l, 0.36, 0.44))
H[..., 0] = (H[..., 0] + w * deg * 255 / 360) % 255
A[y0:y1, x0:x1] = np.asarray(Image.fromarray(H.astype(np.uint8), 'HSV').convert('RGB'))
Image.fromarray(A).save(out); print('mean w', round(float(w.mean()), 3))
