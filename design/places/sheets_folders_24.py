"""Листы в папках A-11 и A-29 (24-09, 24-08): три отдельных листа вместо ровной белой полосы. После tone_folders_24.py.
python sheets_folders_24.py 09|08 SRC OUT"""
import sys, numpy as np, cv2
from scipy import ndimage as nd
mode, src, out = sys.argv[1:4]
P = {"09": dict(box=(1185, 1425, 1815, 1525), old=(1194, 1456.5, 1800),
        F=[(1202.5, 1515), (1207, 1505), (1212, 1494), (1218, 1489.5), (1390, 1485.5), (1400, 1483.5), (1406, 1477), (1410, 1467), (1416, 1461.5), (1426, 1459.5), (1600, 1453.8), (1806, 1451.5)],
        S=[[(1205.5, 1460), (1793, 1437.5)], [(1201.8, 1467.5), (1787, 1442.6)], [(1207.5, 1475.5), (1779, 1447.2)]], low=1512, sig=2.0, sh=.42, paper=(184, 172, 166), lab=1456, blur=.55,
        strip=(1120, 1300, 1150, 1640, (.36, .70))),
     "08": dict(box=(404, 1285, 572, 1342), old=(408.5, 1311, 566),
        F=[(415.4, 1342), (415.6, 1337), (418, 1330), (422, 1324.6), (464, 1320.4), (468.6, 1318.6), (471, 1313), (474, 1310), (525, 1303.6), (566, 1298)],
        S=[[(411.6, 1312.6), (561, 1293.8)], [(410.2, 1316.1), (559, 1297)], [(412.8, 1319.4), (555, 1301.5)]], low=1345, sig=1.0, sh=.40, paper=(140, 126, 117), lab=1310.5, blur=.6,
        strip=(404, 1340, 420, 1500, (.5,)))}[mode]
I = cv2.imread(src).astype(np.float32); x0, y0, x1, y1 = P["box"]; h, w = y1 - y0, x1 - x0; r = I[y0:y1, x0:x1].copy()
k = 6; T = lambda pts: np.int32(np.round((np.array(pts) - (x0, y0)) * k))
def mask(pts):
    m = np.zeros((h * k, w * k), np.uint8); cv2.fillPoly(m, [T(pts)], 255); return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
rng = np.random.default_rng(8); fx = np.array([p[0] for p in P["F"]]); fy = np.array([p[1] for p in P["F"]])
X = np.arange(x0, x1); F = np.interp(X, fx, fy)
front = mask(P["F"] + [(x1, P["F"][-1][1]), (x1, y1 + 5), (P["F"][0][0], y1 + 5)])
rgb = np.float32(P["paper"])[::-1]
# 1. старая полоса -> картон задней створки
Y = np.arange(y0, y1)[:, None] + .5; lab = np.interp(X, [x0, 1386 if mode == "09" else 461], [P["lab"], P["lab"] - 3.6])
ox0, oy0, ox1 = P["old"]; (ax, ay), (bx, by) = P["S"][0]
top = np.where(X < (1388 if mode == "09" else 462), lab, np.minimum(ay + (by - ay) * (X - ax) / (bx - ax), np.interp(X, fx, fy)) - (3 if mode == "09" else 2))
zone = ((Y > top) & (X >= ox0) & (X <= ox1)).astype(np.float32); zone = cv2.GaussianBlur(zone, (0, 0), .4) * (1 - front)
ref = np.stack([nd.gaussian_filter1d(r[int(np.clip(t - y0 - 2, 0, h - 1)), :, 0] * 0 + 1, 1) for t in [top[0]]], 0)
leaf = np.zeros((w, 3), np.float32)
for i in range(w):
    j = int(np.clip(top[i] - y0 - 1, 1, h - 2)); leaf[i] = r[max(j - 3, 0):j, i].mean(0)
