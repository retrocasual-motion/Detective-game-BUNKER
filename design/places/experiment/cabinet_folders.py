"""Шкаф кабинета на карте (плитка SM12-K): пять зелёных папок за стеклом — порядок язычков и просвет как на 24-09 (ART-170).
Основа — генерация F3 (стекло, отражение, цвет картона); раскладку NB3 трижды повторил неверно, поэтому папки сложены кодом:
лево, центр, право — просвет с голой проволокой — центр, право.   python cabinet_folders.py F3.jpg BASE.png OUT.png
BASE — та же вырезка до F3: стекло вокруг папок берётся с неё (F3 его затемнил)."""
import sys, numpy as np, cv2
src, base, out = sys.argv[1:4]
a = cv2.imread(src).astype(np.float32); K = a.shape[1] / 1700          # координаты ниже — для ширины 1700
H, W = a.shape[:2]; A0 = a.copy(); k = lambda v: int(round(v * K))
G = lambda m, s: cv2.GaussianBlur(m, (0, 0), s * K)
bb = cv2.resize(cv2.imread(base), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); bb[k(137):k(466), k(345):k(1080)] = a[k(137):k(466), k(345):k(1080)]; a = bb
# 1. чистое стекло под папками: отражение ковра справа от них, зеркальной плиткой
x0, x1, y0, y1 = k(330), k(1086), k(137), k(466); tw = k(170); t = a[y0:y1, k(1100):k(1100) + tw]
g = a.copy(); n = (x1 - x0) // tw + 1; g[y0:y1, x0:x1] = np.hstack([t if i % 2 else t[:, ::-1] for i in range(n, 0, -1)])[:, -(x1 - x0):]
e = np.zeros((H, W), np.float32); e[y0:y1, x0:x1] = 1; e = G(e, 4)[..., None]; g = a * (1 - e) + g * e
refl = cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); refl = (refl - G(refl, 22)) / (G(refl, 22) + 1)   # рисунок отражения
front = np.median(A0[k(345):k(385), k(400):k(1000)].reshape(-1, 3), 0) * np.float32([.94, .92, .90]); white = np.float32([168, 178, 180])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / K
TAB = {"L": (366, 590), "C": (604, 822), "R": (838, 1056)}
def poly(p):
    m = np.zeros((H * 2, W * 2), np.uint8); cv2.fillPoly(m, [np.int32(np.float32(p) * K * 2)], 255); return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def lay(o, m, c): m = m[..., None]; return o * (1 - m) + c * m
def folder(o, top, tab, lum, bot, fade):
    """картон: верхний край top, язычок tab; вниз темнеет (fade) — туда свет не достаёт"""
    s = (328 - top) * .035; l, r = 350 + s, 1077 - s; tx0, tx1 = TAB[tab]
    body = poly([(l, top + 4), (l + 4, top), (r - 4, top), (r, top + 4), (r - 12, bot), (l, bot)])
    tb = poly([(tx0 - 14, top + 1), (tx0 - 4, top - 13), (tx1, top - 13), (tx1 + 8, top + 1)])
    sh = G(np.clip(body + tb, 0, 1), 5) * .35; o = o * (1 - np.roll(sh, -k(5), 0)[..., None])              # тень на том, что сзади
    pap = poly([(l + 16, top - 4), (r - 20, top - 4), (r - 20, top + 2), (l + 16, top + 2)])                 # край листов
    o = lay(o, pap * .85, white * lum * .9 * (1 + .15 * refl[..., None]))
    d = np.clip((yy - top) / fade, 0, 1); c = front * lum * (1.06 - .62 * d ** .8)[..., None] * (1 + .24 * refl[..., None])
    o = lay(o, np.clip(body + tb, 0, 1) * .97, c)
    lb = poly([(tx0 + 6, top - 10), (tx1 - 6, top - 10), (tx1 - 6, top + 2), (tx0 + 6, top + 2)])
    return lay(o, lb, white * lum * (1 + .15 * refl[..., None]))
o = g
o = folder(o, 164, "R", .60, 452, 60); o = folder(o, 196, "C", .68, 452, 58)
w = poly([(352, 232), (1070, 232), (1070, 236), (352, 236)]); o = lay(o, w * .9, np.float32([16, 18, 20]))   # голая проволока пустого отделения
o = folder(o, 262, "R", .80, 452, 60); o = folder(o, 295, "C", .88, 452, 60); o = folder(o, 330, "L", .97, 452, 260)
# передняя скоба — с генерации
br = A0[k(388):k(456), k(480):k(952)]; gb = cv2.cvtColor(br.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); m = np.clip((62 - G(gb, .6)) / 22, 0, 1)
yb, xb = np.mgrid[0:br.shape[0], 0:br.shape[1]] / K; m *= ((yb < 22) | (xb < 26) | (xb > 442)); o[k(388):k(456), k(480):k(952)] = o[k(388):k(456), k(480):k(952)] * (1 - m[..., None]) + np.float32([18, 22, 24]) * m[..., None]
s = np.zeros((H, W), np.float32); s[k(130):k(475), k(325):k(1090)] = 1; s = G(s, 3)[..., None]; o = o * (1 - s) + G(o, 1.1) * s
cv2.imwrite(out, o.clip(0, 255).astype(np.uint8))
