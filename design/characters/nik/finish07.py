# Video 07, medium shot: NK_IS_M_4 + the re-photographed head NK_face07_1 + the tattoo + the wall colour of the plate + grain. Run from the repo root.
import cv2, numpy as np
from tattoo import put
C = "E:/Projects/bunker-media/references/"; D = C + "characters/nik/interview_m_v1/"; rng = np.random.default_rng(7)
im = cv2.imread(D + "NK_IS_M_4.png"); HH, WW = im.shape[:2]; K = WW / 1920
# 1. the head. Points are measured on an 859 px view of the crop (800,100)-(1130,430).
x0, y0, n = int(800 * K), int(100 * K), int(430 * K) - int(100 * K); u = n / 859
o = im[y0:y0 + n, x0:x0 + n].astype(np.float32); g = cv2.imread(D + "NK_face07_1.png").astype(np.float32); v = g.shape[0] / 859
s = .985; e0, e1 = np.array([422, 449.5]) * u, np.array([421.5, 425]) * v; a = s * u / v; M = np.array([[a, 0, e0[0] - a * e1[0]], [0, a, e0[1] - a * e1[1]]], np.float32)
g = cv2.warpAffine(g, M, (n, n), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
P = lambda *p: cv2.fillPoly(np.zeros((n, n), np.uint8), [(np.array(p) * u).astype(np.int32)], 1).astype(np.float32)
wall = P((0, 0), (859, 0), (859, 600), (720, 600), (720, 300), (660, 90), (440, 5), (200, 90), (140, 300), (140, 600), (0, 640)); B = lambda z: cv2.GaussianBlur(cv2.resize(z, (236, 236), interpolation=cv2.INTER_AREA), (0, 0), 45)
g *= cv2.resize(B(o * wall[..., None]) / (B(g * wall[..., None]) + 1e-6), (n, n), interpolation=cv2.INTER_CUBIC)
m = cv2.GaussianBlur(P((50, 45), (430, 8), (800, 45), (800, 600), (700, 625), (634, 622), (606, 690), (585, 745), (530, 815), (432, 846), (340, 818), (284, 752), (262, 695), (240, 628), (150, 625), (50, 640)), (0, 0), 7 * u)[..., None]
im[y0:y0 + n, x0:x0 + n] = np.clip(o * (1 - m) + g * m, 0, 255)
# 2. the stray strap behind the left sleeve -> wall from the right
q = lambda x, y: ((780 + x / 2.865) * K, (680 + y / 2.865) * K)
t = np.zeros((HH, WW), np.uint8); cv2.fillPoly(t, [np.array([q(*p) for p in ((1282, 428), (1395, 452), (1392, 498), (1352, 499), (1322, 474), (1296, 453), (1276, 444))], np.int32)], 255)
w = cv2.GaussianBlur(t.astype(np.float32) / 255, (0, 0), 3)[..., None]; im = np.clip(im * (1 - w) + np.roll(im, -int(60 * K), 1) * w, 0, 255).astype(np.uint8)
# 3. wall colour of the plate; the person gets a half of it
f = im.astype(np.float32); pl = cv2.resize(cv2.imread(C + "locations/interview_set/v1/IS_M_window_empty.png"), (WW, HH)).astype(np.float32)
patch = lambda z: np.stack([z[int(b * HH):int((b + .2) * HH), int(x * WW):int((x + .1) * WW)].reshape(-1, 3).mean(0) for x, b in ((.03, .05), (.87, .05), (.87, .35), (.75, .1))])
gain = (patch(pl) / patch(f)).mean(0); print("gains BGR", gain.round(3))
sm = cv2.resize(im, (1920, 1072), interpolation=cv2.INTER_AREA); gc = np.full(sm.shape[:2], cv2.GC_PR_BGD, np.uint8)
gc[:, :560] = cv2.GC_BGD; gc[:, 1370:] = cv2.GC_BGD; gc[:80] = cv2.GC_BGD; cv2.ellipse(gc, (962, 265), (85, 135), 0, 0, 360, cv2.GC_FGD, -1)
cv2.fillPoly(gc, [np.array([(900, 420), (1030, 420), (1170, 450), (1220, 760), (1280, 900), (1290, 1071), (640, 1071), (650, 900), (710, 760), (770, 450)], np.int32)], cv2.GC_FGD)
cv2.grabCut(sm, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
w = cv2.resize(cv2.GaussianBlur(((gc == 0) | (gc == 2)).astype(np.float32), (0, 0), 2), (WW, HH))[..., None]; f *= 1 + (gain - 1) * (w + (1 - w) * .5)
# 4. the tattoo and grain
f = put(np.clip(f, 0, 255), 1142 * K, 841 * K, 58 * K, 50, .95).astype(np.float32); 
# 5. two identity discs on the chain (NT07-2 over the crop _chest.png = (870,400)-(1070,600)); two specks on the wall
q = [int(400 * K), int(600 * K), int(870 * K), int(1070 * K)]; o = f[q[0]:q[1], q[2]:q[3]]; n = o.shape[0]; e = n / 640
g = cv2.resize(cv2.imread(D + "NT07-2.png"), (o.shape[1], n), interpolation=cv2.INTER_AREA).astype(np.float32)
c = cv2.resize(cv2.imread(D + "_chest.png"), (o.shape[1], n)); G = lambda z: cv2.cvtColor(np.clip(z, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
m = np.zeros((n, o.shape[1]), np.uint8); L = lambda a, b, t: cv2.line(m, (int(a[0] * e), int(a[1] * e)), (int(b[0] * e), int(b[1] * e)), 255, int(t * e))
L((110, 70), (185, 235), 44); L((185, 235), (290, 425), 40); L((518, 60), (455, 215), 44); L((455, 215), (335, 425), 40); cv2.ellipse(m, (int(318 * e), int(466 * e)), (int(92 * e), int(76 * e)), 0, 0, 360, 255, -1)
A = np.eye(2, 3, dtype=np.float32); cc, A = cv2.findTransformECC(G(c), G(g), A, cv2.MOTION_AFFINE, (3, 200, 1e-6), 255 - cv2.dilate(m, np.ones((25, 25))), 5); print("discs ecc", round(cc, 4))
g = cv2.warpAffine(g, A, (o.shape[1], n), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
ok = (m == 0).astype(np.float32)[..., None]; N = lambda z: cv2.GaussianBlur(z * ok, (0, 0), 22 * e); g *= (N(o) + 1) / (N(g) + 1)
w = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 5 * e)[..., None]; o[:] = o * (1 - w) + g * w
m = np.zeros((HH, WW), np.uint8); [cv2.circle(m, (int(x * K), int(y * K)), int(6 * K), 255, -1) for x, y in ((62, 65), (683, 127))]
w = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2 * K)[..., None]; f = f * (1 - w) + np.roll(f, -int(25 * K), 1) * w
f += cv2.GaussianBlur(rng.normal(0, 1, (HH, WW)).astype(np.float32), (0, 0), 1.3)[..., None] * 4
out = np.clip(f + .5, 0, 255).astype(np.uint8); cv2.imwrite(D + "NK_IS_M_v1.png", out); sm = cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA); cv2.imwrite(D + "NK_IS_M_v1_1080.png", sm)
R = ".preview/nik_tattoo/"; cv2.imwrite(R + "_w.jpg", sm); cv2.imwrite(R + "_f.jpg", out[int(80 * K):int(460 * K), int(770 * K):int(1150 * K)]); cv2.imwrite(R + "_n.jpg", out[int(380 * K):int(620 * K), int(840 * K):int(1100 * K)]); cv2.imwrite(R + "_m.jpg", out[int(680 * K):int(1060 * K), int(780 * K):int(1330 * K)])
