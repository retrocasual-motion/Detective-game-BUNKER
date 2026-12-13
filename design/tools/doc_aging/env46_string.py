"""Конверт 46: убрать лишний верхний хвостик шнурка — клон чистой бумаги справа. вход, выход, x0, y0 вырезки, многоугольник x3."""
import sys, json
import cv2, numpy as np
src, dst, x0, y0, poly, dx, dy = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), json.loads(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
im = cv2.imread(src).astype(np.float32)
m = np.zeros(im.shape[:2], np.float32)
cv2.fillPoly(m, [np.array([[x0 + x / 3, y0 + y / 3] for x, y in poly], np.int32)], 1)
m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]
sh = np.roll(im, (-dy, -dx), (0, 1))
# свет: крупный тон берём с соседнего чистого места слева направо не меняем — сдвиг мал
cv2.imwrite(dst, (im * (1 - m) + sh * m).clip(0, 255).astype('uint8'), [cv2.IMWRITE_JPEG_QUALITY, 95])
