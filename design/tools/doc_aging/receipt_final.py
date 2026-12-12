"""Лист 19: принятый кадр чека (r19_torn_w1.png) → вещь для стола.

  python receipt_final.py <вход.png> <папка final> [--debug <папка>]

Пишет (прозрачный фон, край рваный, с ворсинками):
  r19.png         — принятый вид, пиксели листа не тронуты: и просмотр крупно, и цвет для 3D
  r19_height.png  — 16 бит, 0.5 = ровно; r19_normal.png — карта нормалей; r19_lit.png — под лампой, не ассет
  r19.json        — размеры и параметры
Рельеф снимается с теней складок; буквы в рельеф не попадают. Он нарочно слабый
(RELIEF): складки уже есть в цвете, сильный рельеф под лампой делал бумагу похожей на гипс (проба 13.12).
"""
import argparse
import json
import os
import sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import normal_map  # noqa: E402

RELIEF, PAD, WIDTH_MM = 1.8, 12, 80
LIGHT = np.array([-0.55, -0.55, 0.63], np.float32)
LIGHT /= np.linalg.norm(LIGHT)
# координаты кадра 1792×2390: заведомо бумага / заведомо не дальше этого / язычок у надрыва в тени
INNER = [[415, 320], [560, 250], [880, 240], [1330, 240], [1370, 300], [1375, 2040], [1290, 2090], [1270, 2140],
         [1060, 2150], [1050, 2060], [900, 2090], [760, 2120], [640, 2060], [520, 2020], [415, 2010]]
OUTER = [[370, 255], [500, 180], [900, 160], [1400, 180], [1425, 300], [1425, 2110], [1320, 2200], [1060, 2215],
         [1000, 2150], [760, 2190], [560, 2110], [370, 2090]]
TONGUE = [[985, 2095], [1013, 2105], [1015, 2086], [1018, 2078], [990, 2070]]

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--debug')
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
im8 = cv2.imread(A.src); H, W = im8.shape[:2]; im = im8.astype(np.float32) / 255
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)


def local(x, mask, s=14):
    """среднее по соседям внутри маски"""
    k = mask.astype(np.float32); d = np.maximum(blur(k, s), 1e-4)
    n = blur(x * (k[..., None] if x.ndim == 3 else k), s)
    return n / (d[..., None] if x.ndim == 3 else d)


# 1. контур
m = np.full((H, W), cv2.GC_BGD, np.uint8)
cv2.fillPoly(m, [np.array(OUTER)], cv2.GC_PR_BGD)
for p in (INNER, TONGUE): cv2.fillPoly(m, [np.array(p)], cv2.GC_FGD)
cv2.grabCut(im8, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
hard = ((m == 1) | (m == 3)).astype(np.uint8)
_, lab, st, _ = cv2.connectedComponentsWithStats(hard)
hard = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
inv = 1 - hard; n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for j in range(1, n):                                   # дыры внутри листа (тёмный надрыв) — это лист
    if st[j, 4] < 5000: hard[lab == j] = 1
# 2. мягкий край: на тёмной тени — по яркости (ворсинки остаются), на светлом фоне — сглаженный контур
E = lambda r: np.ones((2 * r + 1, 2 * r + 1), np.uint8)
fg, bg = cv2.erode(hard, E(5)) > 0, cv2.dilate(hard, E(9)) == 0
F, B = local(im, fg), local(im, bg)
g = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
con = g(F) - g(B)
lumA = np.clip((g(im) - g(B) - 0.10 * con) / np.maximum(0.75 * con, 1e-3), 0, 1)
softA = np.clip((blur(hard.astype(np.float32), 0.9) - 0.15) / 0.7, 0, 1)
use = np.clip((con - 0.22) / 0.1, 0, 1)
near_out = (cv2.dilate(hard, E(7)) > 0) & (hard == 0)
alpha = softA.copy()
alpha[near_out] = np.maximum(softA, lumA * use)[near_out]
alpha[cv2.erode(hard, E(2)) > 0] = 1
# цвет края без фона
C = np.clip((im - (1 - alpha[..., None]) * B) / np.maximum(alpha, 0.35)[..., None], 0, 1)
col = np.where(alpha[..., None] >= 0.999, im, np.where(alpha[..., None] < 0.35, F, C))
# 3. тени складок отдельно от печати
gray = g(col); inside = hard > 0
black = blur((gray < 0.45).astype(np.float32), 1.0) > 0.12
print_ = cv2.dilate(black.astype(np.uint8), E(3)) > 0
paper = inside & ~print_
pb = local(gray, paper, 6); far = blur(paper.astype(np.float32), 6) < 0.02
pb[far] = local(gray, paper, 40)[far]
sh = np.where(paper, gray, pb)                          # бумага под буквами — по соседям
sh = np.where(inside, sh, local(sh, inside, 10))
sm = blur(sh, 1.6)
# 4. рельеф: полоса теней складок σ 2–60 px как высота (так же, как волна NB3 в nb3_hybrid.py). Интегрирование тени по
#    направлению света пробовали 13.12 — даёт косые полосы на нормалях и «грязь» под лампой
hn = local(sm, inside, 2.0) - local(sm, inside, 60)
hn = np.clip(hn / np.percentile(np.abs(hn[inside]), 99.5), -1, 1) * 0.9
hn *= blur(cv2.erode(hard, E(3)).astype(np.float32), 2.5)      # к рваному краю рельеф сходит на нет
fib = np.where(inside & paper, gray - blur(gray, 1.6), 0)       # волокно
hn = hn + np.clip(fib / max(fib.std(), 1e-4), -2, 2) * 0.004
nrm = normal_map(hn, RELIEF)
shade = np.clip(nrm @ LIGHT, 0, 1) / LIGHT[2]
lit = np.clip(col * shade[..., None], 0, 1)
r = float(shade[cv2.erode(hard, E(8)) > 0].std())
# 5. обрезка и запись
ys, xs = np.where(alpha > 0.02)
y0, y1, x0, x1 = ys.min() - PAD, ys.max() + PAD + 1, xs.min() - PAD, xs.max() + PAD + 1
cut = lambda x: x[y0:y1, x0:x1]
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
rgba = lambda x: np.dstack([u8(cut(x)), u8(cut(alpha))])
w = lambda n, x: cv2.imwrite(os.path.join(A.out, n), x)
w('r19.png', rgba(col)); w('r19_lit.png', rgba(lit))
w('r19_height.png', (np.clip(0.5 + cut(hn) * 0.5, 0, 1) * 65535).astype(np.uint16))
w('r19_normal.png', cv2.cvtColor(u8(cut(nrm) * 0.5 + 0.5), cv2.COLOR_RGB2BGR))
pw = int(np.median([np.ptp(np.where(q)[0]) + 1 for q in hard[700:1700]]))
meta = {'src': os.path.basename(A.src), 'size': [int(x1 - x0), int(y1 - y0)], 'paper_width_px': pw,
        'paper_width_mm': WIDTH_MM, 'px_per_mm': round(pw / WIDTH_MM, 2), 'relief': RELIEF,
        'lamp_shade_std': round(r, 3),
        'inner_px_changed': int((np.abs(u8(col).astype(int) - im8).max(2)[cv2.erode(hard, E(3)) > 0] > 0).sum())}
json.dump(meta, open(os.path.join(A.out, 'r19.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(meta, ensure_ascii=False))
