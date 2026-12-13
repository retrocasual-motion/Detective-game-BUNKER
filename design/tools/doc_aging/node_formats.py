"""Лист 20: быстрые болванки форматов (A1 матричная лента, B1 распечатка с пометками, C1 фото экрана). Не ассеты.
python node_formats.py <html> <папка>   — снимки через shot_ids.js рядом; матричная точка и перфорация — здесь."""
import os, subprocess, sys
import cv2
import numpy as np
html, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run(['node', os.path.join(here, 'shot_ids.js'), html, out, '4', 'A1', 'L1', 'B1', 'C1'], check=True)
rng = np.random.default_rng(20); blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)


def paper(h, w, base, k=.010):
    f = blur(rng.normal(0, 1, (h, w)).astype(np.float32), 1.2); s = blur(rng.normal(0, 1, (h, w)).astype(np.float32), 60)
    return np.clip(np.array(base, np.float32)[None, None] * (1 + k * f / f.std() + .0025 * s / s.std())[..., None], 0, 1)


# A1 — удары иголок: клетка 4 px = 0,26 мм, плотность ленты плавает по строкам
g = 1 - cv2.imread(os.path.join(out, 'A1.png'), 0).astype(np.float32) / 255
p = 4; H, W = g.shape; gh, gw = H // p, W // p
on = cv2.resize(g[:gh * p, :gw * p], (gw, gh), interpolation=cv2.INTER_AREA) > .42
d = np.zeros((H, W), np.float32)
for y, x in zip(*np.nonzero(on)):
    c = (int(((x + .5) * p + rng.normal(0, .15)) * 4), int(((y + .5) * p + rng.normal(0, .15)) * 4))
    cv2.circle(d, c, int(2.15 * 4), float(.66 + .2 * np.sin(y / 9.) ** 2 + .12 * rng.random()), -1, cv2.LINE_AA, 2)
d = blur(d, .7)
a = paper(H, W, (.925, .955, .962))
for y in range(1, 12):                                  # перфорация 12,7 мм, отверстие 4 мм; отрывная полоса 12,7 мм
    for x in (6.35, 241 - 6.35):
        cy, cx = int((y - .5) * 12.7 / 25.4 * 384), int(x / 25.4 * 384)
        cv2.circle(a, (cx, cy), 30, (.16, .22, .28), -1, cv2.LINE_AA); cv2.circle(a, (cx, cy), 31, (.75, .78, .8), 1, cv2.LINE_AA)
for x in (12.7, 241 - 12.7):
    cx = int(x / 25.4 * 384)
    for y in range(0, H, 22): cv2.line(a, (cx, y), (cx, y + 10), (.70, .73, .75), 2, cv2.LINE_AA)
a *= 1 - (.80 * d)[..., None]
L = cv2.imread(os.path.join(out, 'L1.png')).astype(np.float32) / 255 * .985       # ярлык бюро, чуть криво
lh, lw = L.shape[:2]; R = cv2.getRotationMatrix2D((lw / 2, lh / 2), 1.1, 1); R[:, 2] += (W - lw - 290, H - lh - 70)
warp = lambda q: cv2.warpAffine(q, R, (W, H), flags=cv2.INTER_LINEAR)
m = warp(np.ones((lh, lw), np.float32)); sh = blur(np.roll(m, (7, 5), (0, 1)), 6)
a = a * (1 - .28 * sh * (1 - m))[..., None]; a = a * (1 - m[..., None]) + warp(L)
cv2.imwrite(os.path.join(out, 'A1.jpg'), cv2.resize((np.clip(a, 0, 1) * 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [1, 93])
b = cv2.imread(os.path.join(out, 'B1.png')).astype(np.float32) / 255
b = b * paper(*b.shape[:2], (.985, .99, .99), .006)
cv2.imwrite(os.path.join(out, 'B1.jpg'), cv2.resize((np.clip(b, 0, 1) * 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [1, 93])
c = cv2.resize(cv2.imread(os.path.join(out, 'C1.png')), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; v = 1 - .45 * (((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2) ** 1.1
c = blur(c, .8) * v[..., None] * np.array([1.03, 1, .95]) + blur(rng.normal(0, 1, (h, w, 3)).astype(np.float32), .8) * .025
cv2.imwrite(os.path.join(out, 'C1.jpg'), (np.clip(c, 0, 1) * 255).astype(np.uint8), [1, 90])
