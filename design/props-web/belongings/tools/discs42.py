"""Жетоны Ника: чистые лица из листа TG-2 (NB3). Диск 1 — только «N. HART»; диск 2 — имени нет, слабые следы букв и гладкое место.
python discs42.py <media>/probes/belongings/42"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D = sys.argv[1] + '/'
a = np.asarray(Image.open(D + 'SV_TG-2.jpg').convert('RGB')).astype(float)
h = a.shape[0] // 2
q = {k: a[y:y + h, x:x + h].copy() for k, (y, x) in dict(f1=(0, 0), b1=(0, h), f2=(h, 0), b2=(h, h)).items()}
def disc(t):                      # центр и радиус по краю диска на светлом фоне
    m = nd.binary_fill_holes(nd.binary_opening(t.mean(2) < 190, iterations=3)); l, n = nd.label(m); m = l == (np.bincount(l.ravel())[1:].argmax() + 1)
    y, x = np.where(m); return (y.min() + y.max()) / 2, (x.min() + x.max()) / 2, (x.max() - x.min() + y.max() - y.min()) / 4
g = {k: disc(v) for k, v in q.items()}; print(g)
def warp(k, ref):                 # совместить диск k с кругом ref
    (cy, cx, r), (ry, rx, rr) = g[k], g[ref]; s = r / rr
    return np.stack([nd.affine_transform(q[k][..., c], [s, s], (cy - ry * s, cx - rx * s), order=1, mode='nearest') for c in range(3)], 2)
Y, X = np.mgrid[:h, :h]
def box(y0, y1, x0, x1, f):
    return nd.gaussian_filter(((Y > y0) & (Y < y1) & (X > x0) & (X < x1)).astype(float), f)[..., None]
# 1: всё поле — с чистого оборота, из лица берём строку имени и край с дыркой
b = warp('b1', 'f1'); cy, cx, r = g['f1']; R = np.hypot(Y - cy, X - cx) / r
edge = np.clip((R - .86) / .06, 0, 1)[..., None]; top = np.clip(((cy - .55 * r) - Y) / (.06 * r), 0, 1)[..., None]
w = np.maximum(np.maximum(edge, top), box(cy - .2 * r, cy + .17 * r, cx - .6 * r, cx + .68 * r, 6))
Image.fromarray((b * (1 - w) + q['f1'] * w).clip(0, 255).astype('uint8')).save(D + 'disc1_front.png')
# 2: то же поле, гладкое место вполсилы, следы букв — только мелкая разница
b = warp('b2', 'f2'); cy, cx, r = g['f2']; R = np.hypot(Y - cy, X - cx) / r
low = lambda t: np.stack([nd.gaussian_filter(t[..., c], 9) for c in range(3)], 2)
inn = np.clip((.8 - R) / .1, 0, 1)[..., None]
soft = np.clip((.62 - np.hypot((Y - cy) * 1.15, X - cx) / r) / .4, 0, 1)[..., None] ** 1.2
det = (q['f2'] - low(q['f2'])); tr = det * (np.abs(det).mean(2, keepdims=True) > 9) * .55
field = b * (1 - .55 * soft) + low(b) * .55 * soft + 12 * soft + tr * inn
w = np.clip((R - .84) / .06, 0, 1)[..., None]
Image.fromarray((field * (1 - w) + q['f2'] * w).clip(0, 255).astype('uint8')).save(D + 'disc2_front.png')
for k in ('b1', 'b2'): Image.fromarray(q[k].astype('uint8')).save(D + dict(b1='disc1_back.png', b2='disc2_back.png')[k])
