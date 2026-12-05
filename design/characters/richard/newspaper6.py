# The fire engine nearer, all the parked cars stay: it stands in the lane in front of their row.
# python newspaper6.py RX-3 [scale bumper_x ground_y] -> RH_newspaper_v6.png
import sys
import cv2, numpy as np
B = "E:/Projects/bunker-media/references/characters/richard/steps_v3/"; k = 4992 / 1800
o = cv2.imread(B + "RH_newspaper_v3.png").astype(np.float32); s = cv2.imread(B + sys.argv[1] + ".png"); q = s.shape[1] / 1500
E_ = [(5000 / k, -9), (556.5, -9), (556.5, 380), (557.2, 420), (560, 720), (562.7, 930), (563, 1209), (5000 / k, 1209)]
rm = cv2.GaussianBlur(cv2.fillPoly(np.zeros(o.shape[:2], np.uint8), [np.int32([(x * k, y * k) for x, y in E_])], 255).astype(np.float32) / 255, (0, 0), 1.5)[..., None]
Z, RX, GY = map(float, sys.argv[2:5] or (.445, 398, 720))  # 1800-wide picture px per 1500-wide source px; the bumper; the ground under the front wheel
U = [(-9, -9), (1509, -9), (1509, 655), (1482, 668), (1482, 735), (1395, 748), (1272, 757), (1230, 757), (1224, 785), (1205, 828), (1165, 862), (1120, 875), (1075, 875), (1030, 858), (985, 820), (958, 775), (942, 848), (900, 835), (905, 775), (742, 766), (640, 775), (540, 805), (240, 815), (140, 806), (50, 800), (30, 828), (-9, 856)]
h = cv2.cvtColor(s, cv2.COLOR_BGR2HSV); green = (abs(h[..., 0].astype(int) - 70) < 22) & (h[..., 1] > 75) & (h[..., 2] > 60)
m = cv2.fillPoly(np.zeros(s.shape[:2], np.uint8), [np.int32([(x * q, y * q) for x, y in U])], 255); m[green] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.uint8(lab == 1 + st[1:, 4].argmax()) * 255; m = cv2.erode(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), np.ones((5, 5), np.uint8))
g = cv2.cvtColor(s, 6).astype(np.float32); S = Z * k / q; M = np.float32([[S, 0, (RX - 1480 * Z) * k], [0, S, (GY - 875 * Z) * k]]); sz = (o.shape[1], o.shape[0])
L = lambda i: cv2.warpAffine(cv2.GaussianBlur(i, (0, 0), max(.45 / S, .1)), M, sz, flags=cv2.INTER_LINEAR)
b = 6.5; a = m.astype(np.float32) / 255; f, a = cv2.GaussianBlur(L(g * a), (0, 0), b), cv2.GaussianBlur(L(a), (0, 0), b); f = f / np.maximum(a, .02) * .83 + 8
sh = cv2.fillPoly(np.zeros(o.shape[:2], np.uint8), [np.int32([((RX + (x - 1480) * Z) * k, (GY + (y - 875) * Z) * k) for x, y in ((-60, 740), (1425, 725), (1370, 820), (1225, 866), (-60, 868))])], 255)
sh = sh.astype(np.float32) / 255; sh = (1 - (1 - cv2.GaussianBlur(sh, (0, 0), 13) * .92) * (1 - cv2.GaussianBlur(sh, (0, 0), 45) * .45))[..., None]
rail = np.zeros(o.shape[:2], np.uint8)
for l in (((172, 713), (325, 893)), ((-8, 735), (280, 1020))): cv2.polylines(rail, [np.int32([(x * k, y * k) for x, y in l])], False, 255, round(20 * k))
P, Q = np.float32((-8, 474)) * k, np.float32((172, 713)) * k; n = (Q - P) / np.hypot(*(Q - P)) @ np.float32([[0, -1], [1, 0]])  # the upper rail by its measured edges
cv2.fillPoly(rail, [np.int32([P + n * 22, Q + n * 22, Q - n * 33, P - n * 53])], 255)
rail[rm[..., 0] > .5] = 255; w = (1 - cv2.GaussianBlur(rail.astype(np.float32) / 255, (0, 0), 2))[..., None]
gr = (cv2.GaussianBlur(np.random.default_rng(3).normal(0, 11, a.shape).astype(np.float32), (0, 0), 1.3) * 1.7)[..., None]
r = o * (1 - sh) + (o * .1 + 8 + gr * .6) * sh; r = r * (1 - a[..., None]) + (f[..., None] + gr) * a[..., None]; r = np.uint8(np.clip(o * (1 - w) + r * w + .5, 0, 255))
cv2.imwrite(B + "RH_newspaper_v6.png", r); cv2.imwrite(".preview/rost/n2.jpg", cv2.resize(r, (1800, 1200), interpolation=cv2.INTER_AREA), [1, 94]); cv2.imwrite(".preview/rost/n3.jpg", cv2.resize(r[1000:2700, :1750], (1400, 1360)))
