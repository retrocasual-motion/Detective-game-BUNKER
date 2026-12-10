"""Перекраска по маске в графит (тетива и полоса стяжки 24-05/24-07: по 3D METAL #55585a, как на 22-02 и 24-06).
python recolor_graphite.py SRC MASK.npy OUT [k=0.82] [r,g,b=1.035,0.994,0.963]
Яркость пикселя сохраняется (×k: графит темнее оливковой краски), цвет — как у графитовой балки площадки в том же кадре."""
import sys, numpy as np, cv2
from PIL import Image
src, mf, out = sys.argv[1:4]; k = float(sys.argv[4]) if len(sys.argv) > 4 else 0.82
ch = np.array([float(v) for v in (sys.argv[5] if len(sys.argv) > 5 else '1.035,0.994,0.963').split(',')], np.float32)
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
Y = im @ np.float32([0.299, 0.587, 0.114])
new = (Y * k)[..., None] * ch
m = cv2.GaussianBlur((np.load(mf) > 0).astype(np.float32), (0, 0), 1.5)[..., None]
Image.fromarray(np.clip(im * (1 - m) + new * m, 0, 255).astype(np.uint8)).save(out); print('ok')
