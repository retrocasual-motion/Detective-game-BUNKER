"""Цвет тонких папок в шкафу Адама (24-08, 24-09), 16.12.2026. Меняется только картон папок, наклейки и листы — чуть темнее.
python tone_folders_24.py 09|08 SRC OUT A1|A2|B1|B2"""
import sys, numpy as np, cv2
from scipy import ndimage as nd
mode, src, out, var = sys.argv[1:5]
# цвет лицевой стороны передней папки (Lab) на 24-09
T = {"A1": (63, 10, 31), "A2": (53, 14, 32), "B1": (43, -7, 13), "B2": (42, -3, -13)}[var]
S = {"09": dict(box=(1080, 1120, 1860, 1960), src=(79.5, 7.9, 22.0), lo=44, kL=1.0, refl=(2876, 1250, 3330, 1770), rk=.75),
     "08": dict(box=(362, 1180, 586, 1530), src=(62.4, 9.4, 23.4), lo=36, kL=.80, refl=(812, 1240, 885, 1450), rk=.7)}[mode]
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
def rgb(L): return lin(cv2.cvtColor(np.float32([[L]]), cv2.COLOR_Lab2BGR)[0, 0])
a = cv2.imread(src).astype(np.float32) / 255
g = rgb((T[0] * S["kL"], T[1], T[2])) / rgb(S["src"])          # во сколько раз меняется каждый канал
gl = np.full(3, .62, np.float32)                                # наклейки и листы: темнее, но белые
x0, y0, x1, y1 = S["box"]; r = a[y0:y1, x0:x1]; lab = cv2.cvtColor(r, cv2.COLOR_BGR2Lab)
L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
from low_sorter_24 import poly, GROUP, REAR, GEO
(ox, oy), k, _, _ = GEO[mode]
sil = np.zeros(a.shape[:2], np.float32); hh, ww = y1 - oy + 20, x1 - ox + 20
pm = np.maximum(poly(GROUP[mode], 0, ww, hh, k), poly(REAR[mode], 0, ww, hh, k)) > .3
sil[oy:oy + hh, ox:ox + ww] = nd.binary_dilation(pm, iterations=3 if mode == "09" else 1); sil = sil[y0:y1, x0:x1] > 0
if mode == "09":                                   # точный край — по яркости внутри контура
    lbl, n = nd.label(sil & (L > S["lo"])); hi = np.isin(lbl, 1 + np.flatnonzero(nd.sum(sil, lbl, range(1, n + 1)) > 400))
    sil = nd.binary_closing(hi, iterations=9) & sil
sil = cv2.GaussianBlur(nd.binary_dilation(sil, iterations=1).astype(np.float32), (0, 0), .8)
bs = cv2.GaussianBlur(B, (0, 0), 1.0); thr = 13
if mode == "08":                                   # задние папки в тени бледнее передних — свой порог
    gm = np.zeros(a.shape[:2], np.float32); gm[oy:oy + hh, ox:ox + ww] = poly(GROUP[mode], .6, ww, hh, k); thr = 10 + 4.5 * gm[y0:y1, x0:x1]
white = np.clip((thr - bs) / 5, 0, 1) * np.clip((L - (62 if mode == "09" else 46)) / 6, 0, 1)      # наклейки, листы
white = cv2.GaussianBlur(white, (0, 0), .7)
h, w = L.shape; yy = np.linspace(0, 1, h)[:, None]; rng = np.random.default_rng(5)
mot = nd.gaussian_filter(rng.standard_normal((h, w)), 26 if mode == "09" else 8); mot /= mot.std()
fib = nd.gaussian_filter(rng.standard_normal((h, w)), (.7, 2.2) if mode == "09" else (.5, .8)); fib /= fib.std()
shade = (.80 + .20 * np.clip(yy / .45, 0, 1)) * (1 - .10 * np.clip((yy - .72) / .28, 0, 1)) * (1 + .022 * mot + .020 * fib)
gain = g[None, None] * (1 - white[..., None]) + gl[None, None] * white[..., None]
new = srgb(lin(r) * gain * shade[..., None])
a[y0:y1, x0:x1] = r * (1 - sil[..., None]) + new * sil[..., None]
# отражение в стекле: тем же множителем, слабее
x0, y0, x1, y1 = S["refl"]; r = a[y0:y1, x0:x1]; lab = cv2.cvtColor(r, cv2.COLOR_BGR2Lab)
warm = lab[..., 2] - np.median(lab[..., 2][:, -6:]); m = cv2.GaussianBlur(np.clip((warm - 5) / 8, 0, 1), (0, 0), 1.5) * S["rk"]
wall = np.median(a[y0:y1, x1 - 8:x1], axis=(0, 1))
new = srgb(lin(r) * np.maximum(g, .30)); new = np.maximum(new, wall * .9)
a[y0:y1, x0:x1] = r * (1 - m[..., None]) + new * m[..., None]
cv2.imwrite(out, (a * 255).clip(0, 255).round().astype(np.uint8))
