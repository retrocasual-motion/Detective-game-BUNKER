"""Обрезка плитки по контуру комнаты: всё дальше стен (полосы соседних коридоров, скала, светлые пятна от генерации)
заменяется ровным тёмным фоном [29, 30, 29] с лёгким шумом 1,2 — как у принятой галереи (TILES_LOOK.md).
  python clip_room.py <вход.png> <комната> <выход.png> [толщина_стен_м=0.47] [перо_px=6] [порог=0]
порог > 0: граница — по нарисованному срезу стен (яркость выше порога внутри расширенного контура, дыры залиты,
берётся связная часть с полом), а не по плану: генерация рисует стены толще и чуть со сдвигом.
Рядом сохраняется <выход>_overlay.jpg — граница обрезки красным, проверить, что срез стен целый."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy import ndimage
import tiles, local_eval as le

src, name, out = sys.argv[1:4]
grow = float(sys.argv[4]) if len(sys.argv) > 4 else 0.47
feather = float(sys.argv[5]) if len(sys.argv) > 5 else 6
a = np.asarray(Image.open(src).convert('RGB'), np.float32)
H, W = a.shape[:2]
m = np.asarray(tiles.room_mask(name, le.META[name], grow, size=(W, H)), np.float32) / 255
thr = float(sys.argv[6]) if len(sys.argv) > 6 else 0
if thr > 0:
    L = ndimage.gaussian_filter(a.mean(2), 2)
    c = (L > thr) & (m > 0.5)
    c = ndimage.binary_closing(c, iterations=6)
    c = ndimage.binary_fill_holes(c | (np.asarray(tiles.room_mask(name, le.META[name], 0.05, size=(W, H))) > 0))
    lab, n = ndimage.label(c); sz = ndimage.sum(c, lab, range(1, n + 1))
    m = (lab == 1 + int(np.argmax(sz))).astype(np.float32)
    # проёмы дверей (по плану, с запасом) — тёмная щель прохода остаётся, а не уходит в фон
    meta = le.META[name]; dm = np.zeros((meta["h"], meta["w"]), np.uint8)
    for d in tiles.GRAPH["doors"]:
        if name in d["name"].split("|"):
            dm = np.maximum(dm, np.asarray(tiles.door_pass(d, meta, (meta["w"], meta["h"]), name)))
    dm = np.asarray(Image.fromarray(dm).resize((W, H)), np.float32) > 127
    big = np.asarray(tiles.room_mask(name, meta, grow, size=(W, H))) > 0
    m = (m > 0.5) | (ndimage.binary_dilation(dm, iterations=int(0.012 * W)) & big)
    m = (ndimage.gaussian_filter(m.astype(np.float32), 0.004 * W) > 0.5).astype(np.float32)   # ровный край без рваных зубцов
ms = ndimage.gaussian_filter(m, feather)[..., None]
rng = np.random.default_rng(7)
bg = np.array([29, 30, 29], np.float32) + rng.normal(0, 1.2, (H, W, 1))
res = a * ms + bg * (1 - ms)
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
edge = (ndimage.binary_dilation(m > 0.5, iterations=3) & ~(m > 0.5))
ov = a.copy(); ov[edge] = [255, 40, 40]
Image.fromarray(ov.astype(np.uint8)).resize((W // 2, H // 2)).save(os.path.splitext(out)[0] + '_overlay.jpg', quality=85)
print(out)
