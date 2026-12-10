"""Довести оливу стены до эталона (22-08: тон ~38–40°, насыщенность ~0,35) кодом, яркость и фактуру не трогать.
python recolor_wall_olive.py SRC OUT x0,y0,x1,y1 [--hue 40] [--sat 0.34] [--l 0.9] [--minsat 0.07] [--maxl 1.0] [--h0 25] [--h1 70]
Маска: пиксели рамки с оливковым тоном (25–70°) и насыщенностью > 0,07 — белые косяки, серые трубки и металл не трогаются."""
import sys, numpy as np
from PIL import Image, ImageFilter
import colorsys
a = sys.argv; src, out = a[1], a[2]; x0, y0, x1, y1 = map(int, a[3].split(','))
def opt(k, d): return float(a[a.index(k) + 1]) if k in a else d
H, SAT, LK = opt('--hue', 40) / 360, opt('--sat', 0.34), opt('--l', 0.9)
MINS, MAXL, H0, H1 = opt('--minsat', 0.07), opt('--maxl', 1.0), opt('--h0', 25), opt('--h1', 70)
im = Image.open(src).convert('RGB'); A = np.asarray(im).astype(float) / 255
R = A[y0:y1, x0:x1]
mx, mn = R.max(2), R.min(2); l = (mx + mn) / 2; d = mx - mn
s = np.where(d == 0, 0, d / (1 - np.abs(2 * l - 1) + 1e-6))
r, g, b = R[..., 0], R[..., 1], R[..., 2]
h = np.zeros_like(l)
m = d > 0
h = np.where((mx == r) & m, ((g - b) / (d + 1e-9)) % 6, h)
h = np.where((mx == g) & m, (b - r) / (d + 1e-9) + 2, h)
h = np.where((mx == b) & m, (r - g) / (d + 1e-9) + 4, h)
h = h * 60
mask = ((h > H0) & (h < H1) & (s > MINS) & (l < MAXL)).astype(np.uint8) * 255
mk = Image.fromarray(mask).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
mk = np.asarray(mk).astype(float)[..., None] / 255
sm = np.median(s[mask > 0])
ns = np.clip(s / sm * SAT, 0, 0.6); nl = l * LK
def hls2rgb(hh, ll, ss):
    c = (1 - np.abs(2 * ll - 1)) * ss; x = c * (1 - np.abs((hh * 6) % 2 - 1)); mm = ll - c / 2
    return np.stack([c + mm, x + mm, mm * np.ones_like(ll)], -1) if 0 <= hh * 6 < 1 else (np.stack([x + mm, c + mm, mm * np.ones_like(ll)], -1))
N = hls2rgb(H, nl, ns)
A[y0:y1, x0:x1] = R * (1 - mk) + N * mk
Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).save(out)
print('median sat before', round(float(sm), 3), 'pixels', int((mask > 0).sum()))
