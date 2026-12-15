"""Доводка после NB3 (K4, K5) — тонкие папки в шкафу, 16.12.2026.
python fix_folders_2409.py 09 SRC OUT   — отражение в стекле: убрать кольца старых регистраторов, ослабить до силы прежнего
python fix_folders_2409.py 08 SRC OUT   — папки общего кадра: тон под свет полки (темнее к задней стенке и к полке сверху)"""
import sys, numpy as np, cv2
from scipy import ndimage as nd
mode, src, out = sys.argv[1:4]
a = cv2.imread(src).astype(np.float32)
if mode == "09":
    x0, y0, x1, y1 = 2868, 1212, 3304, 1724
    r = a[y0:y1, x0:x1].copy(); g = r.mean(2)
    # блики колец: центры в пикселях кадра 4000 x 3000; заплата — тот же столбец выше (папка) или ниже (стена)
    src_r = r.copy()
    for cx, cy, rx, dy in ((3104, 1574, 12, -75), (3160, 1564, 11, -75), (3177, 1583, 11, -75), (3217, 1553, 8, -75), (3235, 1574, 8, -75),
                           (3117, 1599, 12, -75), (2922, 1615, 13, 70), (2993, 1602, 14, 70), (3005, 1628, 11, 50), (2939, 1644, 13, 50)):
        m = np.zeros(g.shape, np.float32)
        cv2.ellipse(m, (cx - x0, cy - y0), (rx, 18), 20, 0, 360, 1, -1); m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
        p = np.roll(src_r, -dy, 0)
        ring = np.s_[max(cy-y0-26, 0):cy-y0+26, cx-x0-rx-10:cx-x0+rx+10]
        p += np.median(src_r[ring] - p[ring], axis=(0, 1))                                   # тон — по месту
        r = r * (1 - m) + p * m
    wall = nd.gaussian_filter1d(a[y0:y1, 3310:3380].mean(1), 12, axis=0)[:, None, :]      # стена без отражения, по строкам
    weak = wall + (r - wall) * .6
    k = np.zeros(g.shape, np.float32); k[14:-14, 14:-14] = 1; k = cv2.GaussianBlur(k, (0, 0), 7)[..., None]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - k) + weak * k
else:
    x0, y0, x1, y1 = 370, 1200, 655, 1500
    r = a[y0:y1, x0:x1]; L = r.mean(2); sat = r.max(2) - r.min(2)
    m = cv2.GaussianBlur(nd.binary_opening(L > 110, iterations=2).astype(np.float32), (0, 0), 2)
    yy = np.linspace(0, 1, y1 - y0)[:, None]; xx = np.linspace(0, 1, x1 - x0)[None]
    f = .74 + .17 * np.clip(yy * 1.3, 0, 1) + .03 * xx                                        # верх — в тени полки
    a[y0:y1, x0:x1] = r * (1 - m * (1 - f))[..., None]
cv2.imwrite(out, a.clip(0, 255).astype(np.uint8))
