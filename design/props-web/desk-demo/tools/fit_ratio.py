# fit_ratio.py — карта «во сколько раз цель светлее нашего кадра» по сетке (линейная яркость) и отношение цветов по зонам.
# Раскладка у цели и сцены одна, поэтому карта прямо показывает, где не хватает или лишнего света.
# Запуск: python tools/fit_ratio.py <наш кадр.png> <цель.png> [cols rows]
import sys
import numpy as np
from PIL import Image
ours, goal = sys.argv[1], sys.argv[2]; C, Rw = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (16, 9)
lin = lambda v: np.where(v <= 10.31, v / 3294.6, ((v / 255 + 0.055) / 1.055) ** 2.4)
def grid(path):
    im = Image.open(path).convert('RGB').resize((1600, 900), Image.LANCZOS); a = lin(np.asarray(im).astype(np.float64))
    h, w = 900 // Rw * Rw, 1600 // C * C
    return a[:h, :w].reshape(Rw, h // Rw, C, w // C, 3).mean((1, 3))
a, b = grid(ours), grid(goal); L = np.array([0.2126, 0.7152, 0.0722])
np.set_printoptions(linewidth=250, precision=2, suppress=True)
print('цель / наш, яркость:'); print((b @ L) / np.maximum(a @ L, 1e-4))
print('наш: R/G, B/G'); print(np.round(a[..., 0] / np.maximum(a[..., 1], 1e-4), 2)); print(np.round(a[..., 2] / np.maximum(a[..., 1], 1e-4), 2))
print('цель: R/G, B/G'); print(np.round(b[..., 0] / np.maximum(b[..., 1], 1e-4), 2)); print(np.round(b[..., 2] / np.maximum(b[..., 1], 1e-4), 2))
print('цель, яркость ×100:'); print(np.round((b @ L) * 100, 1))
