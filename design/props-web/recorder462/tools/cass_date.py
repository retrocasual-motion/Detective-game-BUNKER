# cass_date.py <nb3_HW-A6_1.jpg> <src/cass_ink_font.png> <out cass_ink.png> — дата «06.10.08» рукой Адама (NB3, вариант 1) на полоску кассеты вместо шрифта
import sys
import numpy as np, cv2
src, old, out = sys.argv[1:4]
im = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
x0, y0, x1, y1 = 520, 360, 1000, 500                                  # вариант 1 (верхний левый)
p = im[y0:y1, x0:x1]; L = p.mean(2); paper = cv2.GaussianBlur(cv2.dilate(L, np.ones((25, 25), np.uint8)), (0, 0), 12)
a = np.clip(((paper - L) / paper.clip(1) - 0.05) / 0.45, 0, 1)        # густота пасты: бумага — ноль
ys, xs = np.where(a > 0.25); a = a[ys.min() - 4:ys.max() + 5, xs.min() - 4:xs.max() + 5]; print('дата, пикс', a.shape[::-1])
o = cv2.imdecode(np.fromfile(old, np.uint8), cv2.IMREAD_UNCHANGED); H, W = o.shape[:2]; CM = W / 8.7
oy, ox = np.where(o[..., 3] > 40); print('прежняя дата: поперёк мм', round(ox.min() / CM, 2), round(ox.max() / CM, 2), 'вдоль мм', round(oy.min() / CM, 2), round(oy.max() / CM, 2))
LEN = 17.0                                                            # длина даты, мм: цифры около 3 мм высотой — как пишут на вкладыше 8,7 мм
k = LEN * CM / a.shape[1]; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, 1)
a = cv2.rotate(a, cv2.ROTATE_90_COUNTERCLOCKWISE)                     # строка идёт вдоль полоски снизу вверх, как прежняя
cx, cy = (ox.min() + ox.max()) / 2, (oy.min() + oy.max()) / 2; X, Y = round(cx - a.shape[1] / 2), round(cy - a.shape[0] / 2)
print('новая дата: поперёк мм', round(X / CM, 2), round((X + a.shape[1]) / CM, 2), 'вдоль мм', round(Y / CM, 2), round((Y + a.shape[0]) / CM, 2), 'высота цифр ≈ мм', round(a.shape[1] / CM, 2))
res = np.zeros((H, W, 4), np.float32); res[..., :3] = (0x7c, 0x2f, 0x1f)                                  # паста Адама #1f2f7c (HANDS.md), BGR
res[Y:Y + a.shape[0], X:X + a.shape[1], 3] = a * 255
cv2.imencode('.png', res.astype(np.uint8))[1].tofile(out); print('ok', out)
