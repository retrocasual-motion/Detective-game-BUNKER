"""Доводка после NB3 (L4, L5) — тонкие папки в шкафу, 16.12.2026.
python fix_folders_2409.py 09 SRC OUT   — отражение в стекле: слабее и мягче, знаки на наклейках не читаются
python fix_folders_2409.py 08 SRC OUT   — папки общего кадра: тон под свет полки (верх — в тени полки)"""
import sys, numpy as np, cv2
from scipy import ndimage as nd
mode, src, out = sys.argv[1:4]
a = cv2.imread(src).astype(np.float32)
if mode == "09":
    x0, y0, x1, y1 = 2876, 1250, 3330, 1770
    r = a[y0:y1, x0:x1]
    wall = nd.gaussian_filter1d(a[y0:y1, 3310:3380].mean(1), 12, axis=0)[:, None, :]      # стена без отражения, по строкам
    soft = cv2.GaussianBlur(r, (0, 0), 2.2); grain = r - cv2.GaussianBlur(r, (0, 0), 1.2)
    weak = wall + (soft - wall) * .62 + grain * .8
    k = np.zeros(r.shape[:2], np.float32); k[16:-16, 10:-20] = 1
    k = cv2.GaussianBlur(k, (0, 0), 6); k[:, :24] = np.minimum(k[:, 24:25], 1) * np.clip((np.arange(24) - 6) / 6, 0, 1)   # у рамы дверцы — резкий край
    a[y0:y1, x0:x1] = r * (1 - k[..., None]) + weak * k[..., None]
else:
    x0, y0, x1, y1 = 360, 1190, 625, 1560
    r = a[y0:y1, x0:x1]; L = r.mean(2)
    m = cv2.GaussianBlur(nd.binary_opening(L > 112, iterations=2).astype(np.float32), (0, 0), 2)
    yy = np.linspace(0, 1, y1 - y0)[:, None]; xx = np.linspace(0, 1, x1 - x0)[None]
    f = .76 + .14 * np.clip(yy * 1.2, 0, 1) + .04 * xx
    a[y0:y1, x0:x1] = r * (1 - m * (1 - f))[..., None]
cv2.imwrite(out, a.clip(0, 255).astype(np.uint8))
