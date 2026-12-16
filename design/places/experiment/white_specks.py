"""Белые сколы на металле (память: «без белых сколов», износ — тёмный): мелкие светлые точки-царапины на ровных
серых поверхностях заменяются медианой окрестности. Только малые пятна (≤ max_px), только где окрестность — серый
металл (низкая насыщенность, L 90–220), вне ядер ламп (L > 245 крупным пятном) — блики бутылей и решётка ламп целы.
  python white_specks.py <вход.png> <выход.png> [порог=32] [max_px=400] [x0,y0,x1,y1;… — только в этих рамках: ровные плоскости с отступом от кромок]
Рядом — <выход>_specks.jpg: найденные точки красным."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
src, out = sys.argv[1:3]
thr = float(sys.argv[3]) if len(sys.argv) > 3 else 32
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 400
a = np.asarray(Image.open(src).convert('RGB'), np.float32); H, W = a.shape[:2]
L = a.mean(2)
med = np.stack([ndimage.median_filter(a[..., c], 25) for c in range(3)], 2); Lm = med.mean(2)
sat = (med.max(2) - med.min(2)) / (med.max(2) + 1)
lamp = ndimage.binary_dilation(ndimage.binary_opening(L > 245, iterations=2), iterations=60)
sp = (L - Lm > thr) & (sat < 0.12) & (Lm > 90) & (Lm < 220) & ~lamp
if len(sys.argv) > 5:
    box = np.zeros_like(sp)
    for r in sys.argv[5].split(';'):
        x0, y0, x1, y1 = map(int, r.split(',')); box[y0:y1, x0:x1] = True
    sp &= box
lab, n = ndimage.label(ndimage.binary_dilation(sp, iterations=2)); sz = ndimage.sum(np.ones_like(L), lab, range(1, n + 1))
sp = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s <= mx])
m = ndimage.gaussian_filter(ndimage.binary_dilation(sp, iterations=3).astype(np.float32), 1.5)[..., None]
Image.fromarray(np.clip(a * (1 - m) + med * m, 0, 255).astype(np.uint8)).save(out)
ov = a.copy(); ov[ndimage.binary_dilation(sp, iterations=4) & ~sp] = [255, 0, 0]
Image.fromarray(ov.astype(np.uint8)).save(out.rsplit('.', 1)[0] + '_specks.jpg', quality=85)
print(out, 'точек:', int(ndimage.label(sp)[1]))
