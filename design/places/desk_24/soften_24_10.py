"""24-10, правки автора 12.12 (второй круг): убрать отблеск вспышки у мыши, смягчить пятно лампы, стол чуть менее насыщен.
python soften_24_10.py SRC OUT [SAT] [LAMP]   SRC — кадр до grade_24_10.py; SAT — снижение насыщенности дерева, LAMP — ослабление пятна лампы"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1:3]; SAT = float(sys.argv[3]) if len(sys.argv) > 3 else .18; LAMP = float(sys.argv[4]) if len(sys.argv) > 4 else .5
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); H, W = a.shape[:2]
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
hsv = cv2.cvtColor(a / 255, cv2.COLOR_RGB2HSV); lum = a @ np.float32([.2126, .7152, .0722])
top = np.zeros((H, W), np.uint8); cv2.fillPoly(top, [np.int32([(360, 860), (2560, 610), (3300, 690), (3900, 1520), (2500, 1690), (60, 2110)])], 255)
wood = ((top > 0) & (hsv[..., 0] < 45) & (hsv[..., 1] > .42) & (lum > 14)).astype(np.uint8)
wood = cv2.morphologyEx(wood, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)).astype(np.float32)
yy, xx = np.mgrid[:H, :W].astype(np.float32)
wood[np.hypot((xx - 1140) / 175, (yy - 1470) / 260) < 1] = 1                                     # белёсое ядро пятна лампы — тоже дерево
rim = np.zeros((H, W), np.uint8); cv2.fillPoly(rim, [np.int32([(2835, 1490), (2852, 1465), (2885, 1440), (2930, 1480), (2880, 1560), (2790, 1570), (2700, 1545), (2720, 1520), (2770, 1538), (2815, 1531), (2848, 1506)])], 255)
wood[rim > 0] = 1                                                                                # светлый ободок у тени мыши

def flat(cx, cy, rx, ry, keep, sig, shadow=None):
    """низкие частоты дерева в овале → ровный фон, взятый с кольца вокруг; фактура остаётся"""
    global a
    yy, xx = np.mgrid[:H, :W].astype(np.float32); r = np.hypot((xx - cx) / rx, (yy - cy) / ry)
    m = wood.copy()
    if shadow is not None: m *= 1 - shadow
    low = np.stack([G(a[..., i] * m, sig) / np.maximum(G(m, sig), 1e-3) for i in range(3)], -1)
    ring = (r > 1.0) & (r < 1.45) & (m > 0)
    A = np.stack([np.ones(ring.sum()), (xx[ring] - cx) / rx, (yy[ring] - cy) / ry], 1)
    P = np.stack([np.ones((H, W), np.float32), (xx - cx) / rx, (yy - cy) / ry], -1)
    tgt = np.stack([P @ np.linalg.lstsq(A, a[..., i][ring], rcond=None)[0].astype(np.float32) for i in range(3)], -1)
    w = np.clip((1.12 - r) / .5, 0, 1); w = w * w * (3 - 2 * w)
    g = np.clip(tgt / np.maximum(low, 1), .2, 1.0)
    mm = G(m, 1.6)[..., None] * w[..., None] * (1 - keep)
    a = a * (1 - mm + mm * g)
    return low, tgt

# 1. мышь: тень от вспышки — отдельный контур, её не трогаем
sh = np.zeros((H, W), np.uint8); cv2.fillPoly(sh, [np.int32([(2655, 1335), (2665, 1300), (2850, 1480), (2845, 1505), (2815, 1527), (2770, 1532), (2720, 1510), (2682, 1460), (2660, 1400)])], 255)
sh = G(sh.astype(np.float32) / 255, 3)
flat(2760, 1420, 420, 330, 0., 34, sh)
# 2. пятно лампы: ниже и шире, ядро не белое
flat(1130, 1420, 560, 430, 1 - LAMP, 26)
t = np.exp(-(np.hypot((xx - 1140) / 260, (yy - 1470) / 330) ** 2))[..., None] * G(wood, 3)[..., None]; a = a * (1 - t + t * np.float32([1.03, .95, .78]))      # ядро тёплое, не серое
kb = np.zeros((H, W), np.uint8); cv2.fillPoly(kb, [np.int32([(2080, 1010), (2940, 985), (3010, 1215), (2110, 1235)])], 255)
kl = a @ np.float32([.2126, .7152, .0722]); a *= np.where((kb > 0) & (kl > 105), 105 / np.maximum(kl, 1) * .9, 1)[..., None]                        # значки Win/Menu не светятся
# 3. дерево (вместе с тумбами и ящиками) спокойнее по цвету
h2 = cv2.cvtColor(np.clip(a, 0, 255) / 255, cv2.COLOR_RGB2HSV)
w = ((h2[..., 0] < 40) & (h2[..., 1] > .45)).astype(np.float32); des = np.zeros((H, W), np.uint8)
cv2.fillPoly(des, [np.int32([(340, 840), (2560, 600), (3320, 680), (3920, 1500), (3700, 1620), (3340, 2360), (2640, 2360), (2300, 1850), (1480, 2600), (1440, 2780), (700, 2960), (40, 2120)])], 255)
w = G(w * (des > 0), 3)[..., None]; n = (a @ np.float32([.2126, .7152, .0722]))[..., None]
a = n + (a - n) * (1 - SAT * w)
Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(out)
