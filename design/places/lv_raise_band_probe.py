"""Проба: в медкабинете (принятый 39-1) цветная панель поднимается до 1,5 м. Кодом, бесплатно.
Стена между 1,5 м и прежним верхом панели перекрашивается в цвет зоны (свет и фактура стены сохраняются),
три полосы переезжают наверх, на их старое место — краска панели. Кушетка и монитор не трогаются."""
import sys
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
H, W, _ = im.shape
out = im.copy()
lerp = lambda x, x0, x1, a, b: a + (b - a) * (x - x0) / (x1 - x0)

def lines(x):
    """верх полос, низ полос, линия пола — по замеру кадра (левая стена — перспектива, задняя — ровно)"""
    if x < 810:
        return lerp(x, 0, 810, 964, 805), lerp(x, 0, 810, 1084, 842), lerp(x, 0, 810, 1824, 1080)
    if x < 1630:
        return 805.0, 842.0, 1080.0
    return lerp(x, 1630, 1700, 805, 820), lerp(x, 1630, 1700, 842, 860), lerp(x, 1630, 1700, 1080, 1110)
H_TOP = 0.97                                   # высота верха полос сейчас, м (стена до свода 2,3 м по кадру)

# цвет панели относительно стены — по чистому участку задней стены
wall_ref = im[770:798, 860:1060].reshape(-1, 3).mean(0)
teal_ref = im[846:880, 860:960].reshape(-1, 3).mean(0)
ratio = teal_ref / wall_ref

couch = lambda x, y: 495 <= x <= 990 and y >= lerp(x, 502, 978, 1063, 885) - 4
monitor = lambda x, y: 1200 <= x <= 1305 and y >= 788
X1 = 1656                                       # правее — шкаф со стеклом и дверь: не трогаем
for x in range(0, X1):
    bt, bb, fl = lines(x)
    s = int(round(bb - bt)); bt = int(round(bt)); bb = bt + s
    y15 = int(round(fl - 1.5 / H_TOP * (fl - bt)))
    # 1) стена [y15, bt) → краска панели (свет и фактура стены сохраняются)
    seg = im[y15:bt, x] * ratio
    out[y15:bt, x] = seg
    # 2) старые полосы [bt, bb) → краска панели: отражение только что перекрашенной стены над ними
    fill = out[bt - s:bt, x][::-1]
    for i in range(s):
        if not (couch(x, bt + i) or monitor(x, bt + i)):
            out[bt + i, x] = fill[i]
    # 3) полосы — наверх, к новому верху панели
    xs = x - 130 if 1185 <= x <= 1315 else x     # над монитором полосы — с соседнего столбца
    bt2 = int(round(lines(xs)[0]))
    out[y15:y15 + s, x] = im[bt2:bt2 + s, xs]
    out[y15 - 2:y15, x] *= 0.9                  # кромка краски
# шов со старой краской: подогнать новый участок по столбцу к старой панели под ним (плавно, сверху вниз)
gains = np.full((X1, 3), np.nan)
for x in range(0, X1):
    bt, bb, fl = lines(x); bb = int(round(bb))
    if x >= 1495 or any(couch(x, y) or monitor(x, y) for y in (bb + 2, bb + 18)): continue   # под полосой справа — копир: не мерим
    gains[x] = im[bb + 3:bb + 18, x].mean(0) / np.maximum(1, out[bb - 14:bb - 2, x].mean(0))
xs_ok = np.where(~np.isnan(gains[:, 0]))[0]
for c in range(3):
    g = np.interp(np.arange(X1), xs_ok, gains[xs_ok, c])
    k = 61; g = np.convolve(np.pad(g, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
    gains[:, c] = g
for x in range(0, X1):
    bt, bb, fl = lines(x); s = int(round(bb - bt)); bt = int(round(bt)); bb = bt + s
    y15 = int(round(fl - 1.5 / H_TOP * (fl - bt)))
    a, b = y15 + s, bb
    t = np.linspace(0, 1, b - a)[:, None]
    mask = np.array([not (couch(x, y) or monitor(x, y)) for y in range(a, b)])[:, None]
    out[a:b, x] = np.where(mask, out[a:b, x] * (1 + (gains[x] - 1) * t), out[a:b, x])
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
print("ok", ratio.round(3))
