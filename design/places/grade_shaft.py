"""Свет шахты (LT) для черновиков серии: python grade_shaft.py SRC OUT amb fl cx,cy,rx,ry [olive_desat]
Основа темнее (amb), вспышка — эллипс у ближнего плана (доли кадра), ядра ламп сохраняются, их ореол тоже."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out, amb, fl = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
cx, cy, rx, ry = [float(v) for v in sys.argv[5].split(",")]
od = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
H, W = a.shape[:2]
lin = a ** 2.2
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d2 = ((xx / W - cx) / rx) ** 2 + ((yy / H - cy) / ry) ** 2
flash = 1 / (1 + 2.4 * d2 ** 1.2)
L = a.mean(2)
core = np.clip((L - 0.93) / 0.05, 0, 1)
lab, n = nd.label(core > 0.5)                                       # ядро лампы — маленькое пятно, не светлая стена
if n:
    sz = nd.sum(core > 0.5, lab, range(1, n + 1))
    core *= (np.isin(lab, 1 + np.nonzero(sz < W * H * 0.004)[0]) | (core <= 0.5))
pool = np.clip(nd.gaussian_filter(core, W * 0.04) * 6, 0, 1)      # ореол ламп
k = amb + fl * flash + (1 - amb) * 0.8 * pool
o = lin * k[..., None]
o = o ** (1 / 2.2)
o = o * (1 - core[..., None]) + a * core[..., None]
if od > 0:   # олива слишком жёлтая → приглушить жёлто-зелёный
    import colorsys
    r, g, b = o[..., 0], o[..., 1], o[..., 2]
    mx = o.max(2); mn = o.min(2); s = (mx - mn) / (mx + 1e-6)
    yel = (g >= b) & (r >= b) & (s > 0.25) & (np.abs(r - g) < 0.12)
    m = nd.gaussian_filter(yel.astype(np.float32), 2)[..., None] * od
    grey = o.mean(2, keepdims=True); o = o * (1 - m) + (grey + (o - grey) * 0.55) * m
Image.fromarray(np.clip(o * 255, 0, 255).astype(np.uint8)).save(out, quality=94)
