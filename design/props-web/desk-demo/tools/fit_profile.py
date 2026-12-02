# fit_profile.py — профили «цель / наш» (линейная яркость, медианы) по доске и по полосам стены: по ним правится формула света.
# Запуск: python tools/fit_profile.py <наш кадр.png> <цель.png>
import sys
import numpy as np
from PIL import Image
lin = lambda v: np.where(v <= 10.31, v / 3294.6, ((v / 255 + 0.055) / 1.055) ** 2.4)
def load(p):
    a = lin(np.asarray(Image.open(p).convert('RGB').resize((1600, 900), Image.LANCZOS)).astype(np.float64)); return a @ np.array([0.2126, 0.7152, 0.0722])
A, B = load(sys.argv[1]), load(sys.argv[2]); W, H = 1600, 900
def cells(x0, y0, x1, y1, nx, ny):
    r = np.zeros((ny, nx)); t = np.zeros((ny, nx))
    for j in range(ny):
        for i in range(nx):
            s = (slice(int((y0 + (y1 - y0) * j / ny) * H), int((y0 + (y1 - y0) * (j + 1) / ny) * H)), slice(int((x0 + (x1 - x0) * i / nx) * W), int((x0 + (x1 - x0) * (i + 1) / nx) * W)))
            r[j, i] = np.median(B[s]) / max(np.median(A[s]), 1e-4); t[j, i] = np.median(B[s]) * 100
    return r, t
np.set_printoptions(linewidth=250, precision=2, suppress=True)
r, t = cells(0.168, 0.05, 0.835, 0.515, 12, 8)
print('доска 12×8, цель/наш:'); print(r); print('по строкам (сверху вниз):', np.median(r, 1)); print('по столбцам:', np.median(r, 0))
for name, box, n in (('стена над доской (по x)', (0.10, 0.003, 0.90, 0.028, 16, 1), 0), ('стена слева (сверху вниз)', (0.10, 0.02, 0.15, 0.50, 1, 8), 1), ('стена справа (сверху вниз)', (0.852, 0.02, 0.888, 0.20, 1, 4), 1),
                     ('стена под доской (по x)', (0.36, 0.555, 0.64, 0.60, 6, 1), 0), ('стол, ряды сверху вниз × 8 столбцов', (0.02, 0.63, 0.98, 0.99, 8, 5), 2)):
    r, t = cells(*box); print(name, 'цель/наш:', r.round(2).tolist() if n == 2 else r.flatten().round(2).tolist()); print('   цель×100:', t.round(1).tolist() if n == 2 else t.flatten().round(1).tolist())
