"""Конверт Кейт (46), открытый оборот: живая кромка горловины, глубина и след листа вчетверо.

Лист Letter вчетверо = 108 x 140 мм; конверт 229 мм перегнут пополам (половина 114 мм) — лист лежал в правой половине,
низ у дна, верх в ~11 мм под сгибом клапана. Вмятин несколько: лист вынимали и клали обратно много раз.
"""
import sys
from pathlib import Path
import cv2
import numpy as np

M = Path('E:/Projects/bunker-media/probes/doc_aging/46')
src = cv2.imread(str(M / 'nb3_EV-O1.jpg')).astype(np.float32)
H, W = src.shape[:2]
S = 2336 / 2212
KX, KY, X0, Y0 = 6.36, 6.34, 336, 565
rng = np.random.default_rng(46)
mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


def noise1d(n, sig):
    v = cv2.GaussianBlur(rng.normal(size=(1, n)).astype(np.float32), (0, 0), sig)[0]
    return v / (v.std() + 1e-6)


def blur(m, s):
    return cv2.GaussianBlur(m, (0, 0), s)


edge = [(335, 549), (352, 553), (376, 570), (412, 628), (450, 689), (495, 712), (1000, 715), (1520, 711), (1567, 688),
        (1608, 622), (1648, 553), (1688, 541)]
edge = np.array([(x * S, y * S) for x, y in edge], np.int32)
line = np.zeros((H, W), np.uint8)
cv2.polylines(line, [edge], False, 255, 7, cv2.LINE_AA)
lf = line.astype(np.float32) / 255

# 1. кромка: сдвиг самой фотографии волной — линия перестаёт быть чертёжной, фактура остаётся своей
fall = np.clip(blur(lf, 16) * 5, 0, 1)
wave = (noise1d(W, 3) * 0.7 + noise1d(W, 18) * 1.5 + noise1d(W, 90) * 2.2).astype(np.float32)
wav2 = (noise1d(H, 3) * 0.7 + noise1d(H, 18) * 1.2).astype(np.float32)
dy, dx = fall * wave[None, :], fall * wav2[:, None]
im = cv2.remap(src, mx + dx, my + dy, cv2.INTER_CUBIC)
lw = cv2.remap(lf, mx + dx, my + dy, cv2.INTER_LINEAR)
poly = np.zeros((H, W), np.uint8)
cv2.fillPoly(poly, [np.vstack([edge, np.array([(1688 * S, 538 * S), (1000 * S, 535 * S), (900 * S, 538 * S), (335 * S, 540 * S)], np.int32)])], 255, cv2.LINE_AA)
mouth = cv2.remap(poly.astype(np.float32) / 255, mx + dx, my + dy, cv2.INTER_LINEAR)
# светлый волосок кромки — слабее и с пропусками
base = blur(im, 5)
peak = np.clip(im.mean(2) - base.mean(2), 0, None) * np.clip(lw * 1.6, 0, 1)
gap = (0.35 + 0.5 * np.clip(0.5 + noise1d(W, 16) * 0.55, 0, 1))[None, :]
im -= (peak * (1 - gap))[..., None]

# 2. глубина: тёплая тень у кромки внутри
hard = blur(mouth, 0.8)
out = 1 - mouth
low = np.clip((my - 568) / 70, 0, 1)
ao = low * (0.34 * np.clip(blur(out, 2.6) * 1.5, 0, 1) + 0.16 * np.clip(blur(out, 11) * 1.4, 0, 1) + 0.10 * blur(out, 34)) + 0.05
warm = np.array([1.18, 1.0, 0.86], np.float32)
im *= 1 - (hard * ao)[..., None] * warm

# 3. вмятины листа
def imprint(ox, oy, rot, k, tone):
    global im
    x1, yT = X0 + (118 + ox) * KX, Y0 + (11 + oy) * KY
    t = np.deg2rad(rot)
    u = (mx - x1) * np.cos(t) + (my - yT) * np.sin(t)
    v = -(mx - x1) * np.sin(t) + (my - yT) * np.cos(t)
    u = u + noise1d(H, 45)[:, None] * 0.9
    v = v + noise1d(W, 45)[None, :] * 0.9
    r = 9.0                                              # скруглённый мягкий угол
    q = np.where((u < r) & (v < r), r - np.hypot(r - np.minimum(u, r), r - np.minimum(v, r)), np.minimum(u, v))
    ins = np.clip(q / 2.4 + 0.5, 0, 1).astype(np.float32)
    ins *= np.clip((X0 + 226 * KX - mx) / 2, 0, 1)
    e = ins - blur(ins, 2.0)
    br = np.clip(0.62 + noise1d(W, 40)[None, :] * 0.28, 0.15, 1) * np.clip(0.8 + noise1d(H, 14)[:, None] * 0.2, 0.3, 1)
    im += (e * hard * br * k)[..., None] * np.array([0.8, 0.95, 1.05], np.float32)
    if tone:
        halo = np.clip(blur(ins, 20) * (1 - ins), 0, 1)
        d = blur(rng.normal(size=(H, W)).astype(np.float32), 10); d /= d.std()
        im *= 1 - (halo * hard * tone * np.clip(1 + d * 0.5, 0.1, 2))[..., None] * warm
        im *= 1 + (ins * hard * 0.035 * np.clip(1 - v / 120, 0.2, 1))[..., None]


imprint(0.0, 0.0, 0.5, 74, 0.20)
imprint(-2.3, 2.6, -0.5, 26, 0)
imprint(1.9, -2.4, 1.5, 22, 0)

res = im.clip(0, 255).astype('uint8')
cv2.imwrite(str(M / 'env46_B1_open.png'), res)
cv2.imwrite(sys.argv[1], res, [cv2.IMWRITE_JPEG_QUALITY, 95])
