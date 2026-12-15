"""Лист 19: рваные края чека. Середина — из принятого кадра R19-3, низ и верх слева — из R19-5,
верх справа (потёртые зубцы вместо «дырок от пружины») — из R19-4. Кадры совпадают по геометрии;
скрипт выравнивает тон по чистой середине и сшивает мягкими масками.

  python receipt_edges.py <папка с nb3_R19-*.jpg> <выход.png>
"""
import sys
import cv2
import numpy as np

D, out = sys.argv[1], sys.argv[2]
r3, r4, r5 = (cv2.imread(f'{D}/nb3_R19-{n}_1.jpg').astype(np.float32) for n in (3, 4, 5))
H, W = r5.shape[:2]
r3 = cv2.resize(r3, (W, H), interpolation=cv2.INTER_CUBIC)
g = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)


def align(x):
    """Сдвиг и масштаб к r3 по середине чека, тон — поканальной кривой (линейно) по ней же."""
    m = np.zeros((H, W), np.uint8)
    m[560:1800, 420:1380] = 255
    warp = np.eye(2, 3, dtype=np.float32)
    _, warp = cv2.findTransformECC(g(r3), g(x), warp, cv2.MOTION_AFFINE,
                                   (3, 200, 1e-6), m, 5)
    print('сдвиг', np.round(warp, 4).tolist())
    x = cv2.warpAffine(x, warp, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                       borderMode=cv2.BORDER_REPLICATE)
    # низкочастотная поправка тона: отношение размытых кадров, там где чек одинаков
    k = cv2.GaussianBlur(r3, (0, 0), 60) / cv2.GaussianBlur(x, (0, 0), 60)
    mid = np.median(k[560:1800].reshape(-1, 3), axis=0)
    print('тон', mid)
    return x * mid


a4, a5 = align(r4), align(r5)


def ramp(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
bottom = np.maximum(ramp(yy, 1960, 2010),                       # ниже строки «ОПЛАТА»
                    ramp(yy, 1853, 1861) * ramp(xx, 985, 1010) * ramp(-xx, -1090, -1065))  # надрыв
top = ramp(-yy, -305, -275)
right = ramp(xx, 868, 892)
base = r3.copy()
base += (a5 - base) * bottom[..., None]
t = a5 * (1 - right[..., None]) + a4 * right[..., None]
base += (t - base) * top[..., None]
cv2.imwrite(out, np.clip(base, 0, 255).astype(np.uint8))
