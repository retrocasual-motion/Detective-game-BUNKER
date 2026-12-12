"""Глубина света кодом (бесплатно): кадр комнаты со вспышкой в лоб → свет «по-настоящему».
Вспышка мыльницы гаснет с расстоянием (ближнее светло, дальняя стена тусклая), своё тепло дают лампы комнаты —
пятна вокруг них, углы и верх свода уходят в тень. Глубина — по удалению от точки схода (дальше от неё = ближе к камере).

  python relight_depth.py SRC OUT vpx,vpy  lamp1x,lamp1y,r,k  [lamp2 …]  [--base 0.22] [--flash 0.7]
Пример 24-08 (N3-5, 2000×1500): 1000,760  1240,720,520,1.0  425,340,480,0.8
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

a, opt, it = [], {}, iter(sys.argv[1:])
for x in it:
    if x.startswith("--"): opt[x] = next(it)
    else: a.append(x)
BASE, FL = float(opt.get("--base", 0.22)), float(opt.get("--flash", 0.7))
SRC, OUT = a[0], a[1]
vpx, vpy = map(float, a[2].split(","))
lamps = [tuple(map(float, s.split(","))) for s in a[3:]]

im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32) / 255
H, W, _ = im.shape
lin = im ** 2.2
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# вспышка: «близость» к камере — по удалению от точки схода (центр дальней стены = 0, края кадра и пол у камеры = 1)
fx = np.abs(xx - vpx) / (W / 2)
below = np.clip((yy - vpy) / (H - vpy), 0, 1)
above = np.clip((vpy - yy) / vpy, 0, 1)
near = np.maximum(fx, np.maximum(below, 0.6 * above))
near = np.clip(near, 0, 1) ** float(opt.get("--fexp", 1.6))
near *= 1 - 0.45 * above ** 1.5                                          # свод: вспышка мыльницы почти не достаёт

# лампы: тёплые пятна
pool = np.zeros((H, W), np.float32)
for lx, ly, rad, k in lamps:
    d2 = ((xx - lx) ** 2 + (yy - ly) ** 2) / rad ** 2
    pool += k * 1.0 / (1 + 2.2 * d2 ** 1.1)

warm = np.array([1.10, 0.97, 0.76], np.float32)
neutral = np.array([1.02, 1.0, 0.96], np.float32)
gain = BASE * warm + FL * near[..., None] * neutral + pool[..., None] * warm
out = lin * gain

# ядра ламп и яркие светильники — как были
L = im.mean(2)
core = np.clip((L - 0.80) / 0.12, 0, 1)
core = np.asarray(Image.fromarray((core * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
out = out * (1 - core[..., None]) + lin * core[..., None]

# виньетка и мягкое плечо
v = 1 - 0.35 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.55, 0, 1) ** 1.3
out *= v[..., None]
out = out / (1 + 0.25 * out)
res = np.clip(out, 0, 1) ** (1 / 2.2)
rng = np.random.default_rng(2408)
res = np.clip(res + rng.normal(0, 0.012, res.shape).astype(np.float32) * (1 - res) ** 2, 0, 1)
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(OUT)
print("ok")
