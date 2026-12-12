import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, binary_erosion
src, zf, out, ox, oy = sys.argv[1:6]; ox, oy = int(ox), int(oy)
im = np.asarray(Image.open(src).convert('RGB')).astype(float)
Z = np.load(zf); H, W = Z.shape; wall = ~np.isnan(Z); Zf = np.nan_to_num(Z, nan=0)
wall = binary_erosion(wall, iterations=2)
R = im[oy:oy+H, ox:ox+W].copy()
dz = np.clip(np.abs(np.gradient(Zf, axis=0)), 1e-4, 0.05)
def below(a): return np.clip((a - Zf) / dz + .5, 0, 1)
def cov(a, b): return below(b) - below(a)
panel = below(5.55)
teal = sum(cov(s, s + 0.018) for s in (5.00, 5.06, 5.12))
# в кадре: строки границ по надёжным колонкам 40..170 → прямые, ими рисуем всю ширину до косяка
def rowof(zv, c):
    rr = np.where(wall[:, c])[0]; zz = Zf[rr, c]
    if len(rr) < 20 or not (zz.min() < zv < zz.max()): return None
    o = np.argsort(zz); return float(np.interp(zv, zz[o], rr[o]))
fits = {}
for zv in (5.55, 5.009, 5.069, 5.129):
    cc = [c for c in range(40, 171) if rowof(zv, c) is not None]
    fits[zv] = np.polyfit(cc, [rowof(zv, c) for c in cc], 1)
hw = abs(np.polyval(fits[5.009], 100) - np.polyval(fits[5.069], 100)) * 0.018 / 0.06 / 2
rows = np.arange(H)[:, None]; colsA = np.arange(W)[None, :]
P2 = np.clip(rows - np.polyval(fits[5.55], colsA) + .5, 0, 1)
T2 = sum(np.clip(hw + .5 - np.abs(rows - np.polyval(fits[z], colsA)), 0, 1) for z in (5.009, 5.069, 5.129))
panel = np.where(colsA > 40, P2, panel); teal = np.where(colsA > 40, T2, teal)
top = np.array([int(np.polyval(fits[5.55], c)) for c in range(W)])
wall[:, 30:252] = R[:, 30:252].mean(2) < 100
# цвета
lum = R.mean(2)
tealpix = (R[..., 2] > R[..., 0] + 12) & (R[..., 1] > R[..., 0] + 8)
Pn = np.zeros((W, 3)); ok = np.zeros(W, bool)
for c in range(W):
    if top[c] < 0: continue
    rr = slice(top[c] + 150, top[c] + 260); m = wall[rr, c]
    if m.sum() > 10: Pn[c] = np.median(R[rr, c][m], 0); ok[c] = True
idx = np.arange(W)
for k in range(3): Pn[:, k] = np.interp(idx, idx[ok], Pn[ok, k])
Pn = gaussian_filter1d(Pn, 10, axis=0); print('panel', Pn[ok].mean(0))
rng = np.random.default_rng(3); nz = gaussian_filter(rng.normal(0, 1, (H, W)), 0.7); nz = nz / nz.std() * 1.6
hp = R - gaussian_filter(R, (3, 3, 0))
# колонки стены коридора: обрезать края у косяков, где 3D даёт откосы
cl, cr = 30, 249
# медиана панели на глубине и уклон по вертикали
new = R.copy(); msk = np.zeros((H, W))
for c in range(cl, cr):
    if top[c] < 0: continue
    for r in range(max(0, top[c] - 16), min(H, top[c] + 260)):
        if not wall[r, c]: continue
        p = panel[r, c]; t = teal[r, c]
        kc = R[top[c]-24:top[c]-16, c].mean(0) / np.maximum(R[top[c]-74:top[c]-66, c].mean(0), 1)
        up = R[max(0, r - 50), c] * kc
        syn = Pn[c] + hp[min(H - 1, r + 130), c]
        w = np.clip((r - (top[c] + 95)) / 40, 0, 1)
        pn = syn * (1 - w) + R[r, c] * w
        base = up * (1 - p) + pn * p
        tc = Pn[c] * np.array([1.15, 2.24, 2.68]) * 1.15
        new[r, c] = base * (1 - t) + tc * t
        msk[r, c] = 1
msk = gaussian_filter(msk, 0.8)
R2 = R * (1 - msk[..., None]) + new * msk[..., None]
im[oy:oy+H, ox:ox+W] = R2
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(out); print('ok')
