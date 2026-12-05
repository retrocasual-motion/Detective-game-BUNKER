# make_cab.py <gen78> <tex> — атлас шкафа-картотеки из фото GEN78: CS1 (лист боковины 0,66 × 1,17 м) и CF1 (два фасада ящиков анфас).
# Атлас 2048²: слева полоса боковины (0,21 м), за ней лицевая стенка корпуса (0,47 м), справа столбик из четырёх фасадов (второй и четвёртый — зеркально).
# Цвет приводится к нейтральному серому со средней яркостью 0,2 (линейно): тон шкафа задаёт материал. Рельеф и шероховатость — из того же фото.
import sys, os, numpy as np, cv2
G, OUT = sys.argv[1], sys.argv[2]
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(0.4, s), borderType=cv2.BORDER_REFLECT)
lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - 0.055)
rd = lambda f: lin(cv2.imread(os.path.join(G, f)).astype(np.float32) / 255.0)
S = 2048; at = np.zeros((S, S, 3), np.float32); lab = np.zeros((S, S), np.float32)
side = rd('CS1_side.png'); side = side[110:2740]; ppm = side.shape[1] / 0.66
def norm(im, mask=None):      # к нейтральному серому 0,2
    m = im.reshape(-1, 3) if mask is None else im[mask < 0.5]; k = 0.2 / np.median(m, 0); return im * k
side = norm(side); sl = side.mean(2); lb = blur(sl, ppm * 0.25); dm = np.zeros(sl.shape, np.float32)
for cx, cy, r in [(309, 917, 150), (321, 1353, 130), (871, 986, 120), (802, 1375, 110)]: cv2.circle(dm, (cx, cy - 110), r, 1.0, -1)      # вмятины листа на фото (координаты исходной картинки CS1)
dm = blur(dm, 30)[..., None]; side = side * (lb / np.clip(blur(sl, ppm * 0.02), 1e-4, None))[..., None] * (1 - dm) + side * (lb / np.clip(blur(sl, ppm * 0.004), 1e-4, None))[..., None] * dm      # вмятины и крупные пятна света с фото убраны: остаётся мелкая фактура и очень плавный ход тона (автор 04.12: «странная геометрия» на боку)
wa, wb = int(round(S * 0.21 / 1.17)), int(round(S * 0.47 / 1.17)); pa, pb = int(round(0.21 * ppm)), int(round(0.47 * ppm))
at[:, :wa] = cv2.resize(side[:, 150:150 + pa], (wa, S), interpolation=cv2.INTER_AREA); XB = wa + 4
at[:, XB:XB + wb] = cv2.resize(side[:, side.shape[1] - 30 - pb:side.shape[1] - 30], (wb, S), interpolation=cv2.INTER_AREA); XC = XB + wb + 4
fr = rd('CF1_drawers.png'); TW, TH = 731, 470
for i, (x0, y0, x1, y1, flip) in enumerate([(74, 84, 1728, 1178, 0), (78, 1228, 1728, 2306, 0), (74, 84, 1728, 1178, 1), (78, 1228, 1728, 2306, 1)]):
    d = fr[y0:y1, x0:x1]; hsv = cv2.cvtColor(u8(srgb(d)), cv2.COLOR_BGR2HSV).astype(np.float32) / 255.0
    lm = blur(((hsv[..., 1] > 0.25) & (hsv[..., 2] > 0.5)).astype(np.float32), 2.0); d = norm(d, lm) * (1 - lm[..., None]) + d * lm[..., None] * 0.9
    if flip: d = d[:, ::-1]; lm = lm[:, ::-1]
    y = S - (i + 1) * TH - i * 4; at[y:y + TH, XC:XC + TW] = cv2.resize(d, (TW, TH), interpolation=cv2.INTER_AREA); lab[y:y + TH, XC:XC + TW] = cv2.resize(lm, (TW, TH), interpolation=cv2.INTER_AREA)
at[at.sum(2) == 0] = 0.2
lm_ = blur(at.mean(2), 5); at = at / np.clip(at.mean(2) / (lm_ * 1.04), 1, None)[..., None] * (1 - lab[..., None]) + at * lab[..., None]      # светлые царапины — не светлее своего окружения (автор: без белых следов)
g = srgb(at).mean(2).astype(np.float32); fine = g - blur(g, 1.5); mid = blur(g, 1.5) - blur(g, 14); big = blur(g, 10) - blur(g, 90)
h = np.ascontiguousarray(np.clip(fine, -0.02, 0.006) * 0.5 + mid * 0.9, np.float32); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * 3.0; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * 3.0
n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
rough = np.clip(0.52 + 1.2 * big + 0.5 * np.clip(-fine, 0, 1) - 0.6 * np.clip(mid, 0, 1), 0.4, 0.72) * (1 - lab) + 0.88 * lab
cv2.imwrite(os.path.join(OUT, 'cab_a.jpg'), u8(srgb(at)), [cv2.IMWRITE_JPEG_QUALITY, 92]); cv2.imwrite(os.path.join(OUT, 'cab_n.png'), cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
cv2.imwrite(os.path.join(OUT, 'cab_orm.jpg'), u8(np.dstack([np.ones_like(rough), rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('cab atlas: side 0..%d, body %d..%d, drawers %d..%d, tile %dx%d' % (wa, XB, XB + wb, XC, XC + TW, TW, TH))