good = (leaf[:, 1] > leaf[:, 2] + 3); leaf = np.stack([np.interp(X, X[good], leaf[good, c]) for c in range(3)], -1); leaf = nd.gaussian_filter1d(leaf, 25, axis=0)
g = nd.gaussian_filter(rng.standard_normal((h, w)), .7); g = (g / g.std())[..., None] * 1.5
r = r * (1 - zone[..., None]) + (leaf[None] + g) * zone[..., None]
# 2. три листа, каждый со своим краем и тенью на то, что за ним
inside = np.clip(cv2.GaussianBlur(((X >= ox0 - 2) & (Y > top - (0 if mode == "09" else 0))).astype(np.float32) * np.ones((h, 1), np.float32), (0, 0), .4), 0, 1) * (1 - front)
tone = [np.float32([.90, .915, .925]), np.float32([.955, .955, .95]), np.float32([1.0, 1.0, 1.0])]      # B, G, R: задний чуть желтее
for ((ax, ay), (bx, by)), t in zip(P["S"], tone):
    wob = [(ax + (bx - ax) * u, ay + (by - ay) * u + (.35 if mode == "09" else .12) * np.sin(u * 9 + ax)) for u in np.linspace(0, 1, 40)]
    m = cv2.GaussianBlur(mask(wob + [(bx + 1.5, by + 80), (ax + 1.2, P["low"] + 30)]), (0, 0), P["blur"])
    s = cv2.GaussianBlur(m, (0, 0), P["sig"]); r *= (1 - P["sh"] * np.clip(s * 1.5, 0, 1) * (1 - m) * inside)[..., None]
    edge = np.clip(m - nd.shift(m, (1.3, .5), order=1), 0, 1)[..., None]                                  # свет на кромке
    f = nd.gaussian_filter(rng.standard_normal((h, w)), (.8, 2.5)); f = (f / f.std())[..., None] * .9
    a = (m * inside)[..., None]; r = r * (1 - a) + (rgb * t * (1 + .07 * edge) + f + g * .6) * a
s = cv2.GaussianBlur(front, (0, 0), P["sig"] * 1.1); r *= (1 - .34 * np.clip(s * 1.5, 0, 1) * (1 - front) * (Y > top - 1))[..., None]   # тень передней створки
I[y0:y1, x0:x1] = r
# 3. узкая полоса сбоку: линии между листами
sx0, sy0, sx1, sy1, cuts = P["strip"]; q = I[sy0:sy1, sx0:sx1]; white = (q[..., 2] - q[..., 1] > -1) & (q[..., 1] > (95 if mode == "09" else 80))
L, R = [], []
for row in white:
    i = np.flatnonzero(row); L.append(i[0] if len(i) > 2 else np.nan); R.append(i[-1] + 1 if len(i) > 2 else np.nan)
L, R = np.array(L), np.array(R); ok = (R - L) >= (4 if mode == "09" else 3); n = np.arange(len(L))
if ok.sum() > 20:
    L = nd.median_filter(np.interp(n, n[ok], L[ok]), 31); R = nd.median_filter(np.interp(n, n[ok], R[ok]), 31); xx = np.arange(sx1 - sx0)[None] + .5
    for c in cuts:
        pos = (L + (R - L) * c + .35 * np.sin(n / 60 + c * 9))[:, None]; d = np.exp(-((xx - pos) / (.75 if mode == "09" else .6)) ** 2) * nd.gaussian_filter1d(ok.astype(float), 6)[:, None]
        q *= (1 - .36 * nd.gaussian_filter1d(d, 1.5, axis=0))[..., None]
if mode == "09":                                  # остаток прежней дуги на язычке A-23
    col = np.median(I[1324:1339, 1686:1716], axis=1, keepdims=True); p = col + (I[1324:1339, 1596:1678] * 0 + rng.standard_normal((15, 82, 1)) * 1.4)
    q = I[1324:1339, 1596:1678].copy(); m = np.zeros(q.shape[:2], np.float32); m[2:-2, 5:-5] = 1
    m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]; I[1324:1339, 1596:1678] = q * (1 - m) + p * m
cv2.imwrite(out, I.clip(0, 255).round().astype(np.uint8))
