"""Чистка 24-10 (DK-3) и 24-11 (DR-2 + кнопка из DR-1) в 2K, до апскейла.  python prep_2k.py NB3_DIR OUT_DIR"""
import sys, numpy as np, cv2
from PIL import Image
N, O = sys.argv[1:3]; k = 1.46
L = lambda p: np.asarray(Image.open(f'{N}/{p}').convert('RGB')).astype(np.float32)
sv = lambda a, p: Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(f'{O}/{p}')
def poly(shape, pts, f):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.float32(pts) * k)], 255)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), f)[..., None]
rng = np.random.default_rng(3)
# --- 24-10
a = L('DK-3_24-10.jpg'); H, W = a.shape[:2]
src = a[int(52 * k):int(100 * k), int(430 * k):int(1000 * k)]; h = int(48 * k)          # ковёр без лампы и монитора
tile = np.concatenate([src[:, ::-1], src, src[:, ::-1]], 1)[:h, :W]; tile = np.pad(tile, ((0, 0), (0, max(0, W - tile.shape[1])), (0, 0)), mode='reflect')
low = cv2.GaussianBlur(tile, (0, 0), 25); tile = tile - low + np.float32([118, 88, 50]) * np.linspace(.80, .93, h)[:, None, None]
ref = a[int(56 * k):int(70 * k), int(430 * k):int(1000 * k)].mean((0, 1)); tile *= ref / tile[-6:, int(430 * k):int(1000 * k)].mean((0, 1))
m = poly(a.shape, [(184, -9), (1120, -9), (1120, 12), (1028, 16), (1022, 34), (700, 30), (174, 46)], 1.6)
lamp = poly(a.shape, [(180, 58), (243, 22), (250, 4), (268, 0), (288, 8), (290, 30), (330, 66), (240, 60)], 1.2)
m = m * (1 - lamp); b = a.copy(); b[:h] = a[:h] * (1 - m[:h]) + tile * m[:h]; a = b
d = poly(a.shape, [(246, 1010), (548, 955), (560, 1042), (246, 1102)], 5); a *= 1 - .30 * d      # тень в ящике
def folder(a, dy):                                             # белый край бумаги → кромка нижней синей обложки
    q = np.float32([(1005.6, 479), (1013.4, 481), (1009, 540), (1004.6, 606), (1001.6, 660), (999.2, 660), (1002.4, 570)]) + (0, dy)
    m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.round(q * 16))], 255, cv2.LINE_AA, 4)
    t = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .7)[..., None]
    return a * (1 - t) + np.float32([40, 84, 142]) * t
a = folder(a, 0); sv(a, '24-10_open_2k.png')
c = folder(L('DK-2_24-10.jpg'), 124); sv(c, '24-10_closed_2k.png')
# --- 24-11
r1, r = L('DR-1_24-11.jpg'), L('DR-2_24-11.jpg')
x0, y0, x1, y1 = [int(v * k) for v in (408, 446, 478, 520)]; box = r1[y0:y1, x0:x1].copy()
lab = np.zeros(box.shape[:2], np.uint8); cv2.rectangle(lab, (int(16 * k), int(13 * k)), (int(42 * k), int(24 * k)), 255, -1); cv2.circle(lab, (int(34 * k), int(61 * k)), int(6 * k), 255, -1)
box = cv2.inpaint(box.astype(np.uint8), lab, 5, cv2.INPAINT_TELEA).astype(np.float32); box += rng.normal(0, 1.6, box.shape[:2])[..., None] * (lab[..., None] > 0)
mb = poly(r.shape, np.float32([(605, 664), (608, 662), (680, 662), (686, 667), (686, 741), (675, 746), (606, 745)]) / k, .9)
full = r.copy(); full[y0:y1, x0:x1] = box * .92; r = r * (1 - mb) + full * mb
for q in ([(741, 314), (861, 313), (859, 483), (741, 483)], [(511, 558), (574, 550), (638, 551), (638, 586), (574, 588), (511, 595)]):
    p = poly(r.shape, q, .8); t = r * np.float32([.955, 1.045, 1.015]); r = r * (1 - p) + t * p          # бумага белая в вспышке
yy, xx = np.mgrid[:H, :W] / k; dist = np.sqrt(((xx - 800) / 800) ** 2 + ((yy - 560) / 760) ** 2)
w = np.clip((dist - .42) / .62, 0, 1)[..., None]; w = w * w * (3 - 2 * w)
door = poly(r.shape, [(494, 55), (1106, 55), (1055, 1184), (516, 1158)], 14); w = w * (1 - .55 * door)
lum = r @ np.float32([.35, .5, .15]); red = lum[..., None] * np.float32([1.02, .16, .12])
r = r * (1 - .72 * w) + red * .72 * w; r *= 1 - .22 * w; sv(r, '24-11_2k.png')
