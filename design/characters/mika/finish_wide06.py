# Mika, video 06, wide: the generated lowered leg (WM-2) goes into _wide_base.png; everything above the cut stays from the medium frame.
# Run from the repo root: python finish_wide06.py -> interview_m_v1/MK_IS_W_v1.png (+_1080)
import cv2
import numpy as np

D = "E:/Projects/bunker-media/references/characters/mika/interview_m_v1/"
X, Y, W, H = 1700, 1497, 2800, 1575
K = W / 1500                                                     # polygons are measured on a 1500 px wide view
base = cv2.imread(D + "_wide_base.png").astype(np.float32)
b = base[Y:Y + H, X:X + W].copy()
g = cv2.resize(cv2.imread(D + "WM-2.png"), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
gray = lambda a: cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY)


def poly(*p):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [(np.array(p) * K).astype(np.int32)], 255); return m


soft = lambda m, s: cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s)
legs = poly((530, 240), (790, 240), (765, 320), (745, 500), (715, 665), (800, 770), (790, 815), (660, 838), (560, 790), (560, 690), (555, 400))
legs = cv2.dilate(legs, np.ones((31, 31)))
M = np.eye(2, 3, dtype=np.float32)
cc, M = cv2.findTransformECC(gray(b), gray(g), M, cv2.MOTION_AFFINE, (3, 200, 1e-6), 255 - legs, 5)
print("ecc", round(cc, 4), M.round(3).tolist())
g = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
ok = (legs == 0).astype(np.float32)                              # smooth colour field measured outside the leg
n = cv2.GaussianBlur(ok, (0, 0), 120)[..., None] + 1e-4
g *= (cv2.GaussianBlur(b * ok[..., None], (0, 0), 120) / n + 1) / (cv2.GaussianBlur(g * ok[..., None], (0, 0), 120) / n + 1)
y = np.arange(H, dtype=np.float32)[:, None]
m = soft(cv2.dilate(legs, np.ones((15, 15))), 12) * np.clip((y - 470) / 100, 0, 1)      # the cut is at y = 588
m = np.maximum(m, soft(poly((325, 324), (385, 316), (440, 303), (494, 288), (502, 270), (545, 262), (560, 350), (500, 356), (400, 345), (320, 336)), 4))     # the seat
m = np.maximum(m, soft(poly((755, 262), (795, 240), (828, 272), (832, 300), (818, 334), (750, 338)), 5))
m = np.maximum(m, soft(poly((845, 225), (1300, 225), (1300, 372), (845, 372)), 7))     # a step in the wall tone at the cut
m = np.maximum(m, soft(poly((120, 262), (256, 262), (264, 304), (290, 311), (290, 372), (120, 372)), 6))
m = m[..., None]
base[Y:Y + H, X:X + W] = b * (1 - m) + g * m
gr = cv2.GaussianBlur(np.random.default_rng(6).normal(0, 1, base.shape[:2]).astype(np.float32), (0, 0), 1.1) * 4
out = np.clip(base + gr[..., None] + .5, 0, 255).astype(np.uint8)
cv2.imwrite(D + "MK_IS_W_v1.png", out)
cv2.imwrite(D + "MK_IS_W_v1_1080.png", cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA))
P = ".preview/mika_wide/"
cv2.imwrite(P + "_w.jpg", cv2.resize(out, (1920, 1072), interpolation=cv2.INTER_AREA), [1, 94])
cv2.imwrite(P + "_low.jpg", cv2.resize(out[1700:3072, 2000:4100], (1500, 980), interpolation=cv2.INTER_AREA))
