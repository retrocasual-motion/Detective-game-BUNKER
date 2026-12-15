"""Вырезка в рамке Эммы: полоса со сгибом на щите заменяется чистым куском снимка HS-7.
python frame43.py <папка probes/belongings/43>"""
import sys, cv2, numpy as np
D = sys.argv[1]
f = cv2.imread(f'{D}/SV_FR-3.jpg'); s = cv2.imread(f'{D}/SV_HS-7.jpg')[60:1536, 150:2752]
H, W = f.shape[:2]; k = W / 2000
o = cv2.SIFT_create(9000)
k1, d1 = o.detectAndCompute(cv2.resize(cv2.cvtColor(s, 6), None, fx=.4, fy=.4), None)
g = cv2.cvtColor(f, 6); mk = np.zeros_like(g); mk[:, W // 2 + 30:] = 255
k2, d2 = o.detectAndCompute(g, mk)
m = [p for p, q in cv2.BFMatcher().knnMatch(d1, d2, k=2) if p.distance < .75 * q.distance]
M, inl = cv2.findHomography(np.float32([k1[p.queryIdx].pt for p in m]) / .4, np.float32([k2[p.trainIdx].pt for p in m]), cv2.RANSAC, 3)
print(len(m), int(inl.sum()))
c = cv2.warpPerspective(cv2.GaussianBlur(s, (0, 0), 1.2), M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
F = f.astype(np.float32)
x0, x1, y0, y1 = [int(v * k) for v in (1399, 1471, 407, 876)]
L, R = slice(x0 - 26, x0), slice(x1, x1 + 26)
# разница тона слева и справа от полосы, построчно, сглажена по высоте; внутри полосы — плавный переход
sm = lambda a: cv2.GaussianBlur(a.reshape(-1, 1, 3), (0, 0), 14, borderType=cv2.BORDER_REPLICATE).reshape(-1, 3)
dl = sm((F[y0:y1, L] - c[y0:y1, L]).mean(1)); dr = sm((F[y0:y1, R] - c[y0:y1, R]).mean(1))
t = np.linspace(0, 1, x1 - x0)[None, :, None]
new = c[y0:y1, x0:x1] + dl[:, None] * (1 - t) + dr[:, None] * t
new += np.random.default_rng(3).normal(0, F[y0:y0 + 60, L].std(axis=(0, 1)).mean() * .25, new.shape[:2])[..., None]
xs = np.arange(x1 - x0); ys = np.arange(y1 - y0)
wx = np.clip(np.minimum(xs, xs[::-1]) / 10, 0, 1)[None, :, None]
# край бумаги: сверху и снизу берём соседний чистый край, а не снимок
e = int(6 * k)
out = F.copy(); out[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - wx) + np.clip(new, 0, 255) * wx
shift = x1 - x0 + int(14 * k)
for a, b in ((y0 - e, y0 + e), (y1 - 2 * e, y1 + int(10 * k))):
    src = F[a:b, x0 - shift:x1 - shift]
    out[a:b, x0:x1] = out[a:b, x0:x1] * (1 - wx) + src * wx
cv2.imwrite(f'{D}/SV_FR-4.jpg', np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
