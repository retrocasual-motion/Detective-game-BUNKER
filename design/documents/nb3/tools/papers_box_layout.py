"""Раскладка для NB3: папки с PB-4 в высоком коробе, борт сразу под язычками. Запуск: python papers_box_layout.py <папка b3> <выход.jpg>"""
import sys
import cv2
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
K = 2720 / 1400                                   # координаты ниже — в кадре шириной 1400
low = np.asarray(Image.open(f'{src}/PB-4.jpg').convert('RGB')).astype(np.float32)
tall = np.asarray(Image.open(f'{src}/PB-10.jpg').convert('RGB')).astype(np.float32)
H, W = low.shape[:2]


def mask(pts, blur=1.2):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(np.float32(pts) * K)], 255, cv2.LINE_AA)
    return (cv2.GaussianBlur(m, (0, 0), blur).astype(np.float32) / 255)[..., None]


def put(base, layer, m):
    return base * (1 - m) + layer * m


fr = [(366, 447), (972, 548), (985, 742), (440, 628)]         # передняя стенка: верх — сразу под язычком «Коул»
rt = [(972, 548), (1050, 256), (1042, 482), (985, 742)]       # правая стенка
lf = [(366, 447), (514, 210), (560, 260), (430, 470)]         # изнанка левой стенки
stack = [(386, 425), (398, 405), (426, 400), (528, 222), (544, 197), (680, 206), (700, 190), (845, 202), (860, 220), (1005, 235), (1021, 252),
         (1016, 330), (975, 560), (940, 612), (425, 525)]
im = low.copy()
bg = cv2.GaussianBlur(low, (0, 0), 30)
im = put(im, np.float32(np.broadcast_to(bg[int(150 * K), int(440 * K)], im.shape)), mask([(495, 75), (1045, 75), (1045, 320), (495, 240)], 14))
im = put(im, tall, mask([(638, 120), (674, 70), (1163, 163), (1163, 478), (1136, 510), (1036, 486), (1030, 230), (650, 190)]))
im = put(im, np.float32(np.broadcast_to((118, 84, 56), im.shape)), mask(lf))
im = put(im, low, mask(stack))
A = cv2.getPerspectiveTransform(np.float32([(322, 433), (960, 541), (976, 712), (418, 609)]) * np.float32(K), np.float32(fr) * np.float32(K))
im = put(im, cv2.warpPerspective(tall, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), mask(fr))
B = cv2.getPerspectiveTransform(np.float32([(966, 541), (1050, 208), (1042, 440), (984, 708)]) * np.float32(K), np.float32(rt) * np.float32(K))
im = put(im, cv2.warpPerspective(tall, B, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), mask(rt))
r = Image.fromarray(im.clip(0, 255).astype(np.uint8))
r.thumbnail((2300, 2300))
r.save(out, quality=93)
