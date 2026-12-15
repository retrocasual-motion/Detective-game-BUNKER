"""Жетоны Ника с гравировкой: четыре лица в одном размере и тоне (1600 px, диск r = 740).
1 лицо — TF-2, 1 оборот — TB-2 (рука) или TB-3b (точки); 2 лицо — disc2_front; 2 оборот — та же гравировка, стёртая пальцем.
python discs42_engraved.py <media>/probes/belongings/42"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D = sys.argv[1] + '/'; N, RR = 1600, 740
Y, X = np.mgrid[:N, :N]; R = np.hypot(Y - N / 2, X - N / 2) / RR
def load(f):
    a = np.asarray(Image.open(D + f).convert('RGB')).astype(float)
    g = a.mean(2); bg = np.median(np.concatenate([g[:40].ravel(), g[:, :20].ravel()]))
    sat = nd.gaussian_gradient_magnitude(g, 2)
    H, W = g.shape; cy, cx = H / 2, W / 2          # край диска — самый резкий перепад по лучам
    P = []
    for t in np.linspace(0, 2 * np.pi, 240, endpoint=False):
        r = np.arange(.36 * W, .5 * W); v = nd.map_coordinates(sat, [cy + r * np.sin(t), cx + r * np.cos(t)], order=1)
        k = r[v.argmax()]; P.append((cy + k * np.sin(t), cx + k * np.cos(t)))
    P = np.array(P)
    for _ in range(4):                              # окружность по точкам, выбросы прочь
        A = np.c_[2 * P, np.ones(len(P))]; s = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
        cy, cx = s[:2]; r = np.sqrt(s[2] + cy * cy + cx * cx); e = abs(np.hypot(P[:, 0] - cy, P[:, 1] - cx) - r); P = P[e <= max(np.percentile(e, 85), 1)]
    print(f, 'центр', round(cy), round(cx), 'r', round(r), 'ошибка', round(e.max(), 1))
    k = r / RR
    o = np.stack([nd.affine_transform(a[..., c], [k, k], (cy - N / 2 * k, cx - N / 2 * k), order=1, mode='nearest', output_shape=(N, N)) for c in range(3)], 2)
    m = (R > .3) & (R < .8); o *= np.array([138, 137, 136]) / np.median(o[m], 0)      # один тон стали у всех
    return o
def save(o, f):
    a = np.clip((1.0 - R) * RR / 1.5 + .5, 0, 1)[..., None]
    sh = nd.gaussian_filter((np.hypot(Y - N / 2 - 14, X - N / 2) < RR).astype(float), 16)[..., None]
    bg = 222 - 70 * sh * (R > .98)[..., None]
    Image.fromarray((o * a + bg * (1 - a)).clip(0, 255).astype('uint8')).save(D + f)
f1, b1, b1p, f2, b2 = [load(f) for f in ('SV_TF-2.jpg', 'SV_TB-2.jpg', 'SV_TB-3b.jpg', 'disc2_front.png', 'disc2_back.png')]
# стёртая гравировка: поле — чистый оборот, штрихи гравировки вполсилы, в середине почти пропали
blur = lambda t, s: np.stack([nd.gaussian_filter(t[..., c], s) for c in range(3)], 2)
det = b1 - blur(b1, 22)
keep = np.clip(np.hypot((X - N / 2 + 30) / 300, (Y - N / 2 - 60) / 380) - .25, 0, 1)
keep = (.1 + .5 * nd.gaussian_filter(keep, 40)) * (nd.gaussian_filter(((Y > 326) & (Y < 1450) & (R < .85)).astype(float), 6))
line = nd.gaussian_filter(nd.binary_dilation(nd.gaussian_filter(np.abs(det).mean(2), 1.5) > 14, iterations=3).astype(float), 2)
o = b2 + blur(det, .9) * (keep * line)[..., None]
for a, f in ((f1, 'D1_front.png'), (b1, 'D1_back_hand.png'), (b1p, 'D1_back_punch.png'), (f2, 'D2_front.png'), (o, 'D2_back.png')): save(a, f)
