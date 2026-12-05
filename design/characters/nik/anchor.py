# Anchor from NA-2: one scar only (above his left eyebrow), no dots, no crease between the eyebrows. Coordinates are in the crop starting at (900, 750).
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/nik/sheet_v1/"; ox, oy = 900, 750
im = cv2.imread(D + "NA-2.png")
def patch(im, pts, width, dx, dy=0):
    p = np.array(pts, np.int32) + (ox, oy); m = np.zeros(im.shape[:2], np.uint8)
    cv2.polylines(m, [p], False, 255, width, cv2.LINE_AA); m = (m > 127).astype(np.uint8) * 255
    x, y, w, h = cv2.boundingRect(m); k = 200; Y, X = slice(y - k, y + h + k), slice(x - k, x + w + k)
    src = np.roll(np.roll(im, dx, 1), dy, 0)[Y, X].copy(); im[Y, X] = cv2.seamlessClone(src, im[Y, X].copy(), m[Y, X], (k + w // 2, k + h // 2), cv2.NORMAL_CLONE)
    return im
im = patch(im, [(405, 222), (385, 250), (425, 330), (475, 430), (500, 510), (520, 560)], 62, -115)
im = patch(im, [(606, 715), (635, 770), (662, 830)], 46, -75)
im = patch(im, [(548, 575), (552, 612)], 30, -50)
im = patch(im, [(1461, 462), (1461, 478)], 44, 70)
im = patch(im, [(1421, 648), (1421, 662)], 30, -50)
im = patch(im, [(886, 770), (890, 840), (900, 905), (906, 960)], 44, -62)
# the single scar: a little lighter line
l = np.zeros(im.shape[:2], np.float32); p = np.array([(1372, 545), (1360, 590), (1338, 646), (1304, 706), (1276, 762), (1258, 800), (1246, 826)]) + (ox, oy)
for a, b, v in zip(p[:-1], p[1:], (.35, .7, 1, .9, 1, .6)): cv2.line(l, tuple(map(int, a)), tuple(map(int, b)), v, 8, cv2.LINE_AA)
l = cv2.GaussianBlur(l, (0, 0), 5)[..., None]; n = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 14)[..., None]; n = n / n.std()
im = np.clip(im + l * (15 + 5 * n) * (1.05, 1.0, .85), 0, 255).astype(np.uint8)
cv2.imwrite(D + "NK_anchor_v1.png", im); cv2.imwrite(D + "NK_anchor_v1_2k.png", cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/nik_tattoo/_a.jpg", im[oy:oy + 1200, ox:ox + 1800]); cv2.imwrite(".preview/nik_tattoo/_b.jpg", cv2.resize(im, (900, 1205), interpolation=cv2.INTER_AREA))
