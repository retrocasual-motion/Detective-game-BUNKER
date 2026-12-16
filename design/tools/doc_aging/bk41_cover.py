"""Книга Мики (41): на обложке A4d восемь фигур, но дальняя — женщина; меняем её на мужчину (уменьшенный сосед) → четверо и четверо.
python -X utf8 design/tools/doc_aging/bk41_cover.py   → 41/final/book_cover.jpg
"""
import cv2, numpy as np
D = 'E:/Projects/bunker-media/probes/doc_aging/41/'
im = cv2.imread(D + 'things/nb3_BK41-A4d.jpg')
K = 1000 / 1500; X0, Y0 = 430, 920                       # пересчёт из вырезки, по которой мерил
box = lambda x0, y0, x1, y1: [int(round(v * K + o)) for v, o in ((x0, X0), (y0, Y0), (x1, X0), (y1, Y0))]


def figure(x0, y0, x1, y1, thr=26, grow=2, neck=False):
    """Маска фигуры: всё, что заметно темнее дороги вокруг."""
    c = im[y0:y1, x0:x1].astype(np.float32); road = np.median(np.concatenate([c[:, :3].reshape(-1, 3), c[:, -3:].reshape(-1, 3)]), 0)
    m = ((road - c).mean(-1) > thr).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 3), np.uint8)) if neck else m; n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8) if n > 1 else m
    return cv2.dilate(m, np.ones((grow * 2 + 1,) * 2, np.uint8))


wx0, wy0, wx1, wy1 = box(700, 604, 752, 741)             # дальняя женщина
m = np.zeros(im.shape[:2], np.uint8); m[wy0:wy1, wx0:wx1] = figure(wx0, wy0, wx1, wy1, 14, 3)
clean = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
g = np.random.default_rng(41).normal(0, 2.2, im.shape[:2] + (1,)); clean = np.where(m[..., None] > 0, np.clip(clean + g, 0, 255), clean).astype(np.uint8)
mx0, my0, mx1, my1 = 858, 1373, 898, 1488                 # мужчина рядом (без тени)
man, a = im[my0:my1, mx0:mx1], figure(mx0, my0, mx1, my1, 22, 0, True).astype(np.float32)
s = .76; w, h = int(man.shape[1] * s), int(man.shape[0] * s)
man = cv2.resize(man, (w, h), interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA), (0, 0), .5)[..., None]
x, y = 915 - w // 2, 1412 - h; z = clean[y:y + h, x:x + w].astype(np.float32)
clean[y:y + h, x:x + w] = (z * (1 - a) + (man * .94 + 6) * a).astype(np.uint8)
cv2.imwrite(D + 'final/book_cover.jpg', clean, [cv2.IMWRITE_JPEG_QUALITY, 95])
