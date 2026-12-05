# Nik, roll 07, medium: the body, the head and the hands are the new 4K photograph RD-3; the chair and the legs are those of the fixed frame (NK_IS_M_v4). Step 1: alignment.
import cv2, numpy as np
O = "E:/Projects/bunker-media/references/characters/nik/"; H, W = 3072, 5504; K = W / 1920
g = cv2.imread(O + "real_v1/RD-3.png"); b = cv2.imread(O + "interview_m_v1/NK_IS_M_v4.png")
G = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (8, 8)).apply(cv2.cvtColor(cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA), 6)), (0, 0), 2)
m = np.zeros((1080, 1920), np.uint8); m[180:880, 670:1250] = 255
T = np.eye(2, 3, dtype=np.float32); cc, T = cv2.findTransformECC(G(b), G(g), T, cv2.MOTION_AFFINE, (3, 400, 1e-7), m, 5); print("ecc", round(cc, 3), T.round(3).tolist())
T[:, 2] *= K; g = cv2.warpAffine(g, T, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
cv2.imwrite(O + "real_v1/_rd3_al.png", g)
s = lambda a: cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA)
x, y = s(g), s(b); r = np.vstack([np.hstack([x[700:1080, 620:1300], y[700:1080, 620:1300]]), np.hstack([x[150:530, 620:1300], ((x[150:530, 620:1300].astype(int) + y[150:530, 620:1300]) // 2).astype(np.uint8)])]); cv2.imwrite(".preview/rost/_a.jpg", r, [1, 93])

# Step 2: one photograph, only small corrections. The colour of the wall is that of the set.
p = cv2.resize(cv2.imread("E:/Projects/bunker-media/references/locations/interview_set/v1/IS_M_window_empty.png"), (1920, 1080), interpolation=cv2.INTER_AREA).astype(np.float32)
q = s(g).astype(np.float32); w = np.ones((1080, 1920), np.float32); w[90:, 600:1330] = 0; w[560:, 560:1360] = 0
Z = lambda a, e: cv2.GaussianBlur(a, (0, 0), e)
f = (Z(p * w[..., None], 60) + 1e-3 * Z(p * w[..., None], 260)) / (Z(q * w[..., None], 60) + 1e-3 * Z(q * w[..., None], 260) + 1e-6)
f = f.mean(2, keepdims=True) * (f / f.mean(2, keepdims=True)) ** .8; print("gain", f[700, 960].round(3), f[200, 200].round(3))
o = g.astype(np.float32) * cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
# Step 3: the accepted face with the scar (NK_IS_M_v1, full 4K detail) on this head: aligned by the features, the light is taken from the new photograph.
v = cv2.imread(O + "interview_m_v1/NK_IS_M_v1.png"); X0, Y0, X1, Y1 = [round(q * K) for q in (820, 150, 1100, 490)]
D = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (6, 6)).apply(cv2.cvtColor(cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 6)), (0, 0), 2.5)
t0 = np.uint8(np.clip(o[Y0:Y1, X0:X1], 0, 255)); R0 = np.float32([[1.06, 0, 0], [0, 1.06, 0]]); ev, en = np.array([953.5, 263.]), np.array([954.5, 313.])        # the middle between the eyes, frame px
R0[:, 2] = (ev * K - 1.06 * (en * K - (X0, Y0))); R0[:, 2] += 0; L = P = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
poly = lambda *q: cv2.fillPoly(np.zeros((Y1 - Y0, X1 - X0), np.uint8), [np.int32([((x * K) - X0, (y * K) - Y0) for x, y in q])], 255)
face = poly((888, 245), (955, 215), (1022, 245), (1030, 320), (1015, 385), (985, 425), (955, 438), (925, 425), (897, 385), (880, 320))
first = cv2.warpAffine(v, R0, (X1 - X0, Y1 - Y0), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP)
A = np.eye(2, 3, dtype=np.float32); cc, A = cv2.findTransformECC(D(t0), D(first), A, cv2.MOTION_AFFINE, (3, 400, 1e-7), cv2.resize(face, (D(t0).shape[1], D(t0).shape[0])), 5); A[:, 2] *= 2; print("face ecc", round(cc, 3), A.round(3).tolist())
M3 = np.vstack([R0, [0, 0, 1]]) @ np.vstack([A, [0, 0, 1]]); h = cv2.warpAffine(v, M3[:2].astype(np.float32), (X1 - X0, Y1 - Y0), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP).astype(np.float32)
t = o[Y0:Y1, X0:X1]; e = 13 * K; r = (cv2.GaussianBlur(t, (0, 0), e) + 2) / (cv2.GaussianBlur(h, (0, 0), e) + 2); h *= r
w = cv2.GaussianBlur(cv2.erode(face, np.ones((15, 15))).astype(np.float32) / 255, (0, 0), 4 * K)[..., None]; o[Y0:Y1, X0:X1] = t * (1 - w) + h * w
# Step 4: the tattoo; the tip of the chair post at its real height; fine grain over everything
import sys; sys.path.insert(0, "design/characters/nik"); from tattoo import put
m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (round(1233 * K), round(776 * K)), (round(1256 * K), round(838 * K)), 255, -1); w = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2 * K)[..., None]; o = o * (1 - w) + np.roll(o, -round(30 * K), 0) * w
o = put(np.clip(o, 0, 255), 1124 * K, 862 * K, 55 * K, 52, .95).astype(np.float32)
o += cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2)[..., None] * 3
out = np.uint8(np.clip(o + .5, 0, 255)); cv2.imwrite(O + "interview_m_v1/NK_IS_M_v5.png", out); cv2.imwrite(O + "interview_m_v1/NK_IS_M_v5_1080.png", s(out)); cv2.imwrite(".preview/rost/_g.jpg", s(out), [1, 93])
F = lambda x, y, w, h: cv2.resize(out[int(y * K):int((y + h) * K), int(x * K):int((x + w) * K)], (1200, int(1200 * h / w)), interpolation=cv2.INTER_AREA)
cv2.imwrite(".preview/rost/_f.jpg", F(870, 190, 190, 240), [1, 93]); cv2.imwrite(".preview/rost/_h.jpg", F(1060, 740, 230, 190), [1, 93])
