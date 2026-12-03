# Lea, video 05, wide: the generated lower legs (WL-1) go into _wide_base.png; everything above the cut stays from the approved medium frame.
# Run: python finish_wide05.py -> interview_m_v2/LE_IS_W_v1.png (+_1080)
import cv2
import numpy as np

D = "E:/Projects/bunker-media/references/characters/lea/interview_m_v2/"
X, Y, W, H = 1700, 1497, 2800, 1575
base = cv2.imread(D + "_wide_base.png").astype(np.float32)
b = base[Y:Y + H, X:X + W].copy()
g = cv2.resize(cv2.imread(D + "WL-1.png"), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
gray = lambda a: cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY)
pts = np.array([(1355, 480), (1700, 480), (1960, 480), (2150, 760), (2560, 1060), (2480, 1180), (1960, 1150), (1770, 800), (1770, 1574), (1390, 1574), (1400, 600)])
legs = np.zeros((H, W), np.uint8)
cv2.fillPoly(legs, [pts], 255)
legs = cv2.dilate(legs, np.ones((61, 61)))
M = np.eye(2, 3, dtype=np.float32)
try:
    cc, M = cv2.findTransformECC(gray(b), gray(g), M, cv2.MOTION_AFFINE, (3, 200, 1e-6), 255 - legs, 5)
    print("ecc", round(cc, 4), M.round(3).tolist())
except cv2.error as e:
    print(e)
g = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
ok = (legs == 0).astype(np.float32)                              # smooth colour field measured outside the legs
s = 120
n = cv2.GaussianBlur(ok, (0, 0), s)[..., None] + 1e-4
g *= (cv2.GaussianBlur(b * ok[..., None], (0, 0), s) / n + 1) / (cv2.GaussianBlur(g * ok[..., None], (0, 0), s) / n + 1)
m = cv2.GaussianBlur(cv2.dilate(legs, np.ones((15, 15))).astype(np.float32) / 255, (0, 0), 14)
y = np.arange(H, dtype=np.float32)[:, None]
m *= np.clip((y - 500) / 75, 0, 1)                               # the cut is at y = 588: fade in above it
seat = np.zeros((H, W), np.uint8)                                # the whole seat from the same picture, otherwise a texture seam is seen
cv2.fillPoly(seat, [np.array([(560, 560), (600, 440), (760, 425), (1200, 500), (1440, 560), (1440, 690), (640, 690), (570, 620)])], 255)
m = np.maximum(m, cv2.GaussianBlur(seat.astype(np.float32) / 255, (0, 0), 9))
m[:, :W] = np.where(np.arange(W)[None] < 1150, cv2.GaussianBlur(seat.astype(np.float32) / 255, (0, 0), 9), m)
m = m[..., None]
base[Y:Y + H, X:X + W] = b * (1 - m) + g * m
rng = np.random.default_rng(6)
gr = cv2.GaussianBlur(rng.normal(0, 1, base.shape[:2]).astype(np.float32), (0, 0), 1.1) * 4
out = np.clip(base + gr[..., None] + .5, 0, 255).astype(np.uint8)
cv2.imwrite(D + "LE_IS_W_v1.png", out)
cv2.imwrite(D + "LE_IS_W_v1_1080.png", cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA))
P = ".preview/lea_wide/"
cv2.imwrite(P + "LE_video05_wide.jpg", cv2.resize(out, (1920, 1072), interpolation=cv2.INTER_AREA), [1, 94])
cv2.imwrite(P + "_low.jpg", cv2.resize(out[1800:3072, 2200:4500], (1500, 830), interpolation=cv2.INTER_AREA))
