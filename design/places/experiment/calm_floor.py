"""Успокоить пол: внутри комнаты (отступ от стен) и вдали от сильных границ (решётка, лампы, трубы) —
низкие частоты (свет) оставить, средние (пятна, рябь) убрать, тонкое зерно оставить слабо."""
import sys, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import tiles, local_eval as le
from PIL import Image
from scipy import ndimage
src, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
inset = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
sig = float(sys.argv[5]) if len(sys.argv) > 5 else 14
m = le.META[name]
im = Image.open(src).convert('RGB'); W, H = im.size
a = np.asarray(im, np.float32)
f, k = tiles.to_px(m); k *= W / m['w']
room = np.asarray(tiles.room_mask(name, m, 0, size=(W, H))) > 0
fl = ndimage.binary_erosion(room, iterations=max(1, int(inset * k)))
L = a.mean(2); Ls = ndimage.gaussian_filter(L, 1.0)
gm = np.hypot(ndimage.sobel(Ls, 0), ndimage.sobel(Ls, 1))
strong = gm > np.percentile(gm[fl], 93)
strong = ndimage.binary_opening(strong, iterations=1)
lab, n = ndimage.label(strong); sz = ndimage.sum(strong, lab, range(1, n + 1))
strong = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 60])          # только заметные детали, не рябь
fine0 = L - ndimage.gaussian_filter(L, 1.2)
E = ndimage.gaussian_filter(fine0 ** 2, 5)
grate = E > max(6.0, np.percentile(E[fl], 88))                                  # решётка, клетки ламп — частая мелочь
grate = ndimage.binary_opening(grate, iterations=2)
detail = ndimage.binary_dilation(strong | grate, iterations=12)
w = (fl & ~detail).astype(np.float32)
lo = np.stack([ndimage.gaussian_filter(a[..., c] * w, sig) for c in range(3)], 2)
nw = ndimage.gaussian_filter(w, sig)[..., None]
lo = lo / np.maximum(nw, 1e-3)
fine = a - np.stack([ndimage.gaussian_filter(a[..., c], 1.2) for c in range(3)], 2)
mid = a - np.stack([ndimage.gaussian_filter(a[..., c], sig) for c in range(3)], 2) - fine
MIDW = float(sys.argv[6]) if len(sys.argv) > 6 else 0.25
new = lo + MIDW * mid + 0.6 * fine
M = ndimage.gaussian_filter(w, 4)[..., None] * (nw > 0.15)
res = a * (1 - M) + new * M
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
print(out, 'floor share', round(float(w.mean()), 3))
