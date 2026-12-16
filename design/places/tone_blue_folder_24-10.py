"""Синяя папка Адама на столе (24-10) — тот же тёмно-синий, что у тела (24-03, 24-04). 16.12.2026.
Меняется только картон папки; блик вспышки и тени остаются. python tone_blue_folder_24-10.py SRC OUT [L]"""
import sys, numpy as np, cv2
from scipy import ndimage as nd
src, out = sys.argv[1:3]; TL = float(sys.argv[3]) if len(sys.argv) > 3 else 31
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
rgb = lambda L: lin(cv2.cvtColor(np.float32([[L]]), cv2.COLOR_Lab2BGR)[0, 0])
im = cv2.imread(src); x0, y0, x1, y1 = 1000, 750, 1800, 1200
r = im[y0:y1, x0:x1].astype(np.float32) / 255; lab = cv2.cvtColor(r, cv2.COLOR_BGR2Lab)
m = lab[..., 2] < -8; l, n = nd.label(m); m = nd.binary_fill_holes(l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1))))
m = nd.binary_dilation(m, iterations=2)                       # мягкая кайма края — тоже картон
med = [float(np.median(lab[..., i][m])) for i in range(3)]
g = rgb((TL, 6, -33)) / rgb(med)                                # во сколько раз темнее каждый канал
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[..., None]
b = np.clip((lab[..., 2] + 2) / -10, 0, 1)                      # у самого края доля синего меньше — и правка меньше
ins = cv2.GaussianBlur(nd.binary_erosion(m, iterations=6).astype(np.float32), (0, 0), 2)
bl = cv2.GaussianBlur(np.clip(lab[..., 2] / -30, 0, 1), (0, 0), 14)   # тёплый блик вспышки у корешка: плавно, без зерна
b = (b * (1 - ins) + (.86 + .14 * bl) * ins)[..., None]
new = srgb(lin(r) * (g * b + (1 - b)))
o = im.astype(np.float32) / 255; o[y0:y1, x0:x1] = r * (1 - a) + new * a
o = (o * 255).round().clip(0, 255).astype(np.uint8); d = np.abs(o.astype(int) - im).max(2)
print("цвет был", [round(v, 1) for v in med], "| изменено пикселей", int((d > 0).sum()), "вне окна", int((d > 0).sum() - (d[y0:y1, x0:x1] > 0).sum()))
cv2.imwrite(out, o)
