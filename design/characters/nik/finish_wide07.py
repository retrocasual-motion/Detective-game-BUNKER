# Nik, video 07, wide: the generated legs, boots and chair (NW07-2) go under the cut of _wide_base.png. Run from the repo root after wide_base.py.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/nik/interview_m_v1/"
X, Y, W, H = 1700, 1497, 2800, 1575; K = W / 1500                                # points are measured on a 1500 px view of the fragment
base = cv2.imread(D + "_wide_base.png").astype(np.float32); b = base[Y:Y + H, X:X + W].copy()
g = cv2.resize(cv2.imread(D + "NW07-2.png"), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
G = lambda a: cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
def poly(*p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [(np.array(p) * K).astype(np.int32)], 255); return m
soft = lambda m, s: cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s)
new = poly((225, 270), (930, 270), (930, 844), (225, 844))                       # everything here changed
M = np.eye(2, 3, dtype=np.float32); cc, M = cv2.findTransformECC(G(b), G(g), M, cv2.MOTION_AFFINE, (3, 200, 1e-6), 255 - new, 5); print("ecc", round(cc, 4), M.round(3).tolist())
g = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
ok = (new == 0).astype(np.float32); n = cv2.GaussianBlur(ok, (0, 0), 120)[..., None] + 1e-4
g *= (cv2.GaussianBlur(b * ok[..., None], (0, 0), 120) / n + 1) / (cv2.GaussianBlur(g * ok[..., None], (0, 0), 120) / n + 1)
y = np.arange(H, dtype=np.float32)[:, None] / K
m = soft(poly((205, 200), (960, 200), (960, 900), (205, 900)), 25) * np.clip((y - 215) / 45, 0, 1)                      # legs, chair, floor; the cut is at y = 309
m = np.maximum(m, soft(poly((920, 285), (1300, 285), (1300, 335), (920, 335)), 8) * 0)
hands = soft(poly((480, 130), (700, 130), (660, 235), (615, 276), (560, 280), (505, 235)), 5); m = (m * (1 - hands))[..., None]
base[Y:Y + H, X:X + W] = b * (1 - m) + g * m
gr = cv2.GaussianBlur(np.random.default_rng(6).normal(0, 1, base.shape[:2]).astype(np.float32), (0, 0), 1.1) * 4
out = np.clip(base + gr[..., None] + .5, 0, 255).astype(np.uint8)
cv2.imwrite(D + "NK_IS_W_v1.png", out); cv2.imwrite(D + "NK_IS_W_v1_1080.png", cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA))
P = ".preview/nik_wide/"; cv2.imwrite(P + "_w.jpg", cv2.resize(out, (1920, 1072), interpolation=cv2.INTER_AREA)); cv2.imwrite(P + "_low.jpg", cv2.resize(out[1600:3072, 1950:4050], (1500, 1051), interpolation=cv2.INTER_AREA))
