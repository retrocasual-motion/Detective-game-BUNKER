# Nik, roll 07, wide: RW-1 (new photograph with the legs and the chair) + the sharp upper half of NK_IS_M_v5 in its window + the wall colour of the room plate -> NK_IS_W_v5.
import cv2, numpy as np
C = "E:/Projects/bunker-media/references/characters/nik/"; L = "E:/Projects/bunker-media/references/locations/interview_set/v1/"; S = (1376, 768)
g = cv2.imread(C + "real_v1/RW-1.png"); b = cv2.imread(C + "interview_m_v1/_wide5.png"); p = cv2.imread(L + "IS_wide_empty_1.png"); H, W = g.shape[:2]; d = lambda a: cv2.resize(a, S, interpolation=cv2.INTER_AREA)
G = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (8, 8)).apply(cv2.cvtColor(d(a), 6)), (0, 0), 1.5); k = W / S[0]
m = np.zeros(S[::-1], np.uint8); m[130:505, 540:850] = 255; T = np.eye(2, 3, dtype=np.float32); cc, T = cv2.findTransformECC(G(b), G(g), T, cv2.MOTION_AFFINE, (3, 400, 1e-7), m, 5); print("ecc", round(cc, 4), T.round(4).tolist())
T[:, 2] *= k; g = cv2.warpAffine(g, T, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
w = np.ones(S[::-1], np.float32); w[120:, 470:860] = 0; Z = lambda a, e: cv2.GaussianBlur(a, (0, 0), e); P, Q = [d(a).astype(np.float32) * w[..., None] for a in (p, g)]
f = (Z(P, 30) + 1e-3 * Z(P, 160)) / (Z(Q, 30) + 1e-3 * Z(Q, 160) + 1e-6); o = g.astype(np.float32) * cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
u = cv2.resize(cv2.imread(C + "interview_m_v1/NK_IS_M_v5.png"), (3378, 1885), interpolation=cv2.INTER_AREA).astype(np.float32); t = o[200:2085, 1074:4452]
Y, X = np.mgrid[:1885, :3378].astype(np.float32) * 1920 / 3378                  # frame px of the medium shot
poly = np.zeros((1885, 3378), np.uint8); cv2.fillPoly(poly, [np.int32([(x * 3378 / 1920, y * 3378 / 1920) for x, y in ((850, 160), (1070, 160), (1075, 370), (1190, 430), (1245, 760), (1230, 850), (1080, 960), (1010, 1052), (900, 1052), (840, 950), (690, 850), (675, 760), (745, 430), (850, 370))])], 255)
w = cv2.GaussianBlur(poly.astype(np.float32) / 255, (0, 0), 9)[..., None]; e = 45; h = u * (cv2.GaussianBlur(t, (0, 0), e) + 2) / (cv2.GaussianBlur(u, (0, 0), e) + 2)
n = cv2.GaussianBlur(cv2.erode(poly, np.ones((61, 61))).astype(np.float32) / 255, (0, 0), 30)[..., None]; h = h * (1 - n) + u * n * (p[260:1200, 1400:2000].mean((0, 1)) / u[60:1000, 326:926].mean((0, 1)))      # inside - the colours of the medium frame
o[200:2085, 1074:4452] = t * (1 - w) + h * w; o = np.uint8(np.clip(o + .5, 0, 255)); cv2.imwrite(C + "interview_m_v1/NK_IS_W_v5.png", o); cv2.imwrite(C + "interview_m_v1/NK_IS_W_v5_1080.png", cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/rost/_h.jpg", cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA), [1, 93]); cv2.imwrite(".preview/rost/_i.jpg", o[500:3072, 1700:3900][::2, ::2], [1, 93])
