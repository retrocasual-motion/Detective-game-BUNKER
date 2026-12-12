# 22-02 «средний свет»: python grade_mid_22-02.py SRC OUT [основа] [вспышка] [cx,cy,rx,ry]  — M1: 0.24 0.78; M2: 0.15 1.0 1500,1400,860,600
"""22-02: «средний свет» — тёплая ламповая основа темнее, мягкая вспышка бюро только на ближней площадке."""
import sys
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
P = dict(amb=float(sys.argv[3]) if len(sys.argv) > 3 else 0.30,   # линейный множитель основы
         fl=float(sys.argv[4]) if len(sys.argv) > 4 else 0.62)    # сила вспышки
im = Image.open(SRC).convert("RGB")
W, H = im.size
a = np.asarray(im).astype(np.float32) / 255.0
lin = a ** 2.2

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# лампы шахты: ядро сохраняем, вокруг — свой спад света (стены у ламп светлее)
L = a.mean(2)
t = np.clip((L - 0.80) / 0.15, 0, 1)
core = t * t * (3 - 2 * t)            # только сами светящиеся плафоны, без расползания
LAMPS = [(60, 165, 480), (660, 500, 330)]          # (x, y, радиус) в полном кадре
lamp_pool = np.zeros((H, W), np.float32)
for lx, ly, r in LAMPS:
    d2 = ((xx - lx) ** 2 + (yy - ly) ** 2) / r ** 2
    lamp_pool += 1.0 / (1.0 + 2.2 * d2)
lamp_pool = np.clip(lamp_pool, 0, 1)

# вспышка: ближе к камере — ярче (низ и центр площадки), спад в шахту
cx, cy, rx, ry = [float(v) for v in (sys.argv[5] if len(sys.argv) > 5 else "1500,1380,1000,700").split(",")]
d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
flash = 1.0 / (1.0 + 2.6 * d2 ** 1.15)
# шахта вниз по маршу (левая середина) — далеко, вспышка туда почти не достаёт
sh = np.exp(-(((xx - 760) / 360) ** 2 + ((yy - 1080) / 300) ** 2))
flash *= (1 - 0.75 * sh)

amb = P["amb"] * (1 + 0.9 * lamp_pool)
amb *= (1 - 0.45 * sh)
# тёплая основа (лампы накаливания/тёплые ЛЛ), вспышка почти нейтральная
warm = np.array([1.10, 0.98, 0.74], np.float32)
neut = np.array([1.02, 1.00, 0.95], np.float32)
gain = amb[..., None] * warm + (P["fl"] * flash)[..., None] * neut

out = lin * gain
# ядра ламп — как были
out = out * (1 - core[..., None]) + lin * core[..., None]

# мягкая виньетка объектива
r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
out *= (1 - 0.30 * np.clip(r2 - 0.25, 0, None))[..., None]

res = np.clip(out, 0, 1) ** (1 / 2.2)
# лёгкое зерно, чтобы тени не были «пластиковыми»
rng = np.random.default_rng(2202)
res = np.clip(res + rng.normal(0, 0.006, res.shape).astype(np.float32), 0, 1)
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(OUT)
o = (res * 255)
print("mean", round(o.mean(), 1), "rgb", o.reshape(-1, 3).mean(0).round(1),
      "rows", [round(o[int(f * H):int((f + .33) * H)].mean(), 1) for f in (0, .33, .66)])
