"""Тёмный проход в проёме (чек-лист TILES_LOOK 5, п. 1): генерация иногда тянет серый пол комнаты в толщу стены,
и проём читается нишей или светлым коридором. Одна местная правка по плану, не перегенерация:
в прямоугольнике прохода (tiles.door_pass) за линией пола комнаты пиксели «пола» (низкая насыщенность) плавно
уводятся в тёмный [29, 30, 29] — от 55 % у линии стены до 100 % снаружи. Косяки цвета зоны (насыщенные) не трогаются.
  python door_dark.py <вписанная плитка.png> <комната> <выход.png> [inset_m=0]
inset_m > 0 — генерация нарисовала стену в перспективе и за рамой провела срез сплошняком (Склад g1b №2): тогда
и внутри рамы, на inset_m от линии пола в комнату, серый пол уходит в тёмный проход (косяки остаются), а за линией
стены затемняется всё, включая оливковую «заднюю» планку рамы (иначе читается порогом или закрытой нишей).
"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tiles, local_eval as le

src, name, out = sys.argv[1:4]
inset = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
im = Image.open(src).convert("RGB"); W, H = im.size
a = np.asarray(im, np.float32)
meta = le.META[name]
dm = np.zeros((meta["h"], meta["w"]), np.uint8)
for d in tiles.GRAPH["doors"]:
    if name in d["name"].split("|"):
        dm = np.maximum(dm, np.asarray(tiles.door_pass(d, meta, (meta["w"], meta["h"]), name)))
door = np.asarray(Image.fromarray(dm).resize((W, H)), np.float32) > 127
floor = np.asarray(tiles.room_mask(name, meta, 0.02, size=(W, H))) > 0
k = W / meta["w_m"]                                   # px на метр
zone = door & ~floor
dist = ndimage.distance_transform_edt(~floor)         # от линии пола наружу, px
alpha = np.clip(0.55 + 0.45 * dist / (0.35 * k), 0, 1) * zone
mx, mn = a.max(2), a.min(2)
sat = (mx - mn) / (mx + 1)
grey = (sat < 0.16).astype(np.float32)                # пол/бетон, не оливковый косяк
alpha = alpha * grey
if inset > 0:
    from PIL import ImageDraw
    ext = Image.new("L", (meta["w"], meta["h"]), 0)
    for d in tiles.GRAPH["doors"]:
        if name in d["name"].split("|"):
            ImageDraw.Draw(ext).polygon(tiles.door_rect_long(d, inset, meta), fill=255)
    ext = np.asarray(ext.resize((W, H)), np.float32) > 127
    core = np.asarray(tiles.room_mask(name, meta, -0.01, size=(W, H))) > 0
    alpha = np.where(ext & ~core, 1.0, alpha)                         # за линией стены — всё, и планка рамы
    din = ndimage.distance_transform_edt(core)
    alpha = np.where(ext & core & (din < inset * k), np.maximum(alpha, 0.85 * grey), alpha)   # внутри рамы — пол
alpha = ndimage.gaussian_filter(alpha, 1.5)[..., None]
dark = np.array([29, 30, 29], np.float32)
res = a * (1 - alpha) + dark * alpha
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
print(out, f"затемнено px: {(alpha[..., 0] > 0.3).sum()}")
