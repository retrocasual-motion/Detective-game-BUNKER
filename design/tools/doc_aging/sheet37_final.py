"""Лист 37 (таблица выдачи): принятый кадр sheet37_v1.png → вещь для стола.

  python sheet37_final.py <папка 37>      пишет <папка 37>/final/r37.png, _height, _normal, _lit, .json

Принятый кадр не переписывается. Исправлено одно: при сборке фон затемняли по яркости (серое < 185), и тень
загнутого угла внизу справа попала в «фон» — осталось пятно с пиксельной каймой. Здесь эти точки внутри листа
возвращены к яркости исходного кадра NB3. Рельеф слабый, как у чека 19: волна и складки уже есть в цвете.
"""
import json
import os
import sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import normal_map  # noqa: E402

D = sys.argv[1]; OUT = os.path.join(D, 'final'); os.makedirs(OUT, exist_ok=True)
RELIEF, PAD, PPM, DARK = 1.8, 12, 7.05, 87.0 / 142.6
LIGHT = np.array([-0.55, -0.55, 0.63], np.float32); LIGHT /= np.linalg.norm(LIGHT)
raw = cv2.imread(os.path.join(D, 'nb3_PP37-1.jpg')); acc = cv2.imread(os.path.join(D, 'sheet37_v1.png'))
H, W = raw.shape[:2]
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
E = lambda r: np.ones((2 * r + 1, 2 * r + 1), np.uint8)

# 1. контур — по исходному кадру
bright = (raw.astype(np.float32).mean(2) >= 185).astype(np.uint8)
_, lab, st, _ = cv2.connectedComponentsWithStats(bright); page = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
page = cv2.morphologyEx(page, cv2.MORPH_CLOSE, E(4))
m = np.full((H, W), cv2.GC_BGD, np.uint8)
hull = cv2.convexHull(cv2.findContours(page, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0])
wide = cv2.fillConvexPoly(np.zeros((H, W), np.uint8), hull, 1)
x0, y0, w0, h0 = cv2.boundingRect(page)
m[cv2.dilate(wide, E(6)) > 0] = cv2.GC_PR_BGD
m[page > 0] = cv2.GC_PR_FGD; m[cv2.erode(page, E(5)) > 0] = cv2.GC_FGD
cv2.grabCut(raw, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
hard = ((m == 1) | (m == 3)).astype(np.uint8)
hard = cv2.morphologyEx(cv2.morphologyEx(hard, cv2.MORPH_CLOSE, E(3)), cv2.MORPH_OPEN, E(3))
_, lab, st, _ = cv2.connectedComponentsWithStats(hard); hard = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
# загнутый угол внизу справа: его тень той же яркости, что фон, — контур снят с тёмной линии края (кадр 2336×1752)
CORNER = [[2040, 1575], [2155, 1575], [2156, 1590], [2156, 1603], [2154, 1619], [2151, 1634], [2144, 1636], [2133, 1638],
          [2106, 1639], [2060, 1639], [2040, 1639]]
cv2.fillPoly(hard, [np.array(CORNER)], 1)
hard = (blur(hard.astype(np.float32), 5) > 0.5).astype(np.uint8)        # ступеньки маски в 1–2 px сглажены
# 2. точки листа, затемнённые при сборке по ошибке, — обратно
wrong = (raw.astype(np.float32).mean(2) < 186.5) & (hard > 0)
ratio = acc.astype(np.float32).mean(2) / np.maximum(raw.astype(np.float32).mean(2), 1)
wrong &= ratio < 0.72
wrong &= cv2.erode(hard, E(45)) == 0                              # только у края; чернила не трогаем
im = acc.astype(np.float32); im[wrong] = raw[wrong]
im /= 255
# 3. мягкий край: контур сглажен, цвет каймы — от листа, не от фона
alpha = np.clip((blur(hard.astype(np.float32), 1.2) - 0.35) / 0.5, 0, 1)
core = cv2.erode(hard, E(2)); k = blur(core.astype(np.float32), 3)
near = blur(im * core[..., None], 3) / np.maximum(k, 1e-3)[..., None]
col = np.where(core[..., None] > 0, im, near)
# 4. рельеф: волна и складки из бумаги без рукописи, плюс волокно
g = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
inside = hard.astype(np.float32)
loc = lambda x, s: blur(x * inside, s) / np.maximum(blur(inside, s), 1e-3)
hn = loc(g, 9) - loc(g, 80)                    # мелкое зерно в рельеф не берём: на ровном листе выходил гипс
hn = np.clip(hn / np.percentile(np.abs(hn[cv2.erode(hard, E(20)) > 0]), 99.7), -1, 1) * 0.9
hn *= blur(cv2.erode(hard, E(4)).astype(np.float32), 4)
hn += np.clip((g - blur(g, 1.6)) / 0.012, -2, 2) * 0.0015 * inside
nrm = normal_map(hn, RELIEF); shade = np.clip(nrm @ LIGHT, 0, 1) / LIGHT[2]
ys, xs = np.where(alpha > 0.02); a, b, c, d = ys.min() - PAD, ys.max() + PAD + 1, xs.min() - PAD, xs.max() + PAD + 1
cut = lambda x: x[a:b, c:d]
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
rgba = lambda x: np.dstack([u8(cut(x)), u8(cut(alpha))])
wr = lambda n, x: cv2.imwrite(os.path.join(OUT, n), x)
wr('r37.png', rgba(col)); wr('r37_lit.png', rgba(col * shade[..., None]))
wr('r37_height.png', (np.clip(0.5 + cut(hn) * 0.5, 0, 1) * 65535).astype(np.uint16))
wr('r37_normal.png', cv2.cvtColor(u8(cut(nrm) * 0.5 + 0.5), cv2.COLOR_RGB2BGR))
ch = np.abs(u8(col).astype(int) - acc).max(2) > 0
meta = {'src': 'sheet37_v1.png', 'size': [int(d - c), int(b - a)], 'px_per_mm': PPM, 'relief': RELIEF,
        'corner_px_restored': int(wrong.sum()), 'changed_px_away_from_edge': int((ch & (cv2.erode(hard, E(45)) > 0)).sum()),
        'lamp_shade_std': round(float(shade[cv2.erode(hard, E(20)) > 0].std()), 3)}
json.dump(meta, open(os.path.join(OUT, 'r37.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(meta))
