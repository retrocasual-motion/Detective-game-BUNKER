# The fire engine nearer and standing free: the parked car at its bumper and the car by the rail are taken out of the picture.
# python newspaper5.py put RX-3 -> RH_newspaper_v5.png
import sys
import cv2, numpy as np
B = "E:/Projects/bunker-media/references/characters/richard/steps_v3/"; k = 4992 / 1800
o = cv2.imread(B + "RH_newspaper_v3.png").astype(np.float32); s = cv2.imread(B + sys.argv[2] + ".png"); q = s.shape[1] / 1500
# the clean plate: the white car by the wall and the near car by the rail are taken out (all in 1800-wide px), low frequencies from the neighbours + new grain
def patch(o, x0, y0, x1, y1, fx, fy, e=5):
    X, Y = np.meshgrid(np.arange(round(x0 * k), round(x1 * k)), np.arange(round(y0 * k), round(y1 * k))); u, v = X / k, Y / k
    f = cv2.remap(cv2.GaussianBlur(o, (0, 0), 5), np.float32(fx(u, v) * k), np.float32(fy(u, v) * k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f += (cv2.GaussianBlur(np.random.default_rng(int(x0)).normal(0, 11, u.shape).astype(np.float32), (0, 0), 1.3) * GR)[..., None]
    w = np.clip(np.minimum(np.minimum(u - x0, v - y0), y1 - v) / e, 0, 1)[..., None]; s = np.s_[Y[0, 0]:Y[-1, 0] + 1, X[0, 0]:X[0, -1] + 1]
    o[s] = o[s] * (1 - w) + f * w
GR = 2.6; A = o.copy()
patch(o, 425, 488, 566, 592, lambda x, y: x - 14 * (x > 545), lambda x, y: 2 * 490 - y)                       # the wall, mirrored down
patch(o, 425, 584, 566, 668, lambda x, y: x - 130, lambda x, y: 655 + (y - 584) * .8, 14)                       # the ground at its foot
# the near car: its outline is filled along the white line, the tone is led in from the edges (membrane), so there is no seam
a0, b0, a1, b1 = [round(z * k) for z in (470, 690, 566, 945)]; X, Y = np.meshgrid(np.arange(a0, a1), np.arange(b0, b1)); u, v = np.float32(X / k), np.float32(Y / k)
lo = cv2.GaussianBlur(o, (0, 0), 5); g_ = lambda x, y: cv2.remap(lo, np.float32(x * k), np.float32(y * k), cv2.INTER_LINEAR)
t = np.clip((v - 845) / 23, 0, 1)[..., None]; f = g_(u - 75, np.minimum(v + 60, 925)) * (1 - t) + g_(440 + (u - 491) * .7, 900 + (v - 860) * .35) * t
hole = cv2.fillPoly(np.zeros(u.shape, np.uint8), [np.int32([(x * k - a0, y * k - b0) for x, y in ((516, 709), (534, 701), (575, 700), (575, 931), (545, 930), (500, 927), (488, 910), (484, 840), (490, 803), (506, 768))])], 255)
d = cv2.resize(lo[b0:b1, a0:a1] - f, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); n = cv2.resize(hole, d.shape[1::-1], interpolation=cv2.INTER_AREA) > 0; n[:, round((557 * k - a0) / 8):] = True
d[n] = d[~n].mean(0)
for _ in range(4000): d[n] = cv2.blur(cv2.copyMakeBorder(d, 1, 1, 1, 1, cv2.BORDER_REPLICATE), (3, 3))[1:-1, 1:-1][n]
f += cv2.resize(d, u.shape[::-1], interpolation=cv2.INTER_CUBIC) + (cv2.GaussianBlur(np.random.default_rng(9).normal(0, 11, u.shape).astype(np.float32), (0, 0), 1.3) * GR)[..., None]
w = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 7)[..., None]; w[:, round(556 * k - a0):] = np.where(hole[:, round(556 * k - a0):, None] > 0, 1, w[:, round(556 * k - a0):])
o[b0:b1, a0:a1] = o[b0:b1, a0:a1] * (1 - w) + f * w
E_ = [(5000 / k, -9), (556.5, -9), (556.5, 380), (557.2, 420), (560, 720), (562.7, 930), (563, 1209), (5000 / k, 1209)]
rm = cv2.GaussianBlur(cv2.fillPoly(np.zeros(o.shape[:2], np.uint8), [np.int32([(x * k, y * k) for x, y in E_])], 255).astype(np.float32) / 255, (0, 0), 1.5)[..., None]
o = A * rm + o * (1 - rm)
Z, RX, GY = .445, 506, 720  # 1800-wide picture px per 1500-wide source px; the bumper; the ground under the front wheel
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
for l in (((-8, 474), (172, 713), (325, 893)), ((-8, 735), (280, 1020))): cv2.polylines(rail, [np.int32([(x * k, y * k) for x, y in l])], False, 255, round(22 * k))
rail[rm[..., 0] > .5] = 255; w = (1 - cv2.GaussianBlur(rail.astype(np.float32) / 255, (0, 0), 2))[..., None]
gr = (cv2.GaussianBlur(np.random.default_rng(3).normal(0, 11, a.shape).astype(np.float32), (0, 0), 1.3) * 1.7)[..., None]
r = o * (1 - sh) + (o * .1 + 8 + gr * .6) * sh; r = r * (1 - a[..., None]) + (f[..., None] + gr) * a[..., None]; r = np.uint8(np.clip(o * (1 - w) + r * w + .5, 0, 255))
cv2.imwrite(B + "RH_newspaper_v5.png", r); cv2.imwrite(".preview/rost/n2.jpg", cv2.resize(r, (1800, 1200), interpolation=cv2.INTER_AREA), [1, 94]); cv2.imwrite(".preview/rost/n3.jpg", cv2.resize(r[1000:2700, :1750], (1400, 1360)))
