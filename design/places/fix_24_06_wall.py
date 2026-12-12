"""24-06: стена шахты под площадкой по 3D (10.12). NB нарисовал три полосы на высоте ~2,3–2,6 м; по 3D (LV-15)
там гладкий бетон, а полоса 1,38–1,555 м лежит ниже, в тёмной части кадра.
python fix_24_06_wall.py SRC ZMAP OBJMASK OUT ox oy
1) Светлая часть (x ≥ 400 в зоне): полосы закрываются по столбцам — линейная подгонка по чистым пикселям выше и ниже
   полосы; угол стены (свет/тень) сохраняется, т. к. каждый столбец свой. Потом лёгкое сглаживание поперёк столбцов.
2) Тёмная часть под полосой стяжки (x < 400): бегущая медиана по столбцу — слабые полосы уходят.
3) Полоса по 3D: выше 1,38 м — бетон (уровень по столбцу с высоты 1,56–1,8 м), три линии 1,40/1,46/1,52 по 0,035 —
   олива чуть темнее бетона, ниже 1,38 — как у NB (олива в тени). Зерно — шумом силы кадра."""
import sys, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter1d, median_filter
src, zf, mf, out = sys.argv[1:5]; ox, oy = int(sys.argv[5]), int(sys.argv[6])
im = np.asarray(Image.open(src).convert('RGB')).copy()
Z = np.load(zf); M = np.load(mf) > 0; H, W = Z.shape
R = im[oy:oy+H, ox:ox+W].astype(np.float32); new = R.copy()
wall = ~np.isnan(Z) & ~M
import os, json
if os.environ.get('NMAP'):                     # стяжка в 3D уже, чем у NB: стена NB за 3D-стяжкой — тоже стена
    N = np.load(os.environ['NMAP'] + '.npy'); nm = json.load(open(os.environ['NMAP'] + '.json', encoding='utf-8'))
    strap = np.isin(N, [v for k, v in nm.items() if k.startswith('f_') or 'полос' in k]) & ~M
    wall |= strap
    _, ind = cv2.distanceTransformWithLabels(np.isnan(Z).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    vz = ~np.isnan(Z); lab = ind[vz]; zz = np.zeros(lab.max() + 1, np.float32); zz[lab] = Z[vz]
    Z = np.where(strap, zz[ind], Z)
Zf = np.nan_to_num(Z, nan=-9)
ytop = lambda x: 246 - 0.1125 * (x - 440)
done = np.zeros((H, W), bool)
# 1) светлая часть
slopes = []
fits = {}
for x in range(250, W):
    a = int(ytop(x)) - 8; rows = np.arange(H); col = wall[:, x]
    below = np.nonzero(~col[a:])[0]; b = a + (below[0] if len(below) else H - a) - 1   # до края стяжки/трубы
    clean = col & (rows >= a - 70) & (rows < a)
    band = col & (rows >= a) & (rows <= b)
    if clean.sum() < 12 or not band.any(): continue
    yc = rows[clean]; A = np.stack([yc, np.ones_like(yc)], 1).astype(np.float32)
    cs = [np.linalg.lstsq(A, R[yc, x, k], rcond=None)[0] for k in range(3)]
    fits[x] = (cs, band, yc); slopes.append([c[0] for c in cs])
ms = np.median(np.array(slopes), 0)
for x, (cs, band, yc) in fits.items():
    y0 = yc.max(); rows = np.arange(H)
    for k in range(3):
        v0 = cs[k][0] * y0 + cs[k][1]
        new[band, x, k] = v0 + ms[k] * (rows[band] - y0)      # общий наклон: без «ступенек» между столбцами
    done[band, x] = True
sm = gaussian_filter1d(np.where(done[..., None], new, 0), 5, axis=1); w8 = gaussian_filter1d(done.astype(np.float32), 5, axis=1)
new = np.where(done[..., None], sm / np.maximum(w8, 1e-3)[..., None], new)
# 2) тёмная часть под полосой стяжки
dark = wall & (np.arange(W)[None, :] < 250) & (Zf >= 1.6) & (Zf <= 2.6)
for k in range(3):
    ch = np.where(wall, R[..., k], np.nan)
    med = median_filter(np.nan_to_num(ch, nan=np.nanmedian(ch[dark])), size=(41, 3))
    new[..., k] = np.where(dark, med, new[..., k])
done |= dark
# 3) полоса по 3D
dz = np.clip(np.abs(np.gradient(Zf, axis=0)), 1e-4, 0.05)
cov = lambda a, b: np.clip((Zf - a) / dz + .5, 0, 1) - np.clip((Zf - b) / dz + .5, 0, 1)
above = cov(1.38, 9.0) * wall                                   # доля «бетон или линии»
lines = sum(cov(s, s + 0.035) for s in (1.40, 1.46, 1.52)) * wall
ref = wall & (Zf >= 1.56) & (Zf <= 1.8)
lvl = np.zeros((W, 3), np.float32); ok = np.zeros(W, bool)
for x in range(W):
    r = ref[:, x]
    if r.sum() > 4: lvl[x] = np.median(new[r, x], 0); ok[x] = True
idx = np.arange(W)
for k in range(3): lvl[:, k] = gaussian_filter1d(np.interp(idx, idx[ok], lvl[ok, k]), 6)
band = wall & (Zf >= 1.30) & (Zf < 1.56)
conc = np.broadcast_to(lvl[None], (H, W, 3))
olv = conc * np.array([0.86, 0.88, 0.70], np.float32)            # линия: олива чуть темнее бетона
b3 = conc * (1 - lines[..., None]) + olv * lines[..., None]
mix = above[..., None]
new = np.where(band[..., None], new * (1 - mix) + b3 * mix, new); done |= band
# зерно и вклейка
rng = np.random.default_rng(11); g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)
hf = R - cv2.GaussianBlur(R, (0, 0), 2.0); sd = float(hf[wall & ~done].std()) if (wall & ~done).any() else 1.5
new = new + (g / g.std() * min(sd, 2.2))[..., None] * done[..., None]
m = cv2.GaussianBlur(done.astype(np.float32), (0, 0), 1.2)[..., None] * wall[..., None]
im[oy:oy+H, ox:ox+W] = np.clip(R * (1 - m) + new * m, 0, 255).astype(np.uint8)
Image.fromarray(im).save(out); print('ok grain', round(sd, 2))
