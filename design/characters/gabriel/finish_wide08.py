# Roll 08, wide: GV-2 (legs, shoes, chair legs) + the sharp upper part of GB_IS_M_v1 + the colour of the room plate -> GB_IS_W_v1.
import cv2, numpy as np
O = "E:/Projects/bunker-media/references/characters/gabriel/interview_m_v1/"; L = "E:/Projects/bunker-media/references/locations/interview_set/v1/"; S = (1376, 768)
g = cv2.imread(O + "GV-2.png"); b = cv2.imread(O + "_wide08.png"); p = cv2.imread(L + "IS_wide_empty_1.png"); H, W = g.shape[:2]; d = lambda a: cv2.resize(a, S, interpolation=cv2.INTER_AREA); k = W / S[0]
G = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (8, 8)).apply(cv2.cvtColor(d(a), 6)), (0, 0), 1.5)
m = np.zeros(S[::-1], np.uint8); m[95:505, 285:840] = 255; T = np.eye(2, 3, dtype=np.float32); cc, T = cv2.findTransformECC(G(b), G(g), T, cv2.MOTION_AFFINE, (3, 500, 1e-7), m, 5); print("ecc", round(cc, 4), T.round(4).tolist())
T[:, 2] *= k; g = cv2.warpAffine(g, T, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
w = np.ones(S[::-1], np.float32); w[85:, 130:870] = 0; Z = lambda a, e: cv2.GaussianBlur(a, (0, 0), e); P, Q = [d(a).astype(np.float32) * w[..., None] for a in (p, g)]
f = (Z(P, 30) + 1e-3 * Z(P, 160)) / (Z(Q, 30) + 1e-3 * Z(Q, 160) + 1e-6); o = g.astype(np.float32) * cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
F = 3378 / 1920; u = cv2.resize(cv2.imread(O + "GB_IS_M_v1.png"), (3378, 1885), interpolation=cv2.INTER_AREA).astype(np.float32); t = o[200:2085, 1074:4452]; q = np.zeros((1885, 3378), np.uint8)
for a in ([(165, 250), (240, 140), (370, 140), (440, 250), (440, 420), (555, 520), (575, 820), (520, 900), (490, 1000), (105, 1000), (95, 880), (40, 740), (40, 620), (90, 490), (170, 420)],
          [(850, 200), (880, 90), (1040, 90), (1065, 200), (1060, 360), (1090, 360), (1150, 280), (1275, 290), (1270, 480), (1295, 700), (1290, 760), (1200, 770), (1180, 880), (1240, 985), (750, 985), (755, 900), (690, 760), (685, 620), (735, 440), (860, 360)]): cv2.fillPoly(q, [np.int32(np.float32(a) * F)], 255)
w = Z(q.astype(np.float32) / 255, 9)[..., None]; n = Z(cv2.erode(q, np.ones((61, 61))).astype(np.float32) / 255, 30)[..., None]
h = u * ((Z(t, 45) + 2) / (Z(u, 45) + 2)) * (1 - n) + u * n; o[200:2085, 1074:4452] = t * (1 - w) + h * w
o = np.uint8(np.clip(o + .5, 0, 255))
# the hole in the knee is mended with the denim next to it
x, y = 2276 + 100, 1919 + 110; t = o[y:y + 180, x:x + 170].astype(np.float32); h = o[y:y + 180, x + 95:x + 265].astype(np.float32); m = np.zeros((180, 170), np.uint8); cv2.ellipse(m, (84, 92), (54, 62), 0, 0, 360, 255, -1); w = Z(m.astype(np.float32) / 255, 8)[..., None]
r = cv2.dilate(m, np.ones((31, 31))) > m; h *= t[r].mean(0) / h[r].mean(0); o[y:y + 180, x:x + 170] = np.clip(t * (1 - w) + h * w, 0, 255)
cv2.imwrite(".preview/rost/_b.jpg", o[1919:2319, 2276:2676]); cv2.imwrite(O + "GB_IS_W_v1_1080.png", cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA))
cv2.imwrite(O + "GB_IS_W_v1.png", o); cv2.imwrite(".preview/rost/_a.jpg", cv2.resize(o, (1920, 1072), interpolation=cv2.INTER_AREA), [1, 93])
