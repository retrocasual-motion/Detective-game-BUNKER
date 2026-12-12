"""Печать термоголовки для чека: слой print (чёрный текст на белом) → точки на сетке, как у настоящего
чекового принтера (8 точек/мм), затем умножение на слой paper.
python receipt_dotify.py <render_prefix> <out.png> [--pitch 4] [--ink 0.82]
pitch — шаг точки в пикселях рендера (scale 2: 4 px ≈ 0,125 мм на листе 794 px = 210 мм… для 80-мм ленты
подобран на глаз по образцу ref19_nyc_cab_receipt_photo.jpg)."""
import sys, argparse, numpy as np, cv2
ap = argparse.ArgumentParser(); ap.add_argument('prefix'); ap.add_argument('out')
ap.add_argument('--pitch', type=float, default=4.0); ap.add_argument('--ink', type=float, default=0.82)
ap.add_argument('--seed', type=int, default=7)
ap.add_argument('--thr', type=float, default=0.28); ap.add_argument('--bold', type=int, default=1); ap.add_argument('--rad', type=float, default=0.78)
a = ap.parse_args(); rng = np.random.default_rng(a.seed)
pr = cv2.imread(a.prefix + '_print.png', cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
pa = cv2.imread(a.prefix + '_paper.png').astype(np.float32) / 255
cov = 1 - pr                                   # покрытие краской 0..1
if a.bold > 0: cov = cv2.dilate(cov, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.bold + 1,) * 2))
h, w = cov.shape; p = a.pitch
# среднее покрытие в клетке сетки
gh, gw = int(h / p), int(w / p)
cell = cv2.resize(cov[:int(gh * p), :int(gw * p)], (gw, gh), interpolation=cv2.INTER_AREA)
on = cell > a.thr
# термоголовка: точки чуть разной плотности, полоса по строкам (неровный нагрев)
dens = 0.86 + 0.14 * rng.random((gh, gw))
# неровный нагрев/бумага: мягкие пятна плотности
blob = cv2.GaussianBlur(rng.random((gh, gw)).astype(np.float32), (0, 0), 18)
blob = (blob - blob.min()) / (blob.max() - blob.min() + 1e-6)
dens *= 0.88 + 0.12 * blob
dens *= (0.97 + 0.03 * np.sin(np.arange(gw) / gw * np.pi * 3.0 + rng.random() * 6))[None, :]
dots = np.zeros((h, w), np.float32)
r = p * a.rad
ys, xs = np.nonzero(on)
for y, x in zip(ys, xs):
    cx = (x + 0.5) * p + rng.normal(0, 0.12); cy = (y + 0.5) * p + rng.normal(0, 0.12)
    cv2.circle(dots, (int(round(cx * 4)), int(round(cy * 4))), int(round(r * 4)), float(dens[y, x]), -1, cv2.LINE_AA, shift=2)
dots = np.clip(dots, 0, 1)
# сплошная заливка (плашка шапки): точки сливаются, печать почти чёрная, с лёгкой неровностью
solid = cv2.erode((cov > 0.9).astype(np.float32), np.ones((3, 3), np.uint8))
dn = cv2.resize(dens.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
dots = np.maximum(dots, solid * np.clip(dn * 1.08, 0, 1))
dots = cv2.GaussianBlur(dots, (0, 0), 0.55)
ink = np.array([0.15, 0.14, 0.14], np.float32)   # BGR: термопечать — серо-чёрная, чуть тёплая
out = pa * (1 - a.ink * dots[..., None] * (1 - ink))
cv2.imwrite(a.out, np.clip(out * 255, 0, 255).astype(np.uint8))
print('dots', len(ys))
