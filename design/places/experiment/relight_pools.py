"""Режиссёрский свет плитки без генерации: карта света от известных ламп (пятна со спадом) × изображение в линейном
цвете. Ничего не дорисовывает и не добавляет шума — только спад, тёплые пятна и тёмные углы.
  python relight_pools.py <вход.png> <выход.png> <x,y;x,y;…> [фон=0.38] [сигма_px=430] [пик=1.3] [комната] [лампы x,y;…] [широкий спад=0.35]
комната — менять свет только внутри неё (фон плитки не темнеет); лампы — где сами светильники, если пятна сдвинуты от них."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
src, out, pts = sys.argv[1], sys.argv[2], [tuple(map(float, p.split(','))) for p in sys.argv[3].split(';')]
amb = float(sys.argv[4]) if len(sys.argv) > 4 else 0.38
sig = float(sys.argv[5]) if len(sys.argv) > 5 else 430
amp = float(sys.argv[6]) if len(sys.argv) > 6 else 1.3
wide = float(sys.argv[9]) if len(sys.argv) > 9 else 0.35   # доля широкого спада (меньше — темнее между лампами)
a = np.asarray(Image.open(src).convert('RGB'), np.float32) / 255
lin = a ** 2.2
H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
pool = np.zeros((H, W), np.float32)
for x, y in pts:
    d2 = (xx - x) ** 2 + (yy - y) ** 2
    pool += np.exp(-d2 / (2 * sig ** 2)) + wide * np.exp(-d2 / (2 * (sig * 2.2) ** 2))   # ядро + широкий мягкий спад
pool = pool / pool.max()
Lm = amb + (amp - amb) * pool ** 0.9          # amp — яркость в центре пятна (больше 1 — пятно светлее исходника)
warm = np.stack([np.ones_like(pool), 1 - 0.07 * pool, 1 - 0.16 * pool], 2)          # тепло в пятнах
cool = np.stack([0.96 + 0 * pool, 0.98 + 0 * pool, 1.0 + 0 * pool], 2) * (1 - pool[..., None]) + pool[..., None]
res = lin * Lm[..., None] * warm * cool
# сами лампы не гасить
core = np.zeros((H, W), np.float32)
lamps = [tuple(map(float, p.split(','))) for p in sys.argv[8].split(';')] if len(sys.argv) > 8 else pts
for x, y in lamps: core = np.maximum(core, np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * 45 ** 2)))
res = res * (1 - core[..., None]) + lin * core[..., None]
res = np.clip(res, 0, 1) ** (1 / 2.2)
if len(sys.argv) > 7:
    import tiles, local_eval as le
    from scipy import ndimage
    room = np.asarray(tiles.room_mask(sys.argv[7], le.META[sys.argv[7]], 0.05, size=(W, H)), np.float32) / 255
    room = ndimage.gaussian_filter(room, 6)[..., None]
    res = res * room + a * (1 - room)
Image.fromarray((res * 255).astype(np.uint8)).save(out)
print(out)
