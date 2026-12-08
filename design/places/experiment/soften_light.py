"""Смягчить свет без перерисовки: у яркостей низкой частоты (сглаживание sigma) уменьшается отклонение,
мелкая фактура и сами лампы остаются. Режимы:
  glare <вход> <выход> <x,y;…> [k=0.2] [радиус=330] [T=150]  — блик у ламп: выше порога T яркость сжимается в k раз
  pools <вход> <выход> <комната> [k=0.5] [sigma=60]          — пятна света на полу: отклонение от среднего ×k (рассеяннее)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy import ndimage
mode, src, out = sys.argv[1:4]
a = np.asarray(Image.open(src).convert('RGB'), np.float32)
L = a.mean(2) + 1e-3; H, W = L.shape; yy, xx = np.mgrid[0:H, 0:W]

def protect_cores(L, thr=245, grow=14):
    c = L > thr
    lab, n = ndimage.label(c); sz = ndimage.sum(c, lab, range(1, n + 1))
    c = np.isin(lab, [i + 1 for i, s in enumerate(sz) if 50 < s < 40000])      # лампы — небольшие яркие пятна
    return ndimage.gaussian_filter(ndimage.binary_dilation(c, iterations=grow).astype(np.float32), 6)

if mode == "glare":
    pts = [tuple(map(float, p.split(','))) for p in sys.argv[4].split(';')]
    k = float(sys.argv[5]) if len(sys.argv) > 5 else 0.2
    R = float(sys.argv[6]) if len(sys.argv) > 6 else 330
    T = float(sys.argv[7]) if len(sys.argv) > 7 else 150
    lowc = np.stack([ndimage.gaussian_filter(a[..., c], 25) for c in range(3)], 2)
    lowL = lowc.mean(2) + 1e-3
    tgtL = np.where(lowL > T, T + (lowL - T) * k, lowL)
    reg = np.zeros_like(L)
    for x, y in pts: reg = np.maximum(reg, np.clip((R - np.hypot(xx - x, yy - y)) / 120, 0, 1))
    dome = np.zeros_like(L)
    for x, y in pts: dome = np.maximum(dome, np.clip((75 - np.hypot(xx - x, yy - y)) / 25, 0, 1))   # купол лампы не трогать
    wgt = reg * (1 - dome)
    # цвет блика — как у соседней стали (там, где не пережжено), чтобы не было радужной каймы
    ring = (reg > 0.2) & (lowL > T * 0.75) & (lowL < T * 1.15) & (dome == 0)
    chroma = (lowc[ring] / lowL[ring][:, None]).mean(0) if ring.any() else np.ones(3)
    over = np.clip((lowL - T * 0.8) / (T * 0.4), 0, 1)                    # где блик — цвет стали, ниже — как было
    tgtc = tgtL[..., None] * (chroma[None, None, :] * over[..., None] + (lowc / lowL[..., None]) * (1 - over[..., None]))
    delta = np.stack([ndimage.gaussian_filter(tgtc[..., c] - lowc[..., c], 8) for c in range(3)], 2)
    print('steel chroma', chroma.round(3))
    Image.fromarray(np.clip(a + delta * wgt[..., None], 0, 255).astype(np.uint8)).save(out); print(out); sys.exit()
else:
    import tiles, local_eval as le
    name = sys.argv[4]; k = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
    sig = float(sys.argv[6]) if len(sys.argv) > 6 else 60
    m = le.META[name]
    room = np.asarray(tiles.room_mask(name, m, 0.05, size=(W, H)), np.float32) / 255
    room = ndimage.gaussian_filter(room, 6)
    low = np.maximum(ndimage.gaussian_filter(L * room, sig) / np.maximum(ndimage.gaussian_filter(room, sig), 1e-3), 1.0)
    mean = float((low * room).sum() / room.sum())
    ratio = ndimage.gaussian_filter((mean + (low - mean) * k) / low, 8)
    wgt = room * (1 - protect_cores(L))
r = 1 + (ratio - 1) * wgt
Image.fromarray(np.clip(a * r[..., None], 0, 255).astype(np.uint8)).save(out)
print(out)
