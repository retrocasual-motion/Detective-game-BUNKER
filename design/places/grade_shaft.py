"""Свет шахты (LT), «киношнее» (09.12, по 24-05):
python grade_shaft.py SRC OUT amb fl cx,cy,rx,ry [olive_desat] [pool_r] [pool_k] [contrast] [vign]
amb — основа (доля яркости вне вспышки), fl — сила вспышки, эллипс вспышки в долях кадра;
pool_r/pool_k — радиус (доля ширины) и сила света вокруг ядер ламп; contrast — S-кривая; vign — виньетка; steep — крутизна спада вспышки."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
a_ = sys.argv
src, out, amb, fl = a_[1], a_[2], float(a_[3]), float(a_[4])
cx, cy, rx, ry = [float(v) for v in a_[5].split(",")]
od = float(a_[6]) if len(a_) > 6 else 0.0
pr = float(a_[7]) if len(a_) > 7 else 0.04
pk = float(a_[8]) if len(a_) > 8 else 0.8
ct = float(a_[9]) if len(a_) > 9 else 0.0
vg = float(a_[10]) if len(a_) > 10 else 0.0
st = float(a_[11]) if len(a_) > 11 else 2.4      # крутизна спада вспышки (больше — резче граница «ближнее/дальнее»)
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
H, W = a.shape[:2]
lin = a ** 2.2
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d2 = ((xx / W - cx) / rx) ** 2 + ((yy / H - cy) / ry) ** 2
flash = 1 / (1 + st * d2 ** 1.4)
L = a.mean(2)
core = np.clip((L - 0.93) / 0.05, 0, 1)
lab, n = nd.label(core > 0.5)                                       # ядро лампы — маленькое пятно, не светлая стена
if n:
    sz = nd.sum(core > 0.5, lab, range(1, n + 1))
    core *= (np.isin(lab, 1 + np.nonzero(sz < W * H * 0.004)[0]) | (core <= 0.5))
pool = nd.gaussian_filter(core, W * pr); pool = np.clip(pool / (pool.max() + 1e-6), 0, 1) ** 0.7   # пятно света лампы
k = amb + fl * flash + (1 - amb) * pk * pool
o = lin * k[..., None]
warm = np.array([1.0, 0.93, 0.80], np.float32)                      # лампы тёплые, тень холоднее
o = o * (1 + (warm - 1) * pool[..., None] * 0.6)
o = o / (1 + 0.18 * o)                                               # мягкое плечо: ближнее яркое, но не выжжено
o = o ** (1 / 2.2)
if ct > 0:
    o = np.clip(o, 0, 1); s = o * o * (3 - 2 * o); o = o * (1 - ct) + s * ct
if vg > 0:
    r = np.sqrt(((xx / W - 0.5) / 0.75) ** 2 + ((yy / H - 0.5) / 0.75) ** 2)
    o = o * (1 - vg * np.clip(r - 0.35, 0, 1) ** 1.5)[..., None]
o = o * (1 - core[..., None]) + a * core[..., None]
if od > 0:   # олива слишком жёлтая → приглушить жёлто-зелёный
    mx = o.max(2); mn = o.min(2); s = (mx - mn) / (mx + 1e-6)
    r_, g, b = o[..., 0], o[..., 1], o[..., 2]
    yel = (g >= b) & (r_ >= b) & (s > 0.25) & (np.abs(r_ - g) < 0.12)
    m = nd.gaussian_filter(yel.astype(np.float32), 2)[..., None] * od
    grey = o.mean(2, keepdims=True); o = o * (1 - m) + (grey + (o - grey) * 0.55) * m
Image.fromarray(np.clip(o * 255, 0, 255).astype(np.uint8)).save(out, quality=94)
