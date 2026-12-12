"""Контраст «чуть-чуть» для принятого кадра (NB3 мелкую подстройку не делает).
Растяжка яркости вокруг средней в гамма-пространстве с мягкими краями; цвет сохраняется (меняется только яркость),
свет ламп и тени не клипуются.  python contrast_touch.py SRC OUT 1.08"""
import sys, numpy as np
from PIL import Image
src, out, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
L = im @ np.array([0.299, 0.587, 0.114], np.float32)
p = float(np.median(L))
L2 = p + (L - p) * k
# мягкие края: у самых тёмных и самых светлых растяжка сходит на нет
w = np.clip(L * (1 - L) * 4, 0, 1) ** 0.5
w = np.where(L > p, w * np.clip((0.82 - L) / 0.2, 0, 1), w)   # светлое у ламп не дотягиваем — без нового пересвета
L2 = L * (1 - w) + L2 * w
res = np.clip(im * (np.clip(L2, 1e-4, 1) / np.clip(L, 1e-4, 1))[..., None], 0, 1)
Image.fromarray((res * 255 + 0.5).astype(np.uint8)).save(out, quality=95)
print(out, "median", round(p, 3), "clip>250:", int((res.max(2) > 250 / 255).sum()), "vs", int((im.max(2) > 250 / 255).sum()))
