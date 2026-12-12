"""24-10: нутро нижнего ящика из NB3 (вырезка 1000x750 от (480,2250)) → в кадр 4000x3000; стики в полутени ящика.
python paste_drawer_24_10.py FRAME NB3 OUT"""
import sys, numpy as np, cv2
from PIL import Image
fr, nb, out = sys.argv[1:4]; X, Y, w, h = 480, 2250, 1000, 750
a = np.asarray(Image.open(fr).convert('RGB')).astype(np.float32); b = np.asarray(Image.open(nb).convert('RGB').resize((w, h), Image.LANCZOS)).astype(np.float32)
c = a[Y:Y + h, X:X + w]
g = lambda i: cv2.GaussianBlur(cv2.cvtColor(np.clip(i, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
M = np.eye(2, 3, dtype=np.float32); z = np.full((h, w), 255, np.uint8); cv2.fillPoly(z, [np.int32([(130, 275), (900, 160), (905, 365), (110, 515)])], 0)
cc, M = cv2.findTransformECC(g(c), g(b), M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), z, 5); print('совпадение', round(float(cc), 4), M.round(3).tolist())
b = cv2.warpAffine(b, M, (w, h), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
ring = cv2.dilate(255 - z, np.ones((41, 41))) & z > 0; b *= float(np.median(c[ring]) / np.median(b[ring]))
m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([(136, 281), (245, 268), (872, 166), (882, 363), (878, 371), (118, 511), (130, 400)])], 255); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.6)[..., None]
yy, xx = np.mgrid[:h, :w].astype(np.float32); front = 515 - (xx - 95) * (515 - 363) / (907 - 95); d = np.clip((front - yy) / 215, 0, 1)      # 0 у передней стенки, 1 в глубине
wh = ((b.min(2) > 118) * 255).astype(np.uint8); wh = cv2.morphologyEx(cv2.morphologyEx(wh, cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (31, 31))), cv2.MORPH_OPEN, np.ones((9, 9)))   # стик целиком, с печатью
wh = cv2.GaussianBlur(wh.astype(np.float32) / 255, (0, 0), 1.2)[..., None]; k = (.86 - .17 * d)[..., None] * np.float32([1.03, .975, .935]); b = b * (1 - wh * (1 - k)) * (1 - .10 * d[..., None])
# ковёр: розоватые пятна → ровный цвет
q = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(q, [np.int32([(1500, 2420), (2620, 2380), (3330, 2270), (4000, 1850), (4000, 3000), (1080, 3000), (1470, 2800)])], 255); q = cv2.GaussianBlur(q.astype(np.float32) / 255, (0, 0), 14)
lab = cv2.cvtColor(a / 255, cv2.COLOR_RGB2LAB); nb_ = lambda x, s: cv2.GaussianBlur(x * q, (0, 0), s) / np.maximum(cv2.GaussianBlur(q, (0, 0), s), 1e-3)
for i in (1, 2): lab[..., i] += (nb_(lab[..., i], 320) - nb_(lab[..., i], 28)) * q * .9
a = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB) * 255
a[Y:Y + h, X:X + w] = c * (1 - m) + b * m; Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(out)
