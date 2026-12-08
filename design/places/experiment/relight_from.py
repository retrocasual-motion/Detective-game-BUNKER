"""Свет пола — из правки, фактура — из основы. Нужен, когда правкой убрана лишняя лампа: вклейка участка оставляет на полу
тёмное пятно (вокруг — ореол старой лампы). Здесь весь пол комнаты получает низкочастотную яркость правки
(sigma ~60 px), а мелкая фактура и предметы остаются из основы; вне пола — как в основе (или как во вклейке).
  python relight_from.py <основа.png> <правка.png> <комната> <выход.png> [sigma=60] [отступ_м=0.1] [вне_пола.png]
вне_пола — откуда брать всё, что не пол (обычно вклейка diff_paste с убранными лампами); без него — из основы."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy import ndimage
import tiles, local_eval as le

bp, ep, name, out = sys.argv[1:5]
sig = float(sys.argv[5]) if len(sys.argv) > 5 else 60
inset = float(sys.argv[6]) if len(sys.argv) > 6 else 0.1
b = np.asarray(Image.open(bp).convert('RGB'), np.float32)
e = np.asarray(Image.open(ep).convert('RGB').resize((b.shape[1], b.shape[0])), np.float32)
H, W = b.shape[:2]
fl = np.asarray(tiles.room_mask(name, le.META[name], 0, size=(W, H))) > 0
fl = ndimage.binary_erosion(fl, iterations=max(1, int(inset / le.META[name]['w_m'] * W)))
w = ndimage.gaussian_filter(fl.astype(np.float32), 8)


def low(x):   # нормированная свёртка по полу, чтобы стены не подмешивались
    num = np.stack([ndimage.gaussian_filter(x[..., c] * w, sig) for c in range(3)], 2)
    return num / np.maximum(ndimage.gaussian_filter(w, sig), 1e-3)[..., None]


ratio = np.clip(low(e) / np.maximum(low(b), 1.0), 0.6, 1.4)
r = b * (1 + (ratio - 1) * w[..., None])
if len(sys.argv) > 7:
    o = np.asarray(Image.open(sys.argv[7]).convert('RGB'), np.float32)
    r = r * w[..., None] + o * (1 - w[..., None])
Image.fromarray(np.clip(r, 0, 255).astype(np.uint8)).save(out)
print(out)
