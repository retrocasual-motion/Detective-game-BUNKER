import numpy as np, sys, json
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_dilation, gaussian_filter1d
src, zf, nf, out, ox, oy = sys.argv[1:7]; ox, oy = int(ox), int(oy)
keepx = [tuple(map(int, s.split('-'))) for s in sys.argv[7].split(',')] if len(sys.argv) > 7 and sys.argv[7] else []
im = np.asarray(Image.open(src).convert('RGB')).astype(float)
Z = np.load(zf); N = np.load(nf); H, W = Z.shape
R = im[oy:oy+H, ox:ox+W].copy()
wall = ~np.isnan(Z); Zf = np.nan_to_num(Z, nan=0)
# доля "оливы" с антиалиасингом по вертикальному градиенту z
dz = np.abs(np.gradient(Zf, axis=0)); dz = np.clip(np.where(wall, dz, 1e-3), 1e-4, 0.05)
def cov(a, b):  # доля пикселя внутри [a,b)
    return np.clip((Zf - a) / dz + .5, 0, 1) - np.clip((Zf - b) / dz + .5, 0, 1)
olive = 1 - np.clip((Zf - 5.38) / dz + .5, 0, 1)
for s in (5.40, 5.46, 5.52): olive = olive + cov(s, s + 0.035)
olive = np.clip(olive, 0, 1)
# строки полосы по колонкам
top = np.full(W, -1); bot = np.full(W, -1)
for c in range(W):
    r = np.where(wall[:, c] & (Zf[:, c] >= 5.36) & (Zf[:, c] <= 5.58))[0]
    if len(r): top[c], bot[c] = r.min(), r.max()
lum = R.mean(2); mx = R.max(2); mn = R.min(2); sat = (mx - mn) / (mx + 1)
obj = (~wall) | ((R[...,0]>120)&(R[...,2]<R[...,0]*0.6)) | (lum < 18) | ((lum > 135) & (sat > 0.2))
obj = binary_dilation(obj, iterations=3)
import os
tl = os.environ.get('TAPELINE')
if tl:
    a_, b_ = np.load(tl); rr = np.arange(H)[:, None]; cc = np.arange(W)[None, :]
    obj |= (rr >= a_*cc + b_ - 8) & (cc >= 200)
# цвета: светлая стена — над полосой, олива — под ней (по колонкам, сглажено)
A = np.zeros((W, 3)); B = np.zeros((W, 3)); okA = np.zeros(W); okB = np.zeros(W)
for c in range(W):
    if top[c] < 0: continue
    ra = slice(max(0, top[c]-45), max(0, top[c]-12)); rb = slice(bot[c]+50, bot[c]+90)
    m = ~obj[ra, c]
    if m.sum() > 5: A[c] = np.median(R[ra, c][m], 0); okA[c] = 1
    m = ~obj[rb, c] if bot[c]+50 < H else np.zeros(0, bool)
    if m.sum() > 5: B[c] = np.median(R[rb, c][m], 0); okB[c] = 1
def fill(X, ok):
    idx = np.arange(W); g = ok > 0
    for k in range(3): X[:, k] = np.interp(idx, idx[g], X[g, k])
    return gaussian_filter1d(X, 25, axis=0)
A = fill(A, okA); B = A*np.array([0.62,0.59,0.37])
# фактура: мелкий остаток светлой стены над полосой, сдвинутый вниз
rng = np.random.default_rng(7)
nz = gaussian_filter(rng.normal(0, 1, (H, W)), 0.7); nz = nz / nz.std() * 2.2
lf = gaussian_filter(rng.normal(0, 1, (H, W)), 18); lf = lf / lf.std() * 0.025
new = R.copy()
for c in range(W):
    if top[c] < 0: continue
    r0, r1 = max(0, top[c]-14), min(H, bot[c]+48)
    for r in range(r0, r1):
        if obj[r, c] or not wall[r, c]: continue
        o = olive[r, c]
        new[r, c] = (A[c]*(1-o) + B[c]*o) * (1 + lf[r, c]) + nz[r, c]
# мягкий край вокруг объектов и границ обработки
msk = np.zeros((H, W))
for c in range(W):
    if top[c] < 0: continue
    msk[max(0, top[c]-14):min(H, bot[c]+48), c] = 1
msk = msk * (~obj)
msk = gaussian_filter(msk, 1.2)
R2 = R*(1-msk[..., None]) + new*msk[..., None]
for a, b in keepx:
    cs = slice(a-ox-2, b-ox+3); tt = top[cs]; tt = tt[tt >= 0]
    if not len(tt): continue
    rs = int(tt.min()) - 25; rb = int(bot[cs].max()) + 48
    prof = R[rs-6:rs+6, cs].mean(0)          # трубка над полосой: цвет по колонкам
    base = R[rs-6:rs+6, a-ox-8:a-ox-4].mean((0,1)), R[rs-6:rs+6, b-ox+4:b-ox+8].mean((0,1))
    bg = (base[0]+base[1])/2
    al = np.clip(np.abs(prof-bg).mean(1)/max(np.abs(prof-bg).mean(1).max(),1), 0, 1)[:, None]
    for r in range(rs, rb):
        if r >= H: break
        row = R2[r, cs]; oc = ~obj[r, cs]
        row[oc] = (row*(1-al) + prof*al)[oc]
        R2[r, cs] = row
im[oy:oy+H, ox:ox+W] = R2
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(out); print('ok')
