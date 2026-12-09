"""Вклеить в основу только то, что правка заметно изменила (маска по разнице, расширенная и размытая)."""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
base, ed, out = sys.argv[1:4]; thr = float(sys.argv[4]) if len(sys.argv) > 4 else 28
B = Image.open(base).convert('RGB'); E = Image.open(ed).convert('RGB').resize(B.size, Image.LANCZOS)
b = np.asarray(B, np.float32); e = np.asarray(E, np.float32)
d = np.abs(ndimage.gaussian_filter(b, (6, 6, 0)) - ndimage.gaussian_filter(e, (6, 6, 0))).max(2)
m = d > thr
m = ndimage.binary_opening(m, iterations=3)
lab, n = ndimage.label(m); sizes = ndimage.sum(m, lab, range(1, n + 1))
keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 1500])
keep = ndimage.binary_dilation(keep, iterations=18); keep = ndimage.binary_fill_holes(keep)
M = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
Image.composite(E, B, M).save(out)
print(out, 'share', round(float(keep.mean()), 3), 'blobs', int((sizes > 1500).sum()))
M.save(out.replace('.png', '_mask.png'))
