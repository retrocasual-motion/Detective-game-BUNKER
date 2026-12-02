# clean_marks.py — убрать с фото столешницы отдельные следы (белёсые круги от стаканов, пятна), не трогая волокно и потёртости.
# Способ: на месте следа кладётся кусок того же дерева, взятый левее вдоль волокна (волокно идёт слева направо), с подгонкой тона
# под окружение и мягкой границей. Места задаются эллипсами в долях картинки: cx,cy,rx,ry.
# Запуск: python tools/clean_marks.py <фото> <выход> <сдвиг в долях ширины> <cx,cy,rx,ry> [<cx,cy,rx,ry> …]
import sys, numpy as np, cv2
src, dst, shift, regs = sys.argv[1], sys.argv[2], float(sys.argv[3]), [tuple(float(v) for v in a.split(',')) for a in sys.argv[4:]]
img = cv2.imread(src).astype(np.float32); h, w = img.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); M = np.zeros((h, w), np.float32)
for cx, cy, rx, ry in regs:
    d = np.sqrt(((xx / w - cx) / rx) ** 2 + ((yy / h - cy) / ry) ** 2); M = np.maximum(M, np.clip((1 - d) / 0.3, 0, 1))
M = M * M * (3 - 2 * M)                                              # мягкая граница
b = img[..., 0]; small = cv2.resize(b, (w // 8, h // 8)).astype(np.uint8); med = cv2.resize(cv2.blur(cv2.medianBlur(small, 31), (15, 15)), (w, h)).astype(np.float32)
mark = cv2.dilate(((b - med) > 7).astype(np.float32), np.ones((13, 13), np.uint8)); wgt = 1 - mark             # белёсое не участвует в подгонке тона
k = int(round(shift * w)); clone = np.roll(img, k, axis=1)             # кусок дерева левее (k > 0) вдоль волокна
low_c = cv2.GaussianBlur(clone, (0, 0), 60); den = cv2.GaussianBlur(wgt, (0, 0), 110) + 1e-4
low_o = np.dstack([cv2.GaussianBlur(img[..., c] * wgt, (0, 0), 110) / den for c in range(3)])
new = clone - low_c + low_o; out = img * (1 - M[..., None]) + new * M[..., None]
cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8)); print('ok', dst, 'заменено', round(float(M.mean()) * 100, 2), '% площади')
