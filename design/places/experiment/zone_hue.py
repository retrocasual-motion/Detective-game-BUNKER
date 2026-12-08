"""Сдвиг оттенка цвета зоны (только пиксели этого цвета, мягкая маска): генератор уводит оливу в зелень.
  python zone_hue.py <вход.png> <выход.png> <цель_оттенок°=60> [центр_поиска°=65] [ширина°=22]
Остальные цвета (дерево, бетон, вещи) не меняются: вес = близость оттенка к центру × насыщенность."""
import sys, numpy as np
from PIL import Image
src, out = sys.argv[1:3]
tgt = float(sys.argv[3]) if len(sys.argv) > 3 else 60
cen = float(sys.argv[4]) if len(sys.argv) > 4 else 65
wid = float(sys.argv[5]) if len(sys.argv) > 5 else 22
im = Image.open(src).convert("RGB")
hsv = np.asarray(im.convert("HSV"), np.float32)
h = hsv[..., 0] * 360 / 255; s = hsv[..., 1] / 255; v = hsv[..., 2] / 255
d = np.abs((h - cen + 180) % 360 - 180)
w = np.clip(1 - d / wid, 0, 1) * np.clip((s - 0.12) / 0.12, 0, 1) * np.clip((v - 0.08) / 0.1, 0, 1)
a = np.asarray(im).copy()
lo = d < 40   # пиксели около оливы
med = np.median(h[(w > 0.6)]) if (w > 0.6).any() else cen
hsv[..., 0] = ((h + (tgt - med) * w) % 360) * 255 / 360
res = Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")
res = Image.fromarray(np.where((w > 0)[..., None], np.asarray(res), a))
res.save(out); print(out, f"медиана оттенка {med:.0f}° → {tgt:.0f}°, доля {float((w > 0.3).mean()):.3f}")
